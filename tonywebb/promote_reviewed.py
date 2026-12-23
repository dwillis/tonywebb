"""Promote human-reviewed entries into a collection's reference index.

Accepts either an ``approved_index.csv`` from a review desk export, or the
``match_index_reviewed.csv`` written by the "Export Reviewed CSV" button in
``tonywebb browse``. New entries are added and corrected ones update the
existing row, so review decisions both extend and repair the reference index.

A reviewed row with the same teams and page but a different date could be a
correction or a second fixture. The review desk export records which reference
row each entry came from, so that history decides. A browse export has no such
record: those rows are reported as conflicts and left for a person to settle.
"""

from __future__ import annotations

import csv
import json
import os
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from . import config
from .evaluate import IndexRow, load_index
from .indexing import _row_key
from .normalize import normalize_date, symmetric_matchup_key, title_key

HEADER = ["matchup", "page", "date", "content_type", "collection", "pages"]

# What identifies one exact row: (matchup, page, date, content_type).
Value = tuple[str, int, str, str]


def _key(row: IndexRow) -> str:
    # Order-insensitive for matches: a reviewed row shouldn't be treated as
    # "new" just because it lists the same two teams in the opposite order
    # from the existing Willis row -- see symmetric_matchup_key()'s docstring.
    return symmetric_matchup_key(row.matchup) if row.content_type == "match information" else title_key(row.matchup)


def _value(row: IndexRow) -> Value:
    return (row.matchup, row.page, row.date, row.content_type)


def _value_from_dict(raw: dict) -> Value:
    return (str(raw["matchup"]).strip(), int(raw["page"]), normalize_date(raw.get("date") or ""),
            str(raw["content_type"]).strip().lower())


class TruthFile:
    """The reference CSV, kept as raw cells so that untouched rows, extra
    columns and stray trailing commas all survive a rewrite."""

    def __init__(self, path: Path):
        self.path = path
        self.header, self.cells = list(HEADER), []
        if path.exists():
            with path.open(newline="", encoding="utf-8-sig") as f:
                table = list(csv.reader(f))
            if table:
                self.header, self.cells = table[0], table[1:]
        missing = [name for name in HEADER if name not in self.header]
        if missing:
            raise SystemExit(f"{path} is missing column(s): {', '.join(missing)}")
        self.column = {name: self.header.index(name) for name in HEADER}
        self.rows = [self._parse(cells) for cells in self.cells]  # None = malformed, left alone
        self.touched: set[tuple[str, str, str]] = set()

    def _parse(self, cells: list[str]) -> IndexRow | None:
        def cell(name):
            i = self.column[name]
            return cells[i].strip() if i < len(cells) else ""
        try:
            page = int(cell("page"))
        except ValueError:
            return None
        if not cell("matchup") or not cell("content_type"):
            return None
        return IndexRow(cell("matchup"), page, normalize_date(cell("date")), cell("content_type").lower())

    def _touch(self, row: IndexRow) -> None:
        self.touched.add(_row_key(row.matchup, row.date, row.content_type))

    def _set(self, i: int, name: str, value) -> None:
        cells = self.cells[i]
        cells.extend([""] * (self.column[name] + 1 - len(cells)))
        cells[self.column[name]] = str(value)

    def update(self, i: int, new: IndexRow) -> None:
        self._touch(self.rows[i])
        self._touch(new)
        for name in ("matchup", "date", "content_type"):
            self._set(i, name, getattr(new, name))
        self.rows[i] = new

    def add(self, new: IndexRow) -> None:
        self._touch(new)
        self.cells.append([""] * len(self.header))
        self.rows.append(new)
        i = len(self.cells) - 1
        for name in ("matchup", "page", "date", "content_type"):
            self._set(i, name, getattr(new, name))
        self._set(i, "collection", config.COLLECTION_NAME)

    def save(self) -> None:
        """Recount "pages" for the entries that changed, then replace the file in one step."""
        pages = defaultdict(set)
        keys = [row and _row_key(row.matchup, row.date, row.content_type) for row in self.rows]
        for key, row in zip(keys, self.rows):
            if key in self.touched:
                pages[key].add(row.page)
        for i, key in enumerate(keys):
            if key in pages:
                self._set(i, "pages", len(pages[key]))
        temporary = self.path.with_name(self.path.name + ".tmp")
        with temporary.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([self.header, *self.cells])
        os.replace(temporary, self.path)


def load_origins(reviewed_path: Path) -> dict[Value, Origins] | None:
    """For each reviewed value in a review desk export, the reference rows it may replace.

    That is either a value approved earlier for the same entry (it may already
    have been promoted) or the reference row the entry was imported from.
    Returns None when the CSV is not part of a review desk export.
    """
    snapshot = reviewed_path.resolve().parent.parent
    items_path, decisions_path = snapshot / "items.jsonl", snapshot / "decisions.jsonl"
    if not (items_path.exists() and decisions_path.exists()):
        return None
    collection = reviewed_path.resolve().parent.name

    earlier = defaultdict(list)
    with decisions_path.open(encoding="utf-8") as f:
        for line in f:
            decision = json.loads(line)
            if decision["status"] == "approved" and "matchup" in decision["value"]:
                earlier[decision["item_id"]].append(_value_from_dict(decision["value"]))

    entries = []
    with items_path.open(encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            if item["kind"] == "index" and item["collection"] == collection:
                references = [_value_from_dict(c["value"]) for c in item["payload"]["candidates"] if c["reference"]]
                entries.append((item, references))
    owner = {value: item["id"] for item, references in entries for value in references}

    origins: dict[Value, Origins] = {}
    for item, references in entries:
        if not item["active"]:
            continue
        value = _value_from_dict(item["value"])
        origin = origins.setdefault(value, Origins())
        origin.earlier += [v for v in reversed(earlier[item["id"]])
                           if v != value and owner.get(v, item["id"]) == item["id"]]
        origin.references += references
    return origins


@dataclass
class Origins:
    """Where a reviewed value came from, according to the review desk export."""
    earlier: list[Value] = field(default_factory=list)      # approved before, newest first
    references: list[Value] = field(default_factory=list)   # reference rows it was imported from


@dataclass
class Plan:
    updates: list[tuple[int, IndexRow]] = field(default_factory=list)
    new: list[IndexRow] = field(default_factory=list)
    conflicts: list[tuple[IndexRow, str]] = field(default_factory=list)
    unchanged: int = 0


def plan_promotion(truth: TruthFile, reviewed: list[IndexRow],
                   origins: dict[Value, Origins] | None) -> Plan:
    """Decide what each reviewed row does to the reference index; changes nothing."""
    exact, same_entry = defaultdict(list), defaultdict(list)
    for i, row in enumerate(truth.rows):
        if row:
            exact[_value(row)].append(i)
            same_entry[(_key(row), row.page, row.content_type)].append(i)

    plan = Plan()
    claimed: set[int] = set()
    for row in _distinct(reviewed):
        origin = (origins or {}).get(_value(row), Origins())
        sources = next((exact[v] for v in origin.earlier + origin.references
                        if v != _value(row) and exact.get(v)), [])

        if exact.get(_value(row)):
            if sources:
                plan.conflicts.append((row, "the corrected row already exists alongside the original"))
            else:
                plan.unchanged += 1
            continue
        if sources:
            if len(sources) > 1 or sources[0] in claimed:
                plan.conflicts.append((row, "it matches more than one existing row or correction"))
            else:
                claimed.add(sources[0])
                plan.updates.append((sources[0], row))
            continue

        matches = [truth.rows[i] for i in same_entry[(_key(row), row.page, row.content_type)]]
        if any(m.date == row.date for m in matches):
            plan.unchanged += 1   # same entry, spelled differently
        elif origin.references:
            plan.conflicts.append((row, "the reference row it corrects has changed since the export"))
        elif matches and origins is None:
            dates = ", ".join(m.date or "blank" for m in matches)
            plan.conflicts.append((row, f"existing date {dates}: correction or second fixture?"))
        else:
            plan.new.append(row)
    return plan


def _distinct(rows: list[IndexRow]) -> list[IndexRow]:
    """Drop repeats of the same entry on the same page and date."""
    seen, result = set(), []
    for row in rows:
        marker = (_key(row), row.page, row.date, row.content_type)
        if marker not in seen:
            seen.add(marker)
            result.append(row)
    return result


def register_parser(subparsers):
    p = subparsers.add_parser(
        "promote-reviewed",
        help="Add reviewed entries to the reference index and update the rows they correct.",
    )
    p.add_argument(
        "reviewed",
        help="approved_index.csv from a review desk export (leave it in the export folder), "
             "or match_index_reviewed.csv from the browse review queue.",
    )
    config.add_collection_arg(p)
    p.add_argument("--truth", default=None,
                   help="Reference index to update (default: the collection's truth file).")
    p.add_argument("--dry-run", action="store_true", help="Preview what would be promoted without writing.")
    p.set_defaults(func=run)
    return p


def _describe(row: IndexRow) -> str:
    return f"{row.matchup} [{row.date or 'no date'}] ({row.content_type})"


def run(args) -> None:
    reviewed_path = Path(args.reviewed)
    if not reviewed_path.exists():
        raise SystemExit(f"Reviewed-entries file not found: {reviewed_path}")
    reviewed_rows, skipped_reviewed = load_index(reviewed_path)
    if skipped_reviewed:
        print(f"Skipped {len(skipped_reviewed)} malformed row(s) in {reviewed_path}")

    collection = config.Collection.from_arg(getattr(args, "collection", None))
    origins = load_origins(reviewed_path)
    if origins is not None and reviewed_path.resolve().parent.name != collection.slug:
        raise SystemExit(
            f"{reviewed_path} belongs to {reviewed_path.resolve().parent.name}, not {collection.slug}. "
            f"Pass --collection {reviewed_path.resolve().parent.name}."
        )

    truth_path = Path(args.truth) if args.truth else collection.truth_path()
    if not truth_path.exists():
        print(f"{truth_path} does not exist yet -- it will be created.")
    truth = TruthFile(truth_path)
    malformed = truth.rows.count(None)
    if malformed:
        print(f"Left {malformed} malformed row(s) in {truth_path} as they are")

    plan = plan_promotion(truth, reviewed_rows, origins)
    print(f"Reviewed entries: {len(reviewed_rows)}")
    print(f"Already in {truth_path}: {plan.unchanged}")
    print(f"Updated: {len(plan.updates)}")
    print(f"New: {len(plan.new)}")
    print(f"Conflicts: {len(plan.conflicts)}")

    for i, row in sorted(plan.updates, key=lambda u: (u[1].page, u[1].matchup)):
        print(f"  ~ page {row.page}: {_describe(truth.rows[i])} -> {_describe(row)}")
    for row in sorted(plan.new, key=lambda r: (r.page, r.matchup)):
        print(f"  + page {row.page}: {_describe(row)}")
    for row, reason in plan.conflicts:
        print(f"  ! page {row.page}: {_describe(row)} not written: {reason}")

    if not plan.updates and not plan.new:
        print("Nothing to promote.")
        return
    if args.dry_run:
        print("\n--dry-run: no changes written.")
        return

    for i, row in plan.updates:
        truth.update(i, row)
    for row in plan.new:
        truth.add(row)
    truth.save()
    print(f"\nPromoted {len(plan.new)} row(s) into {truth_path}; updated {len(plan.updates)}.")
