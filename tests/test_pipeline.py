from pathlib import Path
import unittest

from data_pipeline.config import DatasetConfig
from data_pipeline.pipeline import RawIngestionPipeline, export_to_s3


class PipelineTests(unittest.TestCase):
    def test_dry_run_builds_ready_manifest_without_s3_upload(self):
        dataset = DatasetConfig(
            name="product_information",
            description="fixture",
            local_path=Path("tests/fixtures/valid_product_small.jsonl"),
            source_name="product_information",
            target_table="raw.product_information_json",
            file_format="jsonl",
            s3_raw_prefix="raw/source=product_information",
            s3_ready_prefix="control/ready/source=product_information",
            required_fields=("product_id",),
        )

        pipeline = RawIngestionPipeline.from_dataset_config(
            dataset,
            bucket="example-bucket",
            dry_run=True,
        )

        manifest = pipeline.run()

        self.assertEqual(manifest.dataset_name, "product_information")
        self.assertEqual(manifest.target_table, "raw.product_information_json")
        self.assertEqual(manifest.record_count, 2)
        self.assertTrue(
            manifest.source_uri.startswith(
                "s3://example-bucket/raw/source=product_information/"
            )
        )
        self.assertTrue(manifest.source_uri.endswith("/valid_product_small.jsonl"))

    def test_export_to_s3_wrapper_builds_manifest_from_config(self):
        manifest = export_to_s3(
            dataset_name="ip_locations",
            config_path=Path("config/test_datasets.json"),
            bucket="example-bucket",
            dry_run=True,
        )

        self.assertEqual(manifest.dataset_name, "ip_locations")
        self.assertEqual(manifest.target_table, "raw.ip_locations_json")
        self.assertEqual(manifest.record_count, 2)
        self.assertTrue(
            manifest.source_uri.startswith("s3://example-bucket/raw/source=ip_locations/")
        )


if __name__ == "__main__":
    unittest.main()
