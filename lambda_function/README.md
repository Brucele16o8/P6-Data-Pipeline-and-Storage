# Lambda Loader

This Lambda replaces the original Cloud Function/BigQuery load step with AWS:

S3 `_READY.json` manifest -> Lambda -> Redshift Data API -> raw Redshift table.

Required environment variables:

- `REDSHIFT_DATABASE`
- `REDSHIFT_WORKGROUP_NAME`
- `REDSHIFT_IAM_ROLE`
- `ALLOWED_DATASETS_JSON`

Example `ALLOWED_DATASETS_JSON`:

```json
{
  "product_information": "raw.product_information_json",
  "ip_locations": "raw.ip_locations_json",
  "raw_events": "raw.raw_events_json"
}
```
