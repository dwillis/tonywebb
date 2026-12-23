"""Score transcription runs against hand-corrected (gold) page transcriptions.

``evaluate`` scores an *index* against Willis; this scores the *text* itself.
It answers "how accurately did this model read the page", which is the
question that decides whether an open-weights OCR model can replace the
frontier ones (see ``docs/plans/2026-12-23-open-weights-ocr-plan.md``).

Every metric is computed on text normalized with ``reconcile.normalize_line``
(dashes/quotes folded, dot-leaders and whitespace collapsed, ornaments
dropped), so models are not penalised for line-wrap or leader style.

Metrics, per run:

* **CER / WER** -- edit distance over the flattened page, order-sensitive.
* **Recall / over-extraction** -- order-insensitive token overlap: share of
  gold tokens the run produced, and share of the run's tokens not in the gold.
  Read these alongside CER: a run that reads every cutting correctly but in a
  different order has a poor CER and a good recall.
* **Score items** -- every figure in the gold text with the words leading up
  to it ("J. Smith b Oats 9"), classified as exact, figure-correct (name or
  punctuation differs, figure right), figure-wrong, or missing. Independent of
  line layout. This is the scorecard measure.
* **Loop rate** -- pages where the run fell into a repetition loop.
* **Printed-error fidelity** -- of the innings whose printed total disagrees
  with the printed scores in the gold text, how many the run reproduced
  instead of silently correcting.
"""

from __future__ import annotations

import random
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from . import config

from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein

from .llm_common import load_pages_from_dir
from .pipeline import parse_page_spec
from .reconcile import arithmetic_flags, normalize_line

BOOTSTRAP_SAMPLES = 1000
BOOTSTRAP_SEED = 1895
# A gold score item pairs with a run's item when their text (figure removed)
# is at least this similar; below it the item counts as missing.
ITEM_PAIR_THRESHOLD = 80.0

# ── Normalization ────────────────────────────────────────────────────────────


def normalized_lines(text: str) -> list[str]:
    """Non-empty comparison keys for each line of a page."""
    return [key for key in (normalize_line(line) for line in text.splitlines()) if key]


def flatten(text: str) -> str:
    """One normalized string for the whole page (line breaks become spaces)."""
    return " ".join(normalized_lines(text))


# ── Score items ──────────────────────────────────────────────────────────────

# Words of preceding text kept as an item's identity ("T. D. White, c Badcock, b Hosking").
CONTEXT_WORDS = 10
_NUMBER = re.compile(r"\d+(?:[.,/\-]\d+)*")
_EDGE_PUNCT = ".,:;()[]|*\"'"
_PUNCT = re.compile(r"[^\w\s]")


@dataclass(frozen=True)
class ScoreItem:
    key: str         # context words + figure, as printed (normalized)
    loose: str       # context words, lower-cased, punctuation removed
    figure: str      # the run of numbers ("9", or "9 196 21.77" for an averages row)
    truncated: bool  # more text preceded the kept context (prose ran into this item)


def score_items(text: str) -> list[ScoreItem]:
    """Every figure on the page with the words that lead up to it.

    The page is read as one stream of words, so the result does not depend on
    how a model wrapped lines or whether it put an innings on one line or
    eleven. A run of numbers closes an item; a semicolon separates items in
    run-on innings. Figures in prose ("an innings of 62", "June 12") are items
    too: a misread date is as much an error as a misread score.
    """
    items: list[ScoreItem] = []
    words: list[str] = []
    numbers: list[str] = []

    def close() -> None:
        if numbers and any(c.isalpha() for w in words for c in w):
            context = words[-CONTEXT_WORDS:]
            loose = re.sub(r"\s+", " ", _PUNCT.sub(" ", " ".join(context)).lower()).strip()
            items.append(ScoreItem(
                " ".join(context + numbers), loose, " ".join(numbers), len(words) > CONTEXT_WORDS
            ))
        if numbers:
            words.clear()
        numbers.clear()

    for token in flatten(text).replace(";", " ; ").split():
        if token == ";":
            close()
            words.clear()
            continue
        core = token.strip(_EDGE_PUNCT)
        if core and _NUMBER.fullmatch(core):
            numbers.append(core)
        else:
            if numbers:
                close()
            words.append(token)
    close()
    return items


@dataclass
class ItemTally:
    exact: int = 0
    figure_correct: int = 0   # paired, figure right, text differs
    figure_wrong: int = 0     # paired, figure differs
    missing: int = 0          # no counterpart in the run
    wrong: list[tuple[str, str]] = field(default_factory=list)  # (gold, run) for the report

    @property
    def total(self) -> int:
        return self.exact + self.figure_correct + self.figure_wrong + self.missing

    @property
    def figures_right(self) -> int:
        return self.exact + self.figure_correct

    def outcomes(self) -> list[int]:
        """One 1/0 per gold item (figure right or not), for bootstrapping."""
        return [1] * self.figures_right + [0] * (self.figure_wrong + self.missing)

    def add(self, other: "ItemTally") -> None:
        self.exact += other.exact
        self.figure_correct += other.figure_correct
        self.figure_wrong += other.figure_wrong
        self.missing += other.missing
        self.wrong.extend(other.wrong)


def compare_items(gold: list[ScoreItem], run: list[ScoreItem]) -> ItemTally:
    """Classify every gold score item against the run's items (each used once)."""
    tally = ItemTally()
    available = Counter(item.key for item in run)
    unmatched_gold = []
    for item in gold:
        if available[item.key] > 0:
            available[item.key] -= 1
            tally.exact += 1
        else:
            unmatched_gold.append(item)

    # Run items not consumed by an exact match are candidates for pairing.
    pool: list[ScoreItem] = []
    remaining = Counter(available)
    for item in run:
        if remaining[item.key] > 0:
            remaining[item.key] -= 1
            pool.append(item)

    for item in unmatched_gold:
        best_idx, best_score = None, ITEM_PAIR_THRESHOLD
        for idx, candidate in enumerate(pool):
            score = fuzz.ratio(item.loose, candidate.loose)
            # Prefer a same-figure candidate when two are equally similar.
            if score > best_score or (
                score == best_score and best_idx is not None
                and candidate.figure == item.figure and pool[best_idx].figure != item.figure
            ):
                best_idx, best_score = idx, score
        if best_idx is None:
            tally.missing += 1
            continue
        candidate = pool.pop(best_idx)
        if candidate.figure == item.figure:
            tally.figure_correct += 1
        else:
            tally.figure_wrong += 1
            tally.wrong.append((item.key, candidate.key))
    return tally


# ── Printed arithmetic errors ────────────────────────────────────────────────


def printed_errors(text: str, page: int = 0) -> list[tuple[int, int]]:
    """(sum of scores, printed total) for each innings where the two disagree.

    Uses ``reconcile.arithmetic_flags``, so it sees innings printed one score
    per line or as one semicolon-separated line. A run that lays an innings
    out differently (all on one line with no semicolons, or as a table) will
    not show the disagreement and counts as not having kept it. Used only to
    ask whether a run shows the same disagreement as the gold text, never to
    correct anything.
    """
    return [(f.computed_sum, f.printed_total) for f in arithmetic_flags(text.splitlines(), page)]


# ── Loops ────────────────────────────────────────────────────────────────────

_WORD_LOOP = re.compile(r"\b(\w+)(?:\W+\1\b){11,}")
_DOT_LOOP = re.compile(r"(?:\.[ \t]*){200,}")
LINE_LOOP_REPEATS = 5
LENGTH_LOOP_RATIO = 3.0


def is_looped(run_text: str, gold_text: str) -> bool:
    """True when the run shows a repetition loop on this page.

    Checked on the raw text, before any sanitizing: one word 12+ times in a
    row, one line 5+ times in a row, a wall of dot-leaders, or output more
    than three times the length of the gold page.
    """
    if _WORD_LOOP.search(run_text) or _DOT_LOOP.search(run_text):
        return True
    streak, previous = 0, None
    for line in normalized_lines(run_text):
        streak = streak + 1 if line == previous else 1
        previous = line
        if streak >= LINE_LOOP_REPEATS:
            return True
    gold_len = len(flatten(gold_text))
    return gold_len > 0 and len(flatten(run_text)) > LENGTH_LOOP_RATIO * gold_len


# ── Per-page and per-run results ─────────────────────────────────────────────


@dataclass
class PageScore:
    page: int
    ref_chars: int
    char_errors: int
    ref_words: int
    word_errors: int
    token_hits: int        # multiset overlap of gold and run tokens
    run_tokens: int
    items: ItemTally
    looped: bool
    missing: bool          # the run has no file for this page
    printed_errors: int    # innings in the gold whose total disagrees with the scores
    printed_errors_kept: int

    @property
    def cer(self) -> float:
        return self.char_errors / self.ref_chars if self.ref_chars else 0.0


def score_page(page: int, gold_text: str, run_text: str | None) -> PageScore:
    missing = run_text is None
    run_text = run_text or ""
    gold_flat, run_flat = flatten(gold_text), flatten(run_text)
    gold_words, run_words = gold_flat.split(), run_flat.split()
    hits = sum((Counter(gold_words) & Counter(run_words)).values())

    gold_errors = printed_errors(gold_text, page)
    run_errors = Counter(printed_errors(run_text, page))
    kept = 0
    for key in gold_errors:
        if run_errors[key] > 0:
            run_errors[key] -= 1
            kept += 1

    return PageScore(
        page=page,
        ref_chars=len(gold_flat),
        char_errors=Levenshtein.distance(gold_flat, run_flat),
        ref_words=len(gold_words),
        word_errors=Levenshtein.distance(gold_words, run_words),
        token_hits=hits,
        run_tokens=len(run_words),
        items=compare_items(score_items(gold_text), score_items(run_text)),
        looped=not missing and is_looped(run_text, gold_text),
        missing=missing,
        printed_errors=len(gold_errors),
        printed_errors_kept=kept,
    )


def _ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def _interval(values: list[float]) -> tuple[float, float]:
    values = sorted(values)
    lo = values[int(0.025 * (len(values) - 1))]
    hi = values[int(0.975 * (len(values) - 1))]
    return lo, hi


@dataclass
class RunScore:
    label: str
    pages: list[PageScore]

    def _sum(self, attr: str) -> int:
        return sum(getattr(p, attr) for p in self.pages)

    @property
    def cer(self) -> float | None:
        return _ratio(self._sum("char_errors"), self._sum("ref_chars"))

    @property
    def wer(self) -> float | None:
        return _ratio(self._sum("word_errors"), self._sum("ref_words"))

    @property
    def recall(self) -> float | None:
        return _ratio(self._sum("token_hits"), self._sum("ref_words"))

    @property
    def over_extraction(self) -> float | None:
        run_tokens = self._sum("run_tokens")
        return _ratio(run_tokens - self._sum("token_hits"), run_tokens)

    @property
    def items(self) -> ItemTally:
        total = ItemTally()
        for p in self.pages:
            total.add(p.items)
        return total

    @property
    def figure_accuracy(self) -> float | None:
        items = self.items
        return _ratio(items.figures_right, items.total)

    @property
    def exact_item_rate(self) -> float | None:
        items = self.items
        return _ratio(items.exact, items.total)

    @property
    def loop_rate(self) -> float | None:
        return _ratio(sum(p.looped for p in self.pages), len(self.pages))

    @property
    def missing_pages(self) -> list[int]:
        return [p.page for p in self.pages if p.missing]

    @property
    def printed_errors(self) -> tuple[int, int]:
        return self._sum("printed_errors_kept"), self._sum("printed_errors")

    def cer_interval(self, rng: random.Random) -> tuple[float, float] | None:
        """95% bootstrap interval for CER, resampling pages."""
        if len(self.pages) < 2 or not self._sum("ref_chars"):
            return None
        samples = []
        for _ in range(BOOTSTRAP_SAMPLES):
            draw = rng.choices(self.pages, k=len(self.pages))
            chars = sum(p.ref_chars for p in draw)
            if chars:
                samples.append(sum(p.char_errors for p in draw) / chars)
        return _interval(samples) if samples else None

    def figure_interval(self, rng: random.Random) -> tuple[float, float] | None:
        """95% bootstrap interval for figure accuracy, resampling score items."""
        outcomes = self.items.outcomes()
        if len(outcomes) < 2:
            return None
        samples = [
            sum(rng.choices(outcomes, k=len(outcomes))) / len(outcomes)
            for _ in range(BOOTSTRAP_SAMPLES)
        ]
        return _interval(samples)


def score_run(label: str, gold: dict[int, str], run: dict[int, str]) -> RunScore:
    """Score one run over every gold page; a page the run lacks scores as empty."""
    return RunScore(label, [score_page(page, text, run.get(page)) for page, text in sorted(gold.items())])


# ── Report ───────────────────────────────────────────────────────────────────


def _pct(value: float | None, digits: int = 1) -> str:
    return "n/a" if value is None else f"{value * 100:.{digits}f}%"


def _pct_interval(interval: tuple[float, float] | None) -> str:
    if interval is None:
        return "n/a"
    return f"{interval[0] * 100:.1f}–{interval[1] * 100:.1f}%"


def format_report(gold_label: str, gold: dict[int, str], runs: list[RunScore]) -> str:
    rng = random.Random(BOOTSTRAP_SEED)
    ranked = sorted(runs, key=lambda r: (-(r.figure_accuracy or 0.0), r.cer if r.cer is not None else 1.0))
    n_items = len([i for text in gold.values() for i in score_items(text)])
    lines = [
        f"# OCR evaluation against {gold_label}",
        "",
        f"Gold pages: {len(gold)} ({', '.join(str(p) for p in sorted(gold))}). "
        f"Gold score items: {n_items}.",
        "",
        "Ranked by figure accuracy. Intervals are 95% bootstrap ranges "
        "(CER over pages, figures over score items); overlapping ranges are a tie.",
        "",
        "## Leaderboard",
        "",
        "| Run | Figures right | Range | Items exact | CER | Range | WER | Recall | Over-extraction | Loop rate | Printed errors kept |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for run in ranked:
        kept, total = run.printed_errors
        lines.append(
            f"| {run.label} | {_pct(run.figure_accuracy)} | {_pct_interval(run.figure_interval(rng))} "
            f"| {_pct(run.exact_item_rate)} | {_pct(run.cer, 2)} | {_pct_interval(run.cer_interval(rng))} "
            f"| {_pct(run.wer)} | {_pct(run.recall)} | {_pct(run.over_extraction)} "
            f"| {_pct(run.loop_rate)} | {f'{kept}/{total}' if total else 'n/a'} |"
        )

    for run in ranked:
        items = run.items
        lines += ["", f"## {run.label}", ""]
        if run.missing_pages:
            lines += [
                "Pages with no transcription (scored as empty): "
                + ", ".join(str(p) for p in run.missing_pages) + ".",
                "",
            ]
        lines += [
            f"Score items: {items.exact} exact, {items.figure_correct} figure right with different text, "
            f"{items.figure_wrong} figure wrong, {items.missing} missing (of {items.total}).",
            "",
            "| Page | CER | Figures right | Looped |",
            "|---|---|---|---|",
        ]
        for p in run.pages:
            lines.append(
                f"| {p.page} | {_pct(p.cer, 2)} | {p.items.figures_right}/{p.items.total} "
                f"| {'yes' if p.looped else ''} |"
            )
        if items.wrong:
            lines += ["", "Wrong figures (gold → run):", ""]
            lines += [f"- `{gold_item}` → `{run_item}`" for gold_item, run_item in items.wrong]
    return "\n".join(lines) + "\n"


# ── CLI ──────────────────────────────────────────────────────────────────────


def register_parser(subparsers):
    p = subparsers.add_parser(
        "ocr-eval",
        help="Score transcription runs against hand-corrected gold transcriptions.",
        description=(
            "Score one or more transcription run directories against a directory of "
            "hand-corrected page transcriptions (e.g. a review export's approved_transcripts/). "
            "Reports CER/WER, token recall, over-extraction, scorecard-figure accuracy, "
            "loop rate and printed-error fidelity, with bootstrap ranges."
        ),
    )
    p.add_argument("run_dirs", nargs="+",
                   help="Runs to score, as directories or as run names under the collection's "
                        "transcripts/ folder")
    config.add_collection_arg(p)
    p.add_argument("--gold", type=Path, required=True, help="Directory of gold per-page .txt files")
    p.add_argument("--pages", default=None, help="Restrict to these gold pages, e.g. 1,5-10")
    p.add_argument("--output", "-o", type=Path, default=None,
                   help="Markdown report path (default: ocr_eval.md in the collection's eval/ folder)")
    p.set_defaults(func=run)
    return p


def run(args) -> None:
    collection = config.Collection.from_arg(getattr(args, "collection", None))
    gold = dict(load_pages_from_dir(args.gold))
    wanted = parse_page_spec(args.pages)
    if wanted is not None:
        gold = {page: text for page, text in gold.items() if page in wanted}
    gold = {page: text for page, text in gold.items() if text.strip()}
    if not gold:
        sys.exit(f"No gold pages found in {args.gold}")

    runs = []
    for run_arg in args.run_dirs:
        run_dir = collection.resolve_run_dir(str(run_arg))
        if not run_dir.is_dir():
            sys.exit(f"Not a directory: {run_dir}")
        runs.append(score_run(run_dir.name, gold, dict(load_pages_from_dir(run_dir))))

    report = format_report(args.gold.name, gold, runs)
    args.output = args.output or collection.eval_dir / "ocr_eval.md"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")

    print(f"Gold pages: {len(gold)}")
    for run_score in sorted(runs, key=lambda r: -(r.figure_accuracy or 0.0)):
        print(
            f"  {run_score.label:<28} figures {_pct(run_score.figure_accuracy):>6}  "
            f"CER {_pct(run_score.cer, 2):>7}  loop {_pct(run_score.loop_rate):>6}"
        )
    print(f"Report written to {args.output}")
