# Tony Webb Minor Counties Cricket Collection

Tools for transcribing and indexing the Tony Webb minor counties cricket newspaper cuttings using LLMs, packaged as a single `tonywebb` CLI. Two collections have been processed so far: [1895](https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1895/) (247 pages) and [1939](https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html) (77 pages).

## Overview

Each collection is a FlippingBook archive of scanned scrapbook pages of cricket newspaper cuttings. Every command takes a `--collection <url-or-slug>` flag (for example `tw_newspaper_cuttings_1939`) and defaults to the 1895 collection when it is omitted. The pipeline has three stages, plus a review desk for checking the results by hand:

1. **Transcription** (`tonywebb transcribe`) — fetches each page image and asks a vision LLM to transcribe the text verbatim, saving one `.txt` file per page. `tonywebb clean-transcriptions` fixes OCR-layer artifacts (dot leaders, soft-wrap hyphens, known typos) in the result. `tonywebb reconcile` runs 2–3 models over the collection and reconciles them with an image referee, auto-accepting agreements and adjudicating only the lines where they disagree — a drop-in higher-accuracy input for the extraction stage.
2. **Extraction** — reads the transcribed text and asks an LLM to pull out structured data:
   - `tonywebb extract-matches` — match/content index entries (match reports, statistics tables, biographies, etc.) into a CSV.
   - `tonywebb extract-stats` — end-of-season player/team averages tables into JSON.
   - `tonywebb index-stats` — a focused pass that indexes *which pages* have end-of-season statistics tables, ACS-style.
   - `tonywebb index-scorecards` — a focused pass that indexes *which match reports* include a full scorecard.
3. **Analysis and assembly** — comparing model outputs, scoring them against a manually-built ground truth, and merging them into one deliverable index:
   - `tonywebb compare` / `tonywebb browse` — cross-model agreement.
   - `tonywebb willis-compare` — page-by-page comparison of any model against the collection's reference index (Willis for 1895), with a model-switching dropdown.
   - `tonywebb evaluate` — score a model's index against the collection's reference index.
   - `tonywebb consensus` — merge every `match_index_*.csv` into one submittable index via majority vote.
   - `tonywebb ocr-eval` — score transcriptions themselves against pages you have corrected by hand.
   - `tonywebb promote-reviewed` — add your approved entries to the reference index and update the rows they correct.
   - `tonywebb clubs` — regenerate the canonical team-name registry (`clubs.csv`).

Each collection's files live under `data/<season>/` (see [Data file layout](#data-file-layout)), and commands read and write there by default, so two collections never mix. The stage 3 commands were written around the 1895 Willis index; they run against any collection's reference index (for 1939, the Noakes index), but wording in their reports still says "Willis" in places.

## Setup

```bash
uv sync
llm keys set anthropic   # or openai, gemini, etc.
```

For Ollama cloud models:
```bash
export OLLAMA_HOST=https://api.ollama.com
llm keys set ollama      # paste your Ollama API key
```

Run any command with `uv run tonywebb <command> --help`.

## Durable review desk (1895 and 1939)

The local review desk imports existing index candidates and reconciled
transcriptions, saves human decisions in SQLite, and regenerates corrected
outputs without modifying the source files. It does not call an LLM.

From the repository directory:

```bash
uv run tonywebb review import
uv run tonywebb review serve
```

Open <http://127.0.0.1:8765>. Choose a collection, search by team/title or page,
and select an index entry or transcription page. Use **Review focus** to work
through one issue at a time, such as conflicting dates or unresolved OCR.
The scan loads from the ACS
archive, so viewing images requires an internet connection. The text evidence,
saved decisions, and exports work locally.

- **Index entries:** choose a candidate reading or edit the title, date, and
  content type. Dates accept `YYYYMMDD`, `YYYYMM00`, `YYYY0000`, or blank.
  The source page is fixed so the decision stays attached to its evidence.
- **Transcriptions:** edit the working page text, inspect logged OCR disputes,
  and apply a candidate passage when it has one exact, whole-line match in the
  editor. Ambiguous/missing passages require manual editing. Alternative
  full-page transcriptions are also available. Historical machine resolutions
  are evidence, not human approvals; approving a transcription approves the
  complete page, not just the last passage edited.
- **Approve & next** records a decision and advances. **Save draft / defer**
  saves unfinished corrections without approving them. **Reject entry** excludes
  an index candidate from corrected output. Transcription pages cannot be
  rejected. `Ctrl/Cmd+Enter` approves; `Ctrl/Cmd+S` saves a draft without advancing.
- Entries are listed in the order they appear on the page, in the queue, the page
  list and the cutting date list. The order comes from the order each index read
  the page in, merged at import; entries you add by hand come last on their page.
  Use **Review focus** to see only date conflicts or other kinds of entry.
- **All entries on page N** lists everything found on the open page, beside the
  scan; **Keep scan beside list** holds the scan in view as you scroll.
  **Add missing entry** records a match no source found; it is approved at
  once, kept through later imports, and exported and promoted like any other.
  If a source later finds the same match, both entries are kept and yours is
  flagged for another look. To undo an addition, open it and reject it.
- **Mark page complete** records that every match on the scan is in that list.
  Entries on the page still need their own approval. If a later import drops an
  entry that was listed, the page changes to **Check again** and names it.
  Filter by **Page check** to find the pages still to do.
- Use the status filter to revisit decisions. **Reopen review** returns to the
  imported baseline. Earlier values remain in **Decision history** and can be
  restored into the editor and saved as a new decision.
- **Regenerate outputs** writes a new versioned snapshot. This can also run
  without the browser: `uv run tonywebb review export`.

### Resolving dates for one cutting

Open an entry or transcription page and choose **Review dates for this cutting**.
Enter the date printed on the cutting. Use the scan and transcription to tick
the entries belonging to that cutting. A page may contain multiple cuttings.
For each selected entry choose the cutting date or the previous occurrence of
a named weekday. On a Saturday, “previous Saturday” means seven days earlier.

**Preview corrections** shows every selected entry, its current and proposed
index date, and its resulting review status. **Edit selection** returns to
the choices. **Approve dates** saves the entire preview in one transaction.
If any selected entry has changed, reopen the cutting for a fresh preview.

A batch changes only the dates. A previously approved entry retains approval
when its evidence is current. Other selected entries are marked **Date confirmed**
and remain available for full review. Their dates appear in the corrected
index. Each decision records the cutting date, rule, before/after values, and
shared batch ID in the entry history. Rejected entries cannot be selected.

Select **Date batch history** to undo a batch in the current collection.
Choose a cutting to preview every entry’s current date and review status
alongside the values it would have after undo. Later saves (including
note-only edits), changed evidence, removed entries, and previous undos are
flagged and skipped. **Undo entries** restores all eligible entries together.
If someone saves while the preview is open, use **Refresh preview** and
check the updated list. Regenerate outputs to include the reversal.

After an undo, expand an entry under **Review skipped entries** in Date batch
history. Compare the title, date, type, review status, and note at batch approval
with their current values. **Keep current date** records the choice for this
batch. **Restore earlier date** applies the date recorded immediately before
batch approval to the current entry. Later text, type, and note edits survive.
A reopened pending entry becomes date-confirmed on restore and remains open for
full review. Removed entries and completed reversals appear in the overview.
Exports include these choices in the database backup and in
`skipped_date_reviews.jsonl`, linked to the decision history by sequence number.

Choose an optional **Date correction reason** when reviewing an index entry.
Click the selected reason again to clear it. In a batch, the reason applies
to every selected entry and appears in the approval preview. You can also tag
an undo or a skipped-entry decision. Each reason belongs to that particular
save and travels with it in the exported review history.

Open **Correction reasons** to see the most frequent reasons across both
collections or for one year. **Entry decisions** counts every tagged save,
including later-reversed decisions. **Review actions** counts a batch as one
action, so you can distinguish a recurring problem from a single large cutting.
Select a reason to see the original and corrected date for each saved decision,
grouped by cutting batch. Individual decisions appear under **Cutting unrecorded**
on their source page. **Unknown** means the entry had a blank date. **Not recorded**
means the historical date could not be recovered. Use **All reasons** to return
to the ranking with the same collection selected.

### Saved decisions and exports

Decisions live in `review/review.sqlite3`, not browser storage. This is durable
user data, ignored by Git: **back it up rather than deleting/regenerating it**.
Every successful save appends a timestamped decision with its evidence version;
two browser tabs cannot silently overwrite each other's work. Unsaved editor
changes are not automatically persisted.

Each export creates a fresh directory under `review/exports/`, containing:

| File or directory | Meaning |
|---|---|
| `<collection>/corrected_index.csv` | Working draft: imported proposals plus saved corrections; rejected candidates excluded |
| `<collection>/approved_index.csv` | Your approvals whose evidence is still current, plus 1895 entries that match Willis |
| `<collection>/corrected_transcripts/` | All imported pages with saved transcription edits applied |
| `<collection>/approved_transcripts/` | Only complete pages explicitly approved against current evidence |
| `<collection>/pages.csv` | One row per page: whether it is marked complete, and its approved, rejected, and awaiting-review counts |
| `<collection>/pending.csv` | Pending, deferred, and changed-evidence items |
| `manifest.json` | Source/import summary, counts, and export semantics |
| `decisions.jsonl`, `items.jsonl` | Full decision history and candidate/evidence snapshots, including inactive items |
| `review.sqlite3` | Portable database backup of that exact export snapshot |

Corrected files are **drafts**, including deferred edits and preserved decisions
whose evidence changed. An outdated rejection stays excluded from draft output
but appears in the recheck list. Approved-only files exclude stale approvals.
An 1895 entry counts as approved without a saved decision when a model index has
the same title, page, type and date as Willis. It shows as **Approved · matches
Willis** and keeps Willis's wording. Your own corrections, rejections and drafts
take precedence, and **Reopen review** puts the entry back in the queue. Willis
entries that no model found, or found only with another date, still need review,
as do all 1939 entries.
The `pages` column is recomputed separately for each exported index.

To recover from a snapshot without replacing your current database:

```bash
uv run tonywebb review serve --db review/exports/<snapshot>/review.sqlite3
```

### Importing new processing results

Re-run `uv run tonywebb review import` after updating source files, then use
**Refresh sources view** in the browser. Import is atomic: missing required
sources cancel the import; malformed individual rows are reported and skipped.
Identical reimports preserve approvals. Changed candidate or transcription
evidence marks affected decisions **Evidence changed** and retains your edited
value for rechecking. Editing a transcription also invalidates existing index
approvals on its source page; it does not automatically run extraction again.

The importer reads `review_sources.json`, whose paths are relative to the manifest.
It maps each collection to its reference index, model indexes, baseline
transcripts, alternative transcription runs, and conflict log under
`data/<season>/`. Model files with another explicit season suffix are excluded
from a collection's input glob.

For 1895 and 1939, `model_indexes` groups alternative filenames for each
extraction model. Add a new run to its model's list, or add a separate list for
a distinct model version or size. Unassigned files produce a warning and are
skipped. If a model has no usable index, the import stops. Older custom manifests
without `model_indexes` treat each matching CSV as a separate source.

Each review import compares competing runs against that season's reference
using the evaluator's matching rules. The run with the most matched entries
with an agreeing, nonblank date wins. Ties go to the most matched entries,
then the alphabetically first filename. The 1895 comparison is limited to
the pages covered by Willis. The command prints the selected and excluded
files and saves the comparison in the import report.

The reference reading takes precedence where present. Otherwise each selected
model gets one vote per occurrence. If a file gives several spellings for the
same occurrence, the first reading votes and the others remain available
for inspection. A tie between readings goes to the first in file order.

Candidate identity uses the original collection, page, content type, and
normalized title, not your corrected title/date. If a source itself renames an
entry or changes its type, the old candidate is retained under **Removed sources**
and the new candidate requires review; fuzzy matching never silently moves an
approval. When a source lists the same teams on multiple dates on one page,
those occurrences are kept separate rather than collapsed into one match.

This first increment approves complete index entries and transcription pages.
Field approvals beyond dates, automated crop locations, other bulk rules, missing-entry
creation, duplicate linking/merging, and automatic downstream extraction are not
yet included. Corrected transcript folders can already be passed to
`extract-matches --input <folder> --collection <slug> -o <new-output.csv>`.

The local server binds only to `127.0.0.1`; `--port`, `--db`, and `--output-dir`
allow separate workspaces. Stop it with Ctrl-C. The original comparison browser
and its browser-local decisions are separate; those earlier approvals are not
silently imported as verified decisions.

## Stage 1: Transcribe pages

```bash
uv run tonywebb transcribe --model claude-sonnet-4.6 --start-page 1 --end-page 247
```

Output is saved to `data/1895/transcripts/{model}/tw_newspaper_cuttings_1895_{page}.txt` (bulk mode). Already-completed pages are skipped automatically on re-runs. If you omit both `--pages` and `--end-page`, the CLI no longer stops at page 61 — it auto-detects the collection's actual page count from the archive and transcribes the whole thing; an explicit `--end-page` (as in the example above) still overrides that.

To use locally-saved JPGs instead of fetching from the archive:
```bash
uv run tonywebb transcribe --model claude-sonnet-4.6 --pages 24 --local-dir data/1895/images/
```

To transcribe a different Tony Webb collection, pass `--collection`:
```bash
# Transcribe the 1939 collection (page count auto-detected: 77 pages)
uv run tonywebb transcribe --model claude-sonnet-4.6 \
  --collection https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html
```

Each collection writes under its own `data/<season>/transcripts/`, so outputs from different seasons never mix; an explicit `--output-dir` overrides this.

To write a single concatenated file (the `full_text_output_*.txt` format) instead of per-page files:
```bash
uv run tonywebb transcribe --model gpt-5.4 --pages 1,3,5-10 --output data/1895/transcripts-legacy/full_text_output_gpt54.txt
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `--engine` | `llm` | OCR engine: `llm` (a vision model) or `paddleocr` (see below) |
| `--model` | `gpt-5.4` (`PaddleOCR-VL-1.6` for `--engine paddleocr`) | Model ID; for the `llm` engine it must support image attachments |
| `--pages` | — | Specific pages/ranges, e.g. `1,3,5-10` (overrides `--start-page`/`--end-page`) |
| `--collection` | 1895 collection | Collection URL or slug, e.g. `tw_newspaper_cuttings_1939` |
| `--start-page` / `--end-page` | `1` / auto-detected | Page range (bulk mode); explicit `--end-page` overrides auto-detection |
| `--local-dir` | — | Directory of local JPGs to use instead of fetching |
| `--output-dir` | `data/<season>/transcripts/{model}/` | Per-page output directory (bulk mode) |
| `--output` / `-o` | — | Write a single concatenated file/stdout instead of per-page files |

### PaddleOCR engine

Instead of a vision LLM, `--engine paddleocr` runs each page through the
[PaddleOCR](https://paddleocr.aistudio-app.com/) async jobs API. It is true OCR
(no hallucination risk) and writes **raw Markdown** into the same per-page
`.txt` files, so the rest of the pipeline keeps working.

The engine rebuilds each page from PaddleOCR's layout blocks rather than its
flattened markdown, so column-wrapped lines are rejoined: each team's scorecard
lands on one line, matching the LLM transcripts. Headings keep their markdown
markers, stacked scorecards that PaddleOCR renders as a table come back as an
HTML `<table>` block, and fixture lists keep one fixture per line. (PaddleOCR
occasionally mislabels a fixture list as body text, which then reflows into a
run-on line — harmless for that low-value content.)

PaddleOCR's VL model sometimes degenerates, looping the same word hundreds of
times on an unparseable region (a masthead or advert border) or a scorecard's
"..." leader. Those are sanitized: consecutive duplicate words are collapsed,
dot-leader runs are reduced to a single ` .. `, and a block that is left a
low-diversity repetition smear (a tiny vocabulary repeated) is dropped. The
smear test keys on distinct-vocabulary size, not a word ratio, so a
bowler-dominated innings (where one bowler's name and `b` repeat) is kept.

Set your token first (it is read from the environment, never committed):

```bash
export PADDLEOCR_API_TOKEN=<your-token>
uv run tonywebb transcribe --engine paddleocr \
  --collection tw_newspaper_cuttings_1939 --pages 10-12
```

Output goes to `data/<season>/transcripts/PaddleOCR-VL-1.6/`, same as any other model.

## Stage 1b: Clean transcriptions

```bash
uv run tonywebb clean-transcriptions --input data/1895/transcripts/qwen3.5-397b/ --dry-run   # preview counts first
uv run tonywebb clean-transcriptions --input data/1895/transcripts/qwen3.5-397b/             # then write in place
```

Fixes three things in already-transcribed page text: soft line-wrap hyphens that split a word across two lines (`per-\nformances` → `performances`), dot-leader runs in averages tables (`Curtis........... 9 196` → `Curtis .. 9 196`), and a handful of known misreadings (`Ex ras` → `Extras`). The hyphen join is guarded — it skips the join when either side is numeric or the right side starts with a capital letter, so real hyphenated surnames split at a line wrap (`Tasker-\nEvans`, `GRANT-\nCHESTER`) are left alone, with a narrow exception for `Mc-`/`Mac-` prefixes (`Mc-\nGuire` → `McGuire`, which genuinely is one name split by the wrap).

Always run `--dry-run` first — it reports per-file change counts with no writes — then re-run without it once the counts look right. `--skip-dot-leaders`, `--skip-hyphens`, and `--skip-typos` disable individual transforms.

## Stage 1c: Reconcile multiple OCR runs

No single transcription model is error-free — each makes occasional line-level mistakes (a misread digit, a garbled surname, a dropped line), and the bad output looks plausible, so eyeballing 247 pages doesn't scale. `reconcile` runs 2–3 good models over the collection, auto-accepts the lines they agree on, and asks a vision model to read the original page image only where they disagree. Because errors are line-local and line order is stable across good models, line-level alignment plus targeted adjudication turns "review every page" into "review a few flagged lines per page."

```bash
# Calibrate first — no tokens spent: per-page dispute stats over all pages.
uv run tonywebb reconcile qwen3.5-397b gemini-31-pp minimax-m3 --no-referee --dry-run

# Full reconciliation with the image referee (gemini-3.5-flash, not an ensemble member):
uv run tonywebb reconcile qwen3.5-397b gemini-31-pp minimax-m3 --local-dir data/1895/images/
```

The **first** run directory is the reference (best model first); its line breaks, dot-leaders, and ornaments are preserved in the output. Other runs are aligned to it. Where the runs disagree, a `replace` opcode is wrap-repaired (one long paragraph line in qwen equals several column-width-wrapped lines in gemini → treated as agreement), and unsplittable cores become a single multi-line dispute sent to the referee in **one** vision call per page.

Classification precedence: **unanimous** → accept; **2-of-3 majority** → accept the majority text and log the dispute (majorities are never re-adjudicated — two independent models outrank one referee); otherwise **conflict** → the referee reads the page. The referee is told to transcribe what is *printed* even when the arithmetic looks wrong (1895 compositor errors are real), to write `[unclear]` for illegible text, and that its reading need not match any offered version. Missing-line disputes (one run has a line the reference lacks) are resolved as `ABSENT` if the referee sees nothing printed there. No markers are injected into the output text — the downstream `extract-matches` feeds it to an LLM, and disputes are fully recoverable from the JSONL by `(page, ref_line_start)`.

Arithmetic attention-flags detect innings blocks (≥6 score lines including an Extras line, followed by a total within 2 lines — a bare number or a labelled `Total .. 80` — or a whole innings on one semicolon-separated line) where the printed total disagrees with the sum of the scores. Rows from two innings printed side by side are skipped. The flags are the only detector for correlated same-family errors (e.g. both Geminis misreading the same digit). Flags are report-only in v1; they never alter text or trigger the referee.

**Outputs**
- `data/<season>/reconciled/<slug>_{page}.txt` — drop-in input for `clean-transcriptions`/`extract-matches`, same naming as a transcribe run.
- `data/<season>/reconcile/conflicts.jsonl` — append-only, one record per page (notes, stats, disputes, arithmetic flags).
- `data/<season>/reconcile/report.md` — regenerated in full from the JSONL each run: unresolved disputes, referee-novel readings, arithmetic flags, page notes.

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `run_dirs` (positional, 2+) | — | Runs, as directories or as run names under the collection's `transcripts/`; **first** is the reference |
| `--output-dir` | `data/<season>/reconciled/` | Reconciled per-page `.txt` output |
| `--referee-model` | `gemini/gemini-3.5-flash` | Vision model adjudicating disputes (warns if it shares a family prefix with a run) |
| `--no-referee` | — | Majority/flag only; do not call a referee model |
| `--pages` | — | Specific pages/ranges, e.g. `1,5-10` |
| `--local-dir` | — | Local JPG directory (local-first fetch) |
| `--report` | `data/<season>/reconcile/report.md` | Regenerated Markdown report path |
| `--conflicts` | `data/<season>/reconcile/conflicts.jsonl` | Append-only JSONL of per-page disputes |
| `--dry-run` | — | Align + classify + stats only; no writes, no referee |

Already-reconciled pages (non-empty output `.txt`) are skipped on re-runs; the report is rebuilt from the JSONL each time. The rate-limit delay fires only after referee calls.

## Stage 2: Extract match records

```bash
uv run tonywebb extract-matches --model gpt-5.4                 # reads data/1895/reconciled/
uv run tonywebb extract-matches --input data/1895/transcripts/claude-sonnet-4.6/ --model gpt-5.4
```

To extract from a different collection, pass the same `--collection` value used for transcription:
```bash
# Extract its match index
uv run tonywebb extract-matches --collection tw_newspaper_cuttings_1939 \
  -i data/1939/transcripts/claude-sonnet-4.6/
```

Accepts either a directory of per-page `.txt` files or a single concatenated text file. Already-processed pages are skipped on re-runs.

Output:
- `data/<season>/indexes/match_index_{model}.csv` — one row per entry found (20 content types: match reports, statistics, biographies, etc.)
- `data/<season>/raw_responses/raw_responses_{model}.jsonl` — raw LLM output per page for diagnostics

For any collection other than the default 1895 one, both filenames get a season suffix instead — `match_index_{model}_{season}.csv` / `raw_responses_{model}_{season}.jsonl` — so outputs from different collections don't collide; an explicit `--output`/`-o` overrides the CSV name. The same convention applies to `extract-stats`, `index-stats`, and `index-scorecards`.

**CSV format**

```
matchup, page, date, content_type, collection, pages
Penzance v Helston, 62, 18950809, match information, Tony Webb minor counties collection,
```

`pages` is the number of distinct pages this entry was found on -- normally `1`. The same match sometimes gets reported twice, not just as a continuation onto the very next page but in a wholly separate newspaper cutting elsewhere in the collection (team order and even the reported date can differ between the two write-ups). Every run recomputes this column across the whole output file, flagging both occurrences with the shared count rather than merging them into one row, so nothing is silently dropped -- a human decides what to do with the duplicate. `consensus` and `promote-reviewed` also recompute it on their own output.

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `--input` / `-i` | `data/<season>/reconciled/` | Input file or directory |
| `--model` / `-m` | `qwen3.5:397b-cloud` | LLM model ID |
| `--collection` | 1895 collection | Collection URL or slug, e.g. `tw_newspaper_cuttings_1939` |
| `--output` / `-o` | `data/<season>/indexes/match_index_{model}.csv` (`_{season}` suffix for non-default `--collection`) | Output CSV path |
| `--pages` | — | Specific pages, e.g. `1,3,5-10` |
| `--content-types` | all | Filter by type, e.g. `match information,statistics` |

## Stage 2b: Extract season statistics

```bash
uv run tonywebb extract-stats --model qwen3.5:397b-cloud
```

Extracts end-of-season batting/bowling averages tables (not individual match scorecards) into `data/<season>/stats/player_stats_{model}.json`.

## Stage 2c: Index statistics tables and scorecards

Two focused, single-purpose passes that produce ordinary `match_index`-shaped
CSVs (same 6 columns) rather than a separate data model. An earlier version
of this project tried to fully *extract* scorecard batting/bowling figures
into structured JSON (`extract-scorecards`); on a full run, 613/786 (78%) of
the extracted scorecards scored below a 0.7 confidence threshold, because
Victorian print quality and transcription noise make figure-level extraction
unreliable. These two commands instead answer a much more reliable question
— "does this exist on this page" — which is what an ACS-style index needs.

```bash
uv run tonywebb index-stats      --model qwen3.5:397b-cloud
uv run tonywebb index-scorecards --model qwen3.5:397b-cloud
```

- `index-stats` finds end-of-season batting/bowling averages tables and
  writes one `"Team Name player statistics"` row per team per page — even
  when that team has several separate tables (1st XI, 2nd XI, batting,
  bowling), matching the Willis convention of one entry per team, not per
  table. A `"Team Name team aggregates"` row is added when the team also has
  separate aggregate figures (season record, runs for/against as a team).
  Output: `stats_index_{model}.csv` in `data/<season>/stats/` + `raw_responses_stats_index_{model}.jsonl` in `data/<season>/raw_responses/`.
- `index-scorecards` finds match reports that include a full scorecard
  (individual batting lines with dismissals and runs, plus an innings total)
  as opposed to a prose-only result, and writes ordinary
  `"Team A v Team B"` / `match information` rows. The file itself — not a
  special `content_type`, since the ACS controlled vocabulary has none for
  this — is what marks "these matches have scorecards."
  Output: `scorecard_index_{model}.csv` in `data/<season>/stats/` + `raw_responses_scorecard_index_{model}.jsonl` in `data/<season>/raw_responses/`.

Both share `extract-matches`' continuation rule (only index content that
*begins* on the page) and full 1895 date resolution (publication date,
weekday references, bank holidays).

**Options** (both commands)

| Flag | Default | Description |
|------|---------|-------------|
| `--input` / `-i` | `data/<season>/reconciled/` | Input file or directory |
| `--model` / `-m` | `qwen3.5:397b-cloud` | LLM model ID |
| `--output` / `-o` | `stats_index_{model}.csv` / `scorecard_index_{model}.csv` in `data/<season>/stats/` | Output CSV path |
| `--pages` | — | Specific pages, e.g. `1,3,5-10` |

## Stage 3: Evaluate against the reference index

`data/1895/truth/match_index_willis.csv` is a manually-built index covering pages 1–61 (377 rows) — a partial ground truth, not a complete one. `tonywebb evaluate` scores a model's output against it. The 1939 collection is scored the same way against `data/1939/truth/noakes_1939.csv` (1,353 rows over all 77 pages):

```bash
uv run tonywebb evaluate data/1895/indexes/match_index_qwen3.5_cloud.csv
uv run tonywebb evaluate --all   # every 1895 index, plus a leaderboard
uv run tonywebb evaluate --all --collection tw_newspaper_cuttings_1939   # 1939 indexes vs Noakes
```

Because Willis is partial, the headline metric is **coverage** (recall against the rows Willis has), not precision — "surplus" model rows on Willis-covered pages are reported as a review list, not treated as false positives. Each run writes `data/<season>/eval/eval_{label}.md` with coverage by content type, missed Willis rows, low-similarity fuzzy matches, and the surplus list, so it doubles as a human-review worksheet.

`--pages` restricts scoring to only the pages you actually ran (useful for a partial/test run, so coverage isn't diluted by pages you never attempted), and `--content-types` restricts it to only certain content types — use this to score a focused index like `stats_index_*.csv` (`--content-types statistics`) or `scorecard_index_*.csv` (`--content-types "match information"`) against Willis's full mix of content types:

```bash
uv run tonywebb evaluate data/1895/stats/stats_index_qwen3.5_397b-cloud.csv --content-types statistics
```

## Stage 3b: Score transcriptions against hand-corrected pages

`evaluate` scores an index; `ocr-eval` scores the transcribed text itself against pages you have corrected and approved in the review desk. It is the measuring stick for comparing OCR models, including open-weights ones (see `docs/plans/2026-12-23-open-weights-ocr-plan.md`).

```bash
uv run tonywebb review export
uv run tonywebb ocr-eval gemini-31-pp minimax-m3 paddleocr-vl-1.6 \
  --gold review/exports/<snapshot>/tw_newspaper_cuttings_1895/approved_transcripts
```

Each run directory is scored on the gold pages only (a page the run lacks scores as empty) and the report goes to `data/<season>/eval/ocr_eval.md` (`-o` to change, `--pages` to restrict). All text is compared after the same normalization `reconcile` uses, so line wrapping and dot-leader style do not count as errors.

| Measure | Meaning |
|---|---|
| Figures right | Every figure in the gold text, with the words leading up to it, found in the run with the same figure. Independent of line layout. The headline scorecard measure. |
| Items exact | The same, but the leading words must also match exactly (names, dismissals, punctuation). |
| CER / WER | Character and word error rate over the whole page, in reading order. |
| Recall / over-extraction | Order-insensitive: share of gold words the run produced, and share of the run's words not in the gold. A run that reads every cutting correctly in a different order has a poor CER and a good recall. |
| Loop rate | Pages where the run fell into a repetition loop. |
| Printed errors kept | Of the innings whose printed total disagrees with the printed scores, how many the run reproduced instead of silently correcting. |

Ranges are 95% bootstrap intervals (CER over pages, figures over items); treat overlapping ranges as a tie. Each run's section lists its wrong figures as `gold → run` for checking against the scan.

## Stage 4: Merge into a consensus index

Every command above produces one model's opinion, or a diagnostic comparison — nothing assembles them into a single deliverable index. `tonywebb consensus` does:

```bash
uv run tonywebb consensus
```

Groups every `match_index_*.csv` row by (normalized matchup, page, content type) and majority-votes the date and matchup text. `match_index_willis.csv`, when present, is treated as authoritative for any row it has — both spelling and date — since it's the manually-verified ground truth; otherwise the most common value among the model files wins. No group is dropped just because only one model found it (no single model has near-complete recall), but every disagreement — a date split, a matchup-text variant, a row only one model found — is flagged in `consensus_report.md` for human review rather than silently resolved. Writes `consensus_index.csv` to the collection's `indexes/` folder (same 6-column format as everything else) and `consensus_report.md` to its `eval/` folder. `--min-agreement N` drops non-Willis rows found by fewer than `N` model files instead of just flagging them.

## Promoting reviewed entries

`match_index_willis.csv` only covers pages 1–61. `tonywebb promote-reviewed` feeds your review decisions back into it: new entries are added, and entries you corrected (date, title or content type) update the existing row.

```bash
uv run tonywebb review export
uv run tonywebb promote-reviewed review/exports/<snapshot>/tw_newspaper_cuttings_1895/approved_index.csv --dry-run   # preview
uv run tonywebb promote-reviewed review/exports/<snapshot>/tw_newspaper_cuttings_1895/approved_index.csv             # then write
```

Use `approved_index.csv`, not `corrected_index.csv`, which includes unreviewed model readings. Leave it in its export folder: the files beside it record which reference row each entry came from, which is how a corrected date is told apart from a second fixture between the same teams.

The preview marks updates `~`, additions `+` and conflicts `!`. Conflicts are never written: for example, when the reference row has changed since the export. Rejecting an entry in the review desk does not remove it from the reference index.

The `match_index_reviewed.csv` from `tonywebb browse`'s "Export Reviewed CSV" button also works, but carries no history, so a differing date is always reported as a conflict.

## Other analysis commands

```bash
uv run tonywebb compare   # writes reports/compare_results.md
uv run tonywebb browse    # writes browser/compare_browser.html
uv run tonywebb clubs     # writes clubs.csv in the repo root

uv run tonywebb willis-compare
```

`willis-compare` compares the collection's indexes with its reference index,
writing `browser/willis_compare.html`. Where `browse`
shows cross-model agreement, `willis-compare` is a page-by-page view of one
model against the Willis ground truth at a time, switchable via a dropdown,
classifying every row as **matched** (Willis and the model agree), **missed**
(in Willis, not the model), **surplus** (in the model, not Willis, on a
Willis-covered page), or **unindexed** (in the model, on a page outside
Willis's covered range).

## Data file layout

Everything generated or used as reference lives under `data/<season>/`, one
folder per collection. Commands resolve these locations from `--collection`
(default 1895), so most paths never need typing.

| Folder | Contents |
|--------|----------|
| `data/<season>/transcripts/<run>/` | One directory of per-page `.txt` files per transcription run |
| `data/<season>/reconciled/` | Current reconciled transcription (default input to the extraction commands) |
| `data/<season>/reconcile/` | `conflicts.jsonl` and `report.md` from `reconcile` |
| `data/<season>/indexes/` | `match_index_*.csv` model outputs, `consensus_index.csv` |
| `data/<season>/truth/` | The collection's one reference index: `match_index_willis.csv` (1895), `noakes_1939.csv` (1939) |
| `data/<season>/eval/` | `eval_*.md` reports, `ocr_eval.md`, `consensus_report.md` |
| `data/<season>/stats/` | `player_stats_*.json`, `stats_index_*.csv`, `scorecard_index_*.csv`, `scorecards_*.json` |
| `data/<season>/raw_responses/` | Raw LLM response logs (not tracked) |
| `data/1895/images/` | Local page JPGs for `--local-dir` (not tracked) |
| `data/1895/reconciled-v1/` | The first three-run reconciliation; older indexes derive from it |
| `data/1895/transcripts-legacy/` | `full_text_output_*.txt` concatenated transcriptions |
| `reports/` | Findings: `compare_results.md`, `compare_results_1939.md`, `notes.md`, `llm-indexing-report.md` |
| `browser/` | `compare_browser.html`, `willis_compare.html` |
| `docs/plans/` | Dated design documents and implementation plans (tracked) |
| `docs/` | Local reference documents, not tracked (the indexing guide draft, the Noakes 1939 spreadsheet) |
| `review/` | Review database and exports (not tracked) |

`clubs.csv` stays in the repo root. A run can be named instead of given as a
path wherever a command takes run directories (`reconcile`, `ocr-eval`):
`gemini-31-pp` resolves to `data/<season>/transcripts/gemini-31-pp/`.

`truth/` must hold exactly one CSV. `evaluate --all` scores only the
collection's own `indexes/`, so 1895 indexes can no longer be scored against
the 1939 reference by accident.

## Development

```bash
uv run pytest
```

Package layout: `tonywebb/pipeline.py` holds the shared page-iteration/retry/resume scaffolding used by every extraction command; `tonywebb/indexing.py` holds the shared prompt fragments (style rules, 1895 calendar, date-context builder) and CLI runner used by every *index*-producing command (`extract-matches`, `index-stats`, `index-scorecards`); `tonywebb/normalize.py` holds matchup/date normalization and the club registry. `tonywebb/config.py` holds the `Collection` class, which maps a `--collection` value to its archive URLs and its folders under `data/<season>/`; add new default locations there, not as string defaults in a command. `tonywebb/reconcile.py` holds the line alignment, normalization and arithmetic checks that `tonywebb/ocr_eval.py` reuses. `tonywebb/review.py` and `tonywebb/review_store.py` are the review desk's server and SQLite store.

Design documents and plans are in `docs/plans/`, including the plan for testing open-weights OCR models on these cuttings (`2026-12-23-open-weights-ocr-plan.md`).
