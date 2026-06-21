from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class FieldProfile:
    field_name: str
    total_records: int = 0
    null_count: int = 0
    type_counts: Counter[str] = field(default_factory=Counter)
    distinct_values: set[str] = field(default_factory=set)
    distinct_overflow: bool = False
    sample_values: list[Any] = field(default_factory=list)

    def observe(self, value: Any, max_distinct_values: int) -> None:
        self.total_records += 1
        if value is None:
            self.null_count += 1
            self.type_counts["null"] += 1
            return

        type_name = type(value).__name__
        self.type_counts[type_name] += 1

        if len(self.sample_values) < 5:
            self.sample_values.append(value)

        value_key = _stable_value_key(value)
        if len(self.distinct_values) < max_distinct_values:
            self.distinct_values.add(value_key)
        elif value_key not in self.distinct_values:
            self.distinct_overflow = True

    def to_dict(self) -> dict[str, Any]:
        distinct_count: int | str = len(self.distinct_values)
        if self.distinct_overflow:
            distinct_count = f">={len(self.distinct_values)}"

        return {
            "field_name": self.field_name,
            "total_records": self.total_records,
            "null_count": self.null_count,
            "null_percentage": _percentage(self.null_count, self.total_records),
            "type_counts": dict(self.type_counts),
            "distinct_count": distinct_count,
            "sample_values": self.sample_values,
        }


@dataclass
class DatasetProfile:
    dataset_name: str
    source_path: str
    total_records: int
    fields: dict[str, FieldProfile]
    possible_primary_keys: list[str]
    relationship_candidates: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset_name": self.dataset_name,
            "source_path": self.source_path,
            "total_records": self.total_records,
            "possible_primary_keys": self.possible_primary_keys,
            "relationship_candidates": self.relationship_candidates,
            "fields": {
                field_name: profile.to_dict()
                for field_name, profile in sorted(self.fields.items())
            },
        }

    def to_markdown(self) -> str:
        lines = [
            f"# Data Profile: {self.dataset_name}",
            "",
            f"- Source path: `{self.source_path}`",
            f"- Total records: `{self.total_records}`",
            f"- Possible primary keys: `{', '.join(self.possible_primary_keys) or 'None detected'}`",
            f"- Relationship candidates: `{', '.join(self.relationship_candidates) or 'None detected'}`",
            "",
            "| Field | Nulls | Null % | Types | Distinct | Samples |",
            "|---|---:|---:|---|---:|---|",
        ]
        for field_name, profile in sorted(self.fields.items()):
            row = profile.to_dict()
            lines.append(
                "| {field} | {nulls} | {null_pct} | `{types}` | {distinct} | `{samples}` |".format(
                    field=field_name,
                    nulls=row["null_count"],
                    null_pct=row["null_percentage"],
                    types=json.dumps(row["type_counts"], sort_keys=True),
                    distinct=row["distinct_count"],
                    samples=json.dumps(row["sample_values"], default=str)[:120],
                )
            )
        lines.append("")
        return "\n".join(lines)


def profile_jsonl(
    path: Path,
    dataset_name: str,
    max_distinct_values: int = 1000,
) -> DatasetProfile:
    fields: dict[str, FieldProfile] = {}
    total_records = 0

    with path.open("r", encoding="utf-8") as file_obj:
        for line_number, line in enumerate(file_obj, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"Line {line_number} is not a JSON object.")

            total_records += 1
            flattened = _flatten_record(record)
            for field_name, value in flattened.items():
                fields.setdefault(field_name, FieldProfile(field_name)).observe(
                    value,
                    max_distinct_values=max_distinct_values,
                )

            for field_name, profile in fields.items():
                if field_name not in flattened:
                    profile.observe(None, max_distinct_values=max_distinct_values)

    return DatasetProfile(
        dataset_name=dataset_name,
        source_path=str(path),
        total_records=total_records,
        fields=fields,
        possible_primary_keys=_detect_primary_keys(fields, total_records),
        relationship_candidates=_detect_relationship_candidates(fields),
    )


def _flatten_record(record: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    flattened: dict[str, Any] = {}
    for key, value in record.items():
        field_name = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            flattened.update(_flatten_record(value, field_name))
        else:
            flattened[field_name] = value
    return flattened


def _detect_primary_keys(fields: dict[str, FieldProfile], total_records: int) -> list[str]:
    candidates = []
    for field_name, profile in fields.items():
        distinct_count = len(profile.distinct_values)
        if (
            total_records > 0
            and profile.null_count == 0
            and not profile.distinct_overflow
            and distinct_count == total_records
            and field_name.lower().endswith(("id", "_id"))
        ):
            candidates.append(field_name)
    return candidates


def _detect_relationship_candidates(fields: dict[str, FieldProfile]) -> list[str]:
    candidates = []
    for field_name in fields:
        lowered = field_name.lower()
        if lowered.endswith(("product_id", "ip_address", "client_ip", "country_code")):
            candidates.append(field_name)
    return candidates


def _stable_value_key(value: Any) -> str:
    try:
        return json.dumps(value, sort_keys=True, default=str)
    except TypeError:
        return str(value)


def _percentage(numerator: int, denominator: int) -> float:
    if denominator == 0:
        return 0.0
    return round(numerator / denominator * 100, 4)
