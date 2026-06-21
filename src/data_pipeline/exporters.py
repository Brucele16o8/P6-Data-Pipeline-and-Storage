from __future__ import annotations

import abc
from pathlib import Path

from data_pipeline.validation import ValidationResult, validate_jsonl_file


class ExportStrategy(abc.ABC):
    """Strategy for validating and preparing a source file for upload."""

    @abc.abstractmethod
    def prepare(self, input_path: Path, required_fields: tuple[str, ...]) -> ValidationResult:
        """Validate or convert the file before upload."""


class JsonlExportStrategy(ExportStrategy):
    """Raw JSONL strategy: validate, then upload the source file unchanged."""

    def prepare(self, input_path: Path, required_fields: tuple[str, ...]) -> ValidationResult:
        return validate_jsonl_file(input_path, required_fields=required_fields)


def create_export_strategy(file_format: str) -> ExportStrategy:
    if file_format == "jsonl":
        return JsonlExportStrategy()
    raise ValueError(
        f"Unsupported export format {file_format!r}. "
        "This ingestion MVP currently supports jsonl raw ingestion."
    )
