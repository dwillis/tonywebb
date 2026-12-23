"""
Cricket Content Extractor
==========================
Reads pre-transcribed page text, then sends each page's text to an LLM to
extract structured cricket content: match reports, statistics, team
information, player information, biographies, and newspaper cuttings.

Outputs:
    match_index_<model>.csv  — one row per entry found (post-normalized + deduped)
    raw_responses_<model>.jsonl  — per-page raw LLM output for diagnostics
"""

from . import config
from .indexing import (
    STYLE_RULES,
    VALID_CONTENT_TYPES,
    build_date_context,
    normalize_and_dedup,
    run_index_extraction,
    track_cross_page,
)
from .indexing import extract_entries as _extract_entries_generic
from .llm_common import JSONExtractError, parse_json_object

SYSTEM_PROMPT = (
    "You are an expert at reading historical cricket newspaper cuttings "
    "and extracting structured information from them. You identify match "
    "reports, notable individual performances, upcoming fixtures, "
    "player/team statistics, team season summaries, biographical sketches, "
    "general cricket commentary, and player information. "
    "Respond ONLY with a JSON object — no markdown fences, no prose."
)


# ── Prompt building ──────────────────────────────────────────────────────────

def build_user_prompt(page_num: int, page_text: str, season: str = config.SEASON) -> str:
    date_context = build_date_context(page_text)

    return f"""Below is the transcribed text of page {page_num} from the Tony Webb
minor counties collection of cricket newspaper cuttings ({season}).

{date_context}
For each distinct piece of cricket content on this page, create an entry
in "entries" with:
  - "title": a short descriptor (see rules per content_type below)
  - "date_phrase": the VERBATIM text in the source that indicates when this
    happened (e.g. "on Whit-Monday", "on Saturday", "Friday in last week",
    "5th August"), copied exactly as printed. This is resolved to a date
    deterministically in code, NOT by you -- do not compute a date yourself,
    just quote the phrase. Use "" if no date reference is present at all.
  - "date": your own best-effort YYYYMMDD guess, used only as a fallback if
    "date_phrase" can't be resolved. Use "YYYYMMDD" when the day is known,
    "YYYYMM00" (e.g. "{season}0800") when the month is known but the day isn't,
    and "YYYY0000" (e.g. "{season}0000") when only the year is clear. The whole
    collection is {season}, so the year is ALWAYS known -- never leave "date"
    empty; if nothing else applies, use "{season}0000".
  - "content_type": one of the allowed types below
  - "collection": "Tony Webb minor counties collection"
  - "page": {page_num}

{STYLE_RULES}

CONTENT TYPES (most common for this collection listed first):

1. "match information" — A report of a specific cricket match between two
   named teams.
   Title format: "Team A v Team B" (use "v" with no period).
   Examples: "Chalton v Houghton Second XI", "Waterlow's v East Finchley".
   Not every match report is headlined "Team A v. Team B" -- some carry a
   generic label instead (a nickname, a location, or a phrase like "Messrs
   Fordam's Employees"), with the actual competing teams named only in the
   body text. Always title the entry from the REAL opponent names stated
   in the body, not the headline, when they differ.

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

3. "team information" — Any of these, for one named team:
   (a) [Fixture lists are NOT team information -- each upcoming match in a
       fixture list is its own "fixture information" entry; see content
       type 7 below.]
   (b) A DATED MATCH-BY-MATCH LIST of its season's results (rows like
       "May 11 ... Benham Park ... Won"). This list is its own
       "Team Name match list" entry EVEN WHEN a win/loss summary sits
       beside it -- the summary is separately "statistics" (team
       aggregates), so that page yields BOTH entries. What belongs to
       "statistics" alone is a BARE prose summary with no dated list under
       it ("have won six and lost three" and nothing more).
   (c) A club NOTICE or announcement — vacant dates, seeking opponents,
       a change of ground or secretary, contact details for fixtures
       ("... have a vacant date next Saturday. Apply Mr A Webb").
       Title this one with just the club name, no "match list" suffix.
   (d) A narrative recap of the team's season carrying no numbers.
   Title format: "Team Name" or "Team Name match list".
   Examples: "Newbury match list", "Reading School match list",
             "Stockcross match list", "Earley St Peter's".

4. "player information" — Player rosters, lists of player names with roles,
   OR a shared paragraph of brief (one- or two-sentence) character
   assessments covering SEVERAL players on one team (e.g. "Regarding the
   abilities of the players..." followed by a short note on each). This is
   ONE entry per team, no matter how many players are mentioned inside it.
   Distinct from statistics (which have numeric averages).
   Title format: "Team Name players".
   Example: "Reading School players".

5. "biography" — A SUBSTANTIAL, STANDALONE profile devoted to a single
   named individual — its own dedicated write-up, not one sentence sharing
   a paragraph with other players' assessments. If several players each get
   a short note in the same paragraph, that whole paragraph is ONE "player
   information" entry for the team (see above), NOT one "biography" entry
   per player.
   Title format: the person's name.
   Example: "LCR Thring".

6. "newspaper cuttings" — General cricket commentary, gossip columns, or
   cricket news that does not fit the other categories.
   Title format: the location or source name.
   Example: "Cambridge".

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
  "ground information", "laws", "league information", "obituary",
  "organisation information", "photograph", "season information",
  "scorer information", "tour information", "umpire information",
  "updates".

IMPORTANT RULES:
- A page may contain multiple entries of different or the same type.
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
- Exactly one "Team Name player statistics" entry per team per page, no
  matter how many separate tables (batting, bowling, First XI, Second XI,
  "An Eleven", etc.) that team has on the page.
- Do NOT create a "match information" entry for a match that has not been
  played yet. An individual match merely previewed or announced in prose --
  future-tense language like "will play" or "the final will again be fought
  out by X and Y" -- gets NO "match information" entry; do not re-tag that
  match as "newspaper cuttings" or "fixture information" instead. Past-tense
  result language ("was played on... and resulted in a win for...") is what
  makes a MATCH indexable.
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
- If a match report continues from a previous page (starts mid-scorecard
  with no header), do NOT create a new entry for it. Only create entries
  for content that BEGINS on this page.
- A typical prose page has 2-8 entries. If you find more than 12 and the
  page is match REPORTS, reconsider whether you are splitting single reports
  into multiple entries. This cap does NOT apply to fixture-list pages or
  averages pages: a fixture list legitimately yields one entry per match
  (often 30-60+ on a full fixtures column), and each standout performance in
  a results roundup is its own "statistics" entry -- do not suppress these to
  stay under a count.
- Drop "Mr", "Mr." and other honorifics from personal XI names:
  use "F Gentle's XI" not "Mr F Gentle's XI".
- Drop trailing "OC" from team names unless it is clearly part of the
  official team name (e.g., use "Waterlow's" not "Waterlow's OC").
- A headline sometimes wraps across a line break, with a team-strength
  qualifier ("2nd XI", "Second XI", "A team", etc.) landing alone on the
  next line right after one team's name. That qualifier belongs to
  whichever team it's printed immediately after, not the other team
  across the "v." -- do not swap it onto the wrong side when reconstructing
  the title.
- When a page has a run of several short, one-paragraph match recaps in a
  row (a roundup column of the same week's results, not individual match
  reports with their own headers), and only ONE of those paragraphs
  explicitly states a day ("on Saturday", "last Monday", etc.), that same
  date_phrase applies to EVERY recap in the run, not just the one that
  states it. Copy that same date_phrase for each entry in the run, even
  the ones that don't repeat it themselves. Do NOT fill "date" with the
  publication date for the ones that don't state a day themselves -- that
  is a confident-looking but almost always wrong guess.

The PUBLICATION DATE is NOT the match date — matches are typically
reported days after they were played. Do not try to resolve weekday names
or holiday names to a specific date yourself; just quote them verbatim in
"date_phrase" and let the deterministic resolver handle it.

EXAMPLES OF CORRECT EXTRACTION:

Example 1 — Match report with a date reference:
  Text: "KENSWORTH v. DUNSTABLE VICTORIA.--Played on Whit-Monday..."
  Correct: {{"title": "Kensworth v Dunstable Victoria",
             "date_phrase": "on Whit-Monday", "date": "{season}0603",
             "content_type": "match information"}}

Example 2 — Match report whose scorecard highlights a standout feat:
  Text: "SHIRE HALL XI v. ICKWELL.--... W Furlong took 7 wickets for 9 runs
  as Ickwell collapsed..."
  Correct: TWO entries --
    {{"title": "Shire Hall XI v Ickwell",
      "content_type": "match information"}}
    {{"title": "Match Performance W Furlong Shire Hall XI v Ickwell",
      "content_type": "statistics"}}
  The match itself is "match information"; the highlighted individual feat
  ALSO gets its own "statistics" entry. An ordinary scorecard with no
  singled-out feat yields only the "match information" entry -- do NOT emit a
  "Match Performance" row for every player.

Example 3 — A weekday reference:
  Text: "The match was played on Friday"
  Correct: {{"date_phrase": "on Friday", "date": "{season}0607"}}
  (Fill "date" with your own best guess, but "date_phrase" is what actually
  determines the final date — copy it verbatim.)

Example 4 — Shared player-assessment paragraph (NOT one biography per player):
  Text: "Regarding the abilities of the players the following should prove
  of interest:-R. H. Jackson (1892-5) captain. Very useful behind the
  wicket...-J. Hodge (1892-5). A much-improved bowler...-A. T. Cliff
  (1893-5). Is an untiring bowler..." (continuing with a one- or two-
  sentence note on each of several more players)
  Correct: ONE entry, {{"title": "Reading School players",
             "content_type": "player information"}}
  Incorrect: a separate "biography" entry for Jackson, another for Hodge,
  another for Cliff, etc. Only give a player their own "biography" entry
  if they get a substantial, standalone write-up of their own — not a
  single sentence inside a shared team paragraph like this one.

Example 5 — One team, several tables (NOT one entry per table):
  A page headed "LIVERPOOL CRICKET CLUB. BATTING AND BOWLING AVERAGES."
  with separate "BATTING.—First Eleven.", "BOWLING.—First Eleven.",
  "BATTING.—Second Eleven.", and "BOWLING.—Second Eleven." tables is still
  just ONE entry:
  {{"title": "Liverpool player statistics", "content_type": "statistics"}}
  Incorrect: separate entries for "Liverpool batting averages", "Liverpool
  bowling averages", "Liverpool Second XI batting averages", etc.

Example 6 — Single match previewed in PROSE (NO entry at all):
  Text: "The final of the Cambridgeshire Cricket Cup Competition will again
  be fought out by the Old Higher Grade, last year's winners, and the
  Camden... The final promises once more to be an extremely interesting
  one."
  Correct: no entry of any kind.
  Incorrect: {{"title": "Old Higher Grade v Camden",
               "content_type": "fixture information"}}
  This is a single match talked about in running prose, not a fixture list,
  so it is skipped. (Contrast Example 6b: a printed fixture LIST does yield
  one entry per match.)

Example 6b — Published fixture list (ONE entry PER MATCH):
  Text: "TO-MORROW'S FIXTURES (Aug 5).-- Ampthill v Flitwick Ramblers;
  Harpur Sports v Kimbolton; Bedford Town 2nd XI v Hitchin Town 2nd XI; ..."
  Correct: one entry per fixture, all "fixture information", all with the
  list's date_phrase ("Aug 5"):
    {{"title": "Ampthill v Flitwick Ramblers", "date_phrase": "Aug 5",
      "content_type": "fixture information"}}
    {{"title": "Harpur Sports v Kimbolton", "date_phrase": "Aug 5",
      "content_type": "fixture information"}}
    {{"title": "Bedford Town 2nd XI v Hitchin Town 2nd XI",
      "date_phrase": "Aug 5", "content_type": "fixture information"}}
    ... (and so on for every fixture in the column)
  Incorrect: a single "team information" entry per club, or skipping the
  list because the matches are unplayed. Explode the whole column.

Example 7 — A roundup's date stated once, covering several recaps:
  Text: "A match between Liverpool and Oxton culminated in a win for
  Liverpool by 62 runs and 3 wickets. ... Rock Ferry administered a severe
  thrashing to Cheadle Hulme. ... New Brighton were once more obliged to
  knuckle under on Saturday, their conquerors this time being Formby. ...
  Wallasey took on the second string of Oxton, on the latter's ground, and
  succeeded in defeating them by 20 runs..."
  Correct: EVERY recap in this run -- "Liverpool v Oxton", "Rock Ferry v
  Cheadle Hulme", "New Brighton v Formby", "Wallasey v Oxton Second XI",
  and any further recaps in the same run -- gets
  {{"date_phrase": "on Saturday"}}, copied from the one recap that happens
  to state it ("New Brighton...on Saturday...Formby"), even though most of
  these paragraphs don't mention a day at all.
  Incorrect: giving "Liverpool v Oxton" and the other day-less recaps an
  empty date_phrase and a "date" guess of the publication date (e.g.
  "{season}0914"). These are a roundup of LAST week's results, not results
  from publication day -- guessing the publication date as the match date
  is confident-looking but wrong.

Example 8 — Team aggregates with no player-averages table on the page:
  Text: "ROYAL BERKS SEED ESTABLISHMENT CRICKET CLUB. This club has enjoyed
  a successful season. Of the 19 matches played by the 'A.' team, 12 were
  won, 5 lost and 2 drawn. The total of runs obtained reached 2,162 against
  1,741 by their opponents. The 'B' team won six matches and lost four,
  and the juniors..."
  Correct: {{"title": "Royal Berks Seed Establishment team aggregates",
             "content_type": "statistics"}}
  Incorrect: {{"title": "Royal Berks Seed Establishment",
               "content_type": "team information"}}
  There's no separate player-averages table here -- just the win/loss/
  drawn record and the runs-for/against totals -- but those ARE the
  "aggregate team statistics" the "statistics" content_type covers.

Example 9 — Generic headline, real opponents named in the body:
  Text: "MESSRS FORDAM'S EMPLOYEES.--A match between the employees of
  Sewell Lime Works and Blows Down Lime Works was played at Houghton Green
  on Saturday, and resulted in a win for the Sewell men by one run..."
  Correct: {{"title": "Sewell Lime Works v Blows Down Lime Works",
             "content_type": "match information"}}
  Incorrect: {{"title": "Messrs Fordam's Employees",
               "content_type": "match information"}}
  The headline is a generic label, not "Team A v Team B" -- use the real
  opponent names stated in the body for the title.

Example 10 — A team-strength qualifier wrapped onto its own line:
  Text: "NEW CHESTERTON JUNIORS v. LIBERAL\n2nd XI.\nPlayed on Parker's
  Piece on Thursday, and won easily by the Liberals."
  Correct: {{"title": "New Chesterton Juniors v Liberal Second XI"}}
  Incorrect: {{"title": "New Chesterton Juniors Second XI v Liberal"}}
  "2nd XI." is printed right after "LIBERAL", on its own line because the
  headline wrapped -- it qualifies Liberal, not New Chesterton Juniors.

Return ONLY a JSON object with a single key "entries" (array). If no
cricket content is found, return {{"entries": []}}.

PAGE {page_num} TEXT:
{page_text}"""


# ── LLM extraction ───────────────────────────────────────────────────────────

def _parse_response(raw: str) -> list[dict]:
    parsed = parse_json_object(raw)
    entries = parsed.get("entries")
    if entries is None:
        entries = parsed.get("matches")
    if entries is None:
        raise JSONExtractError("missing 'entries' (or 'matches') key", raw=raw)
    if not isinstance(entries, list):
        raise JSONExtractError("'entries' is not a list", raw=raw)
    for entry in entries:
        if isinstance(entry, dict):
            if "title" in entry and "matchup" not in entry:
                entry["matchup"] = entry.pop("title")
            ct = (entry.get("content_type") or "").strip().lower()
            if ct not in VALID_CONTENT_TYPES:
                ct = "match information"
            entry["content_type"] = ct
    return entries


def extract_entries(model, page_num: int, page_text: str) -> tuple[list[dict], str]:
    """Returns (entries, raw_response_text). Raises JSONExtractError on bad shape."""
    return _extract_entries_generic(
        model, page_num, page_text,
        prompt_builder=build_user_prompt, system_prompt=SYSTEM_PROMPT, parse_response=_parse_response,
    )


# ── CLI ──────────────────────────────────────────────────────────────────────

def register_parser(subparsers):
    p = subparsers.add_parser(
        "extract-matches",
        help="Extract match/content index entries from transcribed page text.",
    )
    p.add_argument("--input", "-i", default=None,
                   help="Transcription directory or concatenated file (default: the collection's reconciled/ directory).")
    p.add_argument("--model", "-m", default=config.DEFAULT_EXTRACT_MATCHES_MODEL)
    p.add_argument("--output", "-o", default=None)
    config.add_collection_arg(p)
    p.add_argument(
        "--pages",
        default=None,
        help="Comma-separated page numbers or ranges, e.g. '1,3,5-10'",
    )
    p.add_argument(
        "--content-types",
        default=None,
        help="Comma-separated content types to include (default: all). "
             "Common types: 'match information', 'statistics', 'team information', "
             "'newspaper cuttings', 'player information', 'biography'.",
    )
    p.set_defaults(func=run)
    return p


def run(args) -> None:
    content_filter: set[str] | None = None
    if args.content_types:
        content_filter = {t.strip().lower() for t in args.content_types.split(",")}
        invalid = content_filter - VALID_CONTENT_TYPES
        if invalid:
            raise SystemExit(f"Unknown content type(s): {invalid}. Valid: {VALID_CONTENT_TYPES}")
        print(f"Types : {', '.join(sorted(content_filter))}")

    collection = config.Collection.from_arg(args.collection)

    run_index_extraction(
        args,
        prompt_builder=lambda n, t: build_user_prompt(n, t, season=collection.season),
        system_prompt=SYSTEM_PROMPT,
        parse_response=_parse_response,
        csv_prefix="match_index",
        raw_log_prefix="raw_responses",
        allowed_types=content_filter,
    )
