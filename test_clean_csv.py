"""Behavioral checks for CSV cleanup; run with unittest discovery."""

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from clean_csv import clean_csv


HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "clean_csv.py"


class CleanCsvTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "input.csv"
        self.output = self.root / "output"

    def write_input(self, content, encoding="utf-8"):
        with self.source.open("w", encoding=encoding, newline="") as handle:
            handle.write(content)

    def read_output(self):
        with (self.output / "cleaned.csv").open(
            encoding="utf-8-sig", newline=""
        ) as handle:
            return list(csv.DictReader(handle))

    def test_sample_counts_and_persisted_summary(self):
        summary = clean_csv(HERE / "sample.csv", self.output)
        self.assertEqual(summary["rows_before"], 12)
        self.assertEqual(summary["rows_after"], 9)
        self.assertEqual(summary["duplicates_removed"], 3)
        self.assertEqual(summary["rows_with_missing_values"], 4)
        self.assertEqual(summary["missing_cells"], 5)
        self.assertEqual(sum(summary["missing_by_column"].values()), 5)
        rows = self.read_output()
        self.assertEqual(len(rows), 9)
        self.assertEqual(sum(row["has_missing_values"] == "true" for row in rows), 4)
        saved = json.loads((self.output / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, summary)

    def test_exact_duplicates_keep_first_occurrence_and_original_values(self):
        self.write_input("id,note\n1,A\n1, A\n1,A\n1,a\n1, A\n")
        summary = clean_csv(self.source, self.output)
        self.assertEqual(summary["rows_before"], 5)
        self.assertEqual(summary["rows_after"], 3)
        self.assertEqual(summary["duplicates_removed"], 2)
        self.assertEqual([row["note"] for row in self.read_output()], ["A", " A", "a"])

    def test_bom_quoted_values_and_missing_value_rules(self):
        self.write_input(
            'name,note,value\n'
            'Renée,"line 1\nline 2", \n'
            'Renée,"line 1\nline 2", \n'
            'Arun,"red,blue",0\n'
            'Case,NA,NULL\n',
            encoding="utf-8-sig",
        )
        summary = clean_csv(self.source, self.output)
        self.assertEqual(summary["rows_before"], 4)
        self.assertEqual(summary["rows_after"], 3)
        self.assertEqual(summary["rows_with_missing_values"], 1)
        self.assertEqual(summary["missing_cells"], 1)
        self.assertEqual(summary["missing_by_column"], {"name": 0, "note": 0, "value": 1})
        rows = self.read_output()
        self.assertEqual(rows[0]["name"], "Renée")
        self.assertEqual(rows[0]["note"], "line 1\nline 2")
        self.assertEqual(rows[0]["value"], " ")
        self.assertEqual(rows[0]["missing_columns"], "value")
        self.assertEqual(rows[1]["note"], "red,blue")
        self.assertEqual(rows[1]["has_missing_values"], "false")
        self.assertEqual(rows[2]["value"], "NULL")
        self.assertEqual(rows[2]["has_missing_values"], "false")

    def test_multiple_missing_fields_and_blank_record_lines(self):
        self.write_input("id,name,city\n\n1,, \n\n2,Bo,Pune\n")
        summary = clean_csv(self.source, self.output)
        self.assertEqual(summary["rows_before"], 2)
        self.assertEqual(summary["missing_cells"], 2)
        self.assertEqual(summary["missing_by_column"], {"id": 0, "name": 1, "city": 1})
        self.assertEqual(self.read_output()[0]["missing_columns"], "name|city")

    def test_header_only_csv_produces_zero_counts(self):
        self.write_input("id,name\n")
        summary = clean_csv(self.source, self.output)
        for key in (
            "rows_before", "rows_after", "duplicates_removed",
            "rows_with_missing_values", "missing_cells",
        ):
            self.assertEqual(summary[key], 0)
        self.assertEqual(summary["missing_by_column"], {"id": 0, "name": 0})
        self.assertEqual(self.read_output(), [])
        with (self.output / "cleaned.csv").open(encoding="utf-8-sig", newline="") as handle:
            self.assertEqual(
                next(csv.reader(handle)),
                ["id", "name", "has_missing_values", "missing_columns"],
            )

    def test_invalid_input_does_not_overwrite_existing_results(self):
        self.output.mkdir()
        expected = {"cleaned.csv": b"keep existing CSV\n", "summary.json": b"keep existing report\n"}
        for filename, content in expected.items():
            (self.output / filename).write_bytes(content)
        invalid_inputs = {
            "empty file": "",
            "blank header": "\n",
            "empty header field": "id,\n1,value\n",
            "whitespace header field": "id, \n1,value\n",
            "duplicate headers": "id,id\n1,2\n",
            "reserved flag header": "id,has_missing_values\n1,false\n",
            "reserved columns header": "id,missing_columns\n1,name\n",
            "short record after valid record": "id,name\n1,A\n2\n",
            "long record after valid record": "id,name\n1,A\n2,B,C\n",
            "unterminated quoted record": 'id,name\n1,A\n2,"unfinished\n',
        }
        for label, content in invalid_inputs.items():
            with self.subTest(case=label):
                self.write_input(content)
                with self.assertRaises(ValueError):
                    clean_csv(self.source, self.output)
                for filename, original in expected.items():
                    self.assertEqual((self.output / filename).read_bytes(), original)

    def test_missing_input_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            clean_csv(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_input_cannot_be_either_output_file(self):
        self.output.mkdir()
        for filename in ("cleaned.csv", "summary.json"):
            with self.subTest(filename=filename):
                source = self.output / filename
                original = b"id,name\n1,A\n"
                source.write_bytes(original)
                with self.assertRaises(ValueError):
                    clean_csv(source, self.output)
                self.assertEqual(source.read_bytes(), original)

    def test_cli_success_and_failure(self):
        self.write_input("id,name\n1,A\n1,A\n2,\n")
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.source), "--output-dir", str(self.output)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertTrue((self.output / "cleaned.csv").is_file())
        self.assertTrue((self.output / "summary.json").is_file())
        self.assertIn("3", completed.stdout)
        self.assertIn("2", completed.stdout)
        self.write_input("id,name\n1,A,extra\n")
        failed = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.source), "--output-dir", str(self.output)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(failed.returncode, 1)
        self.assertTrue(failed.stderr.strip())
        self.assertNotIn("Traceback", failed.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
