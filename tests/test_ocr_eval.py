"""Tests for tonywebb.ocr_eval — scoring transcriptions against gold text."""

import random

import pytest

from tonywebb import ocr_eval
from tonywebb.cli import main
from tonywebb.ocr_eval import (
    compare_items,
    flatten,
    is_looped,
    score_items,
    score_page,
    score_run,
)

INNINGS = """GULVAL.
J. Kelynack, b Nunn .. 9
W. Polglase, c Quick b Nunn .. 12
T. Roscorla, run out .. 0
E. Dyer, b Oats .. 6
H. Tregenza, not out .. 21
R. Donaldson, b Oats .. 3
Extras .. 4
Total .. 80
"""


class TestNormalization:
    def test_flatten_ignores_wrapping_and_leaders(self):
        wrapped = "Played at Penzance on\nSaturday.\nCurtis........ 9"
        assert flatten(wrapped) == flatten("Played at Penzance on Saturday. Curtis .. 9")


class TestScoreItems:
    def test_one_item_per_line(self):
        items = score_items(INNINGS)
        assert [i.figure for i in items] == ["9", "12", "0", "6", "21", "3", "4", "80"]
        assert items[0].key == "GULVAL. J. Kelynack, b Nunn 9"
        assert items[1].key == "W. Polglase, c Quick b Nunn 12"
        assert items[-1].loose == "total"

    def test_run_on_innings_split_on_semicolons(self):
        items = score_items("Old Warden.-R. Bayliss 48; E. Williss 0; extras 1; total 84.")
        assert [i.figure for i in items] == ["48", "0", "1", "84"]

    def test_layout_does_not_change_items(self):
        one_line = " ".join(INNINGS.splitlines())
        wrapped = INNINGS.replace("c Quick b Nunn", "c Quick\nb Nunn")
        assert score_items(one_line) == score_items(INNINGS) == score_items(wrapped)

    def test_averages_row_keeps_all_its_figures(self):
        items = score_items("Curtis ........ 9 196 21.77\nHosking .. 12 150 12.50")
        assert [(i.loose, i.figure) for i in items] == [("curtis", "9 196 21.77"), ("hosking", "12 150 12.50")]

    def test_prose_figure_is_an_item_with_capped_context(self):
        prose = "The match was played on the ground of the home club before a large company on June 12"
        (item,) = score_items(prose)
        assert item.figure == "12" and item.truncated
        assert item.loose.endswith("on june")

    def test_bare_numbers_are_not_items(self):
        assert score_items("136") == []


class TestCompareItems:
    def test_identical_is_all_exact(self):
        tally = compare_items(score_items(INNINGS), score_items(INNINGS))
        assert (tally.exact, tally.total) == (8, 8)

    def test_misread_digit_is_figure_wrong(self):
        run = INNINGS.replace("b Oats .. 6", "b Oats .. 0")
        tally = compare_items(score_items(INNINGS), score_items(run))
        assert tally.figure_wrong == 1
        assert tally.exact == 7
        assert tally.wrong == [("E. Dyer, b Oats 6", "E. Dyer, b Oats 0")]

    def test_one_line_innings_scores_like_one_per_line(self):
        tally = compare_items(score_items(INNINGS), score_items(" ".join(INNINGS.splitlines())))
        assert tally.exact == 8

    def test_garbled_name_with_right_figure_is_figure_correct(self):
        run = INNINGS.replace("W. Polglase, c Quick", "W. Polglaze c Quick")
        tally = compare_items(score_items(INNINGS), score_items(run))
        assert tally.figure_correct == 1
        assert tally.figures_right == 8

    def test_dropped_line_is_missing(self):
        run = INNINGS.replace("T. Roscorla, run out .. 0\n", "")
        tally = compare_items(score_items(INNINGS), score_items(run))
        assert tally.missing == 1

    def test_run_item_is_used_only_once(self):
        gold = score_items("A. Smith b Jones 4\nA. Smith b Jones 4")
        run = score_items("A. Smith b Jones 4")
        tally = compare_items(gold, run)
        assert (tally.exact, tally.missing) == (1, 1)


class TestLoops:
    def test_clean_page_is_not_looped(self):
        assert not is_looped(INNINGS, INNINGS)

    def test_repeated_word_wall(self):
        assert is_looped("ADVERTISER " * 40, INNINGS)

    def test_repeated_line(self):
        assert is_looped("b Nunn 0\n" * 6, INNINGS)

    def test_bowler_dominated_card_is_not_a_loop(self):
        card = "\n".join(f"Player{i}, b Nunn .. {i}" for i in range(11))
        assert not is_looped(card, card)

    def test_runaway_length(self):
        runaway = "\n".join(f"Invented{i} b Nobody {i}" for i in range(200))
        assert is_looped(runaway, INNINGS)


class TestScorePage:
    def test_gold_against_itself_is_perfect(self):
        p = score_page(62, INNINGS, INNINGS)
        assert p.char_errors == 0 and p.word_errors == 0
        assert p.token_hits == p.ref_words == p.run_tokens
        assert not p.looped and not p.missing

    def test_known_cer(self):
        p = score_page(1, "abcdefghij", "abcdefghiX")
        assert p.cer == pytest.approx(0.1)

    def test_missing_page_scores_as_empty(self):
        p = score_page(1, INNINGS, None)
        assert p.missing
        assert p.char_errors == p.ref_chars
        assert p.items.missing == 8

    def test_dropped_text_lowers_recall_not_over_extraction(self):
        run = "\n".join(INNINGS.splitlines()[:4])
        p = score_page(1, INNINGS, run)
        assert p.token_hits < p.ref_words
        assert p.token_hits == p.run_tokens

    def test_reordered_cuttings_keep_recall(self):
        other = "PENZANCE.\nA. Hosking, b Quick .. 17\n"
        p = score_page(1, INNINGS + other, other + INNINGS)
        assert p.token_hits == p.ref_words
        assert p.char_errors > 0

    def test_printed_error_kept_or_silently_corrected(self):
        # Scores sum to 55; the compositor printed 80.
        assert score_page(1, INNINGS, INNINGS).printed_errors == 1
        assert score_page(1, INNINGS, INNINGS).printed_errors_kept == 1
        tidied = INNINGS.replace("Total .. 80", "Total .. 55")
        assert score_page(1, INNINGS, tidied).printed_errors_kept == 0


class TestRunScore:
    def test_aggregates_and_intervals(self):
        gold = {1: INNINGS, 2: INNINGS, 3: INNINGS}
        run = {1: INNINGS, 2: INNINGS.replace(".. 6", ".. 0")}
        score = score_run("model", gold, run)
        assert score.missing_pages == [3]
        assert score.items.total == 24
        assert score.figure_accuracy == pytest.approx(15 / 24)
        assert score.printed_errors == (1, 3)
        lo, hi = score.cer_interval(random.Random(1))
        assert 0.0 <= lo <= score.cer <= hi <= 1.0
        lo, hi = score.figure_interval(random.Random(1))
        assert lo <= score.figure_accuracy <= hi

    def test_single_page_has_no_cer_interval(self):
        score = score_run("model", {1: INNINGS}, {1: INNINGS})
        assert score.cer == 0.0
        assert score.cer_interval(random.Random(1)) is None


class TestCli:
    def _write(self, directory, page, text):
        directory.mkdir(exist_ok=True)
        (directory / f"tw_newspaper_cuttings_1895_{page}.txt").write_text(text, encoding="utf-8")

    def test_end_to_end_ranks_better_run_first(self, tmp_path, capsys):
        gold, good, bad = tmp_path / "gold", tmp_path / "good", tmp_path / "bad"
        for page in (1, 2):
            self._write(gold, page, INNINGS)
            self._write(good, page, INNINGS)
            self._write(bad, page, INNINGS.replace(".. 6", ".. 0").replace("Polglase", "Polglaze"))
        out = tmp_path / "report.md"
        main(["ocr-eval", str(bad), str(good), "--gold", str(gold), "-o", str(out)])
        report = out.read_text(encoding="utf-8")
        assert report.index("| good |") < report.index("| bad |")
        assert "`E. Dyer, b Oats 6` → `E. Dyer, b Oats 0`" in report
        assert "Gold pages: 2" in capsys.readouterr().out

    def test_pages_filter(self, tmp_path):
        gold, run = tmp_path / "gold", tmp_path / "run"
        for page in (1, 2):
            self._write(gold, page, INNINGS)
            self._write(run, page, INNINGS)
        out = tmp_path / "report.md"
        main(["ocr-eval", str(run), "--gold", str(gold), "--pages", "2", "-o", str(out)])
        assert "Gold pages: 1 (2)" in out.read_text(encoding="utf-8")

    def test_empty_gold_exits(self, tmp_path):
        (tmp_path / "gold").mkdir()
        (tmp_path / "run").mkdir()
        with pytest.raises(SystemExit):
            main(["ocr-eval", str(tmp_path / "run"), "--gold", str(tmp_path / "gold")])


class TestPrintedErrors:
    def test_run_on_innings(self):
        innings = "Ickwell.-D. Humphries 11; G. Reeks 4; G. Brunt 1; G. Dilley 0; A. Elliman 0; N. Dunger 5; extras 1; total 31."
        assert ocr_eval.printed_errors(innings) == [(22, 31)]
        assert ocr_eval.printed_errors(innings.replace("total 31", "total 22")) == []

    def test_bare_number_total_still_detected(self):
        lines = [f"Player{i}, b Nunn {i}" for i in range(6)] + ["Extras 2", "———", "99"]
        assert ocr_eval.printed_errors("\n".join(lines)) == [(17, 99)]

    def test_short_block_without_extras_is_ignored(self):
        assert ocr_eval.printed_errors("A. Smith 4\nB. Jones 5\nTotal 20") == []

    def test_prose_figures_before_the_scores_are_not_summed(self):
        prose = "Nunn played a fine innings of 62 for the visitors, and Blackwell batted well for the home team. Scores:\n"
        assert ocr_eval.printed_errors(prose + INNINGS) == [(55, 80)]


def test_bootstrap_is_reproducible():
    gold = {1: INNINGS, 2: INNINGS}
    run = {1: INNINGS, 2: INNINGS.replace(".. 6", ".. 0")}
    report_a = ocr_eval.format_report("gold", gold, [score_run("m", gold, run)])
    report_b = ocr_eval.format_report("gold", gold, [score_run("m", gold, run)])
    assert report_a == report_b
