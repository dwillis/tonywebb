# Collection Parameterization Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Let `tonywebb transcribe` and the extraction commands (`extract-matches`, `extract-stats`, `index-stats`, `index-scorecards`, `reconcile`) accept any Tony Webb collection URL — e.g. `https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html` — instead of being hardwired to the 1895 collection.

**Architecture:** Introduce a frozen `Collection` dataclass in `config.py` that owns everything currently hardcoded per-collection: slug, season year, image URL template, and per-page filename. Every collection-aware command gains a `--collection` flag (URL or slug) that defaults to the 1895 collection, so all existing invocations behave identically. Season-dependent prompt text and date logic (`1895` literals, holiday tables, `18950000` fallbacks) become functions of the collection's season. Page count for a new collection is auto-discovered by probing image URLs (verified: the archive returns 404 past the last page; 1939 has 77 pages).

**Tech Stack:** Python 3.12, argparse, requests, pytest. No new dependencies (Easter is computed with the standard 15-line Gregorian computus rather than adding `python-dateutil`).

**Verified facts about the archive (2026-08-07):**
- The 1939 collection uses the identical FlippingBook URL scheme: `{base}/files/assets/common/page-html5-substrates/page{NNNN}_5.jpg`.
- Page images 404 past the last page (1939: page 77 is the last; 78 returns 404 at every resolution suffix).
- `{base}/files/assets/html/workspace.js` has a `title` but **no page count** (`bookSize: 95` is a display size, identical for 1895 and 1939 — do not use it).

**Bug fixed by this plan:** the hardcoded 1895 Whit-Monday was 27 May, but Easter 1895 was 14 April, which puts Whit-Monday at 3 June (Whit-Tuesday at 4 June). Good Friday, Easter Monday, and August Bank Holiday were already correct. Task 4 removes the hand-set 1895 override and computes every year — including 1895 — via the same Gregorian computus, so this bug is fixed rather than preserved. Any transcribed page with an explicit "27 May" or "28 May" date reference is unaffected (explicit dates always win over holiday-name resolution); only pages that say "on Whit-Monday"/"Whit-Tuesday" verbatim change from `18950527`/`18950528` to `18950603`/`18950604`.

**Scope guard (YAGNI):** downstream analysis commands (`evaluate`, `consensus`, `compare`, `build-browser`, `willis-compare`, `clubs`, `promote-reviewed`) stay 1895-only — they depend on 1895 ground truth (`match_index_willis.csv`) that doesn't exist for other collections. `config.COLLECTION_NAME` (the CSV `collection` column value) is the collection *family* name and stays the same for all years. Legacy aliases (`config.SEASON`, `config.page_url`, `indexing.KEY_1895_DATES`) are kept so untouched modules keep working.

---

### Task 1: `Collection` dataclass in config.py

**Files:**
- Modify: `tonywebb/config.py`
- Create: `tests/test_config.py`

**Step 1: Write the failing tests**

```python
"""Tests for config.Collection parsing and URL/filename generation."""

import pytest

from tonywebb.config import Collection, DEFAULT_COLLECTION


FULL_URL = "https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html"


def test_from_arg_full_url():
    c = Collection.from_arg(FULL_URL)
    assert c.slug == "tw_newspaper_cuttings_1939"
    assert c.season == "1939"


def test_from_arg_url_without_index_html():
    c = Collection.from_arg("https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/")
    assert c.slug == "tw_newspaper_cuttings_1939"


def test_from_arg_bare_slug():
    c = Collection.from_arg("tw_newspaper_cuttings_1939")
    assert c.season == "1939"


def test_from_arg_none_returns_default():
    assert Collection.from_arg(None) is DEFAULT_COLLECTION
    assert DEFAULT_COLLECTION.slug == "tw_newspaper_cuttings_1895"
    assert DEFAULT_COLLECTION.season == "1895"


def test_from_arg_rejects_unrelated_url():
    with pytest.raises(SystemExit):
        Collection.from_arg("https://example.com/whatever")


def test_from_arg_rejects_slug_without_year():
    with pytest.raises(SystemExit):
        Collection.from_arg("tw_newspaper_cuttings")


def test_page_url():
    c = Collection.from_arg(FULL_URL)
    assert c.page_url(3) == (
        "https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939"
        "/files/assets/common/page-html5-substrates/page0003_5.jpg"
    )


def test_page_filename():
    c = Collection.from_arg(FULL_URL)
    assert c.page_filename(3) == "tw_newspaper_cuttings_1939_3.txt"


def test_default_collection_page_url_matches_legacy():
    from tonywebb import config
    assert DEFAULT_COLLECTION.page_url(7) == config.page_url(7)
```

**Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_config.py -v`
Expected: FAIL with `ImportError: cannot import name 'Collection'`

**Step 3: Implement in config.py**

Add below the existing `BASE_JPG` block (keep `COLLECTION_NAME`, `SEASON`, `BASE_JPG`, and `page_url` exactly as they are — legacy modules import them):

```python
from dataclasses import dataclass

ARCHIVE_ROOT = "https://archive.acscricket.com/research/tw"

# Accepts a full collection URL (any path under the collection), a URL with a
# trailing slash, or a bare slug like "tw_newspaper_cuttings_1939".
_COLLECTION_ARG_RE = re.compile(
    r"^(?:https?://archive\.acscricket\.com/research/tw/)?"
    r"(?P<slug>tw_[a-z0-9_]+?)(?:/.*)?$"
)


@dataclass(frozen=True)
class Collection:
    """One Tony Webb FlippingBook collection (a single season's cuttings)."""

    slug: str    # e.g. "tw_newspaper_cuttings_1939"
    season: str  # e.g. "1939"

    @property
    def base_url(self) -> str:
        return f"{ARCHIVE_ROOT}/{self.slug}"

    def page_url(self, page_num: int) -> str:
        """Image URL for a page. Suffix _5 is the maximum resolution."""
        return (
            f"{self.base_url}/files/assets/common/page-html5-substrates/"
            f"page{page_num:04d}_5.jpg"
        )

    def page_filename(self, page_num: int) -> str:
        """Per-page transcription filename, e.g. tw_newspaper_cuttings_1939_3.txt."""
        return f"{self.slug}_{page_num}.txt"

    @classmethod
    def from_arg(cls, arg: str | None) -> "Collection":
        """Resolve a --collection value (URL or slug) to a Collection.

        None means the default 1895 collection, so every existing invocation
        keeps working unchanged.
        """
        if not arg:
            return DEFAULT_COLLECTION
        m = _COLLECTION_ARG_RE.match(arg.strip())
        if not m:
            raise SystemExit(
                f"Unrecognized collection {arg!r}. Expected a URL like "
                f"{ARCHIVE_ROOT}/tw_newspaper_cuttings_1939/index.html or a "
                f"slug like tw_newspaper_cuttings_1939."
            )
        slug = m.group("slug")
        year_m = re.search(r"(18|19|20)\d{2}", slug)
        if not year_m:
            raise SystemExit(
                f"Could not find a season year in collection slug {slug!r}."
            )
        return cls(slug=slug, season=year_m.group(0))


DEFAULT_COLLECTION = Collection(slug="tw_newspaper_cuttings_1895", season=SEASON)


def add_collection_arg(parser) -> None:
    """Attach the shared --collection flag to a subcommand parser."""
    parser.add_argument(
        "--collection",
        default=None,
        help="Collection URL or slug (e.g. "
             "https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html). "
             "Default: the 1895 collection.",
    )
```

**Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_config.py -v`
Expected: 9 PASS

**Step 5: Run the whole suite, then commit**

Run: `uv run pytest -q` — expected: all pass (nothing existing touched).

```bash
git add tonywebb/config.py tests/test_config.py
git commit -m "feat: add Collection dataclass for multi-collection support"
```

---

### Task 2: Collection-aware image fetching + page-count discovery

**Files:**
- Modify: `tonywebb/images.py`
- Create: `tests/test_images.py`

**Step 1: Write the failing tests**

```python
"""Tests for collection-aware image fetching and page-count discovery."""

from unittest.mock import MagicMock

from tonywebb.config import Collection
from tonywebb.images import discover_page_count, fetch_image

C1939 = Collection(slug="tw_newspaper_cuttings_1939", season="1939")


def _session_with_pages(last_page: int):
    """Fake session: HEAD/GET return 200 up to last_page, 404 after."""
    session = MagicMock()

    def _resp(url):
        import re
        page = int(re.search(r"page(\d{4})_5\.jpg", url).group(1))
        resp = MagicMock()
        resp.status_code = 200 if page <= last_page else 404
        resp.ok = page <= last_page
        resp.content = b"jpgbytes"
        resp.headers = {"Content-Type": "image/jpeg"}
        resp.raise_for_status = MagicMock(
            side_effect=None if page <= last_page else Exception("404")
        )
        return resp

    session.head.side_effect = lambda url, **kw: _resp(url)
    session.get.side_effect = lambda url, **kw: _resp(url)
    return session


def test_fetch_image_uses_collection_url():
    session = _session_with_pages(77)
    fetch_image(3, collection=C1939, session=session)
    url = session.get.call_args[0][0]
    assert "tw_newspaper_cuttings_1939" in url
    assert "page0003_5.jpg" in url


def test_discover_page_count_77():
    assert discover_page_count(C1939, session=_session_with_pages(77)) == 77


def test_discover_page_count_1():
    assert discover_page_count(C1939, session=_session_with_pages(1)) == 1


def test_discover_page_count_247():
    assert discover_page_count(C1939, session=_session_with_pages(247)) == 247


def test_discover_page_count_empty_collection():
    import pytest
    with pytest.raises(SystemExit):
        discover_page_count(C1939, session=_session_with_pages(0))
```

**Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_images.py -v`
Expected: FAIL — `fetch_image` doesn't accept `collection`, `discover_page_count` doesn't exist.

**Step 3: Implement in images.py**

Change `fetch_image` to take a collection (default preserves current behavior) and add discovery:

```python
def fetch_image(
    page_num: int,
    local_dir: Path | None = None,
    session: requests.Session | None = None,
    collection: config.Collection = config.DEFAULT_COLLECTION,
) -> tuple[bytes, str]:
    ...
    resp = session.get(collection.page_url(page_num), timeout=(60, 120))
    ...


def _page_exists(collection, session, page_num: int) -> bool:
    resp = session.head(collection.page_url(page_num), timeout=(30, 60))
    return resp.status_code == 200


def discover_page_count(
    collection: config.Collection, session: requests.Session | None = None
) -> int:
    """Find the collection's page count by probing image URLs.

    The archive returns 404 past the last page, so gallop upward (1, 2, 4, …)
    to bracket the last page, then binary-search inside the bracket.
    ~2*log2(n) HEAD requests (about 16 for a 250-page collection).
    """
    session = session or new_session()
    if not _page_exists(collection, session, 1):
        raise SystemExit(
            f"No pages found for {collection.slug} — is the collection URL right?"
        )
    lo, hi = 1, 2
    while _page_exists(collection, session, hi):
        lo, hi = hi, hi * 2
    # invariant: page lo exists, page hi does not
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _page_exists(collection, session, mid):
            lo = mid
        else:
            hi = mid
    return lo
```

(The local-file branch of `fetch_image` is unchanged — local JPGs are named `page{NNNN}_5.jpg` regardless of collection.)

**Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_images.py -v` — expected: 5 PASS.

**Step 5: Full suite + commit**

Run: `uv run pytest -q` — all pass.

```bash
git add tonywebb/images.py tests/test_images.py
git commit -m "feat: collection-aware image fetching and page-count discovery"
```

---

### Task 3: Collection-aware transcribe

**Files:**
- Modify: `tonywebb/transcribe.py`
- Test: `tests/test_transcribe.py` (extend existing)

**Step 1: Write the failing tests** (append to `tests/test_transcribe.py`)

```python
def test_transcribe_parser_accepts_collection_url():
    from tonywebb.cli import build_parser
    args = build_parser().parse_args([
        "transcribe",
        "--collection",
        "https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html",
        "--pages", "1",
    ])
    assert args.collection.endswith("1939/index.html")


def test_user_prompt_mentions_collection_season():
    from tonywebb.transcribe import build_user_prompt
    prompt = build_user_prompt(page_num=3, season="1939")
    assert "1939" in prompt
    assert "1895" not in prompt
```

**Step 2: Run to verify failure**

Run: `uv run pytest tests/test_transcribe.py -v`
Expected: FAIL — no `--collection` flag; `build_user_prompt` doesn't exist (the prompt is built inline in `transcribe_page`).

**Step 3: Implement**

In `tonywebb/transcribe.py`:

1. Extract the inline user prompt from `transcribe_page` (lines 48–84) into a module-level `build_user_prompt(page_num: int, season: str = config.SEASON) -> str`, replacing the literal `(1895)` in its first sentence with `({season})`. `transcribe_page` gains a `season` keyword and calls the builder. The reading-order/scorecard instructions are season-independent — leave them verbatim.
2. `register_parser`: call `config.add_collection_arg(p)` and change `--end-page` default from `61` to `None` with help text: `"Last page (default: auto-detected from the archive)"`.
3. `run(args)`:

```python
def run(args) -> None:
    collection = config.Collection.from_arg(args.collection)
    local_dir = Path(args.local_dir) if args.local_dir else None
    session = new_session()
    page_filter = parse_page_spec(args.pages)
    if page_filter:
        page_nums = sorted(page_filter)
    else:
        end_page = args.end_page
        if end_page is None:
            end_page = discover_page_count(collection, session=session)
            print(f"{collection.slug}: {end_page} pages")
        page_nums = list(range(args.start_page, end_page + 1))

    model = llm.get_model(args.model)

    if args.output is not None:
        _run_concatenated(model, page_nums, local_dir, session, args.output, collection)
    else:
        default_dir = (
            args.model if collection == config.DEFAULT_COLLECTION
            else f"{args.model}-{collection.season}"
        )
        _run_bulk(model, page_nums, local_dir, session, args.output_dir or default_dir, collection)
```

4. `_run_bulk` / `_run_concatenated` take `collection`, use `collection.page_filename(page_num)` for the output file, and pass `collection=collection` to `fetch_image` and `season=collection.season` to the transcription call.
5. Update the module docstring's output-path line to `{output_dir}/{slug}_{page}.txt`.

**Behavior notes (deliberate):**
- `--end-page` previously defaulted to 61; a bare `tonywebb transcribe` now transcribes the whole collection (247 pages for 1895). The README already documents passing `--end-page` explicitly, and per-page resume makes a big default safe.
- Non-default collections write to `{model}-{season}/` by default so 1939 output never lands in an 1895 directory (`load_pages_from_dir` globs `*.txt`, so mixed dirs would corrupt extraction input).

**Step 4: Run tests**

Run: `uv run pytest tests/test_transcribe.py tests/test_cli.py -v` — expected: PASS.

**Step 5: Full suite + commit**

```bash
git add tonywebb/transcribe.py tests/test_transcribe.py
git commit -m "feat: transcribe any collection via --collection"
```

---

### Task 4: Season-parameterized holiday dates in normalize.py (and fix the 1895 Whit-Monday bug)

**Files:**
- Modify: `tonywebb/normalize.py`
- Test: `tests/test_normalize.py` (extend + fix existing)

**Step 1: Write the failing tests**

First, fix the three existing tests that assert the *wrong* 1895 Whit dates (this is the bug fix, not a new feature — they're currently green because they assert the bug):

```python
# tests/test_normalize.py — change these three assertions:

    def test_whit_monday(self):
        assert resolve_date_phrase("on Whit-Monday", date(1895, 6, 8)) == "18950603"

    def test_whit_tuesday(self):
        assert resolve_date_phrase("Whit Tuesday", date(1895, 6, 8)) == "18950604"

    def test_holiday_takes_priority_over_weekday(self):
        # Even if a weekday name also appears, an explicit holiday name wins.
        assert resolve_date_phrase("on Whit-Monday (a Monday)", date(1895, 6, 8)) == "18950603"
```

Then append new tests for the general mechanism:

```python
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
```

**Step 2: Run to verify failure**

Run: `uv run pytest tests/test_normalize.py -v`
Expected: the three edited tests FAIL against the current (buggy) code; the new `TestHolidayDates` tests FAIL with `ImportError` (`holiday_dates` doesn't exist yet).

**Step 3: Implement**

In `tonywebb/normalize.py`, delete `_HOLIDAY_DATES_1895` entirely and replace it with a computed lookup used uniformly for every year:

```python
def _easter(year: int) -> date:
    """Gregorian Easter Sunday (Anonymous Gregorian computus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def holiday_dates(year: int) -> dict[str, tuple[int, int]]:
    """Movable-feast (month, day) lookup for a season, computed from Easter.

    Whit Monday/Tuesday = Easter + 50/51 days; the August Bank Holiday is
    the first Monday of August (the pre-1971 rule, correct for every season
    in this archive). Applies uniformly to 1895 too — the collection's
    original hand-set table had Whit-Monday wrong (27 May; should be 3 June,
    since Easter 1895 was 14 April). Good Friday/Easter Monday/August Bank
    Holiday were already right and are unchanged by this computation.
    """
    e = _easter(year)
    whit_mon = e + timedelta(days=50)
    whit_tue = e + timedelta(days=51)
    good_fri = e - timedelta(days=2)
    easter_mon = e + timedelta(days=1)
    aug = date(year, 8, 1)
    aug += timedelta(days=(0 - aug.weekday()) % 7)
    return {
        "whit monday": (whit_mon.month, whit_mon.day),
        "whit-monday": (whit_mon.month, whit_mon.day),
        "whit tuesday": (whit_tue.month, whit_tue.day),
        "whit-tuesday": (whit_tue.month, whit_tue.day),
        "good friday": (good_fri.month, good_fri.day),
        "easter monday": (easter_mon.month, easter_mon.day),
        "august bank holiday": (aug.month, aug.day),
        "bank holiday": (aug.month, aug.day),
    }
```

In `resolve_date_phrase`, replace the `_HOLIDAY_DATES_1895.items()` loop with `holiday_dates(year).items()`. The `year: int = 1895` parameter already exists — no signature change. Update the docstring's "named 1895 holidays" to "named holidays for the season".

**Step 4: Run tests**

Run: `uv run pytest tests/test_normalize.py -v` — all pass, including the three corrected assertions.

**Step 5: Fix the one other 1895-Whit-Monday literal outside normalize.py**

`tonywebb/extract_matches.py:209` has a worked example teaching the model the *fallback* `"date"` field's expected value for a Whit-Monday match — currently `"date": "18950527"`. Change it to `"date": "18950603"` so the example stays internally consistent with the corrected holiday table. (`tests/test_extract_matches.py:166` uses `"18950601"` for an unrelated "model's own guess is wrong" scenario — that's an intentionally-wrong illustrative value, not tied to the holiday table, and does not need to change. The many `"18950527"` values in `tests/test_clubs.py`, `tests/test_evaluate.py`, `tests/test_consensus.py`, `tests/test_promote_reviewed.py`, `tests/test_willis_compare.py`, `tests/test_build_browser.py`, and `tests/fixtures/willis_sample.csv` are arbitrary placeholder dates for match rows unrelated to Whit-Monday resolution — leave them alone.)

**Step 6: Full suite + commit**

```bash
uv run pytest -q
git add tonywebb/normalize.py tonywebb/extract_matches.py tests/test_normalize.py
git commit -m "fix: correct 1895 Whit-Monday date and compute holidays for any season"
```

---

### Task 5: Season threading through indexing.py

**Files:**
- Modify: `tonywebb/indexing.py`
- Test: `tests/test_indexing.py` (extend existing)

**Step 1: Write the failing tests** (append)

```python
def test_key_dates_block_1939():
    from tonywebb.indexing import key_dates_block
    block = key_dates_block("1939")
    assert "29 May 1939" in block       # Whit-Monday
    assert "7 August 1939" in block     # August Bank Holiday


def test_key_dates_block_1895_uses_corrected_whit_monday():
    # KEY_1895_DATES is now generated from the fixed holiday_dates() (Task 4),
    # so it reflects 3 June, not the old hardcoded (and wrong) 27 May.
    from tonywebb.indexing import KEY_1895_DATES, key_dates_block
    assert key_dates_block("1895") == KEY_1895_DATES
    assert "3 June 1895" in KEY_1895_DATES
    assert "27 May 1895" not in KEY_1895_DATES


def test_normalize_and_dedup_season_floor():
    # An entry with no resolvable date floors to {season}0000.
    from tonywebb.indexing import normalize_and_dedup
    entries = [{"matchup": "Luton v Leighton", "content_type": "match information",
                "date": "", "date_phrase": ""}]
    out, _ = normalize_and_dedup(entries, page_num=1, publication_date=None, season="1939")
    assert out[0]["date"] == "19390000"
```

(The real function is `normalize_and_dedup(entries, page_num, allowed_types=None, registry=None, publication_date=None)` — add `season: str = config.SEASON` as a new trailing keyword-only-in-practice param; every existing call site already uses keyword args for everything after `page_num`, so this is additive.)

**Step 2: Run to verify failure**

Run: `uv run pytest tests/test_indexing.py -v`
Expected: FAIL — `key_dates_block` doesn't exist; `normalize_and_dedup` has no `season` param.

**Step 3: Implement**

In `tonywebb/indexing.py`:

1. Replace the `KEY_1895_DATES` literal with a generator (keeping the legacy name as an alias):

```python
def key_dates_block(season: str) -> str:
    """KEY DATES prompt block for a season, from normalize.holiday_dates()."""
    year = int(season)
    d = holiday_dates(year)

    def fmt(key):
        month, day = d[key]
        return date(year, month, day).strftime("%-d %B %Y")

    return f"""KEY {season} DATES (for resolving historical date references):
- Whit-Monday (Bank Holiday): {fmt("whit monday")}
- Whit-Tuesday: {fmt("whit tuesday")}
- Good Friday: {fmt("good friday")}
- Easter Monday: {fmt("easter monday")}
- August Bank Holiday: {fmt("august bank holiday")}
When the text says "Whit-Monday", "Bank Holiday", etc., use these dates.
The PUBLICATION DATE is NOT the match date — matches are typically
reported days after they were played."""


KEY_1895_DATES = key_dates_block("1895")
```

   Note: `holiday_dates()` (Task 4) now computes 1895 the same way as every other year, so `KEY_1895_DATES` reflects the corrected 3 June Whit-Monday. `%-d` is fine on macOS/Linux (this repo is darwin).

2. `normalize_and_dedup(entries, page_num, allowed_types=None, registry=None, publication_date=None)` (defined around `tonywebb/indexing.py:88`): add a new trailing parameter `season: str = config.SEASON`. Inside its body (around lines 120-140):
   - `resolved = resolve_date_phrase(entry.get("date_phrase"), publication_date)` → `resolved = resolve_date_phrase(entry.get("date_phrase"), publication_date, year=int(season))`
   - `date = f"{config.SEASON}0000"` → `date = f"{season}0000"`
   - Update the nearby comment "The whole collection is 1895" → "The collection is a single season".

3. `run_index_extraction(args, ...)` (around `tonywebb/indexing.py:316`): resolve `collection = config.Collection.from_arg(getattr(args, "collection", None))` near the top of the function (after `input_path` handling, before `csv_path`/`raw_log_path` are computed). Pass `season=collection.season` into the `normalize_and_dedup(...)` call inside `on_result` (around line 423). Make the default output CSV name season-suffixed for non-default collections: where `csv_path = Path(args.output) if args.output else Path(f"{csv_prefix}_{safe_model}.csv")`, change the else-branch to `Path(f"{csv_prefix}_{safe_model}.csv")` when `collection == config.DEFAULT_COLLECTION` else `Path(f"{csv_prefix}_{safe_model}_{collection.season}.csv")`; apply the same season-suffix rule to `raw_log_path`. This prevents a 1939 run from silently overwriting `match_index_{model}.csv` from 1895. **Use `==`/`!=`, not `is`/`is not`** — `Collection.from_arg()` can construct a new object equal-but-not-identical to `DEFAULT_COLLECTION` (e.g. when a user explicitly passes `--collection tw_newspaper_cuttings_1895`), and an identity check would wrongly season-suffix that case (this exact mistake was caught by code review in Task 3 — `collection` is a frozen dataclass, so `==` is well-defined and is what belongs here).

4. `key_dates_block` needs `date` from `datetime` and `holiday_dates` from `.normalize` — add `from datetime import date` and add `holiday_dates` to the existing `from .normalize import (...)` block at the top of `tonywebb/indexing.py`.

**Step 4: Run tests**

Run: `uv run pytest tests/test_indexing.py -v` — expected: PASS.

**Step 5: Full suite + commit**

```bash
git add tonywebb/indexing.py tests/test_indexing.py
git commit -m "feat: thread season through indexing date logic and output naming"
```

---

### Task 6: Collection flag + season-parameterized prompts in the four extraction commands

**Files:**
- Modify: `tonywebb/extract_matches.py`, `tonywebb/index_stats.py`, `tonywebb/index_scorecards.py`, `tonywebb/extract_stats.py`
- Test: extend `tests/test_extract_matches.py`, `tests/test_index_stats.py`, `tests/test_index_scorecards.py`, `tests/test_extract_stats.py`

Do these one file at a time (test → fail → implement → pass → commit each), same pattern for all four:

**Step 1 (per file): Write the failing test** — example for extract_matches:

```python
def test_build_user_prompt_season_1939():
    from tonywebb.extract_matches import build_user_prompt
    prompt = build_user_prompt(1, "SOME PAGE TEXT", season="1939")
    assert "cuttings (1939)" in prompt
    assert "19390800" in prompt        # month-known example
    assert "19390000" in prompt        # year-only floor
    assert "18950800" not in prompt


def test_parser_accepts_collection():
    from tonywebb.cli import build_parser
    args = build_parser().parse_args(["extract-matches", "--collection",
                                      "tw_newspaper_cuttings_1939"])
    assert args.collection == "tw_newspaper_cuttings_1939"
```

**Step 2: Run** `uv run pytest tests/test_extract_matches.py -k "1939 or collection" -v` — FAIL.

**Step 3: Implement** — in each file:

1. `build_user_prompt(...)` gains `season: str = config.SEASON`. Inside the f-string, replace every season literal:
   - `(1895)` → `({season})`
   - `"18950800"` → `"{season}0800"`, `"18950000"` → `"{season}0000"`
   - "The whole collection is 1895, so the year is ALWAYS known" → "The whole collection is {season}, …"
   - The worked example in extract_matches (`"on Whit-Monday", "date": "18950603"` — corrected in Task 4 — and `"on Friday", "date": "18950607"`) is illustrative, not looked up — replace the year digits with `{season}` (`"{season}0603"`, `"{season}0607"`); index_scorecards' `"18950616"` example likewise.
   - Dated-roundup note (`extract_matches.py:272`, `"18950914"`) → `"{season}0914"`.
   - `{KEY_1895_DATES}` (index_stats) and wherever the other prompts embed the key-dates block → `{key_dates_block(season)}`.
2. `register_parser`: add `config.add_collection_arg(p)`.
3. `run(args)` / the `extract_entries` wiring: `run_index_extraction` already receives `args` (Task 5 reads `args.collection` from it), so the only change is making the `prompt_builder` season-aware: pass `prompt_builder=lambda n, t: build_user_prompt(n, t, season=collection.season)` — or cleaner, have `run_index_extraction` accept `prompt_builder: Callable[[int, str, str], str]` — pick whichever touches fewer call sites (the lambda; the three index commands each build their own `run`).
4. `extract_stats.py` is not on `run_index_extraction` — it has its own `run`. Add the flag, resolve `collection`, pass `season` to its prompt builder, and replace the `config.SEASON` / `config.COLLECTION_NAME` literals in its output rows (`extract_stats.py:170,319-320,354-355`) with `collection.season` (COLLECTION_NAME stays global per scope guard). Season-suffix its default output filename for non-default collections, same rule as Task 5.

**Step 4: Run** the file's tests — PASS. Also `uv run pytest -q` after each file.

**Step 5: Commit per file**, e.g.:

```bash
git commit -m "feat: extract-matches accepts --collection"
git commit -m "feat: index-stats accepts --collection"
git commit -m "feat: index-scorecards accepts --collection"
git commit -m "feat: extract-stats accepts --collection"
```

---

### Task 7: Reconcile output filenames + prompt

**Files:**
- Modify: `tonywebb/reconcile.py` (lines 1009, 1289, plus its `register_parser`/`run`)
- Test: `tests/test_reconcile.py` (extend)

**Step 1: Failing test**

```python
def test_reconcile_output_filename_uses_collection_slug(tmp_path):
    # Exercise the out_file naming path with a 1939 collection and assert the
    # written filename is tw_newspaper_cuttings_1939_{page}.txt.
    # (Wire through whatever seam test_reconcile.py already uses for the
    # output-writing step — follow the existing test style in that file.)
    ...
```

**Step 2: Run** `uv run pytest tests/test_reconcile.py -v` — FAIL.

**Step 3: Implement**

- `register_parser`: `config.add_collection_arg(p)`.
- `run`: resolve `collection = config.Collection.from_arg(args.collection)` and thread it to the two sites:
  - `reconcile.py:1289`: `out_file = out_dir / f"tw_newspaper_cuttings_1895_{page}.txt"` → `out_file = out_dir / collection.page_filename(page)`
  - `reconcile.py:1009`: `"cricket newspaper cuttings (1895)"` → `f"cricket newspaper cuttings ({collection.season})"`
  - Reconcile's image referee fetches page images — pass `collection=collection` to its `fetch_image` call(s).

**Step 4–5: Run tests, full suite, commit**

```bash
git commit -m "feat: reconcile accepts --collection"
```

---

### Task 8: README + end-to-end smoke test

**Files:**
- Modify: `README.md`

**Step 1: Document the flag** — add to the Overview and to the transcribe/extract sections:

```bash
# Transcribe the 1939 collection (page count auto-detected: 77 pages)
uv run tonywebb transcribe --model claude-sonnet-4.6 \
  --collection https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html

# Extract its match index
uv run tonywebb extract-matches --collection tw_newspaper_cuttings_1939 \
  -i claude-sonnet-4.6-1939/
```

Note the two default changes: bare `transcribe` now covers the whole collection (was `--end-page 61`), and non-default collections write to `{model}-{season}/` and `match_index_{model}_{season}.csv`.

**Step 2: Live smoke test (one page, cheap)**

```bash
uv run tonywebb transcribe --collection tw_newspaper_cuttings_1939 --pages 1 --model <cheap-vision-model>
```

Expected: creates `<model>-1939/tw_newspaper_cuttings_1939_1.txt` with plausible 1939 cuttings text. Then:

```bash
uv run tonywebb extract-matches --collection tw_newspaper_cuttings_1939 -i <model>-1939/ --pages 1
```

Expected: `match_index_<model>_1939.csv` rows with dates starting `1939`.

**Step 3: Full suite + commit**

```bash
uv run pytest -q
git add README.md
git commit -m "docs: document --collection flag"
```

---

## Open questions for Derek (do not block implementation)

1. **`collection` CSV column for non-1895 collections**: currently stays "Tony Webb minor counties collection" for all years. If ACS wants per-year values (the archive titles them e.g. "Tony Webb Minor Counties Collection: Newspaper Cuttings 1939"), that's a one-line change in the scope guard.
2. **1939-specific date conventions**: `KEY_1895_DATES`-style holiday hints now generate per-year, but the Friday/Saturday weekend-results heuristic in `normalize_entries` was tuned on 1895 papers — worth spot-checking against 1939 pages before a full run.
3. **Impact of the 1895 Whit-Monday fix on existing indexed data**: any already-extracted 1895 entry whose date came from resolving "Whit-Monday"/"Whit-Tuesday" (rather than an explicit date in the text) will shift from 27/28 May to 3/4 June on the next extraction run. Worth grepping existing `match_index_*.csv` / `reconciled/` output for `18950527`/`18950528` to see how many rows are affected before treating this as done.
