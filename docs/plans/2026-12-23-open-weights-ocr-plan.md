# Plan: an open-weights OCR model for Tony Webb cuttings

## Context

The project transcribes scrapbook pages of cricket cuttings (1895: 247 pages; 1939: 77 pages) with hosted vision models, then reconciles three of them with an image referee. That works but depends on frontier or very large hosted models. The question is whether an open-weights model, stock or fine-tuned, can do the transcription accurately, and to know that from measurement, not impression.

Decisions you gave: answer the question first and build only if viable; 20–30 pages of hand-corrected transcription; rented GPU / HF Jobs; you may be able to get higher-resolution scans from ACS.

### What the existing work shows

- **Model quality on this material varies widely, and bad output looks good.** In the 8-model test on pages 62–63 (`reports/llm-indexing-report.md`), Gemini models made 1–2 errors, qwen3.5-397b and minimax-m3 4–5, and DeepSeek-OCR and gemma4 fabricated players. Only one model reproduced a printed compositor error instead of silently fixing the total.
- **That test ran every model on whole pages.** The conclusion "OCR-badged models are worse" has only been tested in the configuration where they are known to fail (see below).
- **There is no word-level ground truth.** The review desk has 0 saved decisions. `match_index_willis.csv` (377 entries, pages 1–61) and `noakes_1939.csv` (1,353 entries) verify what is on each page, so they can score the end result but not the transcribed text or figures.
- **There is a lot of usable machine evidence.** `reconcile_conflicts.jsonl` holds 5,657 disputes across both collections (2,586 settled by majority, 1,162 by referee, 608 novel referee readings, 1,313 unresolved), plus full transcripts from 3–4 model families per page.
- **Images are 1890×2700 px at most** (`config.py`, suffix `_5`). For multi-column newsprint that is small type; it may cap every model.

### What the sources and research show

- **Maria Antoniak's field note (June 2026):** broad leaderboards do not answer niche humanities questions; the useful infrastructure is running your own evaluation on your own data. It points to Daniel van Strien's `uv-scripts` (about 30 OCR models runnable on HF Jobs with one command) and `ocr-bench`.
- **FineBooks leaderboard (Aug 2026, board of 15 Dec):** on 2,165 expert-transcribed book pages, 1B-class open models reach 2–5% CER (chandra-ocr-2 2.1%, PaddleOCR-VL-1.8 2.4%; PaddleOCR-VL-1.6, the version this repo uses, 4.8% with a 6.5% loop rate). The authors say it does not cover newspapers or multi-column layouts and that scholarly transcription is "not quite yet". Its metrics are worth copying: CER, recall, over-extraction, loop rate.
- **NewsBench (15 dense newspaper pages, one maintainer, not peer-reviewed):** layout handling decides the result. On whole pages, OCR models and even a frontier model collapse (0.50–0.82); behind a region detector, 1B open recognisers score 0.96–0.97, level with frontier models on the same crops.
- **Fine-tuning evidence:** a few hundred pages can be enough (LightOnOCR-2 with QLoRA on 707 pages: 1.05% CER; BLN600 British newspapers: gains flattened after about 70 samples; fine-tuned Qwen3-VL-8B on Swedish newspapers: 1.93% CER). Freezing the vision encoder costs accuracy; input resolution matters a great deal.
- **Tables:** digits are not a special weakness of vision models; misplaced cells and silent substitution are. Arithmetic acceptance checks (column sums to printed total) are the proven remedy, which maps onto scorecards.

Most research figures came from search summaries, not primary papers; treat them as leads to confirm on our own pages.

### Working hypothesis

The gap seen so far is mostly a layout problem, not a recognition problem. A region detector plus a small open recogniser may already be close to frontier accuracy; fine-tuning then targets what remains (period type, surnames, scorecard conventions, literal fidelity).

## Approach

Four phases with a decision gate after each. The durable asset is the test set and harness, because base models will keep changing.

### Phase 0 — Gold test set and harness

1. **Pick 25 pages**, stratified: about 15 from 1895 and 10 from 1939; weighted to scorecards and averages tables; include pages 62–63, pages with `arithmetic_flags`, pages with many unresolved disputes, and 2–3 with handwriting or skewed cuttings.
2. **Correct them in the review desk** (`tonywebb review serve`), starting from the reconciled text and checking every line against the scan. Approved pages export to `approved_transcripts/`. These pages are never used for training.
3. **Mark cutting regions** on the gold pages (boxes plus reading order), so layout detection can be scored separately from recognition.
4. **Ask ACS for higher-resolution scans** of 5 gold pages.
5. **Build `tonywebb ocr-eval`** (new `tonywebb/ocr_eval.py`), reporting per model:
   - CER and WER after `reconcile.normalize_line`
   - scorecard-line exact match, and digit accuracy on score lines
   - surname accuracy
   - recall (dropped text), over-extraction, loop rate
   - printed-error fidelity: does the model reproduce known compositor errors
   - bootstrap confidence intervals over pages and over scorecard lines
6. **Downstream score:** run `extract-matches` on each candidate's transcripts and `evaluate` against Willis and Noakes.

### Phase 1 — Bake-off without training

Run on the 25 gold pages, each in two modes: whole page, and layout detection then per-region recognition.

| Group | Candidates |
|---|---|
| Open specialists (≈1B) | PaddleOCR-VL-1.8, GLM-OCR, LightOnOCR-3, MinerU2.5 |
| Open specialists (larger) | dots.mocr (3B), chandra-ocr-2 (reference only; restrictive licence) |
| Open general | Qwen3.5-9B, one very large open model (qwen3.5-397b, already run) |
| Classical | Tesseract 5, PP-OCRv6 |
| Frontier | Gemini 3.x Pro and Flash, plus the existing reconciled ensemble |

- Layout detectors to compare: PP-DocLayout (inside PaddleOCR-VL) and DocLayout-YOLO, scored against the gold regions.
- Run open models through `uv-scripts` on HF Jobs (pinned revisions); expected cost under $20.
- Resolution test: the 5 higher-resolution pages against their archive versions, best open and best frontier model.

**Gate A.**
- Best open region pipeline within the confidence interval of the frontier ensemble on scorecard-line accuracy: skip to Phase 3; fine-tuning becomes optional polish.
- Clear but moderate gap: go to Phase 2.
- Large gap even on crops and at higher resolution: stop. The answer is that frontier models are needed for now; keep the harness and rerun when new models appear.

### Phase 2 — Fine-tune

1. **Silver training set** (new `tonywebb/silver.py`) from the roughly 300 non-gold pages:
   - detect regions, crop them, and align each crop's draft text to the reconciled page text with `reconcile.align_to_reference`
   - keep only regions where every line was unanimous or majority-agreed across model families; drop regions touching unresolved or referee-novel disputes
   - expect a few thousand region samples
2. **Synthetic scorecards:** render scorecards and averages tables in period-style type with random names and figures, some with deliberately wrong totals, then degrade them. This gives exact labels and counters the tendency to "fix" arithmetic or guess plausible scores.
3. **Public data** for robustness: CHURRO-DS English print (CC BY-SA), NCSE test crops (CC BY). BLN600 for evaluation only (no-derivatives licence).
4. **Train two candidates** with LoRA, vision encoder unfrozen, highest supported input resolution, on one rented A100 (a few dollars per run):
   - PaddleOCR-VL-1.8 (region recogniser, Apache-2.0, official recipe)
   - LightOnOCR (best-documented fine-tuning path, Apache-2.0)
   - one run of Qwen3.5-9B as the "does size help" data point
5. **Ablations:** stock, silver only, silver plus synthetic. Score every checkpoint on the gold set, watching loop rate and over-extraction for regressions.

**Gate B.** Fine-tuning must improve scorecard-line accuracy beyond the confidence interval without raising loop or fabrication rates. If not, report that and stop training.

### Phase 3 — Open pipeline versus frontier pipeline

1. Add a `local` engine to `transcribe.py` (`_build_engine` already takes a uniform engine callable) that runs detector plus recogniser against a vLLM or HF endpoint, reusing the loop sanitiser in `paddle_ocr.py`.
2. Run two or three open models over both collections and feed them to the existing `reconcile` with an open referee, plus `arithmetic_flags` as an acceptance check.
3. Compare the open ensemble with the frontier ensemble on the gold set and on Willis/Noakes coverage.

### Phase 4 — Report and decide

Write up the answer with numbers and intervals: stock open, fine-tuned open, open ensemble, frontier single, frontier ensemble. Publishing a model or benchmark needs ACS permission for the images and is a separate decision.

## Risks and limitations

- **Gold set bias.** Correcting from reconciled frontier output favours those models. Mitigation: check every line against the scan, and settle all disputes by eye.
- **Small test set.** 25 pages gives tight intervals on scorecard lines (probably 1,000+) but loose ones on page-level and layout measures. Small differences will be reported as ties.
- **Silver labels cap the student.** Errors shared by all three teacher families are taught as truth. The synthetic set and gold evaluation are the only checks on this.
- **Resolution ceiling.** If type is illegible at 1890 px, no training fixes it. Phase 1 measures this before any training spend.
- **Fluent fabrication.** Fine-tuning on recurring local clubs and surnames can teach guessing from memory. The printed-error fidelity and synthetic random-name tests target this.
- **Layout on scrapbooks is untested.** Published layout results are for whole newspaper pages, not pasted cuttings at angles with handwriting. Handwritten annotations are out of scope.
- **Generalisation.** A model tuned on 1895 and 1939 may not transfer to other years' type; test on a third collection before relying on it.
- **Model churn.** The best base model will likely change within months, so the harness matters more than any one checkpoint.
- **Fine-tuning can make things worse.** Published attempts report repetition collapse and forgetting after LoRA, especially on Macs; hence rented GPUs and per-checkpoint gold scoring.
- **Licences.** Chandra, BLN600 and possibly MinerU and dots.mocr carry restrictions; confirm on the model cards before building on any of them.

## Effort and cost

- Your time: 25 pages of correction, roughly 15–20 hours, plus region marking.
- Compute: bake-off under $20; each fine-tuning run $5–20; whole programme likely under $150.

## Files

- New: `tonywebb/ocr_eval.py`, `tonywebb/regions.py` (detection and cropping), `tonywebb/silver.py`, `training/` (uv scripts for HF Jobs), matching tests in `tests/`.
- Changed: `tonywebb/transcribe.py` (`local` engine), `tonywebb/cli.py` (registration), `README.md`.
- Reused: `reconcile.normalize_line`, `reconcile.align_to_reference`, `reconcile.arithmetic_flags`, `paddle_ocr._collapse_repeats` / `_is_degenerate`, `images.fetch_image`, `evaluate.evaluate`, the review desk for gold correction.

## Verification

1. `uv run pytest` passes, including new tests for the metrics (known inputs with known CER, a looped output, a dropped innings).
2. Sanity check the harness: scoring the gold text against itself gives 0 errors; scoring `paddleocr-1895/` reproduces known errors such as page 4's "XL" for "XI".
3. Pages 62–63 rank the existing transcripts in the same order as the hand comparison in `reports/llm-indexing-report.md`.
4. Each gate decision is recorded with the table of scores and intervals that justified it.
5. End to end: `extract-matches` on the open pipeline's transcripts, then `evaluate` against Willis, compared with the best existing coverage (89.7%).

## Proposed gold pages (Phase 0)

Chosen from the reconcile logs and reconciled text; swap any of them, and add 2–3 pages you know have handwriting or skewed cuttings (not detectable from the text).

| Collection | Pages | Why |
|---|---|---|
| 1895 | 62, 63 | Already checked by hand; known printed arithmetic errors |
| 1895 | 17, 20, 119, 135, 240 | Most arithmetic flags: misread digits or compositor errors |
| 1895 | 74, 246 | Dense scorecards where the models disagreed most |
| 1895 | 50, 108, 194 | Dense scorecards with little disagreement (are agreed readings actually right?) |
| 1895 | 4 | Run-on innings format |
| 1895 | 32, 106 | Long prose, no scorecards |
| 1939 | 49, 60, 61 | Dense scorecards, most unresolved disputes |
| 1939 | 14, 25 | Dense scorecards, moderate disagreement |
| 1939 | 28, 51 | Scorecards with little disagreement |
| 1939 | 71, 75 | Arithmetic flags, tables without innings totals |
| 1939 | 17 | Long prose |

Score a run once pages are approved and exported:

```bash
uv run tonywebb review export
uv run tonywebb ocr-eval gemini-31-pp minimax-m3 paddleocr-vl-1.6 \
  --gold review/exports/<snapshot>/tw_newspaper_cuttings_1895/approved_transcripts
```
