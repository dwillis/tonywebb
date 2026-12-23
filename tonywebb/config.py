"""Shared configuration for the Tony Webb indexing toolkit."""

import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path

COLLECTION_NAME = "Tony Webb minor counties collection"
SEASON = "1895"
CLUBS_CSV_PATH = "clubs.csv"

# Everything generated or used as reference lives under data/<season>/.
DATA_ROOT = Path("data")
# Used when a collection's truth/ folder is empty.
DEFAULT_TRUTH_FILENAME = "match_index_willis.csv"

BASE_JPG = (
    "https://archive.acscricket.com/research/tw/"
    "tw_newspaper_cuttings_1895/files/assets/common/page-html5-substrates/"
    "page{page:04d}_5.jpg"
)


def page_url(page_num: int) -> str:
    """Return the image URL for a given page number. Suffix _5 is the maximum resolution."""
    return BASE_JPG.format(page=page_num)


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

    # ── Where this collection's files live ──────────────────────────────────

    @property
    def data_dir(self) -> Path:
        return DATA_ROOT / self.season

    @property
    def transcripts_dir(self) -> Path:
        """Parent of the per-run transcription directories."""
        return self.data_dir / "transcripts"

    def run_dir(self, run: str) -> Path:
        """Directory for one transcription run, named after the model."""
        return self.transcripts_dir / safe_model_name(run)

    def resolve_run_dir(self, arg: str) -> Path:
        """A run given as a path, or as a bare run name under transcripts/."""
        path = Path(arg)
        if path.is_dir():
            return path
        for candidate in (self.transcripts_dir / arg, self.run_dir(arg), self.data_dir / arg):
            if candidate.is_dir():
                return candidate
        return path

    @property
    def reconciled_dir(self) -> Path:
        return self.data_dir / "reconciled"

    @property
    def conflicts_path(self) -> Path:
        return self.data_dir / "reconcile" / "conflicts.jsonl"

    @property
    def reconcile_report_path(self) -> Path:
        return self.data_dir / "reconcile" / "report.md"

    @property
    def indexes_dir(self) -> Path:
        return self.data_dir / "indexes"

    @property
    def index_pattern(self) -> str:
        """Glob for this collection's model indexes."""
        return str(self.indexes_dir / "match_index_*.csv")

    @property
    def truth_dir(self) -> Path:
        return self.data_dir / "truth"

    def truth_path(self) -> Path:
        """The collection's reference index: the one CSV in truth/.

        Falls back to truth/match_index_willis.csv when the folder is empty,
        and exits when it holds several, since guessing would score against
        the wrong reference.
        """
        found = sorted(self.truth_dir.glob("*.csv"))
        if len(found) == 1:
            return found[0]
        if not found:
            return self.truth_dir / DEFAULT_TRUTH_FILENAME
        raise SystemExit(
            f"{self.truth_dir} holds {len(found)} CSV files; pass --truth to choose one."
        )

    @property
    def eval_dir(self) -> Path:
        return self.data_dir / "eval"

    @property
    def stats_dir(self) -> Path:
        return self.data_dir / "stats"

    @property
    def raw_responses_dir(self) -> Path:
        return self.data_dir / "raw_responses"

    def suffixed(self, stem: str, ext: str) -> str:
        """A filename that carries the season for every collection but the default.

        suffixed("compare_results", ".md") -> "compare_results.md" for 1895,
        "compare_results_1939.md" for 1939.
        """
        return f"{stem}{ext}" if self == DEFAULT_COLLECTION else f"{stem}_{self.season}{ext}"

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


# Seconds to wait between API calls to avoid rate-limiting.
RATE_LIMIT_DELAY = 1.5

# One retry on transient errors (not on JSON parse errors, which mean the
# model's output was malformed rather than the call failing transiently).
RETRY_ATTEMPTS = 1
RETRY_BACKOFF = 5.0

# Transcription uses more retries since a single failed page is expensive to redo.
TRANSCRIBE_RETRY_ATTEMPTS = 3
TRANSCRIBE_RETRY_BACKOFF = 5.0

DEFAULT_TRANSCRIBE_MODEL = "gpt-5.4"

# PaddleOCR transcription engine (transcribe --engine paddleocr).
PADDLEOCR_JOB_URL = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"
PADDLEOCR_MODEL = "PaddleOCR-VL-1.6"
PADDLEOCR_POLL_INTERVAL = 5.0
PADDLEOCR_JOB_TIMEOUT = 600.0
PADDLEOCR_TOKEN_ENV = "PADDLEOCR_API_TOKEN"
DEFAULT_RECONCILE_MODEL = "gemini/gemini-3.5-flash"
DEFAULT_EXTRACT_MATCHES_MODEL = "qwen3.5:397b-cloud"
DEFAULT_EXTRACT_STATS_MODEL = "qwen3.5:397b-cloud"
DEFAULT_INDEX_STATS_MODEL = "qwen3.5:397b-cloud"
DEFAULT_INDEX_SCORECARDS_MODEL = "qwen3.5:397b-cloud"


VALID_CONTENT_TYPES = {
    "article",
    "award information",
    "biography",
    "fixture information",
    "ground information",
    "laws",
    "league information",
    "match information",
    "newspaper cuttings",
    "obituary",
    "organisation information",
    "photograph",
    "player information",
    "season information",
    "scorer information",
    "statistics",
    "team information",
    "tour information",
    "umpire information",
    "updates",
}


def paddleocr_token() -> str:
    """Return the PaddleOCR API token from the environment, or exit clearly."""
    token = os.environ.get(PADDLEOCR_TOKEN_ENV)
    if not token:
        raise SystemExit(
            f"PaddleOCR engine requires the {PADDLEOCR_TOKEN_ENV} environment "
            f"variable. Set it to your PaddleOCR API token, e.g.\n"
            f"  export {PADDLEOCR_TOKEN_ENV}=<your-token>"
        )
    return token


def safe_model_name(model_id: str) -> str:
    """Sanitize a model ID for use in filenames."""
    return re.sub(r"[^\w\-.]", "_", model_id)


def setup_logging(verbose: bool = False) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )
