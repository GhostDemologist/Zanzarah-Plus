#!/usr/bin/env python3
"""Export research XLSX workbooks to CSV without modifying the originals.

Default input:  research-temp/tables/
Default output: research-temp/tables/csv/

Each workbook gets its own output directory. Every worksheet is exported,
including hidden sheets. A manifest.json records workbook/sheet metadata,
merged-cell ranges, visibility, dimensions, freeze panes, and SHA-256.

By default formulas are preserved as formula strings. Use --data-only to
export cached formula results instead (if the workbook contains them).
Requires: python -m pip install openpyxl
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import date, datetime, time
from pathlib import Path
from typing import Any

try:
    from openpyxl import load_workbook
except ImportError:
    print(
        "Missing dependency: openpyxl\n"
        "Install it with: py -m pip install openpyxl",
        file=sys.stderr,
    )
    raise SystemExit(2)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_name(value: str) -> str:
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value).strip(" .")
    return value or "sheet"


def csv_value(value: Any) -> Any:
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    return value


def export_workbook(source: Path, root: Path, output_root: Path, data_only: bool) -> dict[str, Any]:
    relative_source = source.relative_to(root)
    workbook_output = output_root / safe_name(source.stem)
    workbook_output.mkdir(parents=True, exist_ok=True)

    workbook = load_workbook(source, read_only=False, data_only=data_only)
    sheet_entries: list[dict[str, Any]] = []

    try:
        for index, sheet in enumerate(workbook.worksheets, start=1):
            csv_name = f"{index:02d}_{safe_name(sheet.title)}.csv"
            csv_path = workbook_output / csv_name

            with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream, dialect="excel")
                for row in sheet.iter_rows(
                    min_row=1,
                    max_row=sheet.max_row,
                    min_col=1,
                    max_col=sheet.max_column,
                    values_only=True,
                ):
                    writer.writerow([csv_value(value) for value in row])

            sheet_entries.append(
                {
                    "name": sheet.title,
                    "csv": csv_name,
                    "state": sheet.sheet_state,
                    "max_row": sheet.max_row,
                    "max_column": sheet.max_column,
                    "dimensions": sheet.calculate_dimension(),
                    "merged_cells": [str(item) for item in sheet.merged_cells.ranges],
                    "freeze_panes": str(sheet.freeze_panes) if sheet.freeze_panes else None,
                    "auto_filter": sheet.auto_filter.ref or None,
                }
            )
    finally:
        workbook.close()

    manifest = {
        "source_file": str(relative_source).replace("\\", "/"),
        "source_sha256": sha256_file(source),
        "formula_mode": "cached_values" if data_only else "formulas",
        "worksheets": sheet_entries,
    }
    (workbook_output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Export XLSX worksheets to UTF-8 CSV.")
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("research-temp/tables"),
        help="Folder containing XLSX files (default: research-temp/tables)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("research-temp/tables/csv"),
        help="Output folder (default: research-temp/tables/csv)",
    )
    parser.add_argument(
        "--data-only",
        action="store_true",
        help="Export cached formula results instead of formula expressions.",
    )
    args = parser.parse_args()

    source_root = args.source.resolve()
    output_root = args.output.resolve()
    if not source_root.is_dir():
        parser.error(f"Source directory does not exist: {source_root}")

    files = sorted(
        path for path in source_root.rglob("*.xlsx")
        if path.is_file() and output_root not in path.parents
    )
    if not files:
        print(f"No .xlsx files found in {source_root}")
        return 0

    output_root.mkdir(parents=True, exist_ok=True)
    failures = 0

    for source in files:
        try:
            manifest = export_workbook(source, source_root, output_root, args.data_only)
            print(
                f"OK: {manifest['source_file']} "
                f"({len(manifest['worksheets'])} worksheets)"
            )
        except Exception as exc:
            failures += 1
            print(f"ERROR: {source}: {exc}", file=sys.stderr)

    print(f"Finished: {len(files) - failures}/{len(files)} workbook(s) exported.")
    print(f"Output: {output_root}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
