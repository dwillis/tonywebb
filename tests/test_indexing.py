"""Tests for indexing.py's recompute_pages_column -- the shared cross-page
"pages" count computation used by extract-matches/index-stats/
index-scorecards' own output, and re-used as a post-hoc pass by consensus
and promote-reviewed.
"""

import csv
from pathlib import Path

from tonywebb.indexing import recompute_pages_column


def _write_csv(tmp_path: Path, rows: list[dict]) -> Path:
    path = tmp_path / "match_index_test.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["matchup", "page", "date", "content_type", "collection", "pages"]
        )
        writer.writeheader()
        for r in rows:
            writer.writerow({"collection": "Tony Webb minor counties collection", "pages": 1, **r})
    return path


def _read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class TestRecomputePagesColumn:
    def test_unique_entries_stay_at_1(self, tmp_path):
        path = _write_csv(tmp_path, [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
            {"matchup": "C v D", "page": "2", "date": "18950603", "content_type": "match information"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["1", "1"]

    def test_non_consecutive_pages_still_grouped(self, tmp_path):
        # Regression case: the same match reported on page 59 AND page 61
        # (a different newspaper's recap of the same Saturday) must be
        # flagged, exactly like a continuation onto the very next page --
        # "pages" tracks ANY two pages, not just adjacent ones.
        path = _write_csv(tmp_path, [
            {"matchup": "Liverpool v Oxton", "page": "59", "date": "18950907", "content_type": "match information"},
            {"matchup": "Liverpool v Oxton", "page": "61", "date": "18950907", "content_type": "match information"},
        ])
        changed = recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["2", "2"]
        assert changed == 2

    def test_consecutive_pages_also_grouped(self, tmp_path):
        path = _write_csv(tmp_path, [
            {"matchup": "A v B", "page": "5", "date": "18950527", "content_type": "match information"},
            {"matchup": "A v B", "page": "6", "date": "18950527", "content_type": "match information"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["2", "2"]

    def test_three_pages_counted_correctly(self, tmp_path):
        path = _write_csv(tmp_path, [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
            {"matchup": "A v B", "page": "5", "date": "18950527", "content_type": "match information"},
            {"matchup": "A v B", "page": "9", "date": "18950527", "content_type": "match information"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["3", "3", "3"]

    def test_different_dates_not_grouped(self, tmp_path):
        path = _write_csv(tmp_path, [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
            {"matchup": "A v B", "page": "5", "date": "18950603", "content_type": "match information"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["1", "1"]

    def test_different_content_types_not_grouped(self, tmp_path):
        path = _write_csv(tmp_path, [
            {"matchup": "Newbury", "page": "1", "date": "18950000", "content_type": "team information"},
            {"matchup": "Newbury", "page": "5", "date": "18950000", "content_type": "statistics"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["1", "1"]

    def test_matchup_text_variant_still_grouped(self, tmp_path):
        # Punctuation/apostrophe differences shouldn't defeat grouping --
        # recompute_pages_column uses the same normalized key as
        # track_cross_page.
        path = _write_csv(tmp_path, [
            {"matchup": "Waterlow's v East Finchley", "page": "1", "date": "18950527", "content_type": "match information"},
            {"matchup": "Waterlows v East Finchley", "page": "9", "date": "18950527", "content_type": "match information"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["2", "2"]

    def test_reversed_team_order_still_grouped(self, tmp_path):
        # Cross-page duplicates are frequently two different newspapers'
        # independent write-ups of the same match, which routinely name the
        # teams in the opposite order -- see _row_key()'s docstring in
        # indexing.py. Confirmed live: page 59 ("New Brighton v Formby")
        # and page 61 ("Formby v New Brighton") report the same match.
        path = _write_csv(tmp_path, [
            {"matchup": "Liverpool v Rock Ferry", "page": "1", "date": "18950527", "content_type": "match information"},
            {"matchup": "Rock Ferry v Liverpool", "page": "9", "date": "18950527", "content_type": "match information"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert [r["pages"] for r in rows] == ["2", "2"]

    def test_no_change_returns_zero(self, tmp_path):
        path = _write_csv(tmp_path, [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
        ])
        recompute_pages_column(path)  # first pass sets it to 1 (no change from initial 1)
        changed = recompute_pages_column(path)  # second pass: still 1, no change
        assert changed == 0

    def test_rows_not_dropped(self, tmp_path):
        # Flag, don't merge -- every page's row stays in the CSV.
        path = _write_csv(tmp_path, [
            {"matchup": "A v B", "page": "1", "date": "18950527", "content_type": "match information"},
            {"matchup": "A v B", "page": "5", "date": "18950527", "content_type": "match information"},
        ])
        recompute_pages_column(path)
        rows = _read_rows(path)
        assert len(rows) == 2
        assert {r["page"] for r in rows} == {"1", "5"}


def test_key_dates_block_1939():
    from tonywebb.indexing import key_dates_block
    block = key_dates_block("1939")
    assert "29 May 1939" in block       # Whit-Monday
    assert "7 August 1939" in block     # August Bank Holiday


def test_key_dates_block_1895_uses_corrected_whit_monday():
    # KEY_1895_DATES is now generated from the fixed holiday_dates() (Task 4),
    # so it reflects 3 June, not the old hardcoded (and wrong) 27 May.
    from tonywebb.indexing import KEY_1895_DATES, key_dates_block
    assert key_dates_block("1895") == KEY_1895_DATES
    assert "3 June 1895" in KEY_1895_DATES
    assert "27 May 1895" not in KEY_1895_DATES


def test_normalize_and_dedup_season_floor():
    # An entry with no resolvable date floors to {season}0000.
    from tonywebb.indexing import normalize_and_dedup
    entries = [{"matchup": "Luton v Leighton", "content_type": "match information",
                "date": "", "date_phrase": ""}]
    out, _ = normalize_and_dedup(entries, page_num=1, publication_date=None, season="1939")
    assert out[0]["date"] == "19390000"


def test_fixture_weekday_resolves_forward_but_match_weekday_back():
    from datetime import date

    from tonywebb.indexing import normalize_and_dedup

    entries = [
        {"title": "St Albans v Broxbourne", "date_phrase": "SATURDAY", "content_type": "fixture information"},
        {"title": "Leavesden v Wembley", "date_phrase": "on Saturday", "content_type": "match information"},
    ]
    out, _ = normalize_and_dedup(entries, page_num=51, publication_date=date(1939, 8, 4), season="1939")
    assert [r["date"] for r in out] == ["19390805", "19390729"]
