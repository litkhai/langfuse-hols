-- Questions an auditor asks, answered from the archive alone.

-- Who changed what, newest first
SELECT timestamp, if(actor_type = 'USER', actor_name, actor_type) AS actor, resource_type, action, resource_id
FROM audit.audit_archive FINAL WHERE event_kind = 'change' ORDER BY timestamp DESC, id LIMIT 8;

-- Who read one trace, and through what
SELECT if(actor_type = 'USER', actor_name, actor_type) AS actor, surface, route, outcome, count() AS events
FROM audit.audit_archive FINAL
WHERE event_kind = 'access' AND arrayExists(r -> r LIKE 'trace:%', resource_refs)
GROUP BY ALL ORDER BY events DESC, actor, route;

-- Refused reads
SELECT timestamp, actor_name, route, outcome_reason FROM audit.audit_archive FINAL WHERE outcome != 'success' ORDER BY timestamp;

-- Refused or failed changes: the outcome column says success, the result is in `after` (needs Change snapshots)
SELECT timestamp, actor_name, resource_type, action, outcome, JSONExtractString(after, 'outcome') AS outcome_in_after, JSONExtractString(after, 'error') AS error
FROM audit.audit_archive FINAL
WHERE event_kind = 'change' AND JSONExtractString(after, 'outcome') NOT IN ('', 'success')
ORDER BY timestamp, id;

-- Who changed the export or Access Logging itself
SELECT timestamp, if(actor_type = 'USER', actor_name, actor_type) AS actor, resource_type, action
FROM audit.audit_archive FINAL
WHERE resource_type = 'blobStorageIntegration' OR (resource_type = 'organization' AND after LIKE '%accessAuditLogEnabled%')
ORDER BY timestamp, id;
