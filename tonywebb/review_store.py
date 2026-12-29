"""Durable review overlay. Inputs are immutable; exports are reproducible snapshots.

SQLite owns decisions, not the browser. Candidate identity is derived from its
original collection/key, never from a human's edited value. Evidence versions
and optimistic revisions prevent silent reuse of stale approvals.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
import uuid
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .config import COLLECTION_NAME, VALID_CONTENT_TYPES, Collection
from .evaluate import IndexRow, evaluate
from .normalize import normalize_date, symmetric_matchup_key, title_key


FIELDS = ["matchup", "page", "date", "content_type", "collection", "pages"]
STATUSES = {"approved", "rejected", "deferred", "pending"}
DATE_REASONS = {
    "publication_date": "Publication date used as match date",
    "wrong_saturday": "Wrong Saturday",
    "wrong_cutting": "Date belongs to another cutting",
    "misread_date": "Date misread in scan",
    "other": "Other date reason",
}


def validate_date_reason(reason):
    if reason is not None and (not isinstance(reason, str) or reason not in DATE_REASONS):
        raise ValueError("Choose a listed date reason or clear the selection.")


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def index_key(row):
    return (symmetric_matchup_key(row["matchup"])
            if row["content_type"] in {"match information", "fixture information"}
            else title_key(row["matchup"]))


ADDED_REASON = "Added by reviewer"


def matches_willis(payload):
    """Whether a model index found this Willis entry with the same date.

    Candidates are already grouped by title, page and content type. Only the
    Willis index counts: the 1939 reference is a different person's work.
    """
    candidates = payload.get("candidates", [])
    dates = {c["value"]["date"] for c in candidates
             if c["reference"] and "willis" in Path(c["source"]).name.lower()}
    return any(not c["reference"] and c["value"]["date"] in dates for c in candidates)


def review_status(payload, evidence_hash, decision):
    """(status, approved by matching Willis) for an item and its latest decision, if any.

    A match stands in for an approval nobody has made. It never overrides a
    correction, rejection, draft or reopened review.
    """
    if decision is None:
        return ("approved", True) if matches_willis(payload) else ("pending", False)
    if decision["status"] == "pending" or decision["evidence_hash"] == evidence_hash:
        return decision["status"], False
    # The evidence changed, but the approved value is still the matched Willis entry.
    if decision["status"] == "approved" and decision["value"] == payload["baseline"] and matches_willis(payload):
        return "approved", True
    return "needs_recheck", False


def labels_for(status):
    return {"needs_recheck": "evidence changed", "date_confirmed": "date confirmed"}.get(status, status)


class ReviewConflict(ValueError):
    """A different tab or import changed the evidence or decision being edited."""


class ReviewStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY, collection TEXT NOT NULL,
                    kind TEXT NOT NULL, page INTEGER NOT NULL,
                    payload TEXT NOT NULL, evidence_hash TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1
                );
                CREATE TABLE IF NOT EXISTS decisions (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id TEXT NOT NULL REFERENCES items(id),
                    status TEXT NOT NULL, value TEXT NOT NULL,
                    evidence_hash TEXT NOT NULL, note TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS decisions_item ON decisions(item_id, seq);
                CREATE TABLE IF NOT EXISTS imports (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL, report TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS page_checks (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    collection TEXT NOT NULL, page INTEGER NOT NULL,
                    complete INTEGER NOT NULL, entries TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                -- Where each entry falls on its page. Kept out of the item payload:
                -- a new order is not new evidence and must not reopen approvals.
                CREATE TABLE IF NOT EXISTS entry_order (
                    item_id TEXT PRIMARY KEY REFERENCES items(id),
                    position INTEGER NOT NULL
                );
            """)
            from .date_undo import initialize
            initialize(db)
            for table in ("decisions", "date_skip_reviews"):
                if "date_reason" not in {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}:
                    db.execute(f"ALTER TABLE {table} ADD COLUMN date_reason TEXT")

            from . import date_report
            date_report.initialize(db)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def import_items(self, items, collections, report):
        """Replace the active candidate snapshot atomically; retain all decisions."""
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            # Resolve working transcription overlays while holding the write
            # lock: a decision saved during source loading must not be missed.
            working_hashes = {}
            for item in items:
                if item["kind"] != "transcript":
                    continue
                d = db.execute("SELECT status,value FROM decisions WHERE item_id=? ORDER BY seq DESC LIMIT 1",
                               (item["id"],)).fetchone()
                value = json.loads(d["value"]) if d and d["status"] != "pending" else item["payload"]["baseline"]
                working_hashes[(item["collection"], item["page"])] = digest(value["text"])
            for collection in collections:
                db.execute("UPDATE items SET active=0 WHERE collection=?", (collection,))
            for item in items:
                content = dict(item["payload"])
                if item["kind"] == "index":
                    content["transcript_hash"] = working_hashes.get((item["collection"], item["page"]))
                payload = encode(content)
                db.execute("""INSERT INTO items VALUES (?, ?, ?, ?, ?, ?, 1)
                    ON CONFLICT(id) DO UPDATE SET payload=excluded.payload,
                    evidence_hash=excluded.evidence_hash, active=1""",
                    (item["id"], item["collection"], item["kind"], item["page"],
                     payload, digest(content)))
                db.execute("DELETE FROM entry_order WHERE item_id=?", (item["id"],))
                if item.get("position") is not None:
                    db.execute("INSERT INTO entry_order VALUES (?,?)", (item["id"], item["position"]))
            self._keep_added(db, items, collections, working_hashes)
            db.execute("INSERT INTO imports(created_at, report) VALUES (?, ?)",
                       (now(), encode(report)))

    @staticmethod
    def _keep_added(db, items, collections, working_hashes):
        """Entries a reviewer added have no source file, so an import must not retire them."""
        imported = {(i["collection"], i["page"], i["payload"]["baseline"]["content_type"],
                     index_key(i["payload"]["baseline"])) for i in items if i["kind"] == "index"}
        for row in db.execute("SELECT * FROM items WHERE kind='index' AND active=0").fetchall():
            payload = json.loads(row["payload"])
            if not payload.get("added") or row["collection"] not in collections:
                continue
            base = payload["baseline"]
            found = (row["collection"], row["page"], base["content_type"], index_key(base)) in imported
            payload["reasons"] = [ADDED_REASON] + (["Now also in the imported sources"] if found else [])
            payload["transcript_hash"] = working_hashes.get((row["collection"], row["page"]))
            db.execute("UPDATE items SET payload=?,evidence_hash=?,active=1 WHERE id=?",
                       (encode(payload), digest(payload), row["id"]))

    def add_entry(self, *, collection, page, value, note=""):
        """Record a match that no source found. Adding it from the scan is an approval."""
        if not isinstance(page, int) or isinstance(page, bool):
            raise ValueError("Page must be a positive whole number")
        if not isinstance(note, str) or len(note) > 10000:
            raise ValueError("Notes must be text, at most 10,000 characters")
        if not isinstance(value, dict):
            raise ValueError("Enter the details of the missing entry")
        value = validate_value("index", {**value, "page": page}, "approved")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            on_page = [i for i in self._items(db, collection, page) if i["active"]]
            if not on_page:
                raise ValueError("This page is not in the imported sources")
            for item in on_page:
                if item["kind"] == "index" and all(
                        f(item["value"]) == f(value) for f in
                        (index_key, lambda v: v["date"], lambda v: v["content_type"])):
                    raise ReviewConflict(f"Page {page} already has this entry ({labels_for(item['status'])}): "
                                         f"{item['value']['matchup']}. Open it from the page list instead.")
            transcript = next((i for i in on_page if i["kind"] == "transcript"), None)
            payload = {"title": value["matchup"], "baseline": value, "candidates": [], "added": True,
                       "reasons": [ADDED_REASON], "priority": 2,
                       "transcript_hash": digest(transcript["value"]["text"]) if transcript else None,
                       "image_url": Collection.from_arg(collection).page_url(page)}
            item = make_item(collection, "index", page, ["added", uuid.uuid4().hex], payload)
            evidence = digest(payload)
            db.execute("INSERT INTO items VALUES (?,?,?,?,?,?,1)",
                       (item["id"], collection, "index", page, encode(payload), evidence))
            db.execute("""INSERT INTO decisions (item_id,status,value,evidence_hash,note,created_at)
                          VALUES (?,'approved',?,?,?,?)""",
                       (item["id"], encode(value), evidence, note, now()))
        return self.detail(item["id"])

    @staticmethod
    def _page_checks(db, items):
        """Latest page-complete marks as {collection: {page: check}}.

        A mark needs rechecking once an entry that was listed when the page was
        checked is no longer in the sources: the list may now lack that match.
        New entries can't make a complete page incomplete, so they don't matter.
        """
        by_id = {i["id"]: i for i in items}
        result = {}
        for row in db.execute("""SELECT * FROM page_checks WHERE seq IN
                                 (SELECT MAX(seq) FROM page_checks GROUP BY collection,page)"""):
            lost = [by_id[e]["value"]["matchup"] for e in json.loads(row["entries"])
                    if e in by_id and not by_id[e]["active"]]
            result.setdefault(row["collection"], {})[row["page"]] = {
                "status": "unchecked" if not row["complete"] else "recheck" if lost else "complete",
                "revision": row["seq"], "checked_at": row["created_at"],
                "lost": sorted(lost) if row["complete"] else []}
        return result

    def page_checks(self):
        with self.connect() as db:
            db.execute("BEGIN")
            return self._page_checks(db, self._items(db))

    def check_page(self, *, collection, page, complete, revision, entries):
        """Mark that every match on the scan is listed, or withdraw that mark."""
        if not isinstance(complete, bool) or not isinstance(page, int) or isinstance(page, bool):
            raise ValueError("Incomplete page check; refresh the queue")
        if not isinstance(entries, list) or not all(isinstance(e, str) for e in entries):
            raise ValueError("Incomplete page check; refresh the queue")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            items = [i for i in self._items(db, collection, page) if i["active"]]
            if not items:
                raise ValueError("This page is not in the imported sources")
            current = sorted(i["id"] for i in items if i["kind"] == "index" and i["status"] != "rejected")
            latest = db.execute("SELECT MAX(seq) FROM page_checks WHERE collection=? AND page=?",
                                (collection, page)).fetchone()[0] or 0
            if revision != latest or sorted(entries) != current:
                raise ReviewConflict("This page changed in another tab or import. "
                                     "Refresh the queue and check the list again.")
            db.execute("INSERT INTO page_checks (collection,page,complete,entries,created_at) VALUES (?,?,?,?,?)",
                       (collection, page, int(complete), encode(current), now()))
            return self._page_checks(db, items)[collection][page]

    @staticmethod
    def _decode(row):
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        item["decision"] = json.loads(item.pop("decision_json")) if item.get("decision_json") else None
        decision = item["decision"]
        item["revision"] = decision["seq"] if decision else 0
        item["status"], item["matches_willis"] = review_status(item["payload"], item["evidence_hash"], decision)
        item["stale"] = item["status"] == "needs_recheck"
        item["value"] = (decision["value"] if decision and decision["status"] != "pending"
                         else item["payload"]["baseline"])
        return item

    def _items(self, db, collection=None, page=None):
        # Avoid requiring SQLite's optional JSON extensions.
        latest = {row["item_id"]: dict(row) for row in db.execute("""
            SELECT d.* FROM decisions d JOIN
            (SELECT item_id, MAX(seq) AS seq FROM decisions GROUP BY item_id) x
            ON d.seq=x.seq""")}
        result = []
        where, args = ("WHERE collection=? AND page=?", (collection, page)) if collection is not None else ("", ())
        for row in db.execute(f"""SELECT items.*, entry_order.position FROM items
                                  LEFT JOIN entry_order ON entry_order.item_id=items.id
                                  {where} ORDER BY collection,page,kind,id""", args):
            item = dict(row)
            d = latest.get(item["id"])
            if d:
                d["value"] = json.loads(d["value"])
            item["decision_json"] = encode(d) if d else None
            result.append(self._decode(item))
        return result

    def items(self):
        with self.connect() as db:
            return self._items(db)

    @staticmethod
    def _queue_version(db):
        row = db.execute("""SELECT (SELECT COALESCE(MAX(seq),0) FROM imports),
                                   (SELECT COALESCE(MAX(seq),0) FROM decisions)""").fetchone()
        return list(row)

    def queue_snapshot(self):
        with self.connect() as db:
            db.execute("BEGIN")
            return self._items(db), self._queue_version(db)

    def detail(self, item_id):
        with self.connect() as db:
            db.execute("BEGIN")
            row = db.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()
            if not row:
                raise KeyError("Review item not found")
            history = [dict(r) for r in db.execute(
                "SELECT * FROM decisions WHERE item_id=? ORDER BY seq DESC", (item_id,))]
            for d in history:
                d["value"] = json.loads(d["value"])
            item = dict(row)
            item["decision_json"] = encode(history[0]) if history else None
            item = self._decode(item)
            item["history"] = history
            if item["kind"] == "index":
                transcript = db.execute("SELECT id FROM items WHERE collection=? AND page=? "
                                        "AND kind='transcript' AND active=1",
                                        (item["collection"], item["page"])).fetchone()
                item["transcript_id"] = transcript["id"] if transcript else None
            return item

    def save(self, item_id, *, status, value, note, revision, evidence_hash, date_reason=None):
        validate_date_reason(date_reason)
        if status not in STATUSES:
            raise ValueError("Unknown decision status")
        if not isinstance(note, str) or len(note) > 10000:
            raise ValueError("Notes must be text, at most 10,000 characters")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()
            if not row or not row["active"]:
                raise ReviewConflict("This item is no longer in the imported sources. Refresh the queue.")
            if date_reason and row["kind"] != "index":
                raise ValueError("Date reasons apply to index entries.")
            prior_version = self._queue_version(db)
            latest = db.execute("SELECT seq,status,value FROM decisions WHERE item_id=? ORDER BY seq DESC LIMIT 1",
                                (item_id,)).fetchone()
            if revision != (latest["seq"] if latest else 0) or evidence_hash != row["evidence_hash"]:
                raise ReviewConflict("This item changed in another tab or import. Reload it before saving.")
            if status == "pending":
                value = json.loads(row["payload"])["baseline"]
            else:
                value = validate_value(row["kind"], value, status)
                if row["kind"] == "index" and value["page"] != row["page"]:
                    raise ValueError("The source page is fixed for this candidate. Correct its source file and re-import to move it.")
            before = None
            if date_reason:
                working = (json.loads(latest["value"]) if latest and latest["status"] != "pending"
                           else json.loads(row["payload"])["baseline"])
                before = working["date"]
            db.execute("""INSERT INTO decisions
                (item_id,status,value,evidence_hash,note,created_at,date_reason,date_before) VALUES (?,?,?,?,?,?,?,?)""",
                (item_id, status, encode(value), evidence_hash, note, now(), date_reason, before))
            # A changed transcription invalidates index approvals on that page.
            # Bind their evidence to the current working transcription, so an
            # unchanged approval/defer/reopen doesn't spuriously invalidate them.
            if row["kind"] == "transcript":
                text_hash = digest(value["text"])
                for idx in db.execute("SELECT * FROM items WHERE collection=? AND page=? AND kind='index'",
                                      (row["collection"], row["page"])).fetchall():
                    payload = json.loads(idx["payload"])
                    payload["transcript_hash"] = text_hash
                    db.execute("UPDATE items SET payload=?,evidence_hash=? WHERE id=?",
                               (encode(payload), digest(payload), idx["id"]))
            version = self._queue_version(db)
        result = self.detail(item_id)
        result["prior_queue_version"] = prior_version
        result["queue_version"] = version
        return result

    @staticmethod
    def _cutting_entries(db, anchor):
        source = db.execute("SELECT collection,page FROM items WHERE id=? AND active=1",
                            (anchor,)).fetchone()
        if not source:
            raise ReviewConflict("The source item was removed. Reopen the cutting.")
        entries = {}
        for row in db.execute("""SELECT i.*, d.seq, d.status, d.value, d.evidence_hash AS reviewed_hash
                FROM items i LEFT JOIN decisions d ON d.seq = (
                    SELECT MAX(seq) FROM decisions WHERE item_id=i.id)
                WHERE i.collection=? AND i.page=? AND i.kind='index' AND i.active=1
                ORDER BY i.id""", tuple(source)):
            payload = json.loads(row["payload"])
            decision = row["status"] or "pending"
            value = json.loads(row["value"]) if decision != "pending" else payload["baseline"]
            status, _ = review_status(payload, row["evidence_hash"], {
                "status": decision, "value": value, "evidence_hash": row["reviewed_hash"]} if row["status"] else None)
            entries[row["id"]] = {
                "id": row["id"], "value": value, "revision": row["seq"] or 0,
                "evidence_hash": row["evidence_hash"], "eligible": decision != "rejected",
                "status": status,
                "dates": sorted({c["value"]["date"] for c in payload["candidates"]}),
            }
        return entries

    def cutting_entries(self, anchor):
        with self.connect() as db:
            db.execute("BEGIN")
            entries = self._cutting_entries(db, anchor)
            placed = dict(db.execute("SELECT item_id,position FROM entry_order").fetchall())
            return sorted(entries.values(), key=lambda entry: (
                placed.get(entry["id"], float("inf")), entry["value"]["matchup"].casefold()))

    def cutting_dates(self, *, anchor, cutting, cutting_date, selections, preview=None, commit=False, date_reason=None):
        validate_date_reason(date_reason)
        if not isinstance(cutting, str) or len(cutting) > 300:
            raise ValueError("Use a cutting description of up to 300 characters.")
        if not isinstance(cutting_date, str) or not re.fullmatch(r"[0-9]{8}", cutting_date):
            raise ValueError("Enter a complete cutting date.")
        try:
            printed = date.fromisoformat(cutting_date)
        except ValueError as exc:
            raise ValueError("Enter a valid calendar date for the cutting.") from exc
        if not isinstance(selections, list) or not selections:
            raise ValueError("Select at least one entry from the cutting.")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE" if commit else "BEGIN")
            entries = self._cutting_entries(db, anchor)
            changes = []
            seen = set()
            for selection in selections:
                if not isinstance(selection, dict) or set(selection) != {"id", "revision", "evidence_hash", "rule"}:
                    raise ValueError("Invalid selection. Reopen the cutting.")
                key = selection["id"]
                entry = entries.get(key)
                if key in seen or not entry or not entry["eligible"]:
                    raise ReviewConflict("The selection includes an unavailable entry. Reopen the cutting.")
                seen.add(key)
                if any(entry[k] != selection[k] for k in ("revision", "evidence_hash")):
                    raise ReviewConflict("An entry changed. Reopen the cutting and preview it again.")
                rule = selection["rule"]
                if rule == "cutting":
                    resolved = printed
                elif isinstance(rule, str) and re.fullmatch("previous-[0-6]", rule):
                    offset = (printed.weekday() - int(rule[-1])) % 7 or 7
                    if offset >= printed.toordinal():
                        raise ValueError("The calculated date is outside the calendar.")
                    resolved = printed - timedelta(days=offset)
                else:
                    raise ValueError("Unknown date rule.")
                changes.append({"id": key, "title": entry["value"]["matchup"],
                                "content_type": entry["value"]["content_type"],
                                "before": entry["value"]["date"], "after": resolved.isoformat().replace("-", ""),
                                "rule": rule, "status": "approved" if entry["status"] == "approved" else "date_confirmed"})
            fingerprint = digest([anchor, cutting.strip(), cutting_date, selections, changes, date_reason])
            if not commit:
                return {"preview": fingerprint, "changes": changes}
            if preview != fingerprint:
                raise ReviewConflict("The preview changed. Preview the corrections again.")
            batch = uuid.uuid4().hex
            timestamp = now()
            for change in changes:
                entry = entries[change["id"]]
                note = (f"Cutting date {cutting_date} ({cutting.strip() or 'selected cutting'}). "
                        f"Index date {change['before'] or 'unknown'} → {change['after']}. "
                        f"Rule: {change['rule']}. Batch {batch}.")
                value = {**entry["value"], "date": change["after"]}
                decision = db.execute("""INSERT INTO decisions (item_id,status,value,evidence_hash,note,created_at,date_reason,date_before)
                              VALUES (?,?,?,?,?,?,?,?)""",
                           (entry["id"], change["status"], encode(value), entry["evidence_hash"], note, timestamp, date_reason, change["before"]))
                db.execute("INSERT INTO date_batch_members VALUES (?,?,?,?,NULL)",
                           (decision.lastrowid, batch, cutting.strip() or "selected cutting", cutting_date))
            return {"batch": batch, "count": len(changes)}

    def date_reason_counts(self, collection=None):
        from . import date_report
        with self.connect() as db:
            return date_report.counts(db, collection)

    def date_reason_groups(self, reason, collection=None):
        from . import date_report
        if reason not in DATE_REASONS:
            raise KeyError("Unknown date correction reason")
        with self.connect() as db:
            return date_report.groups(db, reason, collection)

    def latest_import(self):
        with self.connect() as db:
            row = db.execute("SELECT report FROM imports ORDER BY seq DESC LIMIT 1").fetchone()
            return json.loads(row[0]) if row else None

    def export(self, output_dir: Path):
        """Write a new snapshot directory, publishing it only after all files exist."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
        staging = output_dir / (".building-" + name)
        staging.mkdir()
        with self.connect() as db:
            db.execute("BEGIN")  # one consistent snapshot, even while another tab saves
            all_items = self._items(db)
            decisions = [dict(r) for r in db.execute("SELECT * FROM decisions ORDER BY seq")]
            skip_reviews = [dict(r) for r in db.execute("SELECT * FROM date_skip_reviews ORDER BY member_seq")]
            members = db.execute("SELECT * FROM date_batch_members ORDER BY decision_seq").fetchall()
            checks = [dict(r) for r in db.execute("SELECT * FROM page_checks ORDER BY seq")]
            page_checks = self._page_checks(db, all_items)
            imported = db.execute("SELECT report FROM imports ORDER BY seq DESC LIMIT 1").fetchone()
        manifest = {"created_at": now(), "collections": {},
                    "warning": "Corrected files are working drafts. Only approved_index.csv and "
                               "approved_transcripts contain current explicit approvals.",
                    "import": json.loads(imported[0]) if imported else None,
                    "inactive_items": sum(not i["active"] for i in all_items)}
        active = [i for i in all_items if i["active"]]
        for collection in sorted({i["collection"] for i in active}):
            folder = staging / collection
            folder.mkdir()
            items = [i for i in active if i["collection"] == collection]
            corrected, approved, pending = [], [], []
            for item in items:
                # A rejected decision remains rejected in draft output when stale;
                # its changed evidence still appears in the needs-recheck list.
                decision_status = item["decision"]["status"] if item["decision"] else "pending"
                if item["kind"] == "index" and decision_status != "rejected":
                    corrected.append(dict(item["value"]))
                    if item["status"] == "approved":
                        approved.append(dict(item["value"]))
                elif item["kind"] == "transcript":
                    filename = Collection.from_arg(collection).page_filename(item["page"])
                    for subdir in ["corrected_transcripts"] + (["approved_transcripts"]
                                                              if item["status"] == "approved" else []):
                        target = folder / subdir
                        target.mkdir(exist_ok=True)
                        (target / filename).write_text(item["value"]["text"], encoding="utf-8")
                if item["status"] not in {"approved", "rejected"}:
                    pending.append({"id": item["id"], "kind": item["kind"], "page": item["page"],
                                    "status": item["status"], "title": item["payload"]["title"]})
            for filename, rows in [("corrected_index.csv", corrected), ("approved_index.csv", approved)]:
                write_index(folder / filename, rows)
            write_csv(folder / "pending.csv", ["id", "kind", "page", "status", "title"], pending)
            pages = page_summary(items, page_checks.get(collection, {}))
            write_csv(folder / "pages.csv", list(pages[0]), pages)
            manifest["collections"][collection] = {
                "pages": dict(Counter(p["page_check"] for p in pages)),
                "items": len(items), "statuses": dict(Counter(i["status"] for i in items)),
                "corrected_index_rows": len(corrected), "approved_index_rows": len(approved),
                "pending_items": len(pending)}
        for d in decisions:
            d["value"] = json.loads(d["value"])
        (staging / "decisions.jsonl").write_text("".join(encode(d) + "\n" for d in decisions), encoding="utf-8")
        (staging / "skipped_date_reviews.jsonl").write_text(
            "".join(encode(review) + "\n" for review in skip_reviews), encoding="utf-8")
        # Candidate snapshots make each export independently auditable.
        (staging / "items.jsonl").write_text("".join(encode(i) + "\n" for i in all_items), encoding="utf-8")
        (staging / "manifest.json").write_text(encode(manifest) + "\n", encoding="utf-8")
        # A portable database backup from the exact exported snapshot, including
        # inactive items and all historical approvals. No live-file copying.
        backup = ReviewStore(staging / "review.sqlite3")
        with backup.connect() as db:
            for item in all_items:
                db.execute("INSERT INTO items VALUES (?,?,?,?,?,?,?)",
                           (item["id"], item["collection"], item["kind"], item["page"],
                            encode(item["payload"]), item["evidence_hash"], item["active"]))
                if item["position"] is not None:
                    db.execute("INSERT INTO entry_order VALUES (?,?)", (item["id"], item["position"]))
            for d in decisions:
                db.execute("""INSERT INTO decisions(seq,item_id,status,value,evidence_hash,note,created_at,date_reason,date_before)
                              VALUES (?,?,?,?,?,?,?,?,?)""",
                           (d["seq"], d["item_id"], d["status"], encode(d["value"]),
                            d["evidence_hash"], d["note"], d["created_at"], d["date_reason"], d["date_before"]))
            db.executemany("INSERT INTO date_batch_members VALUES (?,?,?,?,?)", members)
            db.executemany("""INSERT INTO date_skip_reviews(member_seq,action,reviewed_seq,result_seq,reviewed_at,
                                                         date_reason,kept_date,kept_title) VALUES
                              (:member_seq,:action,:reviewed_seq,:result_seq,:reviewed_at,:date_reason,:kept_date,:kept_title)""", skip_reviews)
            db.executemany("INSERT INTO page_checks VALUES (:seq,:collection,:page,:complete,:entries,:created_at)", checks)
            if imported:
                db.execute("INSERT INTO imports(created_at,report) VALUES (?,?)",
                           (manifest["created_at"], imported[0]))
        final = output_dir / name
        staging.rename(final)
        return {"path": str(final.resolve()), "manifest": manifest}


def page_summary(items, checks):
    """One row per page: whether its list was checked, and how far its entries are reviewed."""
    rows = []
    for page in sorted({i["page"] for i in items}):
        counts = Counter(i["status"] for i in items if i["page"] == page and i["kind"] == "index")
        check = checks.get(page, {"status": "unchecked", "checked_at": ""})
        rows.append({"page": page, "page_check": check["status"],
                     "checked_at": check["checked_at"] if check["status"] != "unchecked" else "",
                     "approved": counts["approved"], "rejected": counts["rejected"],
                     "awaiting_review": sum(counts.values()) - counts["approved"] - counts["rejected"]})
    return rows


def validate_value(kind, value, status):
    if not isinstance(value, dict):
        raise ValueError("A decision needs an edited value")
    if kind == "transcript":
        if status == "rejected":
            raise ValueError("A transcription page cannot be rejected; defer it or correct the text")
        if not isinstance(value.get("text"), str) or not value["text"].strip():
            raise ValueError("Transcription must contain text")
        if len(value["text"]) > 1000000:
            raise ValueError("Transcription is too large")
        return {"text": value["text"]}
    title = value.get("matchup", "")
    if not isinstance(title, str) or not title.strip() or len(title) > 3000:
        raise ValueError("Enter a title or matchup (at most 3,000 characters)")
    page = value.get("page")
    if isinstance(page, bool) or not isinstance(page, int) or page < 1:
        raise ValueError("Page must be a positive whole number")
    content_type = value.get("content_type")
    if content_type not in VALID_CONTENT_TYPES | {"event information"}:
        raise ValueError("Choose a supported content type")
    raw_date = value.get("date", "")
    if not isinstance(raw_date, str):
        raise ValueError("Date must be text")
    if raw_date:
        if not re.fullmatch(r"\d{8}", raw_date):
            raise ValueError("Use YYYYMMDD, YYYYMM00, YYYY0000, or leave the date blank")
        y, m, d = int(raw_date[:4]), int(raw_date[4:6]), int(raw_date[6:])
        if not 1 <= y <= 9999 or not 0 <= m <= 12 or (m == 0 and d != 0):
            raise ValueError("Invalid date")
        if m and d:
            try:
                date(y, m, d)
            except ValueError as exc:
                raise ValueError("Invalid calendar date") from exc
    return {"matchup": title.strip(), "page": page, "date": raw_date,
            "content_type": content_type, "collection": COLLECTION_NAME, "pages": 1}


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_index(path, rows):
    pages = defaultdict(set)
    for row in rows:
        pages[(index_key(row), row["date"], row["content_type"])].add(row["page"])
    for row in rows:
        row["pages"] = len(pages[(index_key(row), row["date"], row["content_type"])])
    write_csv(path, FIELDS, sorted(rows, key=lambda r: (r["page"], r["matchup"], r["date"])))


def make_item(collection, kind, page, key, payload):
    return {"id": digest([collection, kind, page, key]), "collection": collection,
            "kind": kind, "page": page, "payload": payload}


def page_order(sequences):
    """Merge several sources' reading orders of one page into a single order.

    Each source lists its entries in the order it read them, but none lists
    them all. Start from the longest list and slot each entry it lacks in after
    the entry it follows in its own source. Between lists of equal length, the
    one given first leads.
    """
    order = []
    for sequence in sorted(sequences, key=len, reverse=True):
        placed = set(order)
        previous = None
        for n, entry in enumerate(sequence):
            if entry not in placed:
                if previous is not None:
                    at = order.index(previous) + 1
                else:
                    following = next((e for e in sequence[n + 1:] if e in placed), None)
                    at = order.index(following) if following is not None else len(order)
                order.insert(at, entry)
                placed.add(entry)
            previous = entry
    return order


def _read_review_index(path, warnings):
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not set(FIELDS[:4]) <= set(reader.fieldnames or []):
            raise ValueError(f"Missing index columns in {path}; import cancelled")
        seen = set()
        for line_no, raw in enumerate(reader, 2):
            try:
                row = {"matchup": (raw.get("matchup") or "").strip(),
                       "page": int(raw.get("page") or "0"),
                       "date": normalize_date(raw.get("date") or ""),
                       "content_type": (raw.get("content_type") or "").strip().lower()}
                row = validate_value("index", row, "approved")
            except (ValueError, TypeError) as exc:
                warnings.append(f"{path.name}:{line_no}: {exc}")
                continue
            marker = encode(row)
            if marker in seen:
                continue
            seen.add(marker)
            rows.append(row)
    return rows


def _evaluation_rows(rows):
    return [IndexRow(r["matchup"], r["page"], r["date"], r["content_type"]) for r in rows]


def _review_indexes(root, profile, collection, warnings):
    slug = collection.slug
    files = []
    for pattern in profile["index_patterns"]:
        files.extend(root.glob(pattern))
    exclude = profile.get("exclude_index_suffixes", [])
    files = sorted({p for p in files if not any(p.name.endswith(s) for s in exclude)})
    # Unsuffixed files are the historical default collection. Explicitly
    # season-suffixed new runs must never leak through the broad 1895 glob.
    files = [p for p in files if not (match := re.search(r"_((?:18|19|20)\d{2})\.csv$", p.name))
             or match[1] == collection.season]
    reference = root / profile["reference_index"]
    if not reference.is_file() or not files:
        raise ValueError(f"Missing index sources for {slug}; import cancelled")
    files = sorted(set(files) - {reference})
    models = profile.get("model_indexes")
    if models is None:
        # Older custom manifests treat each matching file as a separate source.
        return {p: _read_review_index(p, warnings) for p in sorted([reference, *files])}, {}

    available = {p.name: p for p in files}
    if len(available) != len(files):
        raise ValueError(f"Ambiguous index filenames for {slug}")
    if not isinstance(models, dict) or not models:
        raise ValueError(f"Expected model indexes for {slug}")
    indexes = {reference: _read_review_index(reference, warnings)}
    truth = _evaluation_rows(indexes[reference])
    if not truth:
        raise ValueError(f"No usable reference rows for {slug}")
    selection = {}
    assigned = set()
    for model, names in models.items():
        if not model.strip() or not isinstance(names, list) or not all(isinstance(n, str) for n in names):
            raise ValueError(f"Invalid index list for {model} in {slug}")
        if assigned.intersection(names) or len(set(names)) != len(names) or reference.name in names:
            raise ValueError(f"Duplicate or reference index assigned to {model} in {slug}")
        assigned.update(names)
        candidates = {}
        for name in sorted(names):
            if name not in available:
                warnings.append(f"{slug}: {model} index unavailable: {name}")
                continue
            rows = _read_review_index(available[name], warnings)
            if rows:
                candidates[name] = rows
            else:
                warnings.append(f"{slug}: no usable rows in {name}")
        if not candidates:
            raise ValueError(f"Missing index sources for {model} in {slug}")

        # A missing date earns no credit. Counting agreements rather than
        # percentages also rewards finding more of the reference entries.
        scores = {}
        if len(candidates) > 1:
            for name, rows in candidates.items():
                result = evaluate(truth, _evaluation_rows(rows))
                scores[name] = {"correct_dates": result.date_agree, "matched": len(result.matched)}
            winner = max(scores, key=lambda name: (scores[name]["correct_dates"], scores[name]["matched"]))
        else:
            winner = next(iter(candidates))
        indexes[available[winner]] = candidates[winner]
        selection[model] = {"selected": winner, "excluded": sorted(set(candidates) - {winner}), "scores": scores}
    for name in sorted(available.keys() - assigned):
        warnings.append(f"{slug}: skipped unassigned index {name}. Add it to model_indexes to include it.")
    return dict(sorted(indexes.items())), selection


def import_sources(store: ReviewStore, manifest_path: Path):
    manifest_path = manifest_path.resolve()
    spec = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = manifest_path.parent
    report = {"manifest": str(manifest_path), "created_at": now(), "warnings": [], "collections": {}}
    all_items, collection_ids = [], []
    for profile in spec["collections"]:
        collection = Collection.from_arg(profile["collection"])
        slug = collection.slug
        if slug in collection_ids:
            raise ValueError(f"Duplicate collection profile: {slug}")
        collection_ids.append(slug)
        baseline_dir = root / profile["transcript_dir"]
        # Prefix is explicit: legacy 1939 reconciliation files were named 1895.
        prefix = profile.get("transcript_prefix", slug)
        text_by_page = {}
        for path in sorted(baseline_dir.glob(prefix + "_*.txt")):
            match = re.fullmatch(re.escape(prefix) + r"_(\d+)\.txt", path.name)
            if match:
                text_by_page[int(match[1])] = path.read_text(encoding="utf-8")
        if not text_by_page:
            raise ValueError(f"No baseline transcripts found in {baseline_dir}; import cancelled")
        logs = {}
        labels = set(profile.get("conflict_labels", []))
        log_path = root / profile.get("conflicts", str(collection.conflicts_path))
        if log_path.exists() and labels:
            for line_no, line in enumerate(log_path.open(encoding="utf-8"), 1):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                    record_labels = {record.get("ref_label")} | {
                        label for d in record.get("disputes", []) for label in d.get("variants", {})}
                    if record_labels <= labels and record.get("ref_label") in labels:
                        logs[int(record["page"])] = record
                except (ValueError, TypeError, KeyError):
                    report["warnings"].append(f"{log_path.name}:{line_no}: invalid conflict record")
        transcript_hashes, transcript_source_hashes = {}, {}
        for page, text in sorted(text_by_page.items()):
            alternatives = []
            for directory in profile.get("transcript_sources", []):
                path = root / directory / collection.page_filename(page)
                if path.exists():
                    alternatives.append({"source": directory, "text": path.read_text(encoding="utf-8")})
            record = logs.get(page, {})
            disputes = record.get("disputes", [])
            reasons = []
            unresolved = sum(d.get("resolution") in {"unresolved", "conflict"} for d in disputes)
            novel = sum(d.get("resolution") == "referee_novel" for d in disputes)
            if unresolved:
                reasons.append(f"{unresolved} unresolved OCR disputes")
            if novel:
                reasons.append(f"{novel} new referee readings")
            if record.get("arithmetic_flags"):
                reasons.append(f"{len(record['arithmetic_flags'])} arithmetic flags")
            if not reasons:
                reasons.append("Transcription spot check")
            payload = {"title": f"Transcription · page {page}", "baseline": {"text": text},
                       "source": profile["transcript_dir"], "alternatives": alternatives,
                       "disputes": disputes, "arithmetic_flags": record.get("arithmetic_flags", []),
                       "notes": record.get("notes", []), "reasons": reasons,
                       "priority": 0 if unresolved else 1 if novel or record.get("arithmetic_flags") else 3,
                       "image_url": collection.page_url(page)}
            all_items.append(make_item(slug, "transcript", page, "page", payload))
            transcript_hashes[page] = digest(text)
            transcript_source_hashes[page] = digest(payload)
        groups = defaultdict(list)
        indexes, selection = _review_indexes(root, profile, collection, report["warnings"])
        reference = root / profile["reference_index"]
        for path, rows in indexes.items():
            source = str(path.relative_to(root))
            for row in rows:
                groups[(row["page"], row["content_type"], index_key(row))].append(
                    {"source": source, "reference": path == reference, "value": row})
        index_count = 0
        item_of, index_items = {}, {}  # (source, row) -> item id; item id -> item
        for (page, content_type, key), candidates in sorted(groups.items()):
            dates_per_source = defaultdict(set)
            for c in candidates:
                dates_per_source[c["source"]].add(c["value"]["date"])
            # Same teams can play twice in a cutting. Never collapse distinct
            # dates that a single source explicitly lists as separate entries.
            repeated = any(len(dates) > 1 for dates in dates_per_source.values())
            partitions = defaultdict(list)
            for c in candidates:
                partitions[c["value"]["date"] if repeated else ""].append(c)
            for occurrence, options in sorted(partitions.items()):
                reference_options = [c for c in options if c["reference"]]
                # Retain spelling variants as evidence, but give a single
                # model only one ballot for this occurrence.
                ballots = {}
                for candidate in options:
                    ballots.setdefault(candidate["source"], encode(candidate["value"]))
                votes = Counter(ballots.values())
                baseline = reference_options[0]["value"] if reference_options else json.loads(votes.most_common(1)[0][0])
                reasons = []
                if len({c["value"]["date"] for c in options}) > 1:
                    reasons.append("Date conflict")
                if len({c["value"]["matchup"] for c in options}) > 1:
                    reasons.append("Title variants")
                if len({c["source"] for c in options}) == 1:
                    reasons.append("One source only")
                if repeated:
                    reasons.append("Repeated matchup: dates kept separate")
                if page not in text_by_page:
                    reasons.append("No imported transcription for this page")
                payload = {"title": baseline["matchup"], "baseline": baseline, "candidates": options,
                           "reasons": reasons or ["Agreement spot check"],
                           "priority": 1 if "Date conflict" in reasons else 2 if reasons else 3,
                           "transcript_hash": transcript_hashes.get(page),
                           "transcript_source_hash": transcript_source_hashes.get(page),
                           "image_url": collection.page_url(page)}
                item = make_item(slug, "index", page, [content_type, key, occurrence], payload)
                all_items.append(item)
                index_items[item["id"]] = item
                for c in options:
                    item_of[(c["source"], encode(c["value"]))] = item["id"]
                index_count += 1
        sequences = defaultdict(list)
        for path, rows in indexes.items():
            by_page = defaultdict(list)
            for row in rows:
                by_page[row["page"]].append(item_of[(str(path.relative_to(root)), encode(row))])
            for page, ids in by_page.items():
                sequences[page].append(list(dict.fromkeys(ids)))
        for lists in sequences.values():
            for position, item_id in enumerate(page_order(lists)):
                index_items[item_id]["position"] = position
        report["collections"][slug] = {"index_items": index_count, "transcript_pages": len(text_by_page),
                                       "index_files": [str(p.relative_to(root)) for p in indexes],
                                       "model_indexes": selection,
                                       "conflict_pages": len(logs)}
    store.import_items(all_items, collection_ids, report)
    return report
