#!/usr/bin/env python3
"""Check product-file records for missing fields, sections and due reviews.

Reads every Markdown file in a folder that starts with a record header and
reports its problems. Never writes. See references/record-format.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path


REQUIRED_FIELDS = ("record", "title", "owner", "audience", "limits", "status")
STATUSES = ("draft", "decided", "superseded", "retired")
DATE_FIELDS = ("decided_on", "review_by", "released_on")
# Sections a record of each type must contain, as level-two headings.
SECTIONS = {
    "direction": (
        "Who it is for",
        "Problem",
        "Goals",
        "Non-goals",
        "Constraints",
        "Horizon",
        "Stop conditions",
        "Opposite case",
        "Evidence",
    ),
    "retire": (
        "What retires",
        "Reason",
        "People who rely on it",
        "End state",
        "Checklist",
        "Owner confirmations",
        "Way back",
        "Evidence",
    ),
    "obligations": (
        "Scope",
        "Already handled",
        "Obligations",
        "Questions for specialists",
        "Not applicable",
        "Evidence",
    ),
    "architecture": (
        "Direction it serves",
        "Horizons",
        "Runway",
        "Gaps",
        "Owner decisions",
        "Evidence",
    ),
    "release": (
        "Goal",
        "Evidence needed",
        "When to check",
        "Triggers",
        "Results",
        "Decision",
        "Evidence",
    ),
}
# Sections frozen at release: their digest goes in `frozen_sha256`.
FROZEN_SECTIONS = {
    "release": ("Goal", "Evidence needed", "When to check", "Triggers"),
}
# Table columns whose cells must hold one of a fixed set of verdicts,
# as (record type, section, column) -> allowed verdicts.
VERDICT_COLUMNS = {
    ("retire", "Checklist", "Verdict"): (
        "met",
        "missed",
        "not applicable",
        "not enough evidence",
        "owner to confirm",
    ),
    ("release", "Results", "Verdict"): (
        "meets",
        "misses",
        "not enough evidence",
        "pending",
    ),
    ("architecture", "Horizons", "Fits"): (
        "fits",
        "gap",
        "not enough evidence",
    ),
    ("obligations", "Obligations", "Applies"): (
        "applies",
        "probably",
        "unclear",
        "not applicable",
    ),
}
# Table columns whose cells must hold a YYYY-MM-DD date once filled in.
DATE_COLUMNS = (
    ("obligations", "Obligations", "Checked on"),
    ("architecture", "Runway", "Lasts until"),
)
HEADER_LINE = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*)$")
HEADING = re.compile(r"^##\s+(.+?)\s*$")
PLACEHOLDER = re.compile(r"<[^<>\n]+>")
FENCE = re.compile(r"^(```|~~~)")


@dataclass
class Record:
    """One parsed record file."""

    path: Path
    fields: dict[str, str]
    sections: dict[str, str]
    problems: list[str] = field(default_factory=list)


def split_header(text: str) -> tuple[dict[str, str], str] | None:
    """Return the header fields and the body, or None without a header."""
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        return None
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        match = HEADER_LINE.match(line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip("'\"")
    return fields, "\n".join(lines[end + 1 :])


def split_sections(body: str) -> dict[str, str]:
    """Map each level-two heading to its text, ignoring fenced code."""
    sections: dict[str, str] = {}
    current: str | None = None
    in_fence = False
    for line in body.split("\n"):
        if FENCE.match(line.strip()):
            in_fence = not in_fence
        match = None if in_fence else HEADING.match(line)
        if match:
            current = match.group(1)
            sections[current] = ""
        elif current is not None:
            sections[current] += line + "\n"
    return sections


def table_column(text: str, column: str) -> list[str] | None:
    """Return the cells of one column of the first table that has it."""
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in text.split("\n")
        if line.strip().startswith("|")
    ]
    for index, row in enumerate(rows):
        if column in row:
            position = row.index(column)
            cells = []
            for data in rows[index + 1 :]:
                if all(re.fullmatch(r":?-+:?", cell) for cell in data if cell):
                    continue
                cells.append(data[position] if position < len(data) else "")
            return cells
    return None


def frozen_digest(kind: str, sections: dict[str, str]) -> str | None:
    """Return the SHA-256 of a record's frozen sections, or None if it has none."""
    names = FROZEN_SECTIONS.get(kind)
    if not names:
        return None
    text = "".join(
        f"## {name}\n{sections.get(name, '').strip()}\n" for name in names
    )
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_date(value: str) -> dt.date | None:
    """Parse a YYYY-MM-DD date, or return None."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def check_record(record: Record, today: dt.date) -> None:
    """Append every problem found to the record."""
    fields = record.fields
    problems = record.problems

    for name in REQUIRED_FIELDS:
        if not fields.get(name):
            problems.append(f"header field `{name}` is missing or empty")

    kind = fields.get("record", "")
    if kind and kind not in SECTIONS:
        known = ", ".join(sorted(SECTIONS))
        problems.append(f"unknown record type `{kind}` (supported: {known})")

    status = fields.get("status", "")
    if status and status not in STATUSES:
        problems.append(f"unknown status `{status}` (use: {', '.join(STATUSES)})")

    dates: dict[str, dt.date] = {}
    for name in DATE_FIELDS:
        value = fields.get(name, "")
        if not value:
            continue
        parsed = parse_date(value)
        if parsed is None:
            problems.append(f"`{name}` is not a YYYY-MM-DD date: {value}")
        else:
            dates[name] = parsed

    if status == "decided":
        for name in ("decided_on", "review_by"):
            if not fields.get(name):
                problems.append(f"decided record has no `{name}`")
        decided, review = dates.get("decided_on"), dates.get("review_by")
        if decided and review and review < decided:
            problems.append("`review_by` is before `decided_on`")
        if review and review <= today:
            problems.append(f"review is due (review_by {review.isoformat()})")

    if status in ("draft", "decided"):
        for name in SECTIONS.get(kind, ()):
            if name not in record.sections:
                problems.append(f"section `{name}` is missing")
            elif not record.sections[name].strip():
                problems.append(f"section `{name}` is empty")

    if status in ("draft", "decided"):
        for (record_kind, section, column), allowed in VERDICT_COLUMNS.items():
            if kind != record_kind or section not in record.sections:
                continue
            cells = table_column(record.sections[section], column)
            if cells is None:
                problems.append(f"section `{section}` has no `{column}` column")
                continue
            for cell in cells:
                if cell.strip("*_ ").lower() not in allowed:
                    problems.append(
                        f"section `{section}`: `{cell}` is not a verdict "
                        f"(use: {', '.join(allowed)})"
                    )
        for record_kind, section, column in DATE_COLUMNS:
            if kind != record_kind or section not in record.sections:
                continue
            cells = table_column(record.sections[section], column)
            if cells is None:
                problems.append(f"section `{section}` has no `{column}` column")
                continue
            for cell in cells:
                if PLACEHOLDER.fullmatch(cell) and status == "draft":
                    continue
                if parse_date(cell) is None:
                    problems.append(
                        f"section `{section}`: `{column}` is not a "
                        f"YYYY-MM-DD date: {cell or '(empty)'}"
                    )

    if kind in FROZEN_SECTIONS:
        frozen = fields.get("frozen_sha256", "")
        if frozen:
            if not fields.get("released_on"):
                problems.append("`frozen_sha256` is set but `released_on` is not")
            if frozen != frozen_digest(kind, record.sections):
                names = ", ".join(FROZEN_SECTIONS[kind])
                problems.append(
                    f"frozen sections changed after release ({names}); "
                    "the plan no longer matches `frozen_sha256`"
                )
        elif status == "decided":
            problems.append("decided release record was never frozen (no `frozen_sha256`)")

    if status == "decided":
        leftovers = [
            name
            for name in ("title", "owner", "audience", "limits")
            if PLACEHOLDER.search(fields.get(name, ""))
        ]
        leftovers += [
            f"section {name}"
            for name, text in record.sections.items()
            if PLACEHOLDER.search(text)
        ]
        if leftovers:
            problems.append(
                "template placeholders remain in: " + ", ".join(leftovers)
            )


def load_records(folder: Path) -> list[Record]:
    """Load every Markdown file in the folder tree that has a record header."""
    records: list[Record] = []
    for path in sorted(folder.rglob("*.md")):
        parsed = split_header(path.read_text(encoding="utf-8"))
        if parsed is None or "record" not in parsed[0]:
            continue
        fields, body = parsed
        records.append(Record(path, fields, split_sections(body)))
    return records


def render(records: list[Record], folder: Path) -> str:
    """Format the report as plain text."""
    if not records:
        return f"No records found in {folder}."
    lines: list[str] = []
    for record in records:
        name = record.path.relative_to(folder).as_posix()
        kind = record.fields.get("record", "?")
        status = record.fields.get("status", "?")
        verdict = "ok" if not record.problems else f"{len(record.problems)} problem(s)"
        lines.append(f"{name}  [{kind}, {status}]  {verdict}")
        lines.extend(f"  - {problem}" for problem in record.problems)
    failing = sum(1 for record in records if record.problems)
    lines.append("")
    lines.append(f"{len(records)} record(s), {failing} with problems.")
    return "\n".join(lines)


def print_digest(path: Path) -> int:
    """Print the digest to paste into `frozen_sha256`, or explain why not."""
    if not path.is_file():
        print(f"Not a file: {path}", file=sys.stderr)
        return 2
    parsed = split_header(path.read_text(encoding="utf-8"))
    if parsed is None:
        print(f"No record header in {path}", file=sys.stderr)
        return 2
    fields, body = parsed
    digest = frozen_digest(fields.get("record", ""), split_sections(body))
    if digest is None:
        print(f"Record type `{fields.get('record', '')}` has no frozen sections.", file=sys.stderr)
        return 2
    print(digest)
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument(
        "folder", type=Path, nargs="?", help="folder that holds the records"
    )
    parser.add_argument(
        "--digest",
        type=Path,
        metavar="FILE",
        help="print the frozen-section digest of one record and exit",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 when any record has a problem",
    )
    parser.add_argument(
        "--today",
        type=dt.date.fromisoformat,
        default=None,
        help="date to compare review dates with (default: today)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.digest is not None:
        return print_digest(args.digest)
    if args.folder is None:
        print("Give a folder, or --digest FILE.", file=sys.stderr)
        return 2
    folder: Path = args.folder
    if not folder.is_dir():
        print(f"Not a folder: {folder}", file=sys.stderr)
        return 2
    today = args.today or dt.date.today()
    records = load_records(folder)
    for record in records:
        check_record(record, today)
    print(render(records, folder))
    if args.check and any(record.problems for record in records):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
