from pathlib import Path
import unittest

from data_pipeline.validation import validate_jsonl_file


class ValidationTests(unittest.TestCase):
    def test_valid_jsonl_file_passes(self):
        result = validate_jsonl_file(
            Path("tests/fixtures/valid_product_small.jsonl"),
            required_fields=("product_id",),
        )

        self.assertTrue(result.is_valid)
        self.assertEqual(result.record_count, 2)

    def test_invalid_jsonl_file_fails(self):
        result = validate_jsonl_file(Path("tests/fixtures/invalid_json.jsonl"))

        self.assertFalse(result.is_valid)
        self.assertEqual(result.record_count, 1)
        self.assertIn("invalid JSON", result.errors[0])


if __name__ == "__main__":
    unittest.main()
