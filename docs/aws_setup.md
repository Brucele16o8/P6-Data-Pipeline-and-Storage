# AWS Setup

## S3

Create one bucket and keep raw data immutable:

```text
s3://<bucket>/raw/source=product_information/...
s3://<bucket>/raw/source=ip_locations/...
s3://<bucket>/control/ready/source=product_information/...
s3://<bucket>/control/ready/source=ip_locations/...
```

Configure an S3 object-created notification for:

- Prefix: `control/ready/`
- Suffix: `_READY.json`
- Destination: Lambda loader

## Redshift Serverless

Create a namespace/workgroup and attach an IAM role that can read the raw S3 prefixes.

Run:

1. `sql/01_create_schemas.sql`
2. `sql/02_create_raw_tables.sql`
3. `sql/03_create_audit_table.sql`

## Lambda Environment Variables

```text
REDSHIFT_DATABASE=<database>
REDSHIFT_WORKGROUP_NAME=<workgroup>
REDSHIFT_IAM_ROLE=arn:aws:iam::<account-id>:role/<redshift-s3-read-role>
ALLOWED_DATASETS_JSON={"product_information":"raw.product_information_json","ip_locations":"raw.ip_locations_json","raw_events":"raw.raw_events_json"}
```
