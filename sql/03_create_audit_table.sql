CREATE TABLE IF NOT EXISTS ops.ingestion_audit (
    run_id                 VARCHAR(100),
    dataset_name           VARCHAR(100),
    source_s3_uri          VARCHAR(2048),
    target_table           VARCHAR(256),
    source_record_count    BIGINT,
    loaded_row_count       BIGINT,
    status                 VARCHAR(30),
    started_at             TIMESTAMP,
    completed_at           TIMESTAMP,
    redshift_statement_id  VARCHAR(100),
    error_message          VARCHAR(65535)
);
