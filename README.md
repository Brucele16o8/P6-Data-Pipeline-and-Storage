# AWS Data Pipeline & Storage

This version converts the original GCP assignment to AWS.

The pipeline validates local JSONL files, uploads them to Amazon S3, writes a `_READY.json` manifest, triggers AWS Lambda from S3, and loads raw JSON into Amazon Redshift Serverless.

## Current datasets

- `product_information.jsonl`
- `ip_locations.jsonl`
- `raw_events_sample.jsonl` is configured for the later MongoDB backfill.

Place local files here:

```text
data/input/product_information.jsonl
data/input/ip_locations.jsonl
```

## Local commands

Direct local execution works without installing the package:

```bash
.venv/bin/python main.py list-datasets
```

Validate a dataset:

```bash
.venv/bin/python main.py validate --dataset product_information
.venv/bin/python main.py validate --dataset ip_locations
```

Profile a dataset:

```bash
.venv/bin/python main.py profile --dataset product_information
.venv/bin/python main.py profile --dataset ip_locations
```

For `product_information`, the profiling command intentionally writes the focused
`product_information_basic_react_data_*` reports. It includes top-level product
fields and `react_data_basic.*` only.

Dry-run an export without AWS upload:

```bash
.venv/bin/python main.py export --dataset product_information --dry-run --bucket example-bucket
```

Run a fixture-backed dry run before your real files are available:

```bash
.venv/bin/python main.py --config config/test_datasets.json export --dataset product_information --dry-run --bucket example-bucket
```

Upload to S3:

```bash
export DATA_PIPELINE_S3_BUCKET=<your-bucket>
.venv/bin/python main.py export --dataset product_information
.venv/bin/python main.py export --dataset ip_locations
```

After installing the package in editable mode, the same CLI is available as `data-pipeline`.

## Design patterns used

- Strategy: `JsonlExportStrategy` validates/prepares the selected file format.
- Factory Method: `create_export_strategy()` creates the correct export strategy.
- Adapter: `S3StorageAdapter` hides the boto3 S3 API behind a project interface.
- Template Method: `RawIngestionPipeline.run()` defines the ETL order.
- Observer: S3 object-created event invokes Lambda when `_READY.json` lands.
- Facade: `main.py` exposes simple CLI commands over the pipeline internals.

## Assignment-facing functions

- `export_to_s3()` is implemented in `src/data_pipeline/pipeline.py`.
- `trigger_redshift_load()` is implemented in `lambda_function/handler.py`.

## Deliverables

- Automated AWS raw ingestion pipeline
- S3-triggered Lambda loader
- Redshift raw tables and audit table
- JSONL validation and profiling reports
- GitHub-ready repository structure
