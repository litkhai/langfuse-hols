-- The archive table. An event can be in more than one file, so the table keeps one row per id: the one from
-- the file written last. The sorting key holds only columns that never change for an id.
CREATE DATABASE IF NOT EXISTS audit;
CREATE TABLE IF NOT EXISTS audit.audit_archive
(
    id                String,
    timestamp         DateTime64(3, 'UTC'),
    org_id            LowCardinality(String),
    project_id        String,
    event_kind        LowCardinality(String),
    outcome           LowCardinality(String),
    outcome_reason    String,
    actor_type        LowCardinality(String),
    user_id           String,
    api_key_id        String,
    actor_name        String,
    actor_email       String,
    user_org_role     LowCardinality(String),
    user_project_role LowCardinality(String),
    resource_type     LowCardinality(String),
    resource_id       String,
    action            LowCardinality(String),
    surface           LowCardinality(String),
    route             String,
    before            String CODEC(ZSTD(3)),   -- '' when the group was off for that run
    after             String CODEC(ZSTD(3)),
    params            String CODEC(ZSTD(3)),
    resource_refs     Array(String),
    result_count      UInt32,
    source_file       LowCardinality(String),
    exported_at       DateTime('UTC')
)
ENGINE = ReplacingMergeTree(exported_at)
PARTITION BY toYYYYMM(timestamp)
ORDER BY (org_id, timestamp, id);
