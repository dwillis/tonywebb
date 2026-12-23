"""Historical entry decisions behind the date reason report."""

import json

from .date_undo import recorded_batch_date


def initialize(db):
    # Upgrade inside the review store's existing write transaction. Preserve any
    # recoverable original dates before the next import replaces the baseline.
    if "date_before" not in {r["name"] for r in db.execute("PRAGMA table_info(decisions)")}:
        db.execute("ALTER TABLE decisions ADD COLUMN date_before TEXT")
        rows = db.execute("""
            SELECT d.seq, d.note, m.batch, p.status, p.value, i.payload,
                   d.evidence_hash=i.evidence_hash AS same_source
            FROM decisions d JOIN items i ON i.id=d.item_id
            LEFT JOIN date_batch_members m ON m.decision_seq=d.seq
            LEFT JOIN decisions p ON p.seq=(SELECT MAX(seq) FROM decisions
                                            WHERE item_id=d.item_id AND seq<d.seq)
            WHERE d.date_reason IS NOT NULL""").fetchall()
        for row in rows:
            before = recorded_batch_date(row["note"]) if row["batch"] else None
            if before is None and row["value"] and row["status"] != "pending":
                before = json.loads(row["value"])["date"]
            if before is None and row["same_source"]:
                before = json.loads(row["payload"])["baseline"]["date"]
            db.execute("UPDATE decisions SET date_before=? WHERE seq=?", (before, row["seq"]))
    if "kept_date" not in {r["name"] for r in db.execute("PRAGMA table_info(date_skip_reviews)")}:
        db.execute("ALTER TABLE date_skip_reviews ADD COLUMN kept_date TEXT")
        db.execute("ALTER TABLE date_skip_reviews ADD COLUMN kept_title TEXT")
        for row in db.execute("""
                SELECT s.member_seq, d.value FROM date_skip_reviews s
                JOIN decisions d ON d.seq=s.reviewed_seq
                WHERE s.action='keep' AND s.date_reason IS NOT NULL AND d.status!='pending'""").fetchall():
            value = json.loads(row["value"])
            db.execute("UPDATE date_skip_reviews SET kept_date=?, kept_title=? WHERE member_seq=?",
                       (value["date"], value["matchup"], row["member_seq"]))


# Both levels of the report use the same events. A restore has its own
# decision, while a keep has only a skip review pointing to an older decision.
_EVENTS = """
    WITH events AS (
        SELECT d.seq, d.item_id, d.date_reason AS reason, d.created_at AS stamp,
               COALESCE(m.decision_seq, u.decision_seq, s.member_seq) AS member_seq,
               CASE WHEN m.batch IS NOT NULL THEN 'batch'
                    WHEN u.batch IS NOT NULL THEN 'undo'
                    WHEN s.member_seq IS NOT NULL THEN 'restore' ELSE 'individual' END AS kind,
               CASE WHEN m.batch IS NOT NULL THEN 'batch:' || m.batch
                    WHEN u.batch IS NOT NULL THEN 'undo:' || u.batch
                    ELSE 'decision:' || d.seq END AS action
        FROM decisions d
        LEFT JOIN date_batch_members m ON m.decision_seq=d.seq
        LEFT JOIN date_batch_members u ON u.undo_seq=d.seq
        LEFT JOIN date_skip_reviews s ON s.result_seq=d.seq AND s.action='restore'
        WHERE d.date_reason IS NOT NULL
        UNION ALL
        SELECT d.seq, d.item_id, s.date_reason, s.reviewed_at, s.member_seq, 'keep', 'keep:' || s.member_seq
        FROM date_skip_reviews s JOIN decisions d ON d.seq=s.reviewed_seq
        WHERE s.action='keep' AND s.date_reason IS NOT NULL
    )
"""


def counts(db, collection):
    return [dict(row) for row in db.execute(_EVENTS + """
        SELECT reason, COUNT(*) AS decisions, COUNT(DISTINCT action) AS actions
        FROM events JOIN items i ON i.id=events.item_id
        WHERE (? IS NULL OR i.collection=?)
        GROUP BY reason ORDER BY decisions DESC, actions DESC, reason""", (collection, collection))]


def groups(db, reason, collection):
    rows = db.execute(_EVENTS + """
        SELECT e.*, i.collection, i.page, d.date_before, d.value, d.status,
               m.batch, m.cutting, m.cutting_date, s.kept_date, s.kept_title
        FROM events e JOIN decisions d ON d.seq=e.seq JOIN items i ON i.id=e.item_id
        LEFT JOIN date_batch_members m ON m.decision_seq=e.member_seq
        LEFT JOIN date_skip_reviews s ON e.kind='keep' AND s.member_seq=e.member_seq
        WHERE e.reason=? AND (? IS NULL OR i.collection=?)
        ORDER BY i.collection, i.page, m.batch IS NULL, m.cutting_date, m.cutting, m.batch,
                 e.stamp, e.seq, e.member_seq""", (reason, collection, collection))
    grouped = {}
    for row in rows:
        key = (row["collection"], row["page"], row["batch"])
        if key not in grouped:
            grouped[key] = {k: row[k] for k in ("collection", "page", "batch", "cutting", "cutting_date")}
            grouped[key]["entries"] = []
        value = json.loads(row["value"])
        keep = row["kind"] == "keep"
        grouped[key]["entries"].append({
            "id": row["item_id"], "title": row["kept_title"] if keep and row["kept_title"] else value["matchup"],
            "before": row["kept_date"] if keep else row["date_before"],
            "after": row["kept_date"] if keep else value["date"],
            "action": row["kind"], "status": row["status"], "created_at": row["stamp"],
        })
    return list(grouped.values())
