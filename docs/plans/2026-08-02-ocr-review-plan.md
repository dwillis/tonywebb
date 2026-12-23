# `tonywebb reconcile` — multi-run OCR reconciliation with image referee

## Context

Manual comparison of 8 models on pages 62/63 (verified against scans) showed that even the best transcription models make single-line errors — a misread digit, a garbled surname, an occasionally dropped line — and that bad output looks plausible, so eyeball review doesn't scale. The fix: run 2–3 good models over the collection, auto-accept where they agree, and use the original page image as referee where they disagree. Errors are line-local and line order is stable across good models, so line-level alignment + targeted adjudication converts "review 247 pages" into "review a few flagged lines per page."

**User decisions (fixed):**
- Ensemble = 3 runs: `qwen3.5:397b/` (complete), `gemini-31-pp/` (running now), + a new **minimax-m3** run (family diversity: the two Geminis made an identical misread on page 62, so a third family matters for honest majorities).
- Referee = **gemini-3.5-flash** (near-best on this material, cheap, not an ensemble member).

## Key empirical constraints

- Runs wrap text differently: qwen emits one long line per paragraph; gemini wraps at printed column width (~60 chars). Alignment must treat "1 line in A == k concatenated lines in B" as agreement.
- Dot-leaders (`....`) and whitespace vary between runs — normalize before comparing.
- Printed innings totals sometimes genuinely disagree with the sum of scores (1895 compositor errors). NEVER auto-correct; literal transcription wins. Arithmetic checks are attention-flags only.
- Referee gets the whole page image (no line coordinates exist; no cropping) — batch all of a page's disputes into ONE vision call.

## Prerequisite (user or session, before/parallel with implementation)

```bash
uv run tonywebb transcribe --model minimax-m3:cloud --pages 1-247 --local-dir jpgs --output-dir minimax-m3
```
(exact model id per `llm models`; same shape as the gemini-31-pp run)

## Implementation

### New module `tonywebb/reconcile.py`

**Normalization & line prep**
- `normalize_line(line) -> str` — comparison key: fold unicode dashes/quotes, collapse dot-runs to a space, collapse whitespace, strip leader residue; ornament-only lines (`———`, `....`) → `""`. Case-sensitive (b/B in dismissals is a real difference).
- `split_content_lines(text) -> (content_lines, ornaments_with_positions)` — ornaments excluded from alignment, re-interleaved into output from the reference run.

**Alignment (net-new; nothing to reuse)**
- `align_to_reference(ref_content, other_content) -> list[Segment]` — `difflib.SequenceMatcher(autojunk=False)` over normalized keys, then a wrap-repair pass on each `replace` opcode: if joined keys match, reclassify as equal (the qwen-vs-gemini wrap case); greedy prefix/suffix peel otherwise; unsplittable cores stay one multi-line dispute. `delete`→`ref_only`, `insert`→`other_only`.
- `Segment(kind: equal|replace|ref_only|other_only, ref_span, other_lines)`.
- First CLI dir = reference run (document "best model first").

**Classification (`reconcile_page`, pure function, no I/O)**
- Overlay the 2 pairwise alignments onto reference positions; group contiguous disagreements into dispute regions (one region = one referee question).
- unanimous → accept; 2-of-3 majority → accept majority text, log dispute (`resolution="majority"`); otherwise conflict → referee. Insertions: both non-reference runs insert matching keys at same gap → accept insert (majority); one run inserts → conflict (`kind="missing_line"`).
- Degenerate guards: page missing from a run → reconcile with the rest (single-source pages copy through with a note); garbage run for a page (len < 200 or char-level `quick_ratio` vs ref < 0.5 — NOT a line-count test, wrap styles differ 3-4x) → drop that run for the page, note it.

**Data model**
- `Dispute(page, dispute_id, ref_line_start, kind, variants: dict[label,str], context_before/after, resolution, chosen, referee_reading, referee_unclear, confidence)`
- `PageReconciliation(page, ref_label, output_lines, disputes, notes, stats)`

**Referee (one vision call per page-with-conflicts)**
- `build_referee_prompt(page, disputes)` — batched: per dispute an id, 2 reference context lines each side, variants labeled neutrally "Version 1/2/3" (never model names). System prompt adapted from `transcribe.SYSTEM_PROMPT` plus: transcribe what is PRINTED even if arithmetic looks wrong; `[unclear]` if illegible; reading need not match any offered version; `ABSENT` for missing_line disputes not actually printed.
- Response schema: `{"disputes": [{"id": 1, "reading": "...", "confidence": "high"}]}` parsed via `llm_common.parse_json_object`; wrapped in `pipeline.call_with_retry`; raw logged via `pipeline.RawResponseLog` (`raw_responses_reconcile_<model>.jsonl`). Missing ids / unparseable → those disputes degrade to `unresolved` (never fail the page).
- `apply_referee`: verdict key-matches a variant → that variant's raw text (`referee`); novel non-empty reading → referee's text (`referee_novel`, always in report); `[unclear]`/missing → `unresolved`, reference reading retained.
- Precedence: unanimous > majority > referee > referee_novel > reference+unresolved. Majority is never re-adjudicated (keeps referee calls down; 2 independent models outrank 1).
- **No markers injected into output text** (downstream extract-matches feeds it to an LLM). Disputes fully recoverable from JSONL by (page, ref_line_start).

**Arithmetic attention-flags (v1, flag-only)**
- `arithmetic_flags(lines)` — detect innings blocks (≥6 consecutive score-pattern lines incl. an Extras line, then a total line within 2 lines), compare sum vs printed total, emit `ArithFlag(page, line_index, computed_sum, printed_total)` into a report section ("compositor error OR misread digit — check the scan"). This is the ONLY detector for correlated same-family errors (the E. Dyer case where both Geminis agreed). Never alters text, never triggers referee in v1.

**Outputs**
- Reconciled dir (default `reconciled/`), same `tw_newspaper_cuttings_1895_{N}.txt` naming — drop-in input for clean-transcriptions/extract-matches.
- `reconcile_conflicts.jsonl` — append-only, one record per page (notes, stats, disputes as dicts).
- `reconcile_report.md` — regenerated in full from the JSONL each run (dedupe latest-per-page): summary counts, unresolved disputes table, referee_novel table, arithmetic flags, page notes.

**CLI (`register_parser`/`run`, registered in cli.py imports + module tuple)**
```
tonywebb reconcile RUN_DIR [RUN_DIR ...]     # 2-3 dirs; first = reference
  --output-dir reconciled/
  --referee-model gemini/gemini-3.5-flash    # via new config.DEFAULT_RECONCILE_MODEL; warn if id shares family prefix with a run dir
  --no-referee                               # majority/flag only
  --pages 1,5-10                             # pipeline.parse_page_spec
  --local-dir jpgs/                          # images.fetch_image local-first
  --report reconcile_report.md
  --conflicts reconcile_conflicts.jsonl
  --dry-run                                  # align+classify+stats only; no writes, no referee
```
Flow: `llm_common.load_pages_from_dir` per dir → union of pages → resume by skipping existing non-empty output txts → per page reconcile → referee if needed (`images.fetch_image` + retry) → write txt + JSONL append → `RATE_LIMIT_DELAY` sleep only after referee calls → rebuild report.

### Tests `tests/test_reconcile.py` (plain pytest, tmp_path, fake models per tests/test_transcribe.py `_FakeModel`)

- normalize_line: dot leaders, `... 136`→`136`, ornaments→`""`, unicode folding.
- align_to_reference: identical; 1-long-line vs 4-wrapped-lines equal (page-62 case); same-with-one-word-diff → single replace; ref_only; other_only at correct gap.
- reconcile_page: unanimous; 2v1 majority; 3-way conflict; both-insert → added; one-inserts → conflict; N=2 any-diff → conflict; garbage-run drop; single-source copy-through.
- referee: parse clean/fenced JSON; missing id → absent; non-JSON raises; apply matches variant / novel / unclear / ABSENT.
- arithmetic_flags: mismatch flagged, match not, prose-with-numbers not (≥6-lines + Extras guard).
- CLI end-to-end with --no-referee on tmp dirs: outputs written, JSONL rows, resume skips, --dry-run writes nothing.

### Files
- `tonywebb/reconcile.py` (new)
- `tonywebb/cli.py` (2-line registration)
- `tonywebb/config.py` (DEFAULT_RECONCILE_MODEL)
- `tests/test_reconcile.py` (new)
- `README.md` (Stage 1c section)

### Deferred (documented, not built)
- Review HTML for unresolved disputes (two-pane zoomable image + variant picker; the JSONL is its designed input) + promote-style patch-back command.
- Crop-based adjudication (no line coordinates; whole-page referee is adequate).
- Referee-on-arithmetic-flags; weighted voting by model quality.

## Verification
1. `uv run pytest` green (new tests included).
2. Calibrate before spending tokens: `uv run tonywebb reconcile qwen3.5:397b gemini-31-pp minimax-m3 --no-referee --dry-run` → per-page dispute stats over all 247 pages (seconds, no cost).
3. Ground-truth check on the hand-verified pages: `--pages 62,63` with referee; confirm the reconciled output matches the manually-verified readings (Kelynack 9, Nunn 62, Quick 8, Gulval total 80, Donaldson 3, T. Letcher 3, Polglase, Roscorla ×2) and that the E. Dyer 0-vs-6 line appears in the arithmetic/conflict flags.
4. Full run; then `extract-matches --input reconciled/` and `evaluate` — expect coverage ≥ the best single run's 89.7%.
