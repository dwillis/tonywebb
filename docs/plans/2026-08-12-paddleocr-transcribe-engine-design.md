# PaddleOCR as a transcribe engine

**Date:** 2026-08-12
**Status:** Approved, ready for implementation

## Goal

Let the `transcribe` command use [PaddleOCR](https://paddleocr.aistudio-app.com/)
as an alternative OCR engine to the vision-LLM path, selected via a new
`--engine` flag. The LLM path stays the default so every existing invocation is
unchanged.

## Motivation

A spike (1939 pages 10–12, compared against the `kimi-1939` transcripts) showed
PaddleOCR-VL-1.6 is competitive with the LLM on flowing prose, captures at least
as much text, and — being true OCR rather than generative — carries **no
hallucination risk**, which matters for a fidelity-focused index. Two structural
differences remain (see Out of scope).

## Surface

`transcribe --engine {llm,paddleocr}`, default `llm`. All existing flags
(`--pages`, `--collection`, `--local-dir`, `--output`/`-o`, `--output-dir`,
resume-skip, both bulk and concatenated modes) work identically for both
engines.

`--model` keeps its current meaning for the LLM engine. When
`--engine paddleocr`, `--model` names the PaddleOCR model, defaulting to
`PaddleOCR-VL-1.6`.

## Architecture

### Engine abstraction (refactor of `transcribe.py`)

Today the bulk/concatenated loops receive a `model` and call
`_transcribe_with_retry(model, …)` → `transcribe_page(model, …)`. Introduce an
**engine callable**:

```
engine(page_num: int, image_bytes: bytes, media_type: str, season: str) -> str
```

`run()` builds one of:

- **LLM engine** — a closure over `llm.get_model(name)` that calls the existing
  `transcribe_page`. Behavior byte-for-byte unchanged.
- **PaddleOCR engine** — a closure over a `requests.Session` + token that calls
  the new `transcribe_page_paddle(...)`.

`_transcribe_with_retry`, `_run_bulk`, `_run_concatenated` take `engine` instead
of `model`. The retry loop is unchanged: a failed PaddleOCR job re-submits, same
as an LLM failure (`TRANSCRIBE_RETRY_ATTEMPTS`, default 3).

### New module `tonywebb/paddle_ocr.py`

Mirrors the spike but uploads the image **bytes** (multipart) rather than a
`fileUrl`, so it works with `--local-dir` and does not depend on PaddleOCR's
servers reaching the archive:

- `submit_job(session, token, image_bytes, media_type, model) -> job_id`
- `poll_job(session, token, job_id, interval, timeout) -> jsonl_url`
  (raises on `failed` state or timeout)
- `text_from_jsonl(session, jsonl_url) -> str` — fetches the result and rebuilds
  the page text from the **layout blocks**, not the flattened markdown (see
  "Block reflow" below).
- `transcribe_page_paddle(session, token, page_num, image_bytes, media_type, model) -> str`
  orchestrates the three; raises if the result is empty.

### Block reflow (the wrapped-line fix)

PaddleOCR's flattened `markdown.text` breaks each physical newspaper column line
into its own blank-line-separated paragraph, so a single logical line (a team's
whole scorecard, a prose paragraph) is scattered across many fragments — and a
real block boundary looks identical to a mid-entry wrap (`\n\n` for both). A
text-only reflow cannot resolve that ambiguity: `Tempsford: … Davis 2.` (ends in
a score, but *continues*) and `Wootton v. Britannia Works.` (ends the same way,
but is *complete*) are indistinguishable from the text alone.

The raw result's `prunedResult.parsing_res_list` already carries the layout
model's segmentation: each team's scorecard is its own block, prose is its own
block, fixture lists come back as `reference_content` blocks, and column wraps
inside a block are single `\n`. So we rebuild the page from the blocks instead
of the markdown:

- `blocks_to_text(parsing_res_list) -> str` — pure function, the core of the
  reflow. Per block, keyed on `block_label`:
  - **`text`** and default: dewrap internal `\n` → space (one logical line per
    block); a trailing `-` before a wrap is preserved as `-\n` so the existing
    `clean-transcriptions` guarded-hyphen pass joins it later.
  - **`doc_title`/`header` → `#`, `paragraph_title` → `##`, `figure_title` →
    `###`**: dewrap, then add the markdown heading marker.
  - **`table`**: emit `block_content` (HTML) verbatim.
  - **`reference_content`**: keep internal line breaks (each `\n` is a distinct
    fixture, not a wrap).
  - Skip blocks whose content is blank.
- `build_page_text(layout_results) -> str` joins each result's `blocks_to_text`
  with a blank line.

This is deterministic and needs no re-guessing: the scorecards come out one
team per line, matching the LLM transcripts. The only residual imperfection is
that PaddleOCR occasionally mislabels a fixture list as `text` (it gets
dewrapped into a run-on), which is acceptable for that low-value content.

Because the block structure exists only in the API response — it is discarded
once the text is flattened and saved — this reflow must run **at transcribe
time**, inside the engine. Existing flattened `.txt` files cannot be perfectly
reflowed after the fact; a re-run is required to benefit.

### Config additions

- `PADDLEOCR_JOB_URL = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"`
- `PADDLEOCR_MODEL = "PaddleOCR-VL-1.6"`
- `PADDLEOCR_POLL_INTERVAL = 5.0`
- `PADDLEOCR_JOB_TIMEOUT = 600.0`
- `paddleocr_token()` — reads env var `PADDLEOCR_API_TOKEN`, exits with a clear
  message if unset. **The token is a secret and is never committed to the repo.**

## Data flow

1. `run()` resolves collection, page list, engine, and model name.
2. For each page: `fetch_image(...)` returns `(image_bytes, media_type)` (already
   shared with the LLM path).
3. `_transcribe_with_retry(engine, page_num, image_bytes, media_type, season)`.
4. PaddleOCR engine: submit bytes → poll to `done` → download JSONL → join
   Markdown → return.
5. Output written to `{slug}_{page}.txt` (extension unchanged so downstream
   commands keep finding the files; content is raw Markdown per the chosen
   output format). Default output dir follows the existing `{model}` /
   `{model}-{season}` pattern.

## Error handling

- Non-200 submit → `RuntimeError` with status + body, caught by the retry loop.
- `failed` job state → `RuntimeError` with the API's `errorMsg`.
- Poll timeout (`PADDLEOCR_JOB_TIMEOUT`) → `RuntimeError`.
- Empty markdown → raises so the retry loop can re-submit.
- Missing `PADDLEOCR_API_TOKEN` → `SystemExit` with instructions before any work
  starts.
- The existing `MIN_EXPECTED_CHARS` short-response warning still applies.

## Testing (TDD)

Mock a fake `requests.Session`:

- `submit_job` posts multipart correctly, returns `jobId`, raises on non-200.
- `poll_job` returns `jsonUrl` on `done`, raises on `failed`, loops on
  `running`, raises on timeout.
- `markdown_from_jsonl` concatenates multiple `layoutParsingResults`.
- `transcribe_page_paddle` end-to-end with mocks; empty result raises.
- `run()` with `--engine paddleocr` selects the paddle path and default model.
- Missing-token path exits.
- Existing transcribe tests still pass (LLM default resolves to `gpt-5.4`).

## Out of scope

Given the chosen "raw Markdown as-is" output: no stripping of the HTML `<table>`
scorecard blocks, and no reflowing of preserved newspaper column line-breaks. If
`extract-matches`/`reconcile` later choke on those, that is a follow-up. Making
PaddleOCR the *default* engine is likewise deferred until the downstream pipeline
is validated against Markdown — a one-line default flip plus a couple of test
edits when ready.
