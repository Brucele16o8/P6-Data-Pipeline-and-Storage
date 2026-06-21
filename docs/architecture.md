# AWS Data Pipeline Architecture

The original assignment mentions GCS, Cloud Functions, and BigQuery. This project uses the AWS equivalents:

| Original requirement | AWS implementation |
|---|---|
| Google Cloud Storage | Amazon S3 |
| Cloud Functions trigger | AWS Lambda triggered by S3 |
| BigQuery raw dataset | Amazon Redshift Serverless raw schema |
| BigQuery load job | Redshift `COPY` from S3 |
| Cloud logging | Amazon CloudWatch Logs |

## Flow

```text
product_information.jsonl / ip_locations.jsonl
        |
        v
Python exporter with validation and logging
        |
        v
S3 raw/source=<dataset>/ingestion_date=<date>/run_id=<run_id>/*.jsonl
        |
        v
S3 control/ready/source=<dataset>/run_id=<run_id>/_READY.json
        |
        v
Lambda loader
        |
        v
Redshift raw.<dataset>_json + ops.ingestion_audit
```

The `_READY.json` manifest is the trigger object. The data file is uploaded first; the manifest is uploaded only after validation, counting, checksum generation, and S3 upload succeed.

## Current Scope

The MVP demonstrates the pipeline with:

- `product_information.jsonl`
- `ip_locations.jsonl`

The large MongoDB raw event dataset is registered in `config/datasets.json` and can be added later without redesigning the pipeline.
