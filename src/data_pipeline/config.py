from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class DatasetConfig:
    name: str
    description: str
    local_path: Path
    source_name: str
    target_table: str
    file_format: str
    s3_raw_prefix: str
    s3_ready_prefix: str
    required_fields: tuple[str, ...]


@dataclass(frozen=True)
class ProjectConfig:
    aws_region: str
    bucket_env_var: str
    datasets: dict[str, DatasetConfig]

    def resolve_bucket(self, override: str | None = None) -> str:
        bucket = override or os.getenv(self.bucket_env_var)
        if not bucket:
            raise ValueError(
                "S3 bucket is required. Pass --bucket or set "
                f"{self.bucket_env_var}."
            )
        return bucket

    def get_dataset(self, dataset_name: str) -> DatasetConfig:
        try:
            return self.datasets[dataset_name]
        except KeyError as exc:
            available = ", ".join(sorted(self.datasets))
            raise ValueError(
                f"Unknown dataset {dataset_name!r}. Available: {available}"
            ) from exc


def load_project_config(config_path: Path) -> ProjectConfig:
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    datasets = {
        name: _parse_dataset(name, dataset)
        for name, dataset in raw["datasets"].items()
    }
    return ProjectConfig(
        aws_region=raw.get("aws_region", "ap-southeast-2"),
        bucket_env_var=raw.get("bucket_env_var", "DATA_PIPELINE_S3_BUCKET"),
        datasets=datasets,
    )


def _parse_dataset(name: str, dataset: dict[str, Any]) -> DatasetConfig:
    return DatasetConfig(
        name=name,
        description=dataset.get("description", ""),
        local_path=Path(dataset["local_path"]),
        source_name=dataset.get("source_name", name),
        target_table=dataset["target_table"],
        file_format=dataset.get("file_format", "jsonl").lower(),
        s3_raw_prefix=dataset["s3_raw_prefix"].strip("/"),
        s3_ready_prefix=dataset["s3_ready_prefix"].strip("/"),
        required_fields=tuple(dataset.get("required_fields", [])),
    )
