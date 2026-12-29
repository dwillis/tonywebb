"""Round-trip review tests: persistence, source isolation, stale evidence and exports."""

import csv
import json
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from tonywebb.cli import build_parser
from tonywebb.review import make_server
from tonywebb.review_store import page_order, ReviewConflict, ReviewStore, import_sources, validate_value


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["matchup", "page", "date", "content_type"])
        writer.writeheader()
        writer.writerows(rows)


def row(title="A v B", page=1, date="18950601"):
    return dict(matchup=title, page=page, date=date, content_type="match information")


@pytest.fixture
def setup(tmp_path):
    profiles = []
    for year in ("1895", "1939"):
        slug = "tw_newspaper_cuttings_" + year
        folder = tmp_path / year
        folder.mkdir()
        (folder / "tw_newspaper_cuttings_1895_1.txt").write_text(f"{year} source\nA v B\nPrinted 62\n")
        write_csv(folder / "reference.csv", [row(date=year + "0601")])
        write_csv(folder / "model.csv", [row(date=year + "0602"), row("C v D", date=year + "0603")])
        profiles.append(dict(collection=slug, transcript_dir=year,
                             transcript_prefix="tw_newspaper_cuttings_1895",
                             reference_index=f"{year}/reference.csv", index_patterns=[f"{year}/*.csv"],
                             transcript_sources=[], conflict_labels=[f"model-{year}"], conflicts="conflicts.jsonl"))
    logs = [dict(page=1, ref_label=f"model-{year}", disputes=[dict(id=1, resolution="unresolved",
             chosen=f"{year} source", variants={f"model-{year}": f"{year} source"})]) for year in ("1895", "1939")]
    (tmp_path / "conflicts.jsonl").write_text("\n".join(json.dumps(r) for r in logs))
    manifest = tmp_path / "sources.json"
    manifest.write_text(json.dumps({"collections": profiles}))
    store = ReviewStore(tmp_path / "review.sqlite3")
    import_sources(store, manifest)
    return store, manifest, tmp_path


def find(store, kind="index", year="1895", title="A v B"):
    return next(i for i in store.items() if i["kind"] == kind and i["collection"].endswith(year)
                and (kind == "transcript" or i["payload"]["title"] == title))


def save(store, item, status="approved", value=None, note="Checked the scan"):
    return store.save(item["id"], status=status, value=value or item["value"], note=note,
                      revision=item["revision"], evidence_hash=item["evidence_hash"])


def read_export(result, year, name="corrected_index.csv"):
    path = Path(result["path"]) / ("tw_newspaper_cuttings_" + year) / name
    return list(csv.DictReader(path.open()))


def test_collections_and_legacy_transcript_names_are_isolated(setup):
    store, _, _ = setup
    assert len(store.items()) == 6
    for year in ("1895", "1939"):
        item = find(store, "transcript", year)
        assert item["value"]["text"].startswith(year)
        assert item["payload"]["disputes"][0]["chosen"] == year + " source"
        assert year in item["payload"]["image_url"]
    assert find(store, year="1895")["id"] != find(store, year="1939")["id"]


def test_corrected_value_survives_restart_and_reimport(setup):
    store, manifest, root = setup
    item = find(store)
    corrected = {**item["value"], "matchup": "Corrected A v B", "date": "18950604"}
    save(store, item, value=corrected)
    reopened = ReviewStore(store.path)
    import_sources(reopened, manifest)
    item = reopened.detail(item["id"])
    assert item["status"] == "approved"
    assert item["value"]["date"] == "18950604"
    assert item["value"]["matchup"] == "Corrected A v B"
    exported = reopened.export(root / "exports")
    assert read_export(exported, "1895", "approved_index.csv")[0]["date"] == "18950604"
    assert "Corrected" not in (root / "1895/reference.csv").read_text()


def test_reject_and_defer_survive_and_export_separately(setup):
    store, manifest, root = setup
    save(store, find(store), "rejected")
    other = find(store, title="C v D")
    save(store, other, "deferred", {**other["value"], "date": "18950000"})
    import_sources(store, manifest)
    result = store.export(root / "exports")
    rows = read_export(result, "1895")
    assert [r["matchup"] for r in rows] == ["C v D"]
    assert rows[0]["date"] == "18950000"
    assert read_export(result, "1895", "approved_index.csv") == []
    assert any(r["status"] == "deferred" for r in read_export(result, "1895", "pending.csv"))


def test_changed_evidence_keeps_correction_but_requires_reapproval(setup):
    store, manifest, root = setup
    item = save(store, find(store), value={**find(store)["value"], "date": "18950604"})
    write_csv(root / "1895/model.csv", [row(date="18950605")])
    import_sources(store, manifest)
    changed = store.detail(item["id"])
    assert changed["status"] == "needs_recheck"
    assert changed["value"]["date"] == "18950604"
    result = store.export(root / "exports")
    assert read_export(result, "1895", "approved_index.csv") == []
    assert read_export(result, "1895")[0]["date"] == "18950604"
    save(store, changed)
    assert store.detail(item["id"])["status"] == "approved"


def test_two_tabs_cannot_overwrite_each_other(setup):
    store, _, _ = setup
    old = find(store)
    save(store, old)
    with pytest.raises(ReviewConflict, match="another tab"):
        save(store, old, "rejected")
    assert len(store.detail(old["id"])["history"]) == 1


def test_import_while_editing_cannot_apply_to_changed_evidence(setup):
    store, manifest, root = setup
    old = find(store)
    write_csv(root / "1895/model.csv", [row(date="18950607")])
    import_sources(store, manifest)
    with pytest.raises(ReviewConflict):
        save(store, old)


def test_reopen_preserves_history_and_resets_active_value(setup):
    store, _, _ = setup
    item = find(store)
    approved = save(store, item, value={**item["value"], "date": "18950610"})
    reopened = save(store, approved, "pending")
    assert reopened["status"] == "pending"
    assert reopened["value"] == item["payload"]["baseline"]
    assert reopened["history"][1]["value"]["date"] == "18950610"
    restored = save(store, reopened, value=reopened["history"][1]["value"])
    assert restored["value"]["date"] == "18950610"
    assert len(restored["history"]) == 3


def test_transcript_edit_invalidates_index_approval_and_exports_correct_season(setup):
    store, manifest, root = setup
    index = save(store, find(store, year="1939"))
    item = find(store, "transcript", "1939")
    edited = item["value"]["text"].replace("62", "63")
    save(store, item, value={"text": edited})
    assert store.detail(index["id"])["status"] == "needs_recheck"
    index = save(store, store.detail(index["id"]))
    import_sources(store, manifest)
    assert store.detail(index["id"])["status"] == "approved"
    result = store.export(root / "exports")
    path = Path(result["path"]) / "tw_newspaper_cuttings_1939/approved_transcripts/tw_newspaper_cuttings_1939_1.txt"
    assert path.read_text() == edited
    assert "Printed 62" in (root / "1939/tw_newspaper_cuttings_1895_1.txt").read_text()


def test_transcript_approval_without_text_change_does_not_invalidate_index(setup):
    store, _, _ = setup
    idx = save(store, find(store))
    save(store, find(store, "transcript"))
    assert store.detail(idx["id"])["status"] == "approved"


def test_removed_source_candidates_retain_history_but_are_not_exported(setup):
    store, manifest, root = setup
    item = save(store, find(store, title="C v D"))
    write_csv(root / "1895/model.csv", [row()])
    import_sources(store, manifest)
    assert not store.detail(item["id"])["active"]
    assert len(store.detail(item["id"])["history"]) == 1
    result = store.export(root / "exports")
    assert "C v D" not in [r["matchup"] for r in read_export(result, "1895")]
    with pytest.raises(ReviewConflict):
        save(store, item)


def test_multiple_matches_between_same_teams_are_not_collapsed(setup):
    store, manifest, root = setup
    write_csv(root / "1895/reference.csv", [row(date="18950601"), row(date="18950608")])
    import_sources(store, manifest)
    entries = [i for i in store.items() if i["active"] and i["kind"] == "index"
               and i["collection"].endswith("1895") and i["payload"]["title"] == "A v B"]
    assert len(entries) == 3  # reference's two matches + model's separate uncertain date


def test_export_recomputes_page_counts_without_merging_sources(setup):
    store, manifest, root = setup
    write_csv(root / "1895/reference.csv", [row(page=1), row(page=2)])
    import_sources(store, manifest)
    result = store.export(root / "exports")
    rows = [r for r in read_export(result, "1895") if r["matchup"] == "A v B"]
    assert len(rows) == 2
    assert all(r["pages"] == "2" for r in rows)


def test_export_is_versioned_and_has_full_audit(setup):
    store, _, root = setup
    save(store, find(store))
    a, b = store.export(root / "exports"), store.export(root / "exports")
    assert a["path"] != b["path"]
    assert (Path(a["path"]) / "manifest.json").is_file()
    events = [json.loads(line) for line in (Path(a["path"]) / "decisions.jsonl").read_text().splitlines()]
    assert events[0]["note"] == "Checked the scan"
    assert len((Path(a["path"]) / "items.jsonl").read_text().splitlines()) == 6
    restored = ReviewStore(Path(a["path"]) / "review.sqlite3")
    assert find(restored)["status"] == "approved"
    assert restored.items() == store.items()


def test_changed_transcript_sources_invalidate_index_even_with_saved_text(setup):
    store, manifest, root = setup
    save(store, find(store, "transcript"))
    idx = save(store, find(store))
    (root / "1895/tw_newspaper_cuttings_1895_1.txt").write_text("Different source evidence")
    import_sources(store, manifest)
    assert store.detail(idx["id"])["status"] == "needs_recheck"


def test_cannot_move_a_decision_away_from_its_evidence_page(setup):
    store, _, _ = setup
    item = find(store)
    with pytest.raises(ValueError, match="source page"):
        save(store, item, value={**item["value"], "page": 20})


def test_failed_import_is_atomic(setup):
    store, manifest, root = setup
    save(store, find(store))
    before = store.items()
    (root / "1939/reference.csv").unlink()
    with pytest.raises(ValueError, match="Missing index"):
        import_sources(store, manifest)
    assert store.items() == before


def test_malformed_rows_are_reported(setup):
    store, manifest, root = setup
    write_csv(root / "1895/model.csv", [row(), row(page="bad"), row(date="18950231")])
    report = import_sources(store, manifest)
    assert len(report["warnings"]) == 2


def test_review_uses_one_index_per_model_and_rescores_on_import(setup):
    store, manifest, root = setup
    spec = json.loads(manifest.read_text())
    profile = spec["collections"][0]
    profile["model_indexes"] = {"Alpha": ["model.csv", "best.csv"], "Beta": ["beta.csv"]}
    manifest.write_text(json.dumps(spec))
    write_csv(root / "1895/best.csv", [row(), row("C v D", date="18950604")])
    write_csv(root / "1895/beta.csv", [row("C v D", date="18950603")])
    write_csv(root / "1895/unknown.csv", [row("C v D", date="18950603")])
    report = import_sources(store, manifest)
    collection = report["collections"][profile["collection"]]
    choice = collection["model_indexes"]["Alpha"]
    assert choice["selected"] == "best.csv"
    assert choice["excluded"] == ["model.csv"]
    assert choice["scores"]["best.csv"] == {"correct_dates": 1, "matched": 1}
    assert any("unknown.csv" in warning for warning in report["warnings"])
    assert set(collection["index_files"]) == {"1895/best.csv", "1895/beta.csv", "1895/reference.csv"}
    item = find(store, title="C v D")
    assert item["value"]["date"] == "18950604"
    assert len(item["payload"]["candidates"]) == 2
    save(store, item)

    write_csv(root / "1895/reference.csv", [row(date="18950602")])
    report = import_sources(store, manifest)
    assert report["collections"][profile["collection"]]["model_indexes"]["Alpha"]["selected"] == "model.csv"
    updated = store.detail(item["id"])
    assert updated["payload"]["baseline"]["date"] == "18950603"
    assert updated["status"] == "needs_recheck"
    assert updated["value"]["date"] == "18950604"
    assert find(store, year="1939")["value"]["date"] == "19390601"


def test_model_selection_fallback_and_duplicate_guard(setup):
    store, manifest, root = setup
    spec = json.loads(manifest.read_text())
    profile = spec["collections"][0]
    profile["model_indexes"] = {"Alpha": ["model.csv", "missing.csv"]}
    manifest.write_text(json.dumps(spec))
    report = import_sources(store, manifest)
    assert report["collections"][profile["collection"]]["model_indexes"]["Alpha"]["selected"] == "model.csv"
    profile["model_indexes"]["Beta"] = ["model.csv"]
    manifest.write_text(json.dumps(spec))
    with pytest.raises(ValueError, match="Duplicate"):
        import_sources(store, manifest)
    assert store.latest_import() == report


def test_one_ballot_per_occurrence_even_with_spelling_variants(setup):
    store, manifest, root = setup
    write_csv(root / "1895/alpha.csv", [row("C v D", date="18950603")])
    write_csv(root / "1895/model.csv", [row("D v C"), row("C v D")])
    write_csv(root / "1895/zeta.csv", [row("C v D")])
    import_sources(store, manifest)
    item = find(store, title="C v D")
    assert item["value"]["date"] == "18950603"
    assert len(item["payload"]["candidates"]) == 4


@pytest.mark.parametrize("invalid", ["18950231", "18951300", "18950012", "00000000", "1895-06-01"])
def test_invalid_dates_are_not_silently_accepted(invalid):
    with pytest.raises(ValueError):
        validate_value("index", row(date=invalid), "approved")


@pytest.mark.parametrize("valid", ["18950601", "18950600", "18950000", ""])
def test_partial_and_unknown_dates_are_preserved(valid):
    assert validate_value("index", row(date=valid), "approved")["date"] == valid


def test_transcript_rejection_and_blank_text_are_not_allowed(setup):
    store, _, _ = setup
    with pytest.raises(ValueError):
        save(store, find(store, "transcript"), "rejected")
    with pytest.raises(ValueError):
        save(store, find(store, "transcript"), value={"text": "  "})


@pytest.fixture
def server(setup):
    store, _, root = setup
    server = make_server(store, 0, root / "http-exports")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}", store
    server.shutdown()
    thread.join()
    server.server_close()


def request(base, path, body=None, token=None, extra_headers=None):
    headers = dict(extra_headers or {})
    if token:
        headers["X-Review-Token"] = token
    data = json.dumps(body).encode() if body is not None else None
    with urlopen(Request(base + path, data=data, headers=headers), timeout=10) as response:
        return response.read()


def test_http_review_save_reload_export(server):
    base, store = server
    html = request(base, "/").decode()
    assert "Review desk" in html
    assert "function save" in request(base, "/app.js").decode()
    queue = json.loads(request(base, "/api/queue"))
    item = find(store)
    payload = dict(status="approved", value={**item["value"], "date": "18950610"},
                   date_reason="wrong_saturday", note="HTTP round trip", revision=0, evidence_hash=item["evidence_hash"])
    saved = json.loads(request(base, "/api/items/" + item["id"], payload, queue["token"]))
    assert saved["status"] == "approved"
    assert saved["prior_queue_version"] == queue["queue_version"]
    after = json.loads(request(base, "/api/queue"))
    assert after["queue_version"] == saved["queue_version"]
    assert after["queue_version"] != queue["queue_version"]
    reloaded = json.loads(request(base, "/api/items/" + item["id"]))
    assert reloaded["value"]["date"] == "18950610"
    assert reloaded["history"][0]["date_reason"] == "wrong_saturday"
    assert queue["date_reasons"]["wrong_saturday"] == "Wrong Saturday"
    assert json.loads(request(base, "/api/date-reasons")) == [
        {"reason": "wrong_saturday", "decisions": 1, "actions": 1}]
    exported = json.loads(request(base, "/api/export", {}, queue["token"]))
    assert read_export(exported, "1895", "approved_index.csv")[0]["date"] == "18950610"
    with pytest.raises(HTTPError) as exc:
        request(base, "/api/items/" + item["id"], payload, queue["token"])
    assert exc.value.code == 409


def test_server_rejects_foreign_mutations_and_host(server):
    base, _ = server
    token = json.loads(request(base, "/api/queue"))["token"]
    for headers, key in [({}, None), ({"Origin": "https://unrelated.example"}, token),
                         ({"Host": "unrelated.example"}, token)]:
        with pytest.raises(HTTPError) as exc:
            request(base, "/api/export", {}, key, headers)
        assert exc.value.code == 403


def test_cli_review_subcommands():
    parser = build_parser()
    for action in ("import", "serve", "export"):
        args = parser.parse_args(["review", action])
        assert args.db == "review/review.sqlite3"

def test_queue_detects_intervening_import_or_decision(setup):
    store, manifest, _ = setup
    items, initial_version = store.queue_snapshot()
    first, second = (find(store, year=year) for year in ("1895", "1939"))
    assert first in items
    a = save(store, first)
    b = save(store, second)
    assert a["prior_queue_version"] == initial_version
    assert b["prior_queue_version"] == a["queue_version"]
    import_sources(store, manifest)
    c = save(store, store.detail(first["id"]))
    assert c["prior_queue_version"][0] != b["queue_version"][0]


def cutting_request(store, anchor, cutting_date="18950601"):
    selections = [{"id": r["id"], "revision": r["revision"], "evidence_hash": r["evidence_hash"],
                   "rule": "previous-5" if r["value"]["matchup"] == "A v B" else "cutting"}
                  for r in store.cutting_entries(anchor) if r["eligible"]]
    return dict(anchor=anchor, cutting="Saturday sports column", cutting_date=cutting_date,
                selections=selections)


@pytest.mark.parametrize("year", ["1895", "1939"])
def test_batch_dates_round_trip(setup, year):
    store, manifest, root = setup
    a = find(store, year=year)
    b = find(store, year=year, title="C v D")
    approved = save(store, b, value={**b["value"], "matchup": "Human title"})
    # Both anchor dates are Saturdays. 'Previous Saturday' means seven days earlier.
    anchor_date = year + ("0601" if year == "1895" else "0603")
    request_data = cutting_request(store, a["id"], anchor_date)
    preview = store.cutting_dates(**request_data)
    assert len(preview["changes"]) == 2
    assert store.detail(a["id"])["revision"] == 0
    assert store.detail(b["id"])["revision"] == approved["revision"]
    batch = store.cutting_dates(**request_data, preview=preview["preview"], commit=True)
    assert batch["count"] == 2
    store = ReviewStore(store.path)
    import_sources(store, manifest)
    a = store.detail(a["id"])
    b = store.detail(b["id"])
    assert a["value"]["date"] == year + ("0525" if year == "1895" else "0527")
    assert a["status"] == "date_confirmed"
    assert b["status"] == "approved"
    assert b["value"]["matchup"] == "Human title"
    assert b["value"]["date"] == anchor_date
    assert batch["batch"] in a["decision"]["note"] and batch["batch"] in b["decision"]["note"]
    snapshot = store.export(root / "exports")
    assert len(read_export(snapshot, year)) == 2
    assert [r["matchup"] for r in read_export(snapshot, year, "approved_index.csv")] == ["Human title"]
    assert find(store, year="1939" if year == "1895" else "1895")["revision"] == 0


def test_stale_batch_or_changed_preview_nothing_written(setup):
    store, _, _ = setup
    a, b = find(store), find(store, title="C v D")
    req = cutting_request(store, a["id"])
    preview = store.cutting_dates(**req)["preview"]
    with pytest.raises(ReviewConflict):
        store.cutting_dates(**{**req, "cutting_date": "18950602"}, preview=preview, commit=True)
    save(store, b)
    with pytest.raises(ReviewConflict):
        store.cutting_dates(**req, preview=preview, commit=True)
    assert store.detail(a["id"])["revision"] == 0
    assert len(store.detail(b["id"])["history"]) == 1


def test_explicit_cutting_membership_and_rejected_exclusion(setup):
    store, _, _ = setup
    a, b = find(store), find(store, title="C v D")
    req = cutting_request(store, a["id"])
    other = cutting_request(store, find(store, year="1939")["id"])["selections"][0]
    with pytest.raises(ReviewConflict):
        store.cutting_dates(**{**req, "selections": [other]})
    with pytest.raises(ValueError):
        store.cutting_dates(**{**req, "cutting_date": "18950230"})
    req["selections"] = [s for s in req["selections"] if s["id"] == a["id"]]
    preview = store.cutting_dates(**req)
    assert len(preview["changes"]) == 1
    store.cutting_dates(**req, preview=preview["preview"], commit=True)
    assert store.detail(b["id"])["revision"] == 0
    with pytest.raises(ReviewConflict):
        store.cutting_dates(**req, preview=preview["preview"], commit=True)
    save(store, b, "rejected")
    rejected = next(e for e in store.cutting_entries(a["id"]) if e["id"] == b["id"])
    assert not rejected["eligible"]
    req["selections"] = [{k: rejected[k] for k in ("id", "revision", "evidence_hash")} | {"rule": "cutting"}]
    with pytest.raises(ReviewConflict):
        store.cutting_dates(**req)


def test_http_cutting_preview_requires_separate_approval(server):
    base, store = server
    a = find(store)
    token = json.loads(request(base, "/api/queue"))["token"]
    assert len(json.loads(request(base, "/api/cutting/" + a["id"]))) == 2
    req = cutting_request(store, a["id"])
    result = json.loads(request(base, "/api/cutting-preview", req, token))
    assert store.detail(a["id"])["status"] == "pending"
    with pytest.raises(HTTPError) as exc:
        request(base, "/api/cutting-approve", req, token)
    assert exc.value.code == 400
    result = json.loads(request(base, "/api/cutting-approve", req | {"preview": result["preview"]}, token))
    assert result["count"] == 2


def approve_test_batch(store):
    req = cutting_request(store, find(store)["id"])
    preview = store.cutting_dates(**req)
    return store.cutting_dates(**req, preview=preview["preview"], commit=True)["batch"]


def test_undo_restores_prior_review_and_export(setup):
    from tonywebb import date_undo
    store, _, root = setup
    a, b = find(store), find(store, title="C v D")
    old = save(store, b, "approved", {**b["value"], "matchup": "Human title", "date": "18950609"})
    batch = approve_test_batch(store)
    assert not date_undo.list_batches(store, "tw_newspaper_cuttings_1939")
    before = store.detail(a["id"])["revision"]
    preview = date_undo.undo(store, batch)
    assert preview["count"] == 2
    assert store.detail(a["id"])["revision"] == before
    assert {r["result_status"] for r in preview["changes"]} == {"approved", "pending"}
    date_undo.undo(store, batch, preview=preview["preview"], commit=True)
    assert store.detail(a["id"])["status"] == "pending"
    assert store.detail(a["id"])["value"] == a["value"]
    restored = store.detail(b["id"])
    assert restored["status"] == old["status"] and restored["value"] == old["value"]
    assert batch in restored["decision"]["note"]
    with pytest.raises(ReviewConflict):
        date_undo.undo(store, batch, preview=preview["preview"], commit=True)
    export = store.export(root / "exports")
    assert read_export(export, "1895", "approved_index.csv")[0]["date"] == "18950609"
    backup = ReviewStore(Path(export["path"]) / "review.sqlite3")
    assert date_undo.list_batches(backup, a["collection"])[0]["undone"] == 2
    assert all(r["flags"] == ["Already undone"] for r in date_undo.undo(backup, batch)["changes"])


def test_undo_flags_intervening_edit_and_rechecks_preview(setup):
    from tonywebb import date_undo
    store, _, _ = setup
    a, b = find(store), find(store, title="C v D")
    batch = approve_test_batch(store)
    preview = date_undo.undo(store, batch)
    edited = save(store, store.detail(b["id"]), note="Checked again after batch")
    with pytest.raises(ReviewConflict, match="preview"):
        date_undo.undo(store, batch, commit=True, preview=preview["preview"])
    assert store.detail(a["id"])["status"] == "date_confirmed"
    refreshed = date_undo.undo(store, batch)
    assert refreshed["count"] == refreshed["skipped"] == 1
    flagged = next(r for r in refreshed["changes"] if r["id"] == b["id"])
    assert flagged["flags"] == ["Edited since approval"]
    date_undo.undo(store, batch, commit=True, preview=refreshed["preview"])
    assert store.detail(b["id"])["revision"] == edited["revision"]
    assert store.detail(b["id"])["decision"]["note"] == "Checked again after batch"
    assert store.detail(a["id"])["status"] == "pending"


def test_prior_batch_format_and_changed_sources(setup):
    from tonywebb import date_undo
    store, manifest, root = setup
    batch = approve_test_batch(store)
    member = store.detail(find(store)["id"])
    save(store, member, note=member["decision"]["note"])
    # Earlier databases only have the generated decision notes.
    with store.connect() as db:
        db.execute("DROP TABLE date_batch_members")
    store = ReviewStore(store.path)
    assert date_undo.list_batches(store, "tw_newspaper_cuttings_1895")[0]["batch"] == batch
    migrated = date_undo.undo(store, batch)
    assert len(migrated["changes"]) == 2
    assert migrated["count"] == 1
    assert any("Edited since approval" in r["flags"] for r in migrated["changes"])
    write_csv(root / "1895/model.csv", [row(date="18950605")])
    import_sources(store, manifest)
    preview = date_undo.undo(store, batch)
    assert preview["count"] == 0
    assert {f for r in preview["changes"] for f in r["flags"]} >= {"Removed from sources", "Source evidence changed"}
    with pytest.raises(ReviewConflict, match="eligible"):
        date_undo.undo(store, batch, commit=True, preview=preview["preview"])


def test_undo_endpoints(server):
    base, store = server
    batch = approve_test_batch(store)
    session = json.loads(request(base, "/api/queue"))
    listed = json.loads(request(base, "/api/date-batches/tw_newspaper_cuttings_1895"))
    assert listed[0]["total"] == 2 and listed[0]["batch"] == batch
    payload = {"batch": batch}
    preview = json.loads(request(base, "/api/date-undo-preview", payload, session["token"]))
    with pytest.raises(HTTPError) as exc:
        request(base, "/api/date-undo", payload, session["token"])
    assert exc.value.code == 400
    result = json.loads(request(base, "/api/date-undo", payload | {"preview": preview["preview"]}, session["token"]))
    assert result["count"] == 2


@pytest.mark.parametrize("choice", ["keep", "restore"])
def test_review_skipped_date_preserves_later_edits(setup, choice):
    from tonywebb import date_undo
    store, _, root = setup
    a = find(store)
    batch = approve_test_batch(store)
    latest = store.detail(a["id"])
    value = dict(latest["value"], matchup="Corrected title", date="18950704", content_type="statistics")
    edited = save(store, latest, "deferred", value=value, note="Score table in left column")
    plan = date_undo.undo(store, batch)
    date_undo.undo(store, batch, preview=plan["preview"], commit=True)
    plan = date_undo.undo(store, batch)
    skipped = next(r for r in plan["changes"] if r["id"] == a["id"])
    assert skipped["edits"]["matchup"] == [a["value"]["matchup"], "Corrected title"]
    assert skipped["edits"]["content_type"] == ["match information", "statistics"]
    assert skipped["edits"]["date"] == [latest["value"]["date"], "18950704"]
    assert skipped["edits"]["status"] == ["date_confirmed", "deferred"]
    assert skipped["edits"]["note"][1] == edited["decision"]["note"]
    request_data = dict(batch=batch, item=a["id"], action=choice, review_key=skipped["review_key"], date_reason="wrong_cutting")
    date_undo.resolve_skipped(store, **request_data)
    with pytest.raises(ReviewConflict):
        date_undo.resolve_skipped(store, **request_data)
    current = store.detail(a["id"])
    expected = a["value"]["date"] if choice == "restore" else "18950704"
    assert current["value"] == dict(edited["value"], date=expected)
    assert current["status"] == "deferred"
    assert current["decision"]["note"] == edited["decision"]["note"]
    snapshot = store.export(root / "exports")
    assert any(
        r["matchup"] == "Corrected title" and r["date"] == expected for r in read_export(snapshot, "1895"))
    backup = ReviewStore(Path(snapshot["path"]) / "review.sqlite3")
    reviewed = next(r for r in date_undo.undo(backup, batch)["changes"] if r["id"] == a["id"])
    assert reviewed["review_key"] is None and reviewed["skip_action"] == choice
    assert reviewed["skip_reason"] == "wrong_cutting"
    assert backup.date_reason_counts() == [{"reason": "wrong_cutting", "decisions": 1, "actions": 1}]
    group, = backup.date_reason_groups("wrong_cutting")
    event, = group["entries"]
    assert group["batch"] == batch
    assert (event["action"], event["title"], event["before"], event["after"]) == (
        choice, "Corrected title", "18950704", expected)


def test_skipped_review_rejects_stale_and_ineligible_choices(setup):
    from tonywebb import date_undo
    store, _, _ = setup
    a, b = find(store), find(store, title="C v D")
    batch = approve_test_batch(store)
    saved = save(store, store.detail(a["id"]), note="Only the note changed")
    plan = date_undo.undo(store, batch)
    row = next(r for r in plan["changes"] if r["id"] == a["id"])
    stale = dict(batch=batch, item=a["id"], action="restore", review_key=row["review_key"])
    save(store, saved, note="Newer note")
    with pytest.raises(ReviewConflict):
        date_undo.resolve_skipped(store, **stale)
    assert store.detail(a["id"])["decision"]["note"] == "Newer note"
    with pytest.raises(ReviewConflict):
        date_undo.resolve_skipped(store, **(stale | {"item": b["id"]}))


def test_skip_http_restores_historical_date_after_baseline_changes(server, setup):
    base, store = server
    _, manifest, root = setup
    a = find(store)
    batch = approve_test_batch(store)
    write_csv(root / "1895/reference.csv", [row(date="18950620")])
    import_sources(store, manifest)
    token = json.loads(request(base, "/api/queue"))["token"]
    preview = json.loads(request(base, "/api/date-undo-preview", {"batch": batch}, token))
    r = next(r for r in preview["changes"] if r["id"] == a["id"])
    assert r["earlier_date"] == a["value"]["date"]
    payload = dict(batch=batch, item=a["id"], action="restore", review_key=r["review_key"])
    request(base, "/api/date-skip-review", payload, token)
    result = store.detail(a["id"])
    assert result["value"]["date"] == a["value"]["date"]
    assert result["status"] == "needs_recheck"


def test_date_reason_ranking_after_migration_and_export(setup):
    from tonywebb import date_undo
    store, manifest, root = setup
    legacy = save(store, find(store), note="Wrong Saturday")
    with store.connect() as db:
        db.execute("ALTER TABLE decisions DROP COLUMN date_reason")
        db.execute("ALTER TABLE date_skip_reviews DROP COLUMN date_reason")
    store = ReviewStore(store.path)
    assert store.detail(legacy["id"])["history"][0]["date_reason"] is None
    assert store.date_reason_counts() == []

    params = cutting_request(store, legacy["id"])
    preview = store.cutting_dates(**params, date_reason="publication_date")["preview"]
    with pytest.raises(ReviewConflict):
        store.cutting_dates(**params, date_reason="other", preview=preview, commit=True)
    assert store.date_reason_counts() == []
    batch = store.cutting_dates(**params, date_reason="publication_date", preview=preview, commit=True)["batch"]
    undo_preview = date_undo.undo(store, batch)["preview"]
    date_undo.undo(store, batch, date_reason="wrong_cutting", preview=undo_preview, commit=True)
    other = find(store, year="1939")
    fields = dict(status="approved", value=other["value"], note="", revision=0, evidence_hash=other["evidence_hash"])
    with pytest.raises(ValueError, match="date reason"):
        store.save(other["id"], date_reason="invalid", **fields)
    store.save(other["id"], date_reason="wrong_saturday", **fields)

    import_sources(store, manifest)
    snapshot = Path(store.export(root / "exports")["path"])
    backup = ReviewStore(snapshot / "review.sqlite3")
    assert backup.date_reason_counts() == [
        {"reason": "publication_date", "decisions": 2, "actions": 1},
        {"reason": "wrong_cutting", "decisions": 2, "actions": 1},
        {"reason": "wrong_saturday", "decisions": 1, "actions": 1},
    ]
    assert backup.date_reason_counts(other["collection"]) == [backup.date_reason_counts()[-1]]
    audit = [json.loads(line) for line in (snapshot / "decisions.jsonl").read_text().splitlines()]
    assert [event["date_reason"] for event in audit if event["item_id"] == legacy["id"]] == [
        None, "publication_date", "wrong_cutting"]


def test_reason_drilldown_scopes_and_replays_each_decision(server, setup):
    from tonywebb import date_undo
    base, store = server
    _, manifest, root = setup
    reason = "wrong_saturday"
    a = find(store)
    first_date = a["value"]["date"]
    batches = []
    for day in ("18950608", "18950615"):
        req = cutting_request(store, a["id"], day) | {"date_reason": reason}
        preview = store.cutting_dates(**req)
        batches.append(store.cutting_dates(**req, preview=preview["preview"], commit=True)["batch"])
    preview = date_undo.undo(store, batches[-1])
    date_undo.undo(store, batches[-1], preview=preview["preview"], commit=True, date_reason=reason)
    for year in ("1895", "1939"):
        item = find(store, year=year)
        store.save(item["id"], status="approved", value=item["value"] | {"date": year + "0700"},
                   note="", date_reason=reason, revision=item["revision"], evidence_hash=item["evidence_hash"])
    write_csv(root / "1939/reference.csv", [row(date="19390808")])
    import_sources(store, manifest)
    save(store, find(store, year="1939"), value=find(store, year="1939")["value"] | {"date": ""})
    endpoint = "/api/date-reasons?reason=" + reason
    groups = json.loads(request(base, endpoint + "&collection=" + a["collection"]))
    assert [group["batch"] for group in groups] == [*batches, None]
    assert groups[0]["cutting"] == groups[1]["cutting"] == "Saturday sports column"
    assert {g["page"] for g in groups} == {1}
    assert sum(len(g["entries"]) for g in groups) == store.date_reason_counts(a["collection"])[0]["decisions"]
    events = [e for g in groups for e in g["entries"] if e["id"] == a["id"]]
    assert [(e["action"], e["before"], e["after"]) for e in events] == [
        ("batch", first_date, "18950601"), ("batch", "18950601", "18950608"),
        ("undo", "18950608", "18950601"), ("individual", "18950601", "18950700")]
    all_groups = json.loads(request(base, endpoint))
    assert len(all_groups) == 4
    entry, = all_groups[-1]["entries"]
    assert (entry["before"], entry["after"]) == ("19390601", "19390700")
    assert json.loads(request(base, "/api/date-reasons?reason=other")) == []


def test_historical_original_date_migration(setup):
    store, manifest, root = setup
    for year in ("1895", "1939"):
        item = find(store, year=year)
        store.save(item["id"], status="approved", value=item["value"] | {"date": ""},
                   note="", date_reason="other", revision=0, evidence_hash=item["evidence_hash"])
    write_csv(root / "1939/reference.csv", [row(date="19390808")])
    import_sources(store, manifest)
    with store.connect() as db:
        db.execute("ALTER TABLE decisions DROP COLUMN date_before")
    store = ReviewStore(store.path)
    groups = store.date_reason_groups("other")
    assert [(g["entries"][0]["before"], g["entries"][0]["after"]) for g in groups] == [
        ("18950601", ""), (None, "")]


SLUG = "tw_newspaper_cuttings_1895"


def add(store, title="E v F", date="18950605", page=1, content_type="match information"):
    return store.add_entry(collection=SLUG, page=page, note="Foot of column 2",
                           value={"matchup": title, "date": date, "content_type": content_type})


def check(store, complete=True, revision=None):
    entries = [i["id"] for i in store.items() if i["active"] and i["kind"] == "index"
               and i["collection"] == SLUG and i["page"] == 1 and i["status"] != "rejected"]
    if revision is None:
        revision = store.page_checks().get(SLUG, {}).get(1, {}).get("revision", 0)
    return store.check_page(collection=SLUG, page=1, complete=complete, revision=revision, entries=entries)


def test_added_entry_is_approved_survives_reimport_and_exports(setup):
    store, manifest, root = setup
    item = add(store)
    assert item["status"] == "approved" and item["payload"]["reasons"] == ["Added by reviewer"]
    import_sources(store, manifest)
    item = store.detail(item["id"])
    assert item["active"] and item["status"] == "approved"
    assert item["payload"]["reasons"] == ["Added by reviewer"]
    result = store.export(root / "exports")
    assert [r["matchup"] for r in read_export(result, "1895", "approved_index.csv")] == ["E v F"]
    assert not any(r["matchup"] == "E v F" for r in read_export(result, "1939"))


def test_added_entry_is_flagged_once_a_source_finds_it(setup):
    store, manifest, root = setup
    item = add(store)
    write_csv(root / "1895/model.csv", [row(), row("E v F", date="18950605")])
    import_sources(store, manifest)
    item = store.detail(item["id"])
    assert item["status"] == "needs_recheck"
    assert "Now also in the imported sources" in item["payload"]["reasons"]
    save(store, item)
    import_sources(store, manifest)
    assert store.detail(item["id"])["status"] == "approved"


def test_added_entry_must_be_new_and_valid(setup):
    store, _, _ = setup
    with pytest.raises(ReviewConflict, match="already has this entry"):
        add(store, "B v A", "18950601")
    assert add(store, "A v B", "18950629")["status"] == "approved"  # a second fixture
    with pytest.raises(ValueError, match="not in the imported sources"):
        add(store, page=99)
    with pytest.raises(ValueError):
        add(store, date="18951340")
    with pytest.raises(ValueError):
        add(store, title=" ")


def test_added_entry_can_be_corrected_reopened_and_rejected(setup):
    store, _, _ = setup
    item = add(store)
    item = save(store, item, value={**item["value"], "date": "18950606"})
    assert item["value"]["date"] == "18950606"
    item = save(store, item, "pending")
    assert item["value"]["date"] == "18950605"
    assert save(store, item, "rejected")["status"] == "rejected"
    assert store.cutting_entries(find(store)["id"])


def test_added_entry_promotes_as_new(setup, capsys):
    import argparse
    from tonywebb.promote_reviewed import run
    store, _, root = setup
    add(store, "A v B", "18950629")
    folder = Path(store.export(root / "exports")["path"]) / SLUG
    truth = root / "truth.csv"
    truth.write_text("matchup,page,date,content_type,collection,pages\nA v B,1,18950601,match information,X,1\n")
    run(argparse.Namespace(reviewed=str(folder / "approved_index.csv"), truth=str(truth),
                           dry_run=False, collection=SLUG))
    assert [r["date"] for r in csv.DictReader(truth.open())] == ["18950601", "18950629"]


def test_page_check_survives_additions_but_not_lost_entries(setup):
    store, manifest, root = setup
    assert check(store)["status"] == "complete"
    write_csv(root / "1895/model.csv", [row(date="18950602"), row("C v D", date="18950603"), row("G v H")])
    import_sources(store, manifest)
    assert store.page_checks()[SLUG][1]["status"] == "complete"
    write_csv(root / "1895/model.csv", [row(date="18950602")])
    import_sources(store, manifest)
    lost = store.page_checks()[SLUG][1]
    assert lost["status"] == "recheck" and lost["lost"] == ["C v D"]
    assert check(store)["status"] == "complete"
    assert check(store, complete=False)["status"] == "unchecked"


def test_page_check_rejects_a_stale_view(setup):
    store, _, _ = setup
    ids = [i["id"] for i in store.items() if i["kind"] == "index" and i["collection"] == SLUG]
    add(store)
    with pytest.raises(ReviewConflict, match="changed"):
        store.check_page(collection=SLUG, page=1, complete=True, revision=0, entries=ids)
    check(store)
    with pytest.raises(ReviewConflict, match="changed"):
        check(store, revision=0)


def test_page_check_in_export_and_backup(setup):
    store, _, root = setup
    add(store)
    check(store)
    result = store.export(root / "exports")
    page = read_export(result, "1895", "pages.csv")[0]
    assert (page["page_check"], page["approved"], page["awaiting_review"]) == ("complete", "1", "2")
    assert read_export(result, "1939", "pages.csv")[0]["page_check"] == "unchecked"
    backup = ReviewStore(Path(result["path"]) / "review.sqlite3")
    assert backup.page_checks() == store.page_checks()


def test_http_add_entry_and_page_check(server):
    base, _ = server
    queue = json.loads(request(base, "/api/queue"))
    body = {"collection": SLUG, "page": 1, "note": "",
            "value": {"matchup": "E v F", "date": "18950605", "content_type": "match information"}}
    with pytest.raises(HTTPError) as exc:
        request(base, "/api/entries", body)
    assert exc.value.code == 403
    added = json.loads(request(base, "/api/entries", body, queue["token"]))
    with pytest.raises(HTTPError) as exc:
        request(base, "/api/entries", body, queue["token"])
    assert exc.value.code == 409
    queue = json.loads(request(base, "/api/queue"))
    ids = [i["id"] for i in queue["items"] if i["kind"] == "index" and i["collection"] == SLUG]
    assert added["id"] in ids
    request(base, "/api/page-check", {"collection": SLUG, "page": 1, "complete": True,
                                      "revision": 0, "entries": ids}, queue["token"])
    assert json.loads(request(base, "/api/queue"))["pages"][SLUG]["1"]["status"] == "complete"


def test_page_order_merges_partial_lists_in_reading_order():
    # "b" is only in the shorter list, where it follows "a"; "z" opens its list.
    assert page_order([["a", "b", "c"], ["a", "c", "d", "e"], ["z", "c"]]) == ["a", "b", "z", "c", "d", "e"]
    assert page_order([["x"], ["a", "b"]]) == ["a", "b", "x"]
    assert page_order([]) == []


def test_entries_follow_page_order_without_reopening_approvals(setup):
    store, manifest, root = setup

    def listed():
        rows = [i for i in store.items() if i["kind"] == "index" and i["active"]
                and i["collection"].endswith("1895")]
        return [i["value"]["matchup"] for i in sorted(rows, key=lambda i: i["position"])]

    write_csv(root / "1895/model.csv", [row("Y v Z"), row("A v B", date="18950602"), row("M v N")])
    import_sources(store, manifest)
    assert listed() == ["Y v Z", "A v B", "M v N"]
    save(store, find(store, title="M v N"))

    # Only the order changes, so the evidence and the approval still stand.
    write_csv(root / "1895/model.csv", [row("M v N"), row("Y v Z"), row("A v B", date="18950602")])
    import_sources(store, manifest)
    assert listed() == ["M v N", "Y v Z", "A v B"]
    assert find(store, title="M v N")["status"] == "approved"
    anchor = find(store, title="Y v Z")["id"]
    assert [e["value"]["matchup"] for e in store.cutting_entries(anchor)] == listed()

    backup = ReviewStore(Path(store.export(root / "exports")["path"]) / "review.sqlite3")
    assert {i["id"]: i["position"] for i in backup.items()} == {i["id"]: i["position"] for i in store.items()}


def test_added_entry_has_no_page_position(setup):
    store, _, _ = setup
    added = store.add_entry(collection="tw_newspaper_cuttings_1895", page=1, value=row("P v Q"))
    assert next(i for i in store.items() if i["id"] == added["id"])["position"] is None


def test_same_teams_twice_on_a_page_keep_separate_positions(setup):
    store, manifest, root = setup
    write_csv(root / "1895/model.csv", [row(date="18950608"), row("C v D"), row(date="18950601")])
    import_sources(store, manifest)
    rows = sorted((i for i in store.items() if i["kind"] == "index" and i["active"]
                   and i["collection"].endswith("1895")), key=lambda i: i["position"])
    assert [(i["value"]["matchup"], i["value"]["date"]) for i in rows] == [
        ("A v B", "18950608"), ("C v D", "18950601"), ("A v B", "18950601")]


@pytest.fixture
def willis(setup):
    """The 1895 fixture with its reference renamed to Willis; one entry agrees, one differs on date."""
    store, manifest, root = setup
    (root / "1895/reference.csv").unlink()
    write_csv(root / "1895/match_index_willis.csv", [row(), row("E v F"), row("Only In v Willis")])
    write_csv(root / "1895/model.csv", [row("B v A"), row("E v F", date="18950608"), row("C v D")])
    spec = json.loads(manifest.read_text())
    spec["collections"][0]["reference_index"] = "1895/match_index_willis.csv"
    manifest.write_text(json.dumps(spec))
    import_sources(store, manifest)
    return store, manifest, root


def test_entries_matching_willis_are_approved_with_willis_wording(willis):
    store, _, root = willis
    assert find(store)["status"] == "approved" and find(store)["matches_willis"]
    for title in ("E v F", "Only In v Willis", "C v D"):
        assert find(store, title=title)["status"] == "pending"
    approved = read_export(store.export(root / "exports"), "1895", "approved_index.csv")
    assert [(r["matchup"], r["date"]) for r in approved] == [("A v B", "18950601")]
    entries = {e["value"]["matchup"]: e["status"] for e in store.cutting_entries(find(store)["id"])}
    assert entries["A v B"] == "approved" and entries["E v F"] == "pending"


def test_only_willis_matches_are_approved(setup):
    store, manifest, root = setup
    write_csv(root / "1939/model.csv", [row(date="19390601")])
    import_sources(store, manifest)
    assert find(store, year="1939")["status"] == "pending"


@pytest.mark.parametrize("status", ["rejected", "deferred", "pending"])
def test_reviewer_decision_beats_a_willis_match(willis, status):
    store, _, _ = willis
    save(store, find(store), status)
    assert find(store)["status"] == status and not find(store)["matches_willis"]


def test_changed_evidence_only_reopens_values_that_differ_from_willis(willis):
    store, manifest, root = willis
    save(store, find(store))
    write_csv(root / "1895/second.csv", [row()])
    import_sources(store, manifest)
    assert find(store)["status"] == "approved"
    save(store, find(store), value={**find(store)["value"], "date": "18950615"})
    write_csv(root / "1895/third.csv", [row()])
    import_sources(store, manifest)
    assert find(store)["status"] == "needs_recheck"
    assert find(store)["value"]["date"] == "18950615"
