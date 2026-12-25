# Step table

Run of 2026-12-25 (UTC) on Langfuse 4.105.0, ClickHouse 26.8.22.13. One row per action an account took in the UI or through the API: the message is what the page or the response said, word for word. Emails and keys are pixelated in the images.

| UTC | Step | Account | Action | Message | Image |
|---|---|---|---|---|---|
| 13:23:58 | 03 | organization key | `GET /api/public/organizations/audit-log-export` before any export exists | HTTP 404 Audit log export is not configured for this organization | — |
| 13:23:58 | 03 | organization key | `PUT /api/public/organizations/audit-log-export` with a complete body | HTTP 200 | — |
| 13:23:58 | 03 | organization key | `GET /api/public/organizations/audit-log-export` | HTTP 200 | — |
| 13:23:58 | 03 | organization key | `PUT /api/public/organizations/audit-log-export` with a prefix that lacks the trailing slash | HTTP 400 Invalid request data | — |
| 13:23:58 | 03 | organization key | `PUT /api/public/organizations/audit-log-export` with a project export's field `exportSource` | HTTP 400 Invalid request data | — |
| 13:23:58 | 03 | project key | `GET /api/public/organizations/audit-log-export` | HTTP 403 Access denied. The "orgAuditLogExport:CRUD" permission is required to access this resource. | — |
| 13:23:58 | 03 | project key | `PUT /api/public/organizations/audit-log-export` | HTTP 403 Access denied. The "orgAuditLogExport:CRUD" permission is required to access this resource. | — |
| 13:23:58 | 03 | project key | `DELETE /api/public/organizations/audit-log-export` | HTTP 403 Access denied. The "orgAuditLogExport:CRUD" permission is required to access this resource. | — |
| 13:23:58 | 03 | no key | `GET /api/public/organizations/audit-log-export` | HTTP 401 Invalid credentials. Confirm that you've configured the correct host. | — |
| 13:23:58 | 03 | no key | `PUT /api/public/organizations/audit-log-export` | HTTP 401 Invalid credentials. Confirm that you've configured the correct host. | — |
| 13:23:58 | 03 | no key | `DELETE /api/public/organizations/audit-log-export` | HTTP 401 Invalid credentials. Confirm that you've configured the correct host. | — |
| 13:23:58 | 03 | organization key | `DELETE /api/public/organizations/audit-log-export` | HTTP 200 Audit log export successfully deleted | — |
| 13:23:58 | 03 | organization key | `DELETE /api/public/organizations/audit-log-export` a second time | HTTP 404 Audit log export is not configured for this organization | — |
| 13:24:03 | 04 | admin | open Audit Logs before setup — opened | Settings / Access Logging / Organization Audit Logs | [001-admin-audit-page-empty-opened.jpg](screens/001-admin-audit-page-empty-opened.jpg) |
| 13:24:05 | 04 | admin | open Audit Logs before setup — reloaded | Settings / Access Logging / Organization Audit Logs | [002-admin-audit-page-empty-reloaded.jpg](screens/002-admin-audit-page-empty-reloaded.jpg) |
| 13:24:07 | 04 | member | open Audit Logs — opened | Access denied Contact your organization administrator to request access. | [003-member-audit-page-opened.jpg](screens/003-member-audit-page-opened.jpg) |
| 13:24:09 | 04 | member | open Audit Logs — reloaded | Access denied Contact your organization administrator to request access. | [004-member-audit-page-reloaded.jpg](screens/004-member-audit-page-reloaded.jpg) |
| 13:24:11 | 04 | member | open Scheduled audit log export — opened | Settings / Organization Name / Debug Information / AI Features | [005-member-export-page-opened.jpg](screens/005-member-export-page-opened.jpg) |
| 13:24:13 | 04 | member | open Scheduled audit log export — reloaded | Settings / Organization Name / Debug Information / AI Features | [006-member-export-page-reloaded.jpg](screens/006-member-export-page-reloaded.jpg) |
| 13:24:15 | 04 | admin | fill in the form and Save — empty form | Settings / Scheduled audit log export / Destination / Export settings | [007-admin-export-save-empty-form.jpg](screens/007-admin-export-save-empty-form.jpg) |
| 13:24:19 | 04 | admin | fill in the form and Save — filled in | Settings / Scheduled audit log export / Destination / Export settings | [008-admin-export-save-filled-in.jpg](screens/008-admin-export-save-filled-in.jpg) |
| 13:24:21 | 04 | admin | fill in the form and Save — after | Data exported up to Never (pending) · Scheduled audit log export Pending | [009-admin-export-save-after.jpg](screens/009-admin-export-save-after.jpg) |
| 13:24:23 | 04 | admin | fill in the form and Save — reloaded | Data exported up to Never (pending) · Scheduled audit log export Pending | [010-admin-export-save-reloaded.jpg](screens/010-admin-export-save-reloaded.jpg) |
| 13:24:27 | 04 | admin | Validate — after | Validation succeeded. Uploaded the test file langfuse/langfuse-validation-test-2026-12-25T13-24-25-440Z.txt. · Data exported up to Never (pending) · Scheduled audit log export Pending | [011-admin-export-validate-after.jpg](screens/011-admin-export-validate-after.jpg) |
| 13:24:29 | 04 | admin | Validate — reloaded | Data exported up to Never (pending) · Scheduled audit log export Pending | [012-admin-export-validate-reloaded.jpg](screens/012-admin-export-validate-reloaded.jpg) |
| 13:24:33 | 04 | admin | Run now, minutes after the first event — after | confirm: Are you sure you want to run the audit log export now? This will export all audit logs since the last export. · Data exported up to Never (pending) · Next export scheduled 12/25/2026, 2:00:00 PM · Scheduled audit log export Pending | [013-admin-export-run-now-early-after.jpg](screens/013-admin-export-run-now-early-after.jpg) |
| 13:24:35 | 04 | admin | Run now, minutes after the first event — reloaded | Data exported up to Never (pending) · Next export scheduled 12/25/2026, 2:00:00 PM · Scheduled audit log export Pending | [014-admin-export-run-now-early-reloaded.jpg](screens/014-admin-export-run-now-early-reloaded.jpg) |
| 13:24:37 | 04 | owner | open Scheduled audit log export — opened | Data exported up to Never (pending) · Next export scheduled 12/25/2026, 2:00:00 PM · Scheduled audit log export Pending | [015-owner-export-page-opened.jpg](screens/015-owner-export-page-opened.jpg) |
| 13:24:39 | 04 | owner | open Scheduled audit log export — reloaded | Data exported up to Never (pending) · Next export scheduled 12/25/2026, 2:00:00 PM · Scheduled audit log export Pending | [016-owner-export-page-reloaded.jpg](screens/016-owner-export-page-reloaded.jpg) |
| 13:24:41 | 04 | owner | open Audit Logs with the export set up — opened | Settings / Access Logging / Organization Audit Logs | [017-owner-audit-page-opened.jpg](screens/017-owner-audit-page-opened.jpg) |
| 13:24:43 | 04 | owner | open Audit Logs with the export set up — reloaded | Settings / Access Logging / Organization Audit Logs | [018-owner-audit-page-reloaded.jpg](screens/018-owner-audit-page-reloaded.jpg) |
| 13:24:44 | 04 | member | tRPC `auditLogExport.get` | HTTP 403 FORBIDDEN: Forbidden, user does not have access to this resource or action | — |
| 13:24:44 | 04 | member | tRPC `auditLogExport.update` | HTTP 403 FORBIDDEN: Forbidden, user does not have access to this resource or action | — |
| 13:24:44 | 04 | member | tRPC `auditLogExport.runNow` | HTTP 403 FORBIDDEN: Forbidden, user does not have access to this resource or action | — |
| 13:24:44 | 04 | member | tRPC `auditLogExport.validate` | HTTP 403 FORBIDDEN: Forbidden, user does not have access to this resource or action | — |
| 13:24:44 | 04 | member | tRPC `auditLogExport.delete` | HTTP 403 FORBIDDEN: Forbidden, user does not have access to this resource or action | — |
| 13:24:58 | 05 | organization key | create project `billing` | HTTP 201 | — |
| 13:25:09 | 05 | organization key | rename project `billing` to `invoicing` | HTTP 200 | — |
| 13:25:19 | 05 | project key | create prompt `greeting` | HTTP 201 | — |
| 13:25:28 | 05 | project key | delete prompt `greeting` | HTTP 204 | — |
| 13:25:31 | 05 | owner | open `/project/audit-lab-app/traces` — opened | Langfuse | [019-owner-traces-logging-off-opened.jpg](screens/019-owner-traces-logging-off-opened.jpg) |
| 13:25:33 | 05 | owner | open `/project/audit-lab-app/traces/f384cde6af213956e9e8a00b29a5115e` — opened | Langfuse | [020-owner-trace-logging-off-opened.jpg](screens/020-owner-trace-logging-off-opened.jpg) |
| 13:25:35 | 05 | project key | GET /api/public/v2/observations | HTTP 200 | — |
| 13:25:37 | 05 | owner | turn on Access Logging — off | Settings / Access Logging / Organization Audit Logs | [021-owner-access-logging-on-off.jpg](screens/021-owner-access-logging-on-off.jpg) |
| 13:25:38 | 05 | owner | turn on Access Logging — after | Settings / Access Logging / Organization Audit Logs | [022-owner-access-logging-on-after.jpg](screens/022-owner-access-logging-on-after.jpg) |
| 13:25:40 | 05 | owner | turn on Access Logging — reloaded | Settings / Access Logging / Organization Audit Logs | [023-owner-access-logging-on-reloaded.jpg](screens/023-owner-access-logging-on-reloaded.jpg) |
| 13:25:43 | 05 | owner | open `/project/audit-lab-app/traces` — opened | Langfuse | [024-owner-traces-logging-on-opened.jpg](screens/024-owner-traces-logging-on-opened.jpg) |
| 13:25:51 | 05 | owner | open `/project/audit-lab-app/traces/f384cde6af213956e9e8a00b29a5115e` — opened | Langfuse | [025-owner-trace-logging-on-opened.jpg](screens/025-owner-trace-logging-on-opened.jpg) |
| 13:26:08 | 05 | project key | GET /api/public/v2/observations | HTTP 200 | — |
| 13:26:18 | 05 | project key | GET /api/public/v3/scores | HTTP 200 | — |
| 13:26:29 | 05 | project key | GET /api/public/experiments | HTTP 200 | — |
| 13:26:38 | 05 | project key | MCP tool listObservations | HTTP 200 | — |
| 13:26:49 | 05 | owner | download the trace as JSON | HTTP 200 | — |
| 13:26:59 | 05 | outsider | read the trace without access | HTTP 401 UNAUTHORIZED: User is not a member of this project and this trace is not public | — |
| 13:27:09 | 05 | owner | start a batch export of the tracing table | HTTP 200 | — |
| 13:27:18 | 05 | owner | download the file of that batch export | HTTP 200 | — |
| 13:27:29 | 05 | owner | download the organization audit log | HTTP 200 | — |
| 13:27:31 | 05 | owner | open `/organization/audit-lab-org/settings/audit-logs` — opened | Settings / Access Logging / Organization Audit Logs | [026-owner-org-audit-log-opened.jpg](screens/026-owner-org-audit-log-opened.jpg) |
| 13:27:33 | 05 | owner | open `/project/audit-lab-app/settings/audit-logs` — opened | Langfuse | [027-owner-project-audit-log-opened.jpg](screens/027-owner-project-audit-log-opened.jpg) |
| 13:27:36 | 05 | owner | open `/project/audit-lab-app/prompts` — opened | Decoupled from code Deploy new prompts without application redeployment, making updates faster and easier · Edit in UI or programmatically Non-technical users can easily edit prompts in the UI. Developers can optionally update prompts programmatically via the API and SDKs · Performance optimized Cli | [028-owner-prompts-opened.jpg](screens/028-owner-prompts-opened.jpg) |
| 13:27:37 | 05 | organization key | GET the audit log export | HTTP 200 | — |
| 13:27:38 | 05 | organization key | GET /api/public/organizations/memberships | HTTP 200 | — |
| 13:27:39 | 05 | project key | GET /api/public/v2/prompts | HTTP 200 | — |
| 13:27:39 | 05 | project key | GET /api/public/v2/datasets | HTTP 200 | — |
| 13:27:40 | 05 | project key | GET /api/public/v2/metrics | HTTP 200 | — |
| 13:27:41 | 05 | wrong key | GET /api/public/v2/observations | HTTP 401 | — |
| 14:00:03 | 06 | organization key | `GET /api/public/organizations/audit-log-export` after the first scheduled run | syncStatus=up_to_date lastSyncAt=2026-12-25T13:40:00.065Z nextSyncAt=2026-12-25T14:20:00.000Z | — |
| 14:00:07 | 06 | owner | open the export after the first scheduled run — opened | Data exported up to 12/25/2026, 1:40:00 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [029-owner-after-window-1-opened.jpg](screens/029-owner-after-window-1-opened.jpg) |
| 14:00:09 | 06 | owner | open the export after the first scheduled run — reloaded | Data exported up to 12/25/2026, 1:40:00 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [030-owner-after-window-1-reloaded.jpg](screens/030-owner-after-window-1-reloaded.jpg) |
| 14:00:12 | 06 | admin | untick Change snapshots and Query details, Save — unticked | Data exported up to 12/25/2026, 1:40:00 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [031-admin-field-groups-off-unticked.jpg](screens/031-admin-field-groups-off-unticked.jpg) |
| 14:00:14 | 06 | admin | untick Change snapshots and Query details, Save — after | Data exported up to 12/25/2026, 1:40:00 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [032-admin-field-groups-off-after.jpg](screens/032-admin-field-groups-off-after.jpg) |
| 14:00:16 | 06 | admin | untick Change snapshots and Query details, Save — reloaded | Data exported up to 12/25/2026, 1:40:00 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [033-admin-field-groups-off-reloaded.jpg](screens/033-admin-field-groups-off-reloaded.jpg) |
| 14:01:03 | 06 | admin | Run now — after | confirm: Are you sure you want to run the audit log export now? This will export all audit logs since the last export. · Data exported up to 12/25/2026, 1:40:00 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Running | [034-admin-run-now-window-2-after.jpg](screens/034-admin-run-now-window-2-after.jpg) |
| 14:01:05 | 06 | admin | Run now — reloaded | Data exported up to 12/25/2026, 1:41:01 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [035-admin-run-now-window-2-reloaded.jpg](screens/035-admin-run-now-window-2-reloaded.jpg) |
| 14:01:07 | 06 | owner | open the export after Run now — opened | Data exported up to 12/25/2026, 1:41:01 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [036-owner-after-window-2-opened.jpg](screens/036-owner-after-window-2-opened.jpg) |
| 14:01:09 | 06 | owner | open the export after Run now — reloaded | Data exported up to 12/25/2026, 1:41:01 PM · Next export scheduled 12/25/2026, 2:20:00 PM · Scheduled audit log export Active | [037-owner-after-window-2-reloaded.jpg](screens/037-owner-after-window-2-reloaded.jpg) |
| 14:01:09 | 06 | organization key | `PUT` {'fileType': 'JSONL', 'compressed': True, 'exportFieldGroups': ['audit_query_details']} | HTTP 200 syncStatus=up_to_date lastSyncAt=2026-12-25T13:41:01.533Z | — |
| 14:20:03 | 06 | organization key | `PUT` {'fileType': 'PARQUET', 'exportFieldGroups': ['audit_snapshots', 'audit_query_details']} | HTTP 200 syncStatus=up_to_date lastSyncAt=2026-12-25T14:00:00.046Z | — |
| 14:20:37 | 06 | admin | Run now — after | confirm: Are you sure you want to run the audit log export now? This will export all audit logs since the last export. · Data exported up to 12/25/2026, 2:00:00 PM · Next export scheduled 12/25/2026, 2:40:00 PM · Scheduled audit log export Running | [038-admin-run-now-window-4-after.jpg](screens/038-admin-run-now-window-4-after.jpg) |
| 14:20:39 | 06 | admin | Run now — reloaded | Data exported up to 12/25/2026, 2:00:36 PM · Next export scheduled 12/25/2026, 2:40:00 PM · Scheduled audit log export Active | [039-admin-run-now-window-4-reloaded.jpg](screens/039-admin-run-now-window-4-reloaded.jpg) |
| 14:20:50 | 09 | admin | Reset — after | confirm: Are you sure you want to reset the audit log export for this organization? · Settings / Scheduled audit log export / Destination / Export settings | [040-admin-reset-after.jpg](screens/040-admin-reset-after.jpg) |
| 14:20:52 | 09 | admin | Reset — reloaded | Settings / Scheduled audit log export / Destination / Export settings | [041-admin-reset-reloaded.jpg](screens/041-admin-reset-reloaded.jpg) |
| 14:20:52 | 09 | organization key | `GET /api/public/organizations/audit-log-export` after Reset | HTTP 404 Audit log export is not configured for this organization | — |
| 14:20:54 | 09 | owner | open Audit Logs after Reset — opened | Settings / Access Logging / Organization Audit Logs | [042-owner-audit-page-after-reset-opened.jpg](screens/042-owner-audit-page-after-reset-opened.jpg) |
| 14:20:56 | 09 | owner | open Audit Logs after Reset — reloaded | Settings / Access Logging / Organization Audit Logs | [043-owner-audit-page-after-reset-reloaded.jpg](screens/043-owner-audit-page-after-reset-reloaded.jpg) |
| 14:20:57 | 09 | organization key | `PUT /api/public/organizations/audit-log-export` again, FULL_HISTORY | HTTP 200 syncStatus=idle lastSyncAt=None | — |
| 14:21:00 | 09 | admin | Run now — after | confirm: Are you sure you want to run the audit log export now? This will export all audit logs since the last export. · Data exported up to Never (pending) · Scheduled audit log export Running | [044-admin-run-now-after-reset-after.jpg](screens/044-admin-run-now-after-reset-after.jpg) |
| 14:21:02 | 09 | admin | Run now — reloaded | Data exported up to 12/25/2026, 2:00:59 PM · Next export scheduled 12/25/2026, 2:40:00 PM · Scheduled audit log export Active | [045-admin-run-now-after-reset-reloaded.jpg](screens/045-admin-run-now-after-reset-reloaded.jpg) |
| 14:21:25 | 10 | admin | tRPC `auditLogExport.runNow` | HTTP 200 | — |
| 14:21:42 | 10 | admin | tRPC `auditLogExport.runNow` | HTTP 200 | — |
