"""Per-collection indexing rules for the extract-matches prompt.

Each collection is indexed in the style of its own reference index, and the
two disagree about granularity:

  - Willis (1895): one entry per match, whatever feats it contains, and one
    "team information" entry for a club's fixture list.
  - Noakes (1939): also one "statistics" entry per standout performance, and
    one "fixture information" entry per match in a fixture list.

Only the wording that differs lives here; the shared prompt text is in
extract_matches.build_user_prompt().
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class IndexingStyle:
    """The style-specific parts of the prompt, in the order they appear."""

    system_prompt: str
    statistics: str
    team_fixture_lists: str
    fixture_section: str
    scorecard_and_fixture_rules: str
    unplayed_match_rule: str
    entry_count_rule: str
    scorecard_example: str
    unplayed_match_example: str


WILLIS_STYLE = IndexingStyle(
    system_prompt=(
        "You are an expert at reading historical cricket newspaper cuttings "
        "and extracting structured information from them. You identify match "
        "reports, player/team statistics, team season summaries, biographical "
        "sketches, general cricket commentary, and player information. "
        "Respond ONLY with a JSON object — no markdown fences, no prose."
    ),
    statistics="""\
2. "statistics" — End-of-season batting averages, bowling averages, or
   aggregate team statistics for a club's season. ONE "player statistics"
   entry per TEAM, no matter how many separate tables that team has (e.g.
   a batting table AND a bowling table, or separate First XI and Second XI
   tables, are ALL covered by a single entry for that team). A club's
   numeric season record -- matches played/won/lost/drawn, and/or total
   runs scored for/against as a team -- is ALSO "statistics", titled
   "Team Name team aggregates", WHETHER OR NOT that same team also has a
   separate player-averages table on the page. Do not default to "team
   information" just because there's no player table to pair it with --
   the presence of season NUMBERS (not just prose) is what makes it
   "statistics". This does NOT absorb a dated match-by-match results list
   printed alongside such a summary: that list is its own "team
   information" entry as well -- see content type 3(b).
   Title format: "Team Name player statistics" or "Team Name team aggregates".
   Examples: "Sunningdale School player statistics",
             "Biscuit Factory team aggregates".

""",
    team_fixture_lists="""\
   (a) A fixture list or schedule — that team's upcoming matches.
""",
    fixture_section="""\
Other allowed content types (use when appropriate):
  "article", "award information", "fixture information",
""",
    scorecard_and_fixture_rules="""\
- Match scorecard details (individual batting/bowling figures within a match
  report) are part of the match, NOT separate "statistics" entries.
  "statistics" means end-of-season averages tables for a team.
- A team's fixture list and that team's batting/bowling averages are SEPARATE
  entries: create BOTH a "team information" entry AND a "statistics" entry.
  The fixture list earns its own "team information" entry whether or not any
  averages appear alongside it.
""",
    unplayed_match_rule="""\
  This rule is about individual matches only. It never suppresses a club's
  own fixture list, season results list, or notice -- those are "team
  information" entries in their own right (content type 3), however
  future-tense their wording.
  EXCEPTION -- a club's OWN PUBLISHED FIXTURE LIST is a different thing and
  IS indexable. A titled block setting out one club's schedule (a season
  card, a cricket-week programme, a "FIXTURES" or "TO-MORROW'S FIXTURES"
  column) is a "team information" entry titled "Team Name match list" --
  see content type 3 above. Index the LIST, one entry per club whose
  schedule is printed; do NOT index the individual unplayed matches inside
  it. A page whose only content is such a fixture list still yields these
  entries -- it is not an empty page.
  Examples: "Newbury match list", "Reading School match list",
            "Herefordshire Club and Ground match list".
""",
    entry_count_rule="""\
- A typical page has 2-8 entries. If you find more than 12, reconsider
  whether you are splitting single match reports into multiple entries.
""",
    scorecard_example="""\
Example 2 — Match report with scorecard:
  A match header followed by detailed batting and bowling figures is
  ONE "match information" entry. Do NOT create separate "statistics"
  entries for the individual scores within a match report.

""",
    unplayed_match_example="""\
Example 6 — Unplayed fixture preview (NO entry at all):
  Text: "The final of the Cambridgeshire Cricket Cup Competition will again
  be fought out by the Old Higher Grade, last year's winners, and the
  Camden... The final promises once more to be an extremely interesting
  one."
  Correct: no entry of any kind.
  Incorrect: {"title": "Old Higher Grade v Camden",
               "content_type": "fixture information"}
  The future tense ("will again be fought out") signals this hasn't been
  played yet -- skip it entirely rather than indexing it under any
  content_type.

""",
)

NOAKES_STYLE = IndexingStyle(
    system_prompt=(
        "You are an expert at reading historical cricket newspaper cuttings "
        "and extracting structured information from them. You identify match "
        "reports, notable individual performances, upcoming fixtures, "
        "player/team statistics, team season summaries, biographical sketches, "
        "general cricket commentary, and player information. "
        "Respond ONLY with a JSON object — no markdown fences, no prose."
    ),
    statistics="""\
2. "statistics" — Notable individual performances and season/aggregate
   figures. THREE kinds, all "statistics":

   (a) NOTABLE INDIVIDUAL MATCH PERFORMANCE. When a match report singles
       out a standout individual feat -- a century or other big score,
       carrying his bat, a five-wicket (or better) bowling haul, a
       hat-trick, or a printed curiosity ("hit 9 boundaries in
       succession") -- create a SEPARATE "statistics" entry for that
       performance, IN ADDITION to the match's own "match information"
       entry. One entry per standout performer.
       Title format: "Match Performance <Player> <Team A> v <Team B>",
       reusing the SAME two team names (and order) as the match entry.
       Add a short feat phrase after the player's name ONLY when the
       source frames the feat itself as the point (a curiosity/record);
       otherwise just player + matchup.
       Examples: "Match Performance W Furlong Shire Hall XI v Ickwell",
                 "Match Performance CJ Longland Bedford Modern School v Northants Amateurs",
                 "Match Performance ED Markham hits 9 boundaries in succession Bedford Town v Harrow Town".
       Only feats the report actually highlights -- do NOT emit a row for
       every batsman and bowler in an ordinary scorecard, only the ones
       the report calls out.

   (b) SEASON / MILESTONE performance for one player not tied to a single
       match -- a season aggregate or a milestone reached.
       Title format: "Season Performance <Player> <feat>", or the player
       name with the milestone.
       Examples: "Season Performance WW Armstrong 100 wickets",
                 "DC Kendrick 50th Wicket of Current Season".
       A newspaper's weekly best-performance column is
       "Current Batting Weeks Best Performances" /
       "Current Bowling Weeks Best Performances" (one entry each).

   (c) TEAM AVERAGES / AGGREGATES. End-of-season batting averages, bowling
       averages, or a club's numeric season record (matches
       played/won/lost/drawn, runs for/against). ONE entry per TEAM, no
       matter how many separate tables that team has (batting AND bowling,
       or First XI and Second XI, are ALL one entry). Do not default to
       "team information" just because there's no player table to pair it
       with -- the presence of season NUMBERS (not just prose) is what
       makes it "statistics". This does NOT absorb a dated match-by-match
       results list printed alongside such a summary: that list is its own
       "team information" entry as well -- see content type 3(b).
       Title format: "Team Name player statistics" or "Team Name team aggregates".
       Examples: "Sunningdale School player statistics",
                 "Biscuit Factory team aggregates".

""",
    team_fixture_lists="""\
   (a) [Fixture lists are NOT team information -- each upcoming match in a
       fixture list is its own "fixture information" entry; see content
       type 7 below.]
""",
    fixture_section="""\
7. "fixture information" — A single UPCOMING match listed in a club's or a
   league's published fixture card/schedule (a titled block or column of
   matches still to be played: a season card, a cricket-week programme, a
   "FIXTURES" / "TO-MORROW'S FIXTURES" column, a league round-up of the
   week's fixtures). Create ONE "fixture information" entry PER MATCH in the
   list -- explode the list, do not collapse it into a single per-club
   entry.
   Title format: "Team A v Team B" (use "v", no period), the two team names
   ONLY. Do NOT prepend the grouping heading the list prints the match under
   -- a league/division/section name ("Bedford and District League Premier
   Division", "Second Division Northern Section") or a day heading
   ("SATURDAY", "MONDAY") is organisational context, NOT part of the title:
   write "Ickwell v Harpur Sports", never "Bedford and District League
   Premier Division Ickwell v Harpur Sports". The ONE prefix you DO keep is a
   specific competition/round label attached to that single match, e.g. a cup
   final ("Hospital Cup Final Marston v Shire Hall 2nd XI").
   Use "2nd XI" / "3rd XI" (not "Second XI" / "Third XI"), and keep
   possessives ("A Bedford's XI", not "A Bedford XI"). Do not abbreviate club
   names.
   Date: the date the fixture is to be PLAYED (from the list's heading or
   the surrounding text), via "date_phrase" as usual.
   Examples: "Ampthill v Flitwick Ramblers",
             "Bedford Town 2nd XI v Hitchin Town 2nd XI",
             "Hospital Cup Final Marston v Shire Hall 2nd XI".
   These lists are OFTEN at the very bottom of a long page under a heading
   like "THE WEEK'S FIXTURES", broken into day sub-headings (SATURDAY,
   SUNDAY, MONDAY...), with the matches packed into running prose separated by
   periods or semicolons ("St. Albans v. Broxbourne. Wembley v. St. Albans
   III. Harpenden v. Stevenage."). Explode EVERY match in EVERY day's list,
   however many there are (such a block can hold 40-70 matches) -- do not
   summarise it, sample it, or stop early because the page already has many
   entries above it. Work all the way to the end of the page text.
   This is DIFFERENT from a single match merely previewed in running prose
   ("the final will be fought out by X and Y") -- that prose preview still
   gets NO entry (see IMPORTANT RULES). Only matches set out in an actual
   fixture LIST become "fixture information" entries.

Other allowed content types (use when appropriate):
  "article", "award information",
""",
    scorecard_and_fixture_rules="""\
- A match report's routine scorecard (the full batting/bowling figures) is
  part of the match's "match information" entry -- do NOT emit a statistics
  row for every player. BUT a standout individual feat the report highlights
  (a century, carrying his bat, a five-wicket haul, a curiosity) DOES get its
  own "statistics" entry titled "Match Performance <Player> <Team A> v
  <Team B>", in addition to the match entry -- see content type 2(a).
- A team's published fixture list explodes into one "fixture information"
  entry PER MATCH (content type 7), NOT a single per-club entry. That team's
  batting/bowling averages remain a SEPARATE "statistics" entry (content
  type 2(c)).
""",
    unplayed_match_rule="""\
  This rule is about a single match previewed in PROSE only. It never
  suppresses a club's season results list or notice (content type 3), nor a
  published FIXTURE LIST.
  EXCEPTION -- a PUBLISHED FIXTURE LIST is indexable, and each match in it is
  its own entry. A titled block or column setting out matches still to be
  played (a season card, a cricket-week programme, a "FIXTURES" or
  "TO-MORROW'S FIXTURES" column, a league's list of the week's fixtures)
  yields ONE "fixture information" entry PER MATCH, titled "Team A v Team B"
  -- see content type 7 above. Explode the list; do NOT collapse it into a
  single per-club entry, and do NOT skip these as unplayed. A page whose only
  content is such a fixture list still yields one entry per fixture -- it is
  not an empty page.
  Examples: "Ampthill v Flitwick Ramblers",
            "Harpur Sports v Kimbolton",
            "Hospital Cup Final Marston v Shire Hall 2nd XI".
""",
    entry_count_rule="""\
- A typical prose page has 2-8 entries. If you find more than 12 and the
  page is match REPORTS, reconsider whether you are splitting single reports
  into multiple entries. This cap does NOT apply to fixture-list pages or
  averages pages: a fixture list legitimately yields one entry per match
  (often 30-60+ on a full fixtures column), and each standout performance in
  a results roundup is its own "statistics" entry -- do not suppress these to
  stay under a count.
""",
    scorecard_example="""\
Example 2 — Match report whose scorecard highlights a standout feat:
  Text: "SHIRE HALL XI v. ICKWELL.--... W Furlong took 7 wickets for 9 runs
  as Ickwell collapsed..."
  Correct: TWO entries --
    {"title": "Shire Hall XI v Ickwell",
      "content_type": "match information"}
    {"title": "Match Performance W Furlong Shire Hall XI v Ickwell",
      "content_type": "statistics"}
  The match itself is "match information"; the highlighted individual feat
  ALSO gets its own "statistics" entry. An ordinary scorecard with no
  singled-out feat yields only the "match information" entry -- do NOT emit a
  "Match Performance" row for every player.

""",
    unplayed_match_example="""\
Example 6 — Single match previewed in PROSE (NO entry at all):
  Text: "The final of the Cambridgeshire Cricket Cup Competition will again
  be fought out by the Old Higher Grade, last year's winners, and the
  Camden... The final promises once more to be an extremely interesting
  one."
  Correct: no entry of any kind.
  Incorrect: {"title": "Old Higher Grade v Camden",
               "content_type": "fixture information"}
  This is a single match talked about in running prose, not a fixture list,
  so it is skipped. (Contrast Example 6b: a printed fixture LIST does yield
  one entry per match.)

Example 6b — Published fixture list (ONE entry PER MATCH):
  Text: "TO-MORROW'S FIXTURES (Aug 5).-- Ampthill v Flitwick Ramblers;
  Harpur Sports v Kimbolton; Bedford Town 2nd XI v Hitchin Town 2nd XI; ..."
  Correct: one entry per fixture, all "fixture information", all with the
  list's date_phrase ("Aug 5"):
    {"title": "Ampthill v Flitwick Ramblers", "date_phrase": "Aug 5",
      "content_type": "fixture information"}
    {"title": "Harpur Sports v Kimbolton", "date_phrase": "Aug 5",
      "content_type": "fixture information"}
    {"title": "Bedford Town 2nd XI v Hitchin Town 2nd XI",
      "date_phrase": "Aug 5", "content_type": "fixture information"}
    ... (and so on for every fixture in the column)
  Incorrect: a single "team information" entry per club, or skipping the
  list because the matches are unplayed. Explode the whole column.

""",
)

# Seasons indexed in the more detailed Noakes style; every other season follows
# Willis.
NOAKES_SEASONS = frozenset({"1939"})


def style_for(season: str) -> IndexingStyle:
    return NOAKES_STYLE if season in NOAKES_SEASONS else WILLIS_STYLE
