# OLake | Build With Codex

Task category: **Automate a CSV or repetitive task**

## Prompt from the assignment

> Create a sample CSV with missing values and duplicate rows. Write a Python
> script that removes exact duplicates and flags missing values. Run it on the
> sample file and show me the row counts before and after cleanup.

## Actual result in Codex desktop

Run: **24 December 2026, 13:27:45 IST (UTC+05:30)**

```text
CSV CLEANUP COMPLETE
Input file:             sample.csv
Rows before cleanup:    12
Rows after cleanup:     9
Exact duplicates:       3
Rows with missing data: 4
Missing cells:          5
Saved: output/cleaned.csv
Saved: output/summary.json

Ran 9 tests in 0.234s
OK
```

Tests cover sample counts, missing fields, exact duplicates and row order,
quoted commas and newlines, Unicode and BOM, invalid CSVs, output protection,
and command-line success and failure.

## Copy into the form

I used the Codex desktop app to build a Python CSV cleanup tool that removes exact duplicate rows, flags missing values, and saves a cleaned CSV and summary report. I ran it on a 12-row sample, verified 9 rows remained after removing 3 duplicates with 4 rows flagged for missing values, and passed all 9 automated tests.

## Screenshot

Capture the actual Codex desktop interface with your prompt and this completed
result readable. Keep the date and time visible and hide personal details,
credentials, and unrelated private content. Upload your own screenshot.

Enter the email actually used to sign in to Codex; the Google Form account may
be different. Answer the remaining personal and experience questions yourself.
The project is saved locally; no public repository link has been created.
