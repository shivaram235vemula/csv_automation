"""Remove exact duplicate CSV records and flag empty fields (standard library only)."""

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
import sys


FLAG_COLUMNS = ("has_missing_values", "missing_columns")


def clean_csv(input_path: Path, output_dir: Path) -> dict:
    """Validate all records before writing cleaned.csv and summary.json.

    Duplicates compare parsed field values exactly, before any transformations.
    Blank physical lines are ignored. Missing counts describe retained records.
    """
    input_path = Path(input_path).resolve()
    output_dir = Path(output_dir).resolve()
    cleaned_path = output_dir / "cleaned.csv"
    summary_path = output_dir / "summary.json"
    for destination in (cleaned_path, summary_path):
        if input_path == destination.resolve() or (
            input_path.exists()
            and destination.exists()
            and input_path.samefile(destination)
        ):
            raise ValueError("Input must be different from both output files.")

    unique_rows = []
    seen = set()
    rows_before = 0
    rows_with_missing = 0

    try:
        with input_path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, strict=True)
            headers = next(reader, None)
            if not headers or any(not name.strip() for name in headers):
                raise ValueError("CSV must have a header with nonblank column names.")
            if len(set(headers)) != len(headers):
                raise ValueError("CSV header contains duplicate column names.")
            if set(headers).intersection(FLAG_COLUMNS):
                raise ValueError(
                    "CSV header must not contain reserved names: "
                    + ", ".join(FLAG_COLUMNS)
                )

            missing_by_column = dict.fromkeys(headers, 0)
            for row in reader:
                if not row:
                    continue
                if len(row) != len(headers):
                    raise ValueError(
                        f"CSV record ending on line {reader.line_num} has "
                        f"{len(row)} fields; expected {len(headers)}."
                    )
                rows_before += 1
                key = tuple(row)
                if key in seen:
                    continue
                seen.add(key)
                missing = [
                    name for name, value in zip(headers, row) if not value.strip()
                ]
                for name in missing:
                    missing_by_column[name] += 1
                rows_with_missing += bool(missing)
                unique_rows.append(
                    row + ["true" if missing else "false", "|".join(missing)]
                )
    except csv.Error as error:
        raise ValueError(f"Malformed CSV: {error}") from error

    summary = {
        "processed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "input_file": input_path.name,
        "rows_before": rows_before,
        "rows_after": len(unique_rows),
        "duplicates_removed": rows_before - len(unique_rows),
        "rows_with_missing_values": rows_with_missing,
        "missing_cells": sum(missing_by_column.values()),
        "missing_by_column": missing_by_column,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    with cleaned_path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.writer(destination)
        writer.writerow(headers + list(FLAG_COLUMNS))
        writer.writerows(unique_rows)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 CSV file with a header")
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    arguments = parser.parse_args()

    try:
        summary = clean_csv(arguments.input, arguments.output_dir)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("CSV CLEANUP COMPLETE")
    print(f"Run date/time:          {summary['processed_at']}")
    print(f"Input file:             {summary['input_file']}")
    print(f"Rows before cleanup:    {summary['rows_before']}")
    print(f"Rows after cleanup:     {summary['rows_after']}")
    print(f"Exact duplicates:       {summary['duplicates_removed']}")
    print(f"Rows with missing data: {summary['rows_with_missing_values']}")
    print(f"Missing cells:          {summary['missing_cells']}")
    print(f"Saved: {arguments.output_dir / 'cleaned.csv'}")
    print(f"Saved: {arguments.output_dir / 'summary.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
