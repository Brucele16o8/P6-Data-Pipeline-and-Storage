from pathlib import Path
import unittest

from data_pipeline.profiling import profile_jsonl


class ProfilingTests(unittest.TestCase):
    def test_profile_jsonl_detects_counts_and_candidates(self):
        report = profile_jsonl(
            Path("tests/fixtures/valid_product_small.jsonl"),
            dataset_name="product_information",
        )

        self.assertEqual(report.total_records, 2)
        self.assertIn("product_id", report.fields)
        self.assertIn("product_id", report.possible_primary_keys)


if __name__ == "__main__":
    unittest.main()
