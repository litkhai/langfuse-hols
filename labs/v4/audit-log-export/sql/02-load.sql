-- Load the export files that a manifest names. A file without a manifest belongs to a run that did not finish.
-- The structure is spelled out: a file written without the optional columns then gives empty values, not an
-- error. exported_at is the time the file was written, so the newest export of an event wins.
-- One INSERT per file format; running both again adds nothing after FINAL.
INSERT INTO audit.audit_archive
SELECT id, timestamp, org_id, project_id, event_kind, outcome, outcome_reason, actor_type, user_id, api_key_id, actor_name, actor_email,
       user_org_role, user_project_role, resource_type, resource_id, action, surface, route,
       ifNull(before, ''), ifNull(after, ''), ifNull(params, ''), resource_refs, result_count, _path, _time
FROM s3('http://minio:9000/audit-archive/langfuse/audit-lab-org/audit_logs/*.parquet', 'minio', 'miniosecret', 'Parquet',
        'id String, timestamp DateTime64(3, ''UTC''), org_id String, project_id String, event_kind String, outcome String, outcome_reason String,
         actor_type String, user_id String, api_key_id String, actor_name String, actor_email String, user_org_role String, user_project_role String,
         resource_type String, resource_id String, action String, surface String, route String,
         before Nullable(String), after Nullable(String), params Nullable(String), resource_refs Array(String), result_count UInt32')
WHERE _path IN (
    SELECT 'audit-archive/' || arrayJoin(JSONExtract(raw_blob, 'files', 'Array(Tuple(key String))')).key
    FROM s3('http://minio:9000/audit-archive/langfuse/audit-lab-org/manifests/*.json', 'minio', 'miniosecret', 'RawBLOB'));

INSERT INTO audit.audit_archive
SELECT id, timestamp, org_id, project_id, event_kind, outcome, outcome_reason, actor_type, user_id, api_key_id, actor_name, actor_email,
       user_org_role, user_project_role, resource_type, resource_id, action, surface, route,
       ifNull(before, ''), ifNull(after, ''), ifNull(params, ''), resource_refs, result_count, _path, _time
FROM s3('http://minio:9000/audit-archive/langfuse/audit-lab-org/audit_logs/*.jsonl.gz', 'minio', 'miniosecret', 'JSONEachRow',
        'id String, timestamp DateTime64(3, ''UTC''), org_id String, project_id String, event_kind String, outcome String, outcome_reason String,
         actor_type String, user_id String, api_key_id String, actor_name String, actor_email String, user_org_role String, user_project_role String,
         resource_type String, resource_id String, action String, surface String, route String,
         before Nullable(String), after Nullable(String), params Nullable(String), resource_refs Array(String), result_count UInt32')
WHERE _path IN (
    SELECT 'audit-archive/' || arrayJoin(JSONExtract(raw_blob, 'files', 'Array(Tuple(key String))')).key
    FROM s3('http://minio:9000/audit-archive/langfuse/audit-lab-org/manifests/*.json', 'minio', 'miniosecret', 'RawBLOB'));
