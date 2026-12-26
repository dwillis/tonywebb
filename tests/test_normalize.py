"""Tests for normalize.py — matchup/title/date normalization and ClubRegistry."""

import csv
import tempfile
from datetime import date
from pathlib import Path

import pytest

from tonywebb.normalize import (
    ClubRegistry,
    _normalize_team,
    detect_publication_date,
    matchup_key,
    normalize_date,
    normalize_matchup,
    normalize_title,
    relative_dates,
    resolve_date_phrase,
    symmetric_matchup_key,
    title_key,
)


# ── Matchup normalization ──────────────────────────────────────────────────


class TestNormalizeMatchup:
    def test_basic_v_separator(self):
        assert normalize_matchup("Team A v Team B") == "Team A v Team B"

    def test_vs_separator(self):
        assert normalize_matchup("Team A vs Team B") == "Team A v Team B"

    def test_vs_dot_separator(self):
        assert normalize_matchup("Team A vs. Team B") == "Team A v Team B"

    def test_versus_separator(self):
        assert normalize_matchup("Team A versus Team B") == "Team A v Team B"

    def test_strips_trailing_cc(self):
        assert normalize_matchup("Waterlow's CC v East Finchley") == "Waterlow's v East Finchley"

    def test_strips_trailing_oc(self):
        assert normalize_matchup("Waterlow's OC v East Finchley") == "Waterlow's v East Finchley"

    def test_strips_trailing_oc_dotted(self):
        assert normalize_matchup("Waterlow's O.C. v East Finchley") == "Waterlow's v East Finchley"

    def test_matchup_key_same_for_oc_variant(self):
        k1 = matchup_key("Waterlow's OC v East Finchley")
        k2 = matchup_key("Waterlow's v East Finchley")
        assert k1 == k2

    def test_strips_trailing_cricket_club(self):
        result = normalize_matchup("Dunstable Cricket Club v Luton")
        assert result == "Dunstable v Luton"

    def test_ordinals_to_words(self):
        assert normalize_matchup("Dunstable 2nd v Luton 1st") == "Dunstable Second v Luton First"

    def test_eleven_to_xi(self):
        result = normalize_matchup("Dunstable Second Eleven v Luton")
        assert result == "Dunstable Second XI v Luton"

    def test_gs_to_grammar_school(self):
        result = normalize_matchup("Dunstable G.S. v Bedford")
        assert result == "Dunstable Grammar School v Bedford"

    def test_title_case(self):
        result = normalize_matchup("DUNSTABLE v LUTON")
        assert result == "Dunstable v Luton"

    def test_preserves_roman_numerals(self):
        result = normalize_matchup("Dunstable XI v Luton XI")
        assert "XI" in result

    def test_preserves_initials(self):
        result = normalize_matchup("MJK Smith's XI v Luton")
        assert "MJK" in result

    def test_empty_string(self):
        assert normalize_matchup("") == ""

    def test_no_v_separator(self):
        result = normalize_matchup("Dunstable Cricket Club")
        assert result == "Dunstable"

    def test_collapses_whitespace(self):
        result = normalize_matchup("Team  A   v   Team  B")
        assert "  " not in result


class TestMatchupKey:
    def test_lowercase(self):
        key = matchup_key("Dunstable v Luton")
        assert key == key.lower()

    def test_strips_periods(self):
        key = matchup_key("Mr. F. Gentle's XI v Luton")
        assert "." not in key

    def test_strips_apostrophes(self):
        key = matchup_key("Waterlow's v King's")
        assert "'" not in key

    def test_same_key_for_variants(self):
        k1 = matchup_key("Waterlow's v East Finchley")
        k2 = matchup_key("Waterlows v East Finchley")
        assert k1 == k2

    def test_order_sensitive(self):
        # matchup_key() is deliberately order-sensitive -- extraction/dedup
        # relies on this so a genuine home-and-away rematch isn't conflated.
        k1 = matchup_key("Liverpool v Rock Ferry")
        k2 = matchup_key("Rock Ferry v Liverpool")
        assert k1 != k2


class TestSymmetricMatchupKey:
    def test_reversed_order_matches(self):
        k1 = symmetric_matchup_key("Liverpool v Rock Ferry")
        k2 = symmetric_matchup_key("Rock Ferry v Liverpool")
        assert k1 == k2

    def test_reversed_order_matches_with_variants(self):
        # Same-order normalization (CC/OC stripping, apostrophes, case) still applies.
        k1 = symmetric_matchup_key("Worcestershire v Cheshire")
        k2 = symmetric_matchup_key("Cheshire v Worcestershire")
        assert k1 == k2

    def test_same_order_still_matches_itself(self):
        k1 = symmetric_matchup_key("Dunstable v Luton")
        k2 = symmetric_matchup_key("Dunstable v Luton")
        assert k1 == k2

    def test_different_matches_still_differ(self):
        k1 = symmetric_matchup_key("Liverpool v Rock Ferry")
        k2 = symmetric_matchup_key("Liverpool v New Brighton")
        assert k1 != k2

    def test_non_match_string_falls_back_unchanged(self):
        # No " v " separator (e.g. a non-match title passed in by mistake) --
        # falls back to the plain matchup_key() output rather than erroring.
        assert symmetric_matchup_key("Newbury") == matchup_key("Newbury")

    def test_case_and_apostrophe_insensitive_both_orders(self):
        k1 = symmetric_matchup_key("Waterlow's v East Finchley")
        k2 = symmetric_matchup_key("East Finchley v Waterlows")
        assert k1 == k2


# ── Title normalization ────────────────────────────────────────────────────


class TestNormalizeTitle:
    def test_strips_trailing_cc(self):
        assert normalize_title("Reading CC") == "Reading"

    def test_strips_cricket_club(self):
        assert normalize_title("Reading Cricket Club") == "Reading"

    def test_preserves_content(self):
        assert normalize_title("LCR Thring") == "LCR Thring"

    def test_empty_string(self):
        assert normalize_title("") == ""


class TestTitleKey:
    def test_lowercase(self):
        assert title_key("Reading School") == "reading school"

    def test_strips_periods(self):
        assert "." not in title_key("Mr. Smith")

    def test_canonicalizes_xi_ordinals(self):
        # "2nd XI" and "Second XI" (and "Second Eleven") must collapse so
        # statistics/fixture titles compare equal across sources.
        assert title_key("Bedford Town 2nd XI") == title_key("Bedford Town Second XI")
        assert title_key("Bedford Town Second Eleven") == title_key("Bedford Town 2nd XI")


# ── Date normalization ─────────────────────────────────────────────────────


class TestNormalizeDate:
    def test_valid_date(self):
        assert normalize_date("18950527") == "18950527"

    def test_partial_year_only(self):
        assert normalize_date("18950000") == "18950000"

    def test_partial_month_only(self):
        assert normalize_date("18950800") == "18950800"

    def test_empty_string(self):
        assert normalize_date("") == ""

    def test_none(self):
        assert normalize_date(None) == ""

    def test_with_hyphens(self):
        assert normalize_date("1895-05-27") == "18950527"

    def test_invalid_month(self):
        assert normalize_date("18951327") == ""

    def test_invalid_day(self):
        assert normalize_date("18950532") == ""

    def test_year_out_of_range(self):
        assert normalize_date("17000527") == ""


# ── Publication date detection ─────────────────────────────────────────────


class TestDetectPublicationDate:
    def test_saturday_format(self):
        text = "SATURDAY 8 JUNE 1895\nSome cricket content here"
        result = detect_publication_date(text)
        assert result == date(1895, 6, 8)

    def test_comma_format(self):
        text = "Saturday, June 8th, 1895\nContent"
        result = detect_publication_date(text)
        assert result == date(1895, 6, 8)

    def test_no_date(self):
        text = "Just some text without a date"
        assert detect_publication_date(text) is None

    def test_only_checks_first_400_chars(self):
        text = "x" * 500 + "SATURDAY 8 JUNE 1895"
        assert detect_publication_date(text) is None


class TestRelativeDates:
    def test_friday_from_saturday(self):
        pub = date(1895, 6, 8)  # Saturday
        rel = relative_dates(pub)
        assert rel["friday"] == "1895-06-07"

    def test_saturday_from_saturday(self):
        pub = date(1895, 6, 8)  # Saturday
        rel = relative_dates(pub)
        assert rel["saturday"] == "1895-06-01"  # previous Saturday

    def test_all_weekdays_present(self):
        rel = relative_dates(date(1895, 6, 8))
        assert len(rel) == 7


class TestResolveDatePhrase:
    def test_none_returns_none(self):
        assert resolve_date_phrase(None, date(1895, 6, 8)) is None

    def test_empty_returns_none(self):
        assert resolve_date_phrase("", date(1895, 6, 8)) is None

    def test_whit_monday(self):
        assert resolve_date_phrase("on Whit-Monday", date(1895, 6, 8)) == "18950603"

    def test_whit_tuesday(self):
        assert resolve_date_phrase("Whit Tuesday", date(1895, 6, 8)) == "18950604"

    def test_good_friday(self):
        assert resolve_date_phrase("played on Good Friday", None) == "18950412"

    def test_easter_monday(self):
        assert resolve_date_phrase("Easter Monday", None) == "18950415"

    def test_august_bank_holiday(self):
        assert resolve_date_phrase("on the August Bank Holiday", None) == "18950805"

    def test_bank_holiday_generic(self):
        assert resolve_date_phrase("Bank Holiday", None) == "18950805"

    def test_explicit_day_month(self):
        assert resolve_date_phrase("5 August", None) == "18950805"

    def test_explicit_day_month_with_ordinal(self):
        assert resolve_date_phrase("5th August", None) == "18950805"

    def test_explicit_month_day(self):
        assert resolve_date_phrase("August 5th", None) == "18950805"

    def test_invalid_explicit_date_returns_none(self):
        assert resolve_date_phrase("31 February", None) is None

    def test_weekday_relative_to_publication(self):
        # Publication is Saturday 8 June 1895 -> "on Friday" means 1895-06-07.
        assert resolve_date_phrase("on Friday", date(1895, 6, 8)) == "18950607"

    def test_weekday_without_publication_date_returns_none(self):
        assert resolve_date_phrase("on Friday", None) is None

    def test_last_week_qualifier_subtracts_a_week(self):
        # "Friday in last week" -- one week further back than plain "Friday".
        plain = resolve_date_phrase("on Friday", date(1895, 6, 8))
        last_week = resolve_date_phrase("Friday in last week", date(1895, 6, 8))
        assert plain == "18950607"
        assert last_week == "18950531"

    def test_plain_last_saturday_not_treated_as_last_week(self):
        # "last Saturday" without the word "week" is just the ordinary
        # most-recent-Saturday resolution, not an extra week back.
        assert resolve_date_phrase("last Saturday", date(1895, 6, 8)) == "18950601"

    def test_unresolvable_phrase_returns_none(self):
        assert resolve_date_phrase("sometime in the spring", date(1895, 6, 8)) is None

    def test_holiday_takes_priority_over_weekday(self):
        # Even if a weekday name also appears, an explicit holiday name wins.
        assert resolve_date_phrase("on Whit-Monday (a Monday)", date(1895, 6, 8)) == "18950603"


class TestHolidayDates:
    def test_1895_computed_matches_all_four_previously_correct_holidays(self):
        from tonywebb.normalize import holiday_dates
        d = holiday_dates(1895)
        assert d["good friday"] == (4, 12)
        assert d["easter monday"] == (4, 15)
        assert d["august bank holiday"] == (8, 5)

    def test_1895_whit_monday_bug_fixed(self):
        # Was hardcoded to 27 May; Easter 1895 was 14 April, so Whit-Monday
        # (Easter + 50 days) is actually 3 June.
        from tonywebb.normalize import holiday_dates
        assert holiday_dates(1895)["whit monday"] == (6, 3)
        assert holiday_dates(1895)["whit tuesday"] == (6, 4)

    def test_1939_computed(self):
        from tonywebb.normalize import holiday_dates
        d = holiday_dates(1939)
        assert d["good friday"] == (4, 7)       # Easter 1939 = 9 April
        assert d["easter monday"] == (4, 10)
        assert d["whit monday"] == (5, 29)
        assert d["whit tuesday"] == (5, 30)
        assert d["august bank holiday"] == (8, 7)  # first Monday of August
        assert d["bank holiday"] == (8, 7)

    def test_resolve_whit_monday_1939(self):
        from tonywebb.normalize import resolve_date_phrase
        assert resolve_date_phrase("on Whit-Monday", None, year=1939) == "19390529"


# ── ClubRegistry ───────────────────────────────────────────────────────────


@pytest.fixture
def registry_csv(tmp_path):
    csv_path = tmp_path / "clubs.csv"
    with csv_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["canonical_name", "aliases", "location", "type"])
        writer.writerow(["Waterlow's", "Waterlow's OC|Waterlows|Waterlows'", "Dunstable", "works"])
        writer.writerow(["F Gentle's XI", "Mr F Gentle's XI", "", "personal_xi"])
        writer.writerow(["Dunstable Grammar School", "Dunstable G.S.", "", "school"])
        writer.writerow(["East Finchley", "", "", "club"])
    return csv_path


class TestClubRegistry:
    def test_load(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        assert len(reg) == 4

    def test_resolve_canonical(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        assert reg.resolve("Waterlow's") == "Waterlow's"

    def test_resolve_alias(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        assert reg.resolve("Waterlows") == "Waterlow's"

    def test_resolve_oc_suffix(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        assert reg.resolve("Waterlow's OC") == "Waterlow's"

    def test_resolve_mr_prefix(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        assert reg.resolve("Mr F Gentle's XI") == "F Gentle's XI"

    def test_resolve_mr_prefix_fallback(self, registry_csv):
        """Strip Mr prefix and resolve to canonical form."""
        reg = ClubRegistry(registry_csv)
        assert reg.resolve("Mr East Finchley") == "East Finchley"

    def test_resolve_unknown(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        assert reg.resolve("Unknown Team") is None

    def test_is_known(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        assert reg.is_known("Waterlow's")
        assert reg.is_known("Waterlows")
        assert not reg.is_known("Nonexistent Club")

    def test_missing_csv(self, tmp_path):
        reg = ClubRegistry(tmp_path / "nonexistent.csv")
        assert len(reg) == 0
        assert reg.resolve("anything") is None

    def test_empty_csv(self, tmp_path):
        csv_path = tmp_path / "empty.csv"
        with csv_path.open("w") as f:
            f.write("canonical_name,aliases,location,type\n")
        reg = ClubRegistry(csv_path)
        assert len(reg) == 0


class TestNormalizeTeamWithRegistry:
    def test_resolves_via_registry(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        result = _normalize_team("Waterlows", registry=reg)
        assert result == "Waterlow's"

    def test_resolves_after_normalization(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        result = _normalize_team("Dunstable G.S.", registry=reg)
        assert result == "Dunstable Grammar School"

    def test_passthrough_without_registry(self):
        result = _normalize_team("Waterlows")
        assert result == "Waterlows"  # no registry, no resolution

    def test_registry_result_gets_style_cleanup_too(self, tmp_path):
        # Regression test: clubs.csv had 38 clubs with a non-style-compliant
        # canonical_name (e.g. "Liberal 2nd XI", with "Liberal Second XI"
        # demoted to a mere alias). _normalize_team() correctly turned "2nd"
        # into "Second" on the RAW input, but then registry.resolve() handed
        # back the un-fixed canonical verbatim, silently undoing the fix --
        # this is why page 44's "New Chesterton Juniors v Liberal Second XI"
        # (extracted correctly per the wrapped-team-qualifier fix) still came
        # out the CSV as "...v Liberal 2nd XI". Style cleanup must also run
        # on whatever the registry returns, not just the raw input.
        csv_path = tmp_path / "clubs.csv"
        with csv_path.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["canonical_name", "aliases", "location", "type"])
            writer.writerow(["Liberal 2nd XI", "Liberal Second XI", "", "club"])
        reg = ClubRegistry(csv_path)
        assert _normalize_team("Liberal 2nd XI", registry=reg) == "Liberal Second XI"
        assert _normalize_team("Liberal Second XI", registry=reg) == "Liberal Second XI"

    def test_normalize_matchup_with_registry(self, registry_csv):
        reg = ClubRegistry(registry_csv)
        result = normalize_matchup("Waterlows v Mr F Gentle's XI", registry=reg)
        assert result == "Waterlow's v F Gentle's XI"


class TestResolveUpcomingDatePhrase:
    """Fixture lists look forward from the publication date, not back."""

    FRIDAY = date(1939, 8, 4)

    def resolve(self, phrase, pub=FRIDAY):
        return resolve_date_phrase(phrase, pub, year=1939, upcoming=True)

    def test_weekday_is_the_coming_one(self):
        # Page 51: under "SATURDAY" in a Friday 4 August paper.
        assert self.resolve("SATURDAY") == "19390805"
        assert self.resolve("WEDNESDAY") == "19390809"

    def test_results_still_look_back(self):
        assert resolve_date_phrase("on Saturday", self.FRIDAY, year=1939) == "19390729"

    def test_today_and_tomorrow(self):
        assert self.resolve("TO-MORROW") == "19390805"
        assert self.resolve("TODAY'S FIXTURES") == "19390804"
        assert self.resolve("TO-DAY (SATURDAY)", date(1939, 8, 5)) == "19390805"

    def test_explicit_date_wins_over_weekday(self):
        assert self.resolve("SATURDAY, AUGUST 26") == "19390826"

    def test_unresolvable(self):
        assert self.resolve("Edmonds Shield") is None
        assert self.resolve("SATURDAY", None) is None
