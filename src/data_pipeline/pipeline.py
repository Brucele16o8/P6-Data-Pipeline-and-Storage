from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

from data_pipeline.config import DatasetConfig, load_project_config
from data_pipeline.exporters import ExportStrategy, create_export_strategy
from data_pipeline.manifest import IngestionManifest, generate_run_id, sha256_file
from data_pipeline.storage import S3StorageAdapter, StorageAdapter

logger = logging.getLogger(__name__)


def export_to_s3(
    dataset_name: str,
    config_path: Path = Path("config/datasets.json"),
    bucket: str | None = None,
    dry_run: bool = False,
) -> IngestionManifest:
    """Assignment-facing entry point for exporting a configured dataset to S3."""
    # AWS replacement for the original assignment pseudocode:
    # export_to_gcs() -> export_to_s3()
    project_config = load_project_config(config_path)
    dataset = project_config.get_dataset(dataset_name)
    resolved_bucket = project_config.resolve_bucket(bucket)
    pipeline = RawIngestionPipeline.from_dataset_config(
        dataset,
        bucket=resolved_bucket,
        dry_run=dry_run,
    )
    return pipeline.run()


@dataclass
class RawIngestionPipeline:
    """Template Method for the raw ingestion workflow."""

    dataset: DatasetConfig
    exporter: ExportStrategy
    storage: StorageAdapter
    bucket: str
    dry_run: bool = False

    @classmethod
    def from_dataset_config(
        cls,
        dataset: DatasetConfig,
        bucket: str,
        dry_run: bool = False,
    ) -> "RawIngestionPipeline":
        return cls(
            dataset=dataset,
            exporter=create_export_strategy(dataset.file_format),
            storage=S3StorageAdapter(bucket=bucket),
            bucket=bucket,
            dry_run=dry_run,
        )

    def run(self) -> IngestionManifest:
        logger.info("Starting raw ingestion: dataset=%s", self.dataset.name)
        validation = self.exporter.prepare(
            self.dataset.local_path,
            required_fields=self.dataset.required_fields,
        )
        if not validation.is_valid:
            raise ValueError(
                f"Validation failed for {self.dataset.local_path}: "
                f"{validation.errors[:5]}"
            )

        manifest = self._build_manifest(record_count=validation.record_count)

        if self.dry_run:
            logger.info(
                "Dry run complete: dataset=%s run_id=%s records=%s",
                manifest.dataset_name,
                manifest.run_id,
                manifest.record_count,
            )
            return manifest

        data_key = _s3_key_from_uri(manifest.source_uri)
        ready_key = self._ready_key(manifest.run_id)

        self.storage.upload_file(self.dataset.local_path, data_key)
        self.storage.upload_json(manifest.to_dict(), ready_key)

        logger.info(
            "Raw ingestion completed: dataset=%s run_id=%s source_uri=%s ready_key=%s",
            manifest.dataset_name,
            manifest.run_id,
            manifest.source_uri,
            ready_key,
        )
        return manifest

    def _build_manifest(self, record_count: int) -> IngestionManifest:
        now = datetime.now(UTC)
        run_id = generate_run_id(now)
        data_key = self._data_key(run_id, now.date())
        return IngestionManifest(
            run_id=run_id,
            dataset_name=self.dataset.name,
            source_uri=f"s3://{self.bucket}/{data_key}",
            target_table=self.dataset.target_table,
            file_format=self.dataset.file_format,
            record_count=record_count,
            sha256=sha256_file(self.dataset.local_path),
            created_at_utc=now.isoformat(),
        )

    def _data_key(self, run_id: str, ingestion_date: date) -> str:
        return (
            f"{self.dataset.s3_raw_prefix}/"
            f"ingestion_date={ingestion_date.isoformat()}/"
            f"run_id={run_id}/"
            f"{self.dataset.local_path.name}"
        )

    def _ready_key(self, run_id: str) -> str:
        return f"{self.dataset.s3_ready_prefix}/run_id={run_id}/_READY.json"


def _s3_key_from_uri(uri: str) -> str:
    if not uri.startswith("s3://"):
        raise ValueError(f"Expected S3 URI, got {uri!r}")
    return uri.removeprefix("s3://").split("/", 1)[1]
