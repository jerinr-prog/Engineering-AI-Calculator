import json
import os
import tempfile
import unittest

from history_store import CalculationHistory


class CalculationHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "nested", "history.json")
        self.history = CalculationHistory(self.path, limit=3)

    def tearDown(self):
        self.temp_dir.cleanup()

    def record(self, expression):
        return {
            "time": "2026-12-22 12:00",
            "mode": "calculate",
            "expression": expression,
            "variable": "x",
            "angle": "rad",
            "result": "RESULT " + expression,
        }

    def test_missing_file_loads_as_empty_history(self):
        self.assertEqual(self.history.load(), [])

    def test_add_creates_directory_and_persists_record(self):
        self.history.add(self.record("2+2"))
        self.assertEqual(self.history.load()[0]["expression"], "2+2")

    def test_only_latest_records_are_retained(self):
        for value in ("1", "2", "3", "4"):
            self.history.add(self.record(value))
        self.assertEqual(
            [item["expression"] for item in self.history.load()],
            ["2", "3", "4"],
        )

    def test_corrupted_file_is_handled_safely(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{not valid json")
        self.assertEqual(self.history.load(), [])

    def test_non_list_json_is_handled_safely(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump({"unexpected": "object"}, file)
        self.assertEqual(self.history.load(), [])

    def test_non_dictionary_entries_are_ignored(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump([None, "bad", self.record("valid")], file)
        self.assertEqual(
            [item["expression"] for item in self.history.load()],
            ["valid"],
        )

    def test_clear_removes_all_history_entries(self):
        self.history.add(self.record("2+2"))
        self.history.clear()
        self.assertEqual(self.history.load(), [])

    def test_invalid_record_is_rejected(self):
        with self.assertRaises(ValueError):
            self.history.add("not a record")

    def test_record_fields_are_bounded(self):
        item = self.history.add(self.record("x" * 1000))
        self.assertEqual(len(item["expression"]), 500)

    def test_invalid_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            CalculationHistory(self.path, limit=0)


if __name__ == "__main__":
    unittest.main()
