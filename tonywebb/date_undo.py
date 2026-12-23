"""Preview and append compensating decisions for a cutting date batch."""

import json
import re

from .review_store import ReviewConflict, digest, now, validate_date_reason


# Previous desk versions recorded batch membership only in this generated note.
_LEGACY_NOTE = re.compile(
    r"Cutting date ([0-9]{8}) \((.*)\)\. Index date (?P<before>unknown|[0-9]{8}) → ([0-9]{8})\. "
    r"Rule: (?:cutting|previous-[0-6])\. Batch ([0-9a-f]{32})\.", re.DOTALL)


def recorded_batch_date(note):
    match = _LEGACY_NOTE.fullmatch(note)
    if match:
        return "" if match["before"] == "unknown" else match["before"]
    return None


def initialize(db):
    db.execute("BEGIN IMMEDIATE")
    db.execute("""CREATE TABLE IF NOT EXISTS date_skip_reviews (
        member_seq INTEGER PRIMARY KEY REFERENCES decisions(seq),
        action TEXT NOT NULL CHECK(action IN ('keep','restore')),
        reviewed_seq INTEGER NOT NULL REFERENCES decisions(seq),
        result_seq INTEGER NOT NULL REFERENCES decisions(seq),
        reviewed_at TEXT NOT NULL)""")
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='date_batch_members'").fetchone():
        return
    db.execute("""CREATE TABLE date_batch_members (
        decision_seq INTEGER PRIMARY KEY REFERENCES decisions(seq),
        batch TEXT NOT NULL, cutting TEXT NOT NULL, cutting_date TEXT NOT NULL,
        undo_seq INTEGER UNIQUE REFERENCES decisions(seq))""")
    db.execute("CREATE INDEX batch_lookup ON date_batch_members(batch)")
    stamps = {}
    for row in db.execute("""SELECT seq,note,value,created_at FROM decisions
                             WHERE status IN ('date_confirmed','approved')
                             AND note LIKE 'Cutting date %' ORDER BY seq"""):
        match = _LEGACY_NOTE.fullmatch(row["note"])
        if match and json.loads(row["value"]).get("date") == match[4]:
            # Editors can carry the original note into a later decision. Only
            # the original atomic approval shares the first batch timestamp.
            if stamps.setdefault(match[5], row["created_at"]) != row["created_at"]:
                continue
            db.execute("INSERT INTO date_batch_members VALUES (?,?,?,?,NULL)",
                       (row["seq"], match[5], match[2], match[1]))


def list_batches(store, collection):
    with store.connect() as db:
        return [dict(row) for row in db.execute("""
            SELECT m.batch,m.cutting,m.cutting_date,i.collection,i.page,d.created_at,
                   COUNT(*) AS total, COUNT(m.undo_seq) AS undone
            FROM date_batch_members m JOIN decisions d ON d.seq=m.decision_seq
            JOIN items i ON i.id=d.item_id WHERE i.collection=?
            GROUP BY m.batch ORDER BY MAX(d.seq) DESC""", (collection,))]


def _members(db, batch):
    return db.execute("""
                SELECT sr.action AS skip_action, sr.date_reason AS skip_reason, m.undo_seq, d.note AS batch_note, d.status AS batch_status, latest.note AS current_note, d.seq, d.item_id, d.evidence_hash AS batch_hash, d.value AS batch_value,
                       i.evidence_hash, i.active, i.payload, i.page,
                       latest.seq AS revision, latest.value, latest.status, latest.evidence_hash AS latest_hash,
                       prior.value AS prior_value, prior.status AS prior_status, prior.evidence_hash AS prior_hash,
                       prior.note AS prior_note
                FROM date_batch_members m JOIN decisions d ON d.seq=m.decision_seq
                LEFT JOIN date_skip_reviews sr ON sr.member_seq=d.seq
                JOIN items i ON i.id=d.item_id
                JOIN decisions latest ON latest.seq=(SELECT MAX(seq) FROM decisions WHERE item_id=i.id)
                LEFT JOIN decisions prior ON prior.seq=(SELECT MAX(seq) FROM decisions WHERE item_id=i.id AND seq<d.seq)
                WHERE m.batch=? ORDER BY d.seq""", (batch,))


def _comparison(r):
    batch_value = json.loads(r["batch_value"])
    current = (json.loads(r["payload"])["baseline"] if r["status"] == "pending"
               else json.loads(r["value"]))
    fields = {}
    for field in ("matchup", "date", "content_type", "page"):
        if batch_value.get(field) != current.get(field):
            fields[field] = [batch_value.get(field), current.get(field)]
    for field, before, after in (("status", r["batch_status"], r["status"]),
                                  ("note", r["batch_note"], r["current_note"])):
        if before != after:
            fields[field] = [before, after]
    # The original approval recorded the actual working date, even when a
    # subsequent import replaced the baseline and no prior decision existed.
    earlier = recorded_batch_date(r["batch_note"])
    if earlier is None and r["prior_value"] and r["prior_status"] != "pending":
        earlier = json.loads(r["prior_value"])["date"]
    can_review = (r["active"] and not r["undo_seq"] and not r["skip_action"]
                  and (r["revision"] != r["seq"] or r["batch_hash"] != r["evidence_hash"]))
    review_key = digest([r["seq"], r["revision"], r["evidence_hash"], earlier]) if can_review else None
    return current, {"edits": fields, "earlier_date": earlier, "review_key": review_key,
                     "skip_action": r["skip_action"], "skip_reason": r["skip_reason"]}


def resolve_skipped(store, *, batch, item, action, review_key, date_reason=None):
    validate_date_reason(date_reason)
    if action not in ("keep", "restore"):
        raise ValueError("Choose keep or restore.")
    with store.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        row = next((r for r in _members(db, batch) if r["item_id"] == item), None)
        if not row:
            raise ReviewConflict("This entry is outside the selected batch.")
        current, comparison = _comparison(row)
        if not comparison["review_key"] or comparison["review_key"] != review_key:
            raise ReviewConflict("This entry changed or was already reviewed. Refresh the preview.")
        stamp = now()
        result_seq = row["revision"]
        before = current["date"]
        if action == "restore":
            if comparison["earlier_date"] is None:
                raise ReviewConflict("The date before this batch could not be recovered.")
            current["date"] = comparison["earlier_date"]
            # Pending means use the imported baseline. A confirmed date override
            # stays open for full review under the existing date_confirmed status.
            status = "date_confirmed" if row["status"] == "pending" else row["status"]
            event = db.execute("""INSERT INTO decisions(item_id,status,value,evidence_hash,note,created_at,date_reason,date_before)
                                  VALUES (?,?,?,?,?,?,?,?)""",
                               (item, status, json.dumps(current, ensure_ascii=False),
                                row["evidence_hash"] if row["status"] == "pending" else row["latest_hash"],
                                row["current_note"], stamp, date_reason, before))
            result_seq = event.lastrowid
        db.execute("""INSERT INTO date_skip_reviews(member_seq,action,reviewed_seq,result_seq,reviewed_at,date_reason,kept_date,kept_title)
                      VALUES (?,?,?,?,?,?,?,?)""", (row["seq"], action, row["revision"], result_seq, stamp, date_reason,
                                                    before if action == "keep" else None,
                                                    current["matchup"] if action == "keep" else None))
        return {"item": item, "action": action, "date": current["date"]}


def undo(store, batch, *, preview=None, commit=False, date_reason=None):
    """Only revert members whose batch decision is still current and supported."""
    validate_date_reason(date_reason)
    with store.connect() as db:
        db.execute("BEGIN IMMEDIATE" if commit else "BEGIN")
        changes = []
        writes = []
        for r in _members(db, batch):
            baseline = json.loads(r["payload"])["baseline"]
            current, comparison = _comparison(r)
            prior_status = r["prior_status"] or "pending"
            target = json.loads(r["prior_value"]) if prior_status != "pending" else baseline
            target_hash = r["prior_hash"] or r["batch_hash"]
            flags = []
            if r["skip_action"]:
                flags.append("Reviewed · kept date" if r["skip_action"] == "keep" else "Reviewed · restored date")
            if r["undo_seq"]:
                flags.append("Already undone")
            if r["revision"] != (r["undo_seq"] or r["seq"]):
                flags.append("Edited since approval")
            if not r["active"]:
                flags.append("Removed from sources")
            if r["batch_hash"] != r["evidence_hash"]:
                flags.append("Source evidence changed")
            if not flags:
                note = f"Undid cutting date batch {batch}."
                if r["prior_note"]:
                    note += "\nPrevious note: " + r["prior_note"]
                writes.append((r["seq"], r["item_id"], prior_status, target, target_hash, note, current["date"]))
            def display_status(status, evidence):
                return "needs_recheck" if status != "pending" and evidence != r["evidence_hash"] else status
            current_status = display_status(r["status"], r["latest_hash"])
            changes.append({**comparison, "id": r["item_id"], "page": r["page"], "title": current["matchup"],
                            "batch_date": json.loads(r["batch_value"])["date"], "current_date": current["date"],
                            "result_date": current["date"] if flags else target["date"],
                            "current_status": current_status,
                            "result_status": current_status if flags else display_status(prior_status, target_hash),
                            "flags": flags, "revision": r["revision"], "evidence_hash": r["evidence_hash"]})
        if not changes:
            raise ReviewConflict("This date batch could not be found.")
        fingerprint = digest([batch, changes])
        result = {"changes": changes, "preview": fingerprint, "count": len(writes),
                  "skipped": len(changes) - len(writes)}
        if not commit:
            return result
        if preview != fingerprint:
            raise ReviewConflict("This batch changed. Refresh the preview before undoing it.")
        if not writes:
            raise ReviewConflict("No entries in this batch are eligible for undo.")
        stamp = now()
        for seq, item, status, target, evidence, note, before in writes:
            event = db.execute("""INSERT INTO decisions (item_id,status,value,evidence_hash,note,created_at,date_reason,date_before)
                                  VALUES (?,?,?,?,?,?,?,?)""", (item, status, json.dumps(target, ensure_ascii=False),
                                                              evidence, note, stamp, date_reason, before))
            db.execute("UPDATE date_batch_members SET undo_seq=? WHERE decision_seq=?", (event.lastrowid, seq))
        return result
