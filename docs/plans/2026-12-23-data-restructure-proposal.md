# Proposal: organise data by collection

Status: carried out on 2026-12-23 (branch `tidy-repo`). Follows the tidy in commit `d9c0fbf`. Differences from the proposal are listed at the end.

## Recommendation

Move all generated and reference data under `data/<season>/`, and do it **before** correcting the gold pages for the OCR plan. The review desk stores directory names inside the evidence it hashes, so any rename after review decisions exist would mark every one of them "evidence changed". The desk has 0 saved decisions today, so the move is free now and costly later.

## Why the current layout causes problems

- **Collection is encoded inconsistently.** Some 1939 directories carry a suffix (`kimi-1939`), 1895 ones mostly carry none (`minimax-m3`), and index files use a `_1939` filename suffix. `evaluate --all` scored 1895 indexes against the 1939 reference for exactly this reason.
- **Three names for reconciled text.** `reconciled/` (first three-run pass, 4 Aug), `reconciled-1895/` (current four-run pass) and `reconcile-1939/`. Only the last two are used by the review desk.
- **1939 files carry an 1895 name.** Every file in `reconcile-1939/` is called `tw_newspaper_cuttings_1895_<n>.txt`; `review_sources.json` needs a `transcript_prefix` override to cope.
- **One conflict log for both collections.** `reconcile_conflicts.jsonl` (331 page records, 17 MB) has no collection field. Records are assigned to a collection by matching run-directory names listed in `review_sources.json`.
- **Colons in names.** 249 tracked files sit under names containing `:` (`qwen3.5:397b/`, the `mistral-large-3:675b-cloud` index and report). These cannot be checked out on Windows and need quoting everywhere.
- **Sixteen data directories and two large data files at the repo root**, next to the code.

## Target layout

```
data/
  1895/
    transcripts/<run>/        one directory per transcription run
    transcripts-legacy/       the four concatenated full_text_output_*.txt files
    reconciled/               current four-run reconciliation
    reconciled-v1/            first three-run reconciliation (kept: older indexes derive from it)
    reconcile/                conflicts.jsonl, report.md
    indexes/                  match_index_*.csv model outputs
    truth/                    match_index_willis.csv
    eval/                     eval_*.md, ocr_eval.md
    stats/                    player stats, stats and scorecard indexes
    raw_responses/            not tracked
    images/                   local page JPGs, not tracked
  1939/
    transcripts/<run>/
    reconciled/
    reconcile/
    indexes/
    truth/                    noakes_1939.csv
    eval/
    raw_responses/            not tracked
browser/                      generated HTML (unchanged)
review/                       review database and exports (unchanged)
clubs.csv                     stays at the root (read by default by several commands)
```

### Directory mapping

| Now | After |
|---|---|
| `gemini-31-pp/` | `data/1895/transcripts/gemini-31-pp/` |
| `minimax-m3/` | `data/1895/transcripts/minimax-m3/` |
| `muse-spark-11/` | `data/1895/transcripts/muse-spark-11/` |
| `qwen3.5:397b/` | `data/1895/transcripts/qwen3.5-397b/` |
| `paddleocr-1895/` | `data/1895/transcripts/paddleocr-vl-1.6/` |
| `reconciled-1895/` | `data/1895/reconciled/` |
| `reconciled/` | `data/1895/reconciled-v1/` |
| `kimi-1939/`, `minimax-1939/`, `qwen-1939/`, `paddleocr-1939/` | `data/1939/transcripts/<name without suffix>/` |
| `reconcile-1939/` | `data/1939/reconciled/`, files renamed to the `1939` prefix |
| `reconcile_conflicts.jsonl`, `reconcile_report.md` | split into `data/<season>/reconcile/` |
| `match_indexes/*_1939.csv`, `noakes_1939.csv` | `data/1939/indexes/`, `data/1939/truth/` |
| other `match_indexes/*.csv`, `match_index_willis.csv` | `data/1895/indexes/`, `data/1895/truth/` |
| `eval/` | split by season into `data/<season>/eval/` |
| `transcripts/`, `stats/` | `data/1895/transcripts-legacy/`, `data/1895/stats/` |
| `raw_responses/`, `jpgs/`, `older/` | `data/<season>/raw_responses/`, `data/1895/images/`, `data/1895/older/` (all untracked) |

Colons in file names become hyphens (`match_index_mistral-large-3-675b-cloud.csv`).

## Code changes

1. **Path helpers on `config.Collection`** (`tonywebb/config.py`): `data_dir`, `transcripts_dir(run)`, `reconciled_dir`, `indexes_dir`, `truth_path`, `eval_dir`, `reconcile_dir`. Everything below uses these instead of string defaults.
2. **Defaults derived from `--collection`:**
   - `transcribe`: output to `data/<season>/transcripts/<model>/`; drop the `{model}-{season}` naming. `safe_model_name` already turns `:` into `_`; use it for directory names too.
   - `reconcile`: `--output-dir`, `--report`, `--conflicts` default to the collection's folders; run directories may be given as bare run names.
   - `extract-matches`, `extract-stats`, `index-stats`, `index-scorecards`: outputs to `indexes/` or `stats/`, raw logs to `raw_responses/` (this removes the "raw logs land in the root" note in the README).
   - `evaluate`, `consensus`, `compare`, `browse`, `willis-compare`, `clubs`, `promote-reviewed`: gain `--collection` and default their pattern and truth file from it. `evaluate --all` then cannot mix collections. This also removes the README's "1895-only" limitation for these commands.
   - `ocr-eval`: default report to the collection's `eval/`.
3. **`review_sources.json`**: new paths; drop `transcript_prefix`, `exclude_index_suffixes` and `conflict_labels`, which exist only to work around the current layout.
4. **Conflict log**: a one-off script splits records by run label into the two per-season files and rewrites the labels `qwen3.5:397b` → `qwen3.5-397b` and `paddleocr-1895` → `paddleocr-vl-1.6`, so labels still match directory names.
5. **README**: rewrite the "Data file layout" section and every example path.

## Migration steps

1. Back up `review/review.sqlite3` (it has no decisions, but it is your file).
2. Add the `Collection` path helpers with tests; no behaviour change yet.
3. Move everything with `git mv` in one commit, with no content edits, so history follows the files.
4. Split and relabel the conflict log; rename the 1939 reconciled files.
5. Switch CLI defaults to the helpers; add `--collection` to the stage-3 commands; update tests.
6. Update `review_sources.json`, run `tonywebb review import`, and confirm item counts match today's (1895: 8,232 index items and 247 transcripts; 1939: 3,163 and 77).
7. Regenerate the eval reports from the new locations and confirm the coverage figures are unchanged.
8. Update the README.

## Risks

- **Review evidence.** Item identity is a hash of collection, kind, page and title, so items survive the move. Evidence payloads include source directory and index file paths, so every evidence hash changes. Harmless with 0 decisions; this is the reason to go first.
- **Path breakage in habits and scripts.** Every command example you have used changes. Mitigation: defaults make most paths unnecessary, and old locations fail loudly because they no longer exist.
- **Label drift in the conflict log.** If the relabel misses a label, those disputes silently drop out of the review desk. Mitigation: step 6 compares counts, and the split script fails on any unrecognised label (seven label combinations exist today).
- **History noise.** One very large rename commit. Keeping it free of content edits keeps `git log --follow` and blame usable.
- **Collections without a season.** `Collection.from_arg` already requires a year in the slug, so `data/<season>/` is always defined. Two collections from the same year would collide; use the full slug as the folder name if that ever arises.

## Not in scope

- Deleting anything. `reconciled-v1/`, `muse-spark-11/` and the legacy concatenated transcripts all move as they are.
- Whether transcripts and indexes should stay in git at all (about 30 MB tracked). Worth deciding separately.
- The OCR plan's new outputs (gold pages, region crops, training sets); they would go under `data/<season>/gold/` and `data/<season>/regions/` when they exist.

## Effort

About one working session: the moves and log split are mechanical; most of the time goes on CLI defaults, the stage-3 `--collection` flag and its tests.

## As carried out

- Done as proposed: the moves, the conflict-log split and relabel, path helpers on `Collection`, collection-derived defaults, `--collection` on the stage-3 commands and `ocr-eval`, the manifest, and the README.
- `conflict_labels` stays in `review_sources.json` (the importer requires it); `transcript_prefix` and `exclude_index_suffixes` are gone.
- Index and raw-log filenames keep their `_1939` suffix; only their folders changed.
- New runs are named with `safe_model_name`, which turns `:` into `_`; the existing `qwen3.5-397b` run keeps its hyphen.
- Verified: review import gives the same item ids, counts, disputes and alternatives as before; regenerated eval reports are byte-identical apart from the renamed mistral label.
