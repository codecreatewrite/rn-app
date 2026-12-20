import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "extract_curriculum_catalogue.py"

class CatalogueExtractorTests(unittest.TestCase):
    def run_extract(self, text):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "curriculum.txt"
            output = Path(directory) / "catalogue.json"
            source.write_text(text, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), "-o", str(output)],
                check=True, capture_output=True, text=True,
            )
            return json.loads(output.read_text(encoding="utf-8")), result.stdout

    def test_extracts_code_title_and_source_line(self):
        data, stdout = self.run_extract(
            "Intro text\nBIO 101: General Biology I (2 Units C)\n"
            "CHM 102: General Chemistry II\n"
        )
        self.assertEqual([entry["course_code"] for entry in data["entries"]], ["BIO 101", "CHM 102"])
        self.assertEqual(data["entries"][0]["transcribed_titles"][0]["source_line"], 2)
        self.assertIn("provisional", stdout.lower())

    def test_preserves_repeated_and_conflicting_titles(self):
        data, _ = self.run_extract(
            "NSC 401: Nursing I\nNSC 401: Nursing I\nNSC 401: Nursing Practice\n"
        )
        entry = data["entries"][0]
        self.assertEqual(len(entry["transcribed_titles"]), 3)
        self.assertTrue(entry["duplicate_or_conflicting_entries"])

    def test_does_not_claim_mapping_or_sequence(self):
        data, _ = self.run_extract("NSC 404: Nursing Course\n")
        entry = data["entries"][0]
        self.assertFalse(entry["mapping_verified"])
        self.assertFalse(entry["sequence_verified"])
        self.assertFalse(entry["current_400_level_scope_verified"])
        self.assertEqual(entry["content_status"], "inventory_only")

    def test_ignores_unmatched_lines(self):
        data, _ = self.run_extract("BIO101 without separator\nCourse text only\n")
        self.assertEqual(data["entries"], [])

if __name__ == "__main__":
    unittest.main()
