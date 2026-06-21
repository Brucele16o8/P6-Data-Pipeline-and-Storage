from __future__ import annotations

import json
import logging
import os
import time
from typing import Any
from urllib.parse import unquote_plus

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client("s3")
redshift = boto3.client("redshift-data")


def trigger_redshift_load(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """Assignment-facing Lambda entry point for loading S3 data into Redshift."""
    # AWS replacement for the original assignment pseudocode:
    # trigger_bigquery_load() -> trigger_redshift_load()
    results = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        if not key.endswith("_READY.json"):
            logger.info("Skipping non-ready object: s3://%s/%s", bucket, key)
            continue
        results.append(process_ready_manifest(bucket, key))
    return {"results": results}


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    return trigger_redshift_load(event, context)


def process_ready_manifest(bucket: str, key: str) -> dict[str, Any]:
    manifest = read_manifest(bucket, key)
    validate_manifest(manifest)

    run_id = manifest["run_id"]
    dataset_name = manifest["dataset_name"]

    if already_succeeded(run_id):
        logger.info("Run already succeeded, skipping: run_id=%s", run_id)
        return {"run_id": run_id, "dataset_name": dataset_name, "status": "SKIPPED"}

    try:
        insert_audit(manifest, status="STARTED")
        copy_sql = build_copy_sql(manifest)
        statement_id = execute_sql(copy_sql)
        wait_for_statement(statement_id)
        update_audit(
            run_id=run_id,
            status="SUCCEEDED",
            loaded_row_count=manifest["record_count"],
            redshift_statement_id=statement_id,
        )
        logger.info(
            "Loaded manifest successfully: run_id=%s dataset=%s",
            run_id,
            dataset_name,
        )
        return {
            "run_id": run_id,
            "dataset_name": dataset_name,
            "status": "SUCCEEDED",
            "statement_id": statement_id,
        }
    except Exception as exc:
        logger.exception("Failed to load manifest: run_id=%s", run_id)
        update_audit(
            run_id=run_id,
            status="FAILED",
            loaded_row_count=0,
            error_message=str(exc),
        )
        raise


def read_manifest(bucket: str, key: str) -> dict[str, Any]:
    response = s3.get_object(Bucket=bucket, Key=key)
    payload = response["Body"].read().decode("utf-8")
    return json.loads(payload)


def validate_manifest(manifest: dict[str, Any]) -> None:
    required = {
        "run_id",
        "dataset_name",
        "source_uri",
        "target_table",
        "format",
        "record_count",
        "sha256",
        "created_at_utc",
    }
    missing = sorted(required - manifest.keys())
    if missing:
        raise ValueError(f"Manifest is missing required keys: {missing}")

    allowed = json.loads(os.environ["ALLOWED_DATASETS_JSON"])
    expected_table = allowed.get(manifest["dataset_name"])
    if expected_table is None:
        raise ValueError(f"Dataset is not allowed: {manifest['dataset_name']}")
    if manifest["target_table"] != expected_table:
        raise ValueError(
            "Manifest target table does not match allow-list: "
            f"{manifest['target_table']} != {expected_table}"
        )
    if manifest["format"] != "jsonl":
        raise ValueError(f"Unsupported manifest format: {manifest['format']}")


def already_succeeded(run_id: str) -> bool:
    sql = (
        "SELECT COUNT(*) "
        "FROM ops.ingestion_audit "
        f"WHERE run_id = {_sql_string(run_id)} AND status = 'SUCCEEDED'"
    )
    statement_id = execute_sql(sql)
    wait_for_statement(statement_id)
    result = redshift.get_statement_result(Id=statement_id)
    return int(result["Records"][0][0]["longValue"]) > 0


def insert_audit(manifest: dict[str, Any], status: str) -> None:
    sql = f"""
INSERT INTO ops.ingestion_audit (
    run_id,
    dataset_name,
    source_s3_uri,
    target_table,
    source_record_count,
    loaded_row_count,
    status,
    started_at,
    completed_at,
    redshift_statement_id,
    error_message
)
VALUES (
    {_sql_string(manifest["run_id"])},
    {_sql_string(manifest["dataset_name"])},
    {_sql_string(manifest["source_uri"])},
    {_sql_string(manifest["target_table"])},
    {int(manifest["record_count"])},
    NULL,
    {_sql_string(status)},
    GETDATE(),
    NULL,
    NULL,
    NULL
)
"""
    statement_id = execute_sql(sql)
    wait_for_statement(statement_id)


def update_audit(
    run_id: str,
    status: str,
    loaded_row_count: int,
    redshift_statement_id: str | None = None,
    error_message: str | None = None,
) -> None:
    sql = f"""
UPDATE ops.ingestion_audit
SET
    status = {_sql_string(status)},
    loaded_row_count = {int(loaded_row_count)},
    completed_at = GETDATE(),
    redshift_statement_id = {_sql_string(redshift_statement_id)},
    error_message = {_sql_string(error_message)}
WHERE run_id = {_sql_string(run_id)}
"""
    statement_id = execute_sql(sql)
    wait_for_statement(statement_id)


def build_copy_sql(manifest: dict[str, Any]) -> str:
    target_table = manifest["target_table"]
    source_uri = manifest["source_uri"]
    iam_role = os.environ["REDSHIFT_IAM_ROLE"]
    return f"""
COPY {target_table}
FROM {_sql_string(source_uri)}
IAM_ROLE {_sql_string(iam_role)}
FORMAT JSON 'noshred';
"""


def execute_sql(sql: str) -> str:
    response = redshift.execute_statement(
        WorkgroupName=os.environ["REDSHIFT_WORKGROUP_NAME"],
        Database=os.environ["REDSHIFT_DATABASE"],
        Sql=sql,
    )
    return response["Id"]


def wait_for_statement(statement_id: str, timeout_seconds: int = 240) -> None:
    deadline = time.time() + timeout_seconds
    while True:
        response = redshift.describe_statement(Id=statement_id)
        status = response["Status"]
        if status == "FINISHED":
            return
        if status in {"FAILED", "ABORTED"}:
            raise RuntimeError(
                f"Redshift statement {statement_id} ended with {status}: "
                f"{response.get('Error', '')}"
            )
        if time.time() > deadline:
            raise TimeoutError(f"Timed out waiting for Redshift statement {statement_id}")
        time.sleep(2)


def _sql_string(value: str | None) -> str:
    if value is None:
        return "NULL"
    return "'" + str(value).replace("'", "''") + "'"
