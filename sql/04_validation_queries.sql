SELECT COUNT(*) AS product_rows
FROM raw.product_information_json;

SELECT COUNT(*) AS ip_location_rows
FROM raw.ip_locations_json;

SELECT
    dataset_name,
    status,
    source_record_count,
    loaded_row_count,
    started_at,
    completed_at
FROM ops.ingestion_audit
ORDER BY started_at DESC;

SELECT payload
FROM raw.product_information_json
LIMIT 5;

SELECT payload
FROM raw.ip_locations_json
LIMIT 5;
