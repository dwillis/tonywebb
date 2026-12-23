"""Tests for promote_reviewed.py — merging reviewed entries into the Willis ground truth."""

import argparse
import csv
import json
from pathlib import Path

import pytest

from tonywebb.indexing import recompute_pages_column
from tonywebb.promote_reviewed import run


def _write_csv(tmp_path: Path, name: str, rows: list[dict], extra_fields: list[str] | None = None) -> Path:
    fieldnames = ["matchup", "page", "date", "content_type", "collection", "pages"] + (extra_fields or [])
    path = tmp_path / name
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({"collection": "Tony Webb minor counties collection", "pages": "", **r})
    return path


def _make_ns(**kwargs) -> argparse.Namespace:
    defaults = dict(reviewed=None, truth="match_index_willis.csv", dry_run=False)
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


class TestPromoteReviewed:
    def test_new_rows_appended(self, tmp_path, monkeypatch, capsys):
        truth_path = _write_csv(tmp_path, "match_index_willis.csv", [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
        ])
        reviewed_path = _write_csv(tmp_path, "match_index_reviewed.csv", [
            {"matchup": "C v D", "page": "2", "date": "18950603", "content_type": "match information", "notes": "looks right"},
        ], extra_fields=["notes"])

        monkeypatch.chdir(tmp_path)
        run(_make_ns(reviewed=str(reviewed_path), truth=str(truth_path)))

        rows = truth_path.read_text().strip().splitlines()
        assert len(rows) == 3  # header + original + new
        assert any("C v D" in r for r in rows)
        out = capsys.readouterr().out
        assert "New: 1" in out
        assert "Promoted 1 row(s)" in out

    def test_duplicate_rows_not_reappended(self, tmp_path, monkeypatch, capsys):
        truth_path = _write_csv(tmp_path, "match_index_willis.csv", [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
        ])
        reviewed_path = _write_csv(tmp_path, "match_index_reviewed.csv", [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information", "notes": ""},
        ], extra_fields=["notes"])

        monkeypatch.chdir(tmp_path)
        run(_make_ns(reviewed=str(reviewed_path), truth=str(truth_path)))

        rows = truth_path.read_text().strip().splitlines()
        assert len(rows) == 2  # header + original only -- nothing appended
        out = capsys.readouterr().out
        assert "New: 0" in out
        assert "Nothing to promote" in out

    def test_duplicate_detected_despite_text_variant(self, tmp_path, monkeypatch, capsys):
        # "Waterlow's OC" and "Waterlow's" normalize to the same key.
        truth_path = _write_csv(tmp_path, "match_index_willis.csv", [
            {"matchup": "Waterlow's v East Finchley", "page": "1", "date": "18950527", "content_type": "match information"},
        ])
        reviewed_path = _write_csv(tmp_path, "match_index_reviewed.csv", [
            {"matchup": "Waterlow's OC v East Finchley", "page": "1", "date": "18950527", "content_type": "match information", "notes": ""},
        ], extra_fields=["notes"])

        monkeypatch.chdir(tmp_path)
        run(_make_ns(reviewed=str(reviewed_path), truth=str(truth_path)))
        out = capsys.readouterr().out
        assert "New: 0" in out

    def test_duplicate_detected_despite_reversed_team_order(self, tmp_path, monkeypatch, capsys):
        # Regression test: a reviewed row shouldn't be treated as new just
        # because it names the same two teams in the opposite order.
        truth_path = _write_csv(tmp_path, "match_index_willis.csv", [
            {"matchup": "Liverpool v Rock Ferry", "page": "54", "date": "18950817", "content_type": "match information"},
        ])
        reviewed_path = _write_csv(tmp_path, "match_index_reviewed.csv", [
            {"matchup": "Rock Ferry v Liverpool", "page": "54", "date": "18950817", "content_type": "match information", "notes": ""},
        ], extra_fields=["notes"])

        monkeypatch.chdir(tmp_path)
        run(_make_ns(reviewed=str(reviewed_path), truth=str(truth_path)))
        out = capsys.readouterr().out
        assert "New: 0" in out

    def test_dry_run_writes_nothing(self, tmp_path, monkeypatch, capsys):
        truth_path = _write_csv(tmp_path, "match_index_willis.csv", [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
        ])
        reviewed_path = _write_csv(tmp_path, "match_index_reviewed.csv", [
            {"matchup": "C v D", "page": "2", "date": "18950603", "content_type": "match information", "notes": ""},
        ], extra_fields=["notes"])
        original_content = truth_path.read_text()

        monkeypatch.chdir(tmp_path)
        run(_make_ns(reviewed=str(reviewed_path), truth=str(truth_path), dry_run=True))

        assert truth_path.read_text() == original_content
        out = capsys.readouterr().out
        assert "--dry-run: no changes written" in out

    def test_missing_reviewed_file_exits(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        import pytest
        with pytest.raises(SystemExit):
            run(_make_ns(reviewed=str(tmp_path / "nope.csv")))

    def test_promoted_row_creating_cross_page_duplicate_updates_pages(self, tmp_path, monkeypatch, capsys):
        # Willis already has this match on page 59; promoting a reviewed row
        # for the same match on page 61 (a second newspaper's recap) should
        # flag BOTH rows pages=2, not just insert an unflagged second row.
        truth_path = _write_csv(tmp_path, "match_index_willis.csv", [
            {"matchup": "A v B", "page": "59", "date": "18950907", "content_type": "match information"},
        ])
        reviewed_path = _write_csv(tmp_path, "match_index_reviewed.csv", [
            {"matchup": "A v B", "page": "61", "date": "18950907", "content_type": "match information", "notes": ""},
        ], extra_fields=["notes"])

        monkeypatch.chdir(tmp_path)
        run(_make_ns(reviewed=str(reviewed_path), truth=str(truth_path)))

        with truth_path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 2
        assert {r["pages"] for r in rows} == {"2"}

    def test_creates_truth_file_if_missing(self, tmp_path, monkeypatch, capsys):
        reviewed_path = _write_csv(tmp_path, "match_index_reviewed.csv", [
            {"matchup": "C v D", "page": "2", "date": "18950603", "content_type": "match information", "notes": ""},
        ], extra_fields=["notes"])
        truth_path = tmp_path / "match_index_willis.csv"

        monkeypatch.chdir(tmp_path)
        run(_make_ns(reviewed=str(reviewed_path), truth=str(truth_path)))

        assert truth_path.exists()
        rows = truth_path.read_text().strip().splitlines()
        assert rows[0] == "matchup,page,date,content_type,collection,pages"
        assert len(rows) == 2
        out = capsys.readouterr().out
        assert "does not exist yet" in out


SLUG = "tw_newspaper_cuttings_1895"


def _row(matchup, date, page=1, content_type="match information"):
    return {"matchup": matchup, "page": page, "date": date, "content_type": content_type}


def _export(tmp_path, entries):
    """A review desk export. entries: (approved value, reference value or None, earlier approvals)."""
    folder = tmp_path / "snapshot" / SLUG
    folder.mkdir(parents=True)
    items, decisions = [], []
    for n, (value, reference, earlier) in enumerate(entries):
        candidates = [{"reference": True, "source": "willis", "value": reference}] if reference else []
        items.append({"id": str(n), "kind": "index", "collection": SLUG, "active": 1,
                      "value": value, "payload": {"candidates": candidates}})
        decisions += [{"item_id": str(n), "status": "approved", "value": v} for v in [*earlier, value]]
    for name, records in (("items.jsonl", items), ("decisions.jsonl", decisions)):
        (folder.parent / name).write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    return _write_csv(folder, "approved_index.csv", [value for value, _, _ in entries])


def _read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return [(r["matchup"], r["date"]) for r in csv.DictReader(f)]


class TestReviewDeskExport:
    def _promote(self, tmp_path, truth_rows, entries):
        truth = _write_csv(tmp_path, "truth.csv", truth_rows)
        run(_make_ns(reviewed=str(_export(tmp_path, entries)), truth=str(truth)))
        return _read(truth)

    def test_corrected_date_updates_existing_row(self, tmp_path):
        old, new = _row("A v B", "18950527"), _row("A v B", "18950603")
        assert self._promote(tmp_path, [old], [(new, old, [])]) == [("A v B", "18950603")]

    def test_corrected_title_updates_instead_of_duplicating(self, tmp_path):
        old, new = _row("A v B", "18950527"), _row("A v Completely Different", "18950527")
        assert self._promote(tmp_path, [old], [(new, old, [])]) == [("A v Completely Different", "18950527")]

    def test_second_fixture_on_same_page_is_added(self, tmp_path):
        old, second = _row("A v B", "18950527"), _row("A v B", "18950603")
        assert self._promote(tmp_path, [old], [(second, None, [])]) == [("A v B", "18950527"), ("A v B", "18950603")]

    def test_recorrecting_a_promoted_entry_updates_it(self, tmp_path):
        first, second = _row("A v B", "18950601"), _row("A v B", "18950603")
        assert self._promote(tmp_path, [first], [(second, None, [first])]) == [("A v B", "18950603")]

    def test_earlier_unpromoted_approval_does_not_block_adding(self, tmp_path):
        entry = (_row("A v B", "18950603"), None, [_row("A v B", "18950601")])
        assert self._promote(tmp_path, [], [entry]) == [("A v B", "18950603")]

    def test_reference_row_changed_since_export_is_reported(self, tmp_path, capsys):
        old, new = _row("A v B", "18950527"), _row("A v B", "18950603")
        assert self._promote(tmp_path, [_row("A v B", "18950530")], [(new, old, [])]) == [("A v B", "18950530")]
        assert "has changed since the export" in capsys.readouterr().out

    def test_swapped_dates_are_reported(self, tmp_path, capsys):
        # Each corrected value equals the other's original, so neither can be
        # applied blindly: both are reported, nothing is lost.
        one, two = _row("A v B", "18950527"), _row("A v B", "18950603")
        assert self._promote(tmp_path, [one, two], [(two, one, []), (one, two, [])]) == [
            ("A v B", "18950527"), ("A v B", "18950603")]
        assert "Conflicts: 2" in capsys.readouterr().out

    def test_running_twice_changes_nothing_more(self, tmp_path, capsys):
        old, new = _row("A v B", "18950527"), _row("A v B", "18950603")
        truth = _write_csv(tmp_path, "truth.csv", [old])
        reviewed = _export(tmp_path, [(new, old, [])])
        run(_make_ns(reviewed=str(reviewed), truth=str(truth)))
        after = truth.read_bytes()
        run(_make_ns(reviewed=str(reviewed), truth=str(truth)))
        assert truth.read_bytes() == after
        assert "Nothing to promote" in capsys.readouterr().out

    def test_wrong_collection_is_refused(self, tmp_path):
        reviewed = _export(tmp_path, [(_row("A v B", "18950527"), None, [])])
        with pytest.raises(SystemExit, match="belongs to"):
            run(_make_ns(reviewed=str(reviewed), truth=str(tmp_path / "t.csv"),
                         collection="tw_newspaper_cuttings_1939"))


def test_browse_export_with_different_date_is_a_conflict(tmp_path, capsys):
    truth = _write_csv(tmp_path, "truth.csv", [_row("A v B", "18950527")])
    reviewed = _write_csv(tmp_path, "match_index_reviewed.csv", [_row("A v B", "18950603")])
    before = truth.read_bytes()
    run(_make_ns(reviewed=str(reviewed), truth=str(truth)))
    assert truth.read_bytes() == before
    assert "correction or second fixture?" in capsys.readouterr().out


def test_extra_columns_and_trailing_commas_survive(tmp_path):
    truth = tmp_path / "truth.csv"
    original = ("matchup,page,date,content_type,collection,pages,,notes,\r\n"
                "A v B,1,18950527,match information,X,1,keep,Bedford Times,\r\n"
                "E v F,2,18950527,match information,X,1,,,,stray\r\n")
    truth.write_bytes(original.encode())
    reviewed = _write_csv(tmp_path, "match_index_reviewed.csv", [_row("C v D", "18950603")])
    run(_make_ns(reviewed=str(reviewed), truth=str(truth)))
    assert truth.read_bytes().decode().startswith(original)
    assert not list(tmp_path.glob("*.tmp"))


def test_recompute_pages_survives_trailing_comma(tmp_path):
    path = tmp_path / "index.csv"
    path.write_text("matchup,page,date,content_type,collection,pages\nA v B,1,18950527,match information,X,1,\n")
    recompute_pages_column(path)
    assert _read(path) == [("A v B", "18950527")]
