# CSV cleanup automation

A small Python tool built and tested in the Codex desktop app for the OLake
Build With Codex assignment. It uses only Python's standard library.
All people and email addresses in `sample.csv` are fictional sample data.

## Run from PowerShell

From the `csv_automation` directory, with Python 3.9 or newer:

```powershell
python clean_csv.py sample.csv --output-dir output
python -m unittest discover -s . -p 'test_*.py' -v
```

If `python` is unavailable on your PATH, run `run_demo.ps1` from this folder.
It can use Python bundled with the installed Codex desktop runtime.

```powershell
.\run_demo.ps1
```

For another CSV, supply its path and a separate output folder:

```powershell
python clean_csv.py 'C:\data\input.csv' --output-dir 'C:\data\cleaned'
```

## What it does

- Removes exact duplicates across every original field, keeping the first copy
  and preserving the original row order and field values.
- Flags empty and whitespace-only values. `0`, `NA`, and `NULL` remain valid
  text values. Nothing is filled in or deleted because a field is missing.
- Appends `has_missing_values` and `missing_columns` to the cleaned CSV.
  Multiple missing column names are separated by `|`.
- Writes `output/cleaned.csv` and `output/summary.json`. Running again with the
  same output directory replaces those two generated files.
- Rejects bad headers, malformed quoting, inconsistent record widths, and an
  input path that points to either output file. Input validation happens before
  any output file is written.

The input must be a comma-separated UTF-8 CSV with a header; a UTF-8 BOM is
supported. Blank lines are skipped. Counts exclude the header and blank lines.
This tool retains unique rows in memory and is intended for small local CSVs.

## Sample results

| Metric | Expected |
| --- | ---: |
| Input rows | 12 |
| Retained rows | 9 |
| Exact duplicates removed | 3 |
| Retained rows with missing values | 4 |
| Missing cells in retained rows | 5 |

Missing cells: `name`: 1, `email`: 1, `city`: 1, `order_amount`: 2.
Missing-value counts refer to retained rows after removing duplicates.

## Assignment submission

Choose **Automate a CSV or repetitive task**.

Suggested prompt to show in Codex:

> Create a sample CSV with missing values and duplicate rows. Write a Python
> script that removes exact duplicates and flags missing values. Run it on the
> sample file and show me the row counts before and after cleanup. Add tests.

Use the actual run and test results when describing your work. Capture your own
readable screenshot of the Codex desktop interface, the prompt, and the completed
results, with the time and date visible. Hide personal details and credentials.
