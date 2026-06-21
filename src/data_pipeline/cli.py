from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from data_pipeline.config import DatasetConfig, load_project_config
from data_pipeline.logging_config import configure_logging
from data_pipeline.pipeline import export_to_s3
from data_pipeline.profiling import profile_jsonl
from data_pipeline.validation import validate_jsonl_file


DEFAULT_CONFIG_PATH = Path("config/datasets.json")


def _load_dataset(config_path: Path, dataset_name: str) -> DatasetConfig:
    project_config = load_project_config(config_path)
    return project_config.get_dataset(dataset_name)


def export_dataset(args: argparse.Namespace) -> None:
    manifest = export_to_s3(
        dataset_name=args.dataset,
        config_path=args.config,
        bucket=args.bucket,
        dry_run=args.dry_run,
    )
    print(json.dumps(manifest.to_dict(), indent=2, sort_keys=True))


def validate_dataset(args: argparse.Namespace) -> None:
    dataset = _load_dataset(args.config, args.dataset)
    result = validate_jsonl_file(
        dataset.local_path,
        required_fields=dataset.required_fields,
        max_errors=args.max_errors,
    )
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))


def profile_dataset(args: argparse.Namespace) -> None:
    dataset = _load_dataset(args.config, args.dataset)
    report = profile_jsonl(
        dataset.local_path,
        dataset_name=dataset.name,
        max_distinct_values=args.max_distinct_values,
    )
    output_name = dataset.name

    if dataset.name == "product_information":
        report.fields = {
            field_name: field_profile
            for field_name, field_profile in report.fields.items()
            if _is_basic_product_field(field_name)
        }
        report.relationship_candidates = [
            field_name
            for field_name in report.relationship_candidates
            if _is_basic_product_field(field_name)
        ]
        output_name = "product_information_basic_react_data"

    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / f"{output_name}_profile.json"
    markdown_path = args.output_dir / f"{output_name}_profile.md"
    null_counts_path = args.output_dir / f"{output_name}_null_counts.csv"

    json_path.write_text(
        json.dumps(report.to_dict(), indent=2, sort_keys=True),
        encoding="utf-8",
    )
    markdown_path.write_text(report.to_markdown(), encoding="utf-8")
    _write_null_counts_csv(
        null_counts_path,
        dataset_name=dataset.name,
        target_table=dataset.target_table,
        report=report,
    )

    print(f"Wrote {json_path}")
    print(f"Wrote {markdown_path}")
    print(f"Wrote {null_counts_path}")


def _is_basic_product_field(field_name: str) -> bool:
    return (
        "." not in field_name
        and field_name not in {"react_data", "react_data_basic"}
    ) or field_name.startswith("react_data_basic.")


def _write_null_counts_csv(
    output_path: Path,
    dataset_name: str,
    target_table: str,
    report,
) -> None:
    rows = []
    for field_name, field_profile in sorted(report.fields.items()):
        field_summary = field_profile.to_dict()
        rows.append(
            {
                "dataset_name": dataset_name,
                "target_table": target_table,
                "column_name": field_name,
                "record_count": report.total_records,
                "null_count": field_summary["null_count"],
                "non_null_count": report.total_records - field_summary["null_count"],
                "null_percentage": field_summary["null_percentage"],
                "type_counts": json.dumps(field_summary["type_counts"], sort_keys=True),
                "distinct_count": field_summary["distinct_count"],
            }
        )

    with output_path.open("w", newline="", encoding="utf-8") as file_obj:
        writer = csv.DictWriter(file_obj, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def list_datasets(args: argparse.Namespace) -> None:
    project_config = load_project_config(args.config)
    for dataset_name, dataset in project_config.datasets.items():
        print(f"{dataset_name}: {dataset.local_path} -> {dataset.target_table}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AWS raw ingestion pipeline tools.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help="Path to dataset configuration JSON.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list-datasets")
    list_parser.set_defaults(func=list_datasets)

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("--dataset", required=True)
    export_parser.add_argument(
        "--bucket",
        default=None,
        help="S3 bucket name. Overrides the DATA_PIPELINE_S3_BUCKET environment variable.",
    )
    export_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and build the manifest without uploading to S3.",
    )
    export_parser.set_defaults(func=export_dataset)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--dataset", required=True)
    validate_parser.add_argument("--max-errors", type=int, default=20)
    validate_parser.set_defaults(func=validate_dataset)

    profile_parser = subparsers.add_parser("profile")
    profile_parser.add_argument("--dataset", required=True)
    profile_parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("reports"),
    )
    profile_parser.add_argument("--max-distinct-values", type=int, default=1000)
    profile_parser.set_defaults(func=profile_dataset)

    return parser


def main() -> None:
    configure_logging()
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
