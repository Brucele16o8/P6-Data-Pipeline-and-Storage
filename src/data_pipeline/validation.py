from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ValidationResult:
    path: str
    record_count: int
    is_valid: bool
    errors: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "record_count": self.record_count,
            "is_valid": self.is_valid,
            "errors": list(self.errors),
        }


def validate_jsonl_file(
    path: Path,
    required_fields: tuple[str, ...] = (),
    max_errors: int = 20,
) -> ValidationResult:
    if not path.exists():
        return ValidationResult(
            path=str(path),
            record_count=0,
            is_valid=False,
            errors=(f"File does not exist: {path}",),
        )

    errors: list[str] = []
    record_count = 0

    with path.open("r", encoding="utf-8") as file_obj:
        for line_number, line in enumerate(file_obj, start=1):
            stripped = line.strip()
            if not stripped:
                continue

            try:
                record = json.loads(stripped)
            except json.JSONDecodeError as exc:
                errors.append(f"line {line_number}: invalid JSON: {exc}")
                if len(errors) >= max_errors:
                    break
                continue

            if not isinstance(record, dict):
                errors.append(f"line {line_number}: expected JSON object")
                if len(errors) >= max_errors:
                    break
                continue

            record_count += 1
            missing_fields = [
                field for field in required_fields
                if _get_nested_value(record, field) is None
            ]
            if missing_fields:
                errors.append(
                    f"line {line_number}: missing required fields {missing_fields}"
                )
                if len(errors) >= max_errors:
                    break

    return ValidationResult(
        path=str(path),
        record_count=record_count,
        is_valid=not errors,
        errors=tuple(errors),
    )


def _get_nested_value(record: dict[str, Any], dotted_field: str) -> Any:
    current: Any = record
    for part in dotted_field.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current
