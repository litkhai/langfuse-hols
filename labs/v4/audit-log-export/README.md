# audit-log-export — organization audit logs to blob storage, read with ClickHouse

[English](#english) | [한국어](#한국어)

## English

> **Langfuse v4 track.** This lab pins its own version, 4.105.0, in [`lib.sh`](lib.sh); the export exists since 4.103.0.
> **Verified on Langfuse v4.105.0 / CH 26.8.22.13** (Enterprise licence, no SDK), 2026-12-25: steps 01–10 ran once, end to
> end, from empty volumes; 138 of 138 checks passed. No model calls. Issue
> [#147](https://github.com/litkhai/langfuse-hols/issues/147).

A self-hosted Langfuse with an Enterprise licence can write the audit log of a whole organization to S3-compatible
storage, Azure Blob Storage or Google Cloud Storage on a schedule. This lab sets that up through the public API and the
UI, does things whose audit events are known, compares every exported file with the `audit_logs` table event by event, and
loads the files into ClickHouse with one row per event.

**In short**

- **The files match the table.** Four windows held 40 rows, 39 distinct events. For each window the ids in
  the file and the ids in the table were the same, and so were the values of all 24 columns in the first file.
- **Reads are in the files only after Access Logging is turned on**, and then only some of them: traces, observations,
  scores and experiments. Reads of prompts, datasets, metrics, members and of the audit log itself leave no event.
- **The newest 20 minutes are always missing.** A run stops 20 minutes before now, so "Run now" right after a change
  exports nothing yet.
- **An event can arrive twice, and a file can lack columns.** Load by manifest, deduplicate by `id`, spell out the
  structure.
- **`outcome` does not show a refused change.** Two refused calls by a plain member are in the file with
  `outcome = success`; the refusal is only inside `after`, which one of the two switches removes.

### Contents

1. [What runs](#what-runs) · 2. [Setting it up, and who may](#setting-it-up-and-who-may) ·
3. [Which events are in the files](#which-events-are-in-the-files) · 4. [Files, manifests, windows](#files-manifests-windows) ·
5. [Reading and loading with ClickHouse](#reading-and-loading-with-clickhouse) · 6. [Worth knowing before you rely on it](#worth-knowing-before-you-rely-on-it) ·
7. [Run it](#run-it) · 8. [What was not checked](#what-was-not-checked) · 9. [Files](#files) · 10. [Sources](#sources)

### What runs

Langfuse web and worker 4.105.0, ClickHouse 26.8.22.13, Postgres, Redis and MinIO, as compose project
`lf-audit-export-lab` on 127.0.0.1:14300 (web) and 127.0.0.1:14900 (MinIO). The export goes to a bucket of its own,
`audit-archive`. All names, addresses and passwords are made up or generated.

| Account | Is | Used for |
|---|---|---|
| owner | organization OWNER | Access Logging, reads, exports |
| admin | organization ADMIN | sets up the export in the UI |
| member | organization MEMBER | what a plain member gets |
| outsider | in another organization | a refused read |
| organization key, project key | API keys | the public API |

Every action, with its time, account, exact message and image: **[results/steps.md](results/steps.md)**.
Every check with expected and measured value: [results/checks.tsv](results/checks.tsv).

### Setting it up, and who may

`/api/public/organizations/audit-log-export` takes `GET`, `PUT` and `DELETE` with an **organization** key.

| Caller | Call | Answer |
|---|---|---|
| organization key | `GET` before any export exists | 404 `Audit log export is not configured for this organization` |
| organization key | `PUT` with a complete body | 200; the secret access key is not in the response |
| organization key | `PUT`, prefix without a trailing slash | 400 `Prefix must be empty or end with a forward slash` |
| organization key | `PUT` with `exportSource`, a field of the project export | 400 `Unrecognized key` |
| project key | `GET`, `PUT`, `DELETE` | 403 `Access denied. The "orgAuditLogExport:CRUD" permission is required to access this resource.` |
| no key | `GET`, `PUT`, `DELETE` | 401 `Invalid credentials. Confirm that you've configured the correct host.` |
| organization key | `DELETE`, then again | 200 `Audit log export successfully deleted`, then 404 |

In the UI it is *Organization settings → Audit Logs → Blob Storage → Configure*. ADMIN and OWNER can open it. An admin
filled in the form, saved, reloaded, and pressed **Validate**: "Validation succeeded. Uploaded the test file …". Seconds
later the bucket was empty again; Langfuse deletes the test file.

![The export form, saved and reloaded, as the organization admin sees it](results/screens/010-admin-export-save-reloaded.jpg)

What a plain **member** gets:

- *Audit Logs* page: "Access denied. Contact your organization administrator to request access."
  ([image](results/screens/003-member-audit-page-opened.jpg))
- The URL of the export page: no message. The *General* settings page opens instead, also after a reload
  ([image](results/screens/006-member-export-page-reloaded.jpg)).
- The five calls behind the page (`get`, `update`, `runNow`, `validate`, `delete`): 403 "Forbidden, user does not have
  access to this resource or action". The stored configuration did not change.

### Which events are in the files

Step 05 ran each action alone and took the new rows of `audit_logs` as that action's events
([results/events.tsv](results/events.tsv)). Step 07 then looked up their ids in the exported file: all 22 were in
the file of window 1, each once, and none in the next two.

**Changes are always recorded** — project create and update, prompt create and delete, Access Logging itself, the
export's own set-up, "Run now" and "Validate". **Reads need Access Logging**, a switch on the organization's Audit Logs
page that is off by default. With it off, the tracing table, a trace and `GET /api/public/v2/observations` left no event.
With it on:

| Action | Events | In the files |
|---|---|---|
| Open the tracing table | `observation.list`, `observation.read` (`trpc`) | yes |
| Open a trace | 5 events: `trace.read` ×2, `observation.read` ×2, `score.list` (`trpc`) | yes |
| Download a trace as JSON | `trace.download` (`internal-api`) | yes |
| `GET /api/public/v2/observations` | `observation.list` (`public-api`) | yes |
| `GET /api/public/v3/scores` | `score.list` (`public-api`) | yes |
| `GET /api/public/experiments` | `experiment.list` (`public-api`) | yes |
| MCP tool `listObservations` | `observation.list` (`mcp`) | yes |
| Read a trace without access, in the UI | `trace.read`, `outcome = denied`, `outcome_reason = UNAUTHORIZED` | yes |
| Start a batch export | `batchExport.export` (access) and `batchExport.create` (change) | yes |
| Download the file of a batch export | `batchExport.download`, a **change** event | yes |
| Download the organization's audit log | `organization.downloadAuditLogs`, a **change** event | yes |
| Open the organization's or a project's audit log | none | no |
| Open Prompts, `GET /api/public/v2/prompts` | none | no |
| `GET /api/public/v2/datasets`, `GET /api/public/v2/metrics` | none | no |
| `GET` the export configuration, `GET` the organization's memberships | none | no |
| API call with a wrong key (401) | none | no |
| A scheduled export run writing a file | none | no |

One page view leaves several events, so count people and resources, not rows.

**Columns.** Two switches, *Change snapshots* and *Query details*, decide on five columns:

| Setting | Columns |
|---|---|
| always | `id` `timestamp` `org_id` `project_id` `event_kind` `outcome` `outcome_reason` `actor_type` `user_id` `api_key_id` `actor_name` `actor_email` `user_org_role` `user_project_role` `resource_type` `resource_id` `action` `surface` `route` (19) |
| Change snapshots (`audit_snapshots`) | + `before` `after` |
| Query details (`audit_query_details`) | + `params` `resource_refs` `result_count` |
| never | `ip` `user_agent` `request_id` `support_access` `inserted_at` |

The table does hold an IP address for 11 and a user agent and request ID for 27 of the 44 events stored by then; the files do not.

**What leaves the instance.** With snapshots on, `before` and `after` carry the full text of prompts, also of a prompt
that has been deleted since. Core columns carry names and email addresses of users. The bucket's secret, the API secret
keys and the input of the trace that was read were in no row. A read event lists which traces and observations it
returned (`resource_refs`), not their content.

### Files, manifests, windows

```
langfuse/<orgId>/audit_logs/2026-12-25T13-40-00.parquet     one file per run, named after the end of the window
langfuse/<orgId>/manifests/2026-12-25T13-40-00.json         written after the file
```

The manifest names the window, the file, its size and its row count (raw output:
[results/run/07-files.txt](results/run/07-files.txt)):

```json
{
  "version": 1,
  "orgId": "audit-lab-org",
  "windowColumn": "inserted_at",
  "exportSource": "AUDIT_LOGS",
  "window": {
    "minTimestamp": "2026-12-25T13:23:58.141Z",
    "maxTimestamp": "2026-12-25T13:40:00.065Z"
  },
  "maxTimestamp": "2026-12-25T13:40:00.065Z",
  "createdAt": "2026-12-25T14:00:00.103Z",
  "tables": [
    "audit_logs"
  ],
  "files": [
    { "key": "langfuse/audit-lab-org/audit_logs/2026-12-25T13-40-00.parquet", "table": "audit_logs",
      "fileType": "PARQUET", "format": "parquet", "compressed": false, "contentType": "application/vnd.apache.parquet",
      "sizeBytes": 16626, "rowCount": 32 }
  ]
}
```

`windowColumn` is `inserted_at`: a file holds the events **stored** in its window, whatever time they carry. Four windows
were made to differ:

| Window | Started by | Settings | Range (UTC) | Rows | What it shows |
|---|---|---|---|---|---|
| 1 | scheduler | Parquet, both groups | 13:23:58 – 13:40:00 | 32 | the events of steps 02–05 |
| 2 | "Run now" | Parquet, both groups off | 13:40:00 – 13:41:01 | 4 | a late row, a row stored twice, a support-access row |
| 3 | scheduler | JSONL + gzip, query details only | 13:41:01 – 14:00:00 | 2 | another format and column set |
| 4 | "Run now" | Parquet, both groups | 14:00:00 – 14:00:36 | 2 | an event of window 1, stored again |

- Each window starts exactly where the one before it ended.
- **Late row:** an event with a `timestamp` five days back, stored during window 2, is in the file of window 2. A
  consumer that picks files by event time would miss it.
- **Twice in one window:** the export writes it once. Checked in step 09 with merges stopped, because in window 2
  ClickHouse had already merged the two rows. **Twice across windows:** the event of window 1 that was stored again later
  is in window 1 and in window 4.
- **Behind the window:** a row whose `inserted_at` lies in a window that had been exported already was in none of the four
  files. The 20-minute margin is there to make this rare; the row was made by hand here.
- **Support access:** rows flagged `support_access` stay in the table and are not exported.
- **An empty window** still produces a file with 0 rows and a manifest (step 10).

**When a run happens.** The scheduler looks every 20 minutes, on the clock. A window ends 20 minutes before its run, and
each run covers at most one interval; when it is behind, the runs queue up one after another. The first scheduled run was
at 14:00 and exported up to 13:40.

![The export page after the first scheduled run: exported up to, next run, status Active](results/screens/029-owner-after-window-1-opened.jpg)

**Reset** deletes the configuration, not the files. After setting the export up again with *Full history*, one "Run now"
wrote 2 windows from the oldest event on, so every event came a second time, together with the row that had been
stored behind the window.

### Reading and loading with ClickHouse

`s3()` reads the files in place; compression follows from the file name:

```sql
SELECT _file, count(), uniqExact(id)
FROM s3('http://minio:9000/audit-archive/langfuse/audit-lab-org/audit_logs/*.parquet', '…', '…', 'Parquet')
GROUP BY _file;
```

Two things to handle, both measured in step 08:

- **Files with different columns.** Asking the window 2 file for `before` ends in
  `Code 47: Unknown expression or function identifier 'before'`. With the structure given as the fourth argument, the
  missing columns are NULL and all rows are read.
- **A file without a manifest.** A run that stops between the two uploads leaves one. A glob reads it; a load that takes
  its file list from the manifests does not.

[`sql/02-load.sql`](sql/02-load.sql) does both and fills [`audit.audit_archive`](sql/01-archive.sql), a
`ReplacingMergeTree(exported_at)` ordered by `(org_id, timestamp, id)`:

| | `count()` | `count()` with `FINAL` |
|---|---|---|
| after the first load | 39 | 39 |
| after loading the same files again | 78 | 39 |
| after `OPTIMIZE … FINAL` | 39 | 39 |
| after the reset, the full export and a third load (step 09) | not read | 40 |

Compared with `audit_logs`, the archive lacked two events: the support-access row and the row stored behind the window.
After the reset and the full export, the second one had arrived. The change of window 2, exported first without
snapshots, now has its snapshot, because the newest export of an event replaces the older one.
Queries for an auditor — who changed what, who read one trace, refused reads, refused changes, who touched the export —
are in [`sql/03-questions.sql`](sql/03-questions.sql); their output is in
[results/run/08-clickhouse.txt](results/run/08-clickhouse.txt).

### Worth knowing before you rely on it

- **Refused changes say `outcome = success`.** The member's `runNow` and `validate` were answered with 403. Both are in
  the file as `change` events with `outcome = success` and `after = {"outcome":"failure","error":"FORBIDDEN"}`. An alert
  on `outcome != 'success'` finds refused reads only; read the field inside `after` as well, and keep *Change snapshots*
  on for it. The refused `get`, `update` and `delete` left no event.
- **Turn Access Logging on first.** Reads from before that are not recorded and cannot be exported later.
- **Watch `lastSyncAt`.** The API returns `syncStatus`, `lastSyncAt`, `nextSyncAt` and `lastError`; a `lastSyncAt` that
  stops moving means the schedule has stopped. According to the source, a failed run also sends mail to administrators,
  and an export whose bucket or credentials are at fault is switched off. Neither was run here.
- **No IP address in the files.** If your audit needs it, read it from the table.

### Run it

Needs Docker with Compose, `python3` (standard library only), Node with [Playwright](https://playwright.dev) for the
screenshots, and `LANGFUSE_EE_LICENSE_KEY` in `_base/.env`. About 60 minutes, nearly all of it waiting for windows.

```bash
export PLAYWRIGHT=/path/to/node_modules/playwright/index.mjs
# export LF_ENV_FILE=/path/to/.env        # if the licence key is not in _base/.env
./01-up.sh
for s in 02-setup 03-public-api 04-ui 05-events 06-windows 07-files 08-clickhouse 09-reset 10-empty-window; do python3 $s.py || break; done
./99-down.sh --purge                      # containers, volumes and generated keys
```

Start again from empty volumes to repeat it: the steps expect the state the one before left.

### What was not checked

- Amazon S3, Azure Blob Storage and Google Cloud Storage; only MinIO.
- CSV and JSON files, uncompressed JSONL; hourly, daily and weekly schedules; the modes "from today" and "from a custom
  date"; several organizations exporting at once.
- Large volumes. The biggest file had 38 rows.
- A storage outage or a failed run, and what Langfuse then reports. The file without a manifest was made by hand.
- Sessions, comments and media in the UI, the other MCP tools, and `LANGFUSE_AUDIT_LOG_ACCESS_EVENTS=enforced`.
- Real support access: the flag was set on a copied row.
- Langfuse Cloud.

### Files

| File | Does |
|---|---|
| [`01-up.sh`](01-up.sh) · [`99-down.sh`](99-down.sh) | start; stop (`--purge` removes volumes and generated keys) |
| [`02-setup.py`](02-setup.py) | accounts, organization key, one trace with a score |
| [`03-public-api.py`](03-public-api.py) · [`04-ui.py`](04-ui.py) | set-up through the API and the UI, with refusals |
| [`05-events.py`](05-events.py) | known actions and the events they leave |
| [`06-windows.py`](06-windows.py) · [`07-files.py`](07-files.py) | four windows; files and manifests against the table |
| [`08-clickhouse.py`](08-clickhouse.py) · [`sql/`](sql/) | read, load twice, query |
| [`09-reset.py`](09-reset.py) · [`10-empty-window.py`](10-empty-window.py) | reset, full export, load again; a window without events |
| [`lablib.py`](lablib.py) · [`lib.sh`](lib.sh) · [`ui.mjs`](ui.mjs) · [`docker-compose.yml`](docker-compose.yml) | helpers, browser driver, stack |
| [`results/`](results/) | raw output per step, checks, step table, screenshots |

### Sources

- Langfuse docs: [audit logs](https://langfuse.com/docs/administration/audit-logs)
- Langfuse pull requests [#22565](https://github.com/langfuse/langfuse/pull/22565) and
  [#22586](https://github.com/langfuse/langfuse/pull/22586); source read at tag
  [v4.105.0](https://github.com/langfuse/langfuse/tree/v4.105.0)
- ClickHouse docs: [`s3` table function](https://clickhouse.com/docs/sql-reference/table-functions/s3),
  [ReplacingMergeTree](https://clickhouse.com/docs/engines/table-engines/mergetree-family/replacingmergetree)

## 한국어

> **Langfuse v4 트랙.** 이 랩은 자체적으로 4.105.0을 고정해 씁니다([`lib.sh`](lib.sh)). 예약 내보내기는 4.103.0부터 있습니다.
> **검증 환경: Langfuse v4.105.0 / CH 26.8.22.13**(Enterprise 라이선스, SDK 사용 안 함), 2026-12-25. 빈 볼륨에서 01–10단계를 처음부터
> 끝까지 한 번에 실행했습니다. 검사 138건을 모두 통과했습니다. 모델 호출은 없습니다. 이슈
> [#147](https://github.com/litkhai/langfuse-hols/issues/147).

Enterprise 라이선스가 있는 셀프호스팅 Langfuse는 조직 전체의 감사 로그를 S3 호환 스토리지, Azure Blob Storage, Google Cloud
Storage에 주기적으로 내보낼 수 있습니다. 이 랩에서는 공개 API와 UI로 내보내기를 설정하고, 어떤 이벤트가 남는지 아는 작업을 실행한 뒤,
내보낸 파일을 `audit_logs` 테이블과 이벤트 단위로 비교합니다. 마지막으로 파일을 ClickHouse에 이벤트당 한 행으로 적재합니다.

**요약**

- **파일과 테이블이 일치합니다.** 네 구간에 40행, 중복을 뺀 이벤트는 39건이었습니다. 구간마다 파일의 id와 테이블의 id가 같았고,
  첫 파일은 24개 컬럼의 값까지 모두 같았습니다.
- **조회 기록은 Access Logging을 켠 뒤부터 파일에 들어갑니다.** 그것도 trace, observation, score, experiment 조회만입니다. 프롬프트,
  데이터셋, 메트릭, 멤버, 감사 로그 자체를 조회한 것은 이벤트로 남지 않습니다.
- **최근 20분은 항상 빠집니다.** 내보내기는 현재 시각의 20분 전까지만 다루므로, 변경 직후에 "Run now"를 눌러도 그 변경은 아직 나오지 않습니다.
- **같은 이벤트가 두 번 올 수 있고, 컬럼이 없는 파일도 있습니다.** 매니페스트를 기준으로 적재하고, `id`로 중복을 없애고, 스키마는 직접
  지정하세요.
- **거부된 변경은 `outcome`으로 구분되지 않습니다.** 일반 멤버의 호출 두 건이 거부됐는데 파일에는 `outcome = success`로 들어 있습니다.
  거부됐다는 사실은 `after` 안에만 있고, 이 컬럼은 설정 하나로 빠질 수 있습니다.

### 목차

1. [구성](#구성) · 2. [설정 방법과 권한](#설정-방법과-권한) · 3. [파일에 들어가는 이벤트](#파일에-들어가는-이벤트) ·
4. [파일, 매니페스트, 구간](#파일-매니페스트-구간) · 5. [ClickHouse로 읽고 적재하기](#clickhouse로-읽고-적재하기) ·
6. [운영 전에 알아둘 점](#운영-전에-알아둘-점) · 7. [실행 방법](#실행-방법) · 8. [확인하지 않은 것](#확인하지-않은-것) ·
9. [파일 목록](#파일-목록) · 10. [출처](#출처)

### 구성

Langfuse web·worker 4.105.0, ClickHouse 26.8.22.13, Postgres, Redis, MinIO를 compose 프로젝트 `lf-audit-export-lab`로 띄웁니다. 포트는
127.0.0.1:14300(web)과 127.0.0.1:14900(MinIO)입니다. 내보낸 파일은 전용 버킷 `audit-archive`에 쌓입니다. 이름, 주소, 비밀번호는 모두
가상이거나 실행할 때 생성한 값입니다.

| 계정 | 역할 | 용도 |
|---|---|---|
| owner | 조직 OWNER | Access Logging, 조회, 내보내기 |
| admin | 조직 ADMIN | UI에서 예약 내보내기 설정 |
| member | 조직 MEMBER | 일반 멤버에게 보이는 결과 확인 |
| outsider | 다른 조직 소속 | 거부되는 조회 |
| 조직 키, 프로젝트 키 | API 키 | 공개 API |

모든 작업의 시각, 계정, 메시지 원문, 화면: **[results/steps.md](results/steps.md)**.
모든 검사의 기댓값과 측정값: [results/checks.tsv](results/checks.tsv).

### 설정 방법과 권한

`/api/public/organizations/audit-log-export`는 **조직** 키로 `GET`, `PUT`, `DELETE`를 받습니다.

| 호출한 쪽 | 호출 | 응답 |
|---|---|---|
| 조직 키 | 설정이 없을 때 `GET` | 404 `Audit log export is not configured for this organization` |
| 조직 키 | 필요한 값을 모두 넣은 `PUT` | 200. 응답에 secret access key는 없음 |
| 조직 키 | prefix 끝에 `/`가 없는 `PUT` | 400 `Prefix must be empty or end with a forward slash` |
| 조직 키 | 프로젝트 내보내기의 필드인 `exportSource`를 넣은 `PUT` | 400 `Unrecognized key` |
| 프로젝트 키 | `GET`, `PUT`, `DELETE` | 403 `Access denied. The "orgAuditLogExport:CRUD" permission is required to access this resource.` |
| 키 없음 | `GET`, `PUT`, `DELETE` | 401 `Invalid credentials. Confirm that you've configured the correct host.` |
| 조직 키 | `DELETE` 두 번 | 200 `Audit log export successfully deleted`, 두 번째는 404 |

UI에서는 *Organization settings → Audit Logs → Blob Storage → Configure*로 들어갑니다. ADMIN과 OWNER가 열 수 있습니다. admin 계정으로 양식을
채워 저장하고 새로고침한 뒤 **Validate**를 누르면 "Validation succeeded. Uploaded the test file …"가 나옵니다. 몇 초 뒤 버킷은 다시
비어 있었습니다. 테스트 파일은 Langfuse가 지웁니다.

![저장하고 새로고침한 내보내기 양식, 조직 admin 화면](results/screens/010-admin-export-save-reloaded.jpg)

일반 **member** 계정의 결과는 다음과 같습니다.

- *Audit Logs* 페이지: "Access denied. Contact your organization administrator to request access."
  ([화면](results/screens/003-member-audit-page-opened.jpg))
- 내보내기 페이지 URL을 직접 열 때: 안내 메시지 없이 *General* 설정 페이지가 열립니다. 새로고침해도 같습니다
  ([화면](results/screens/006-member-export-page-reloaded.jpg)).
- 그 페이지가 쓰는 호출 다섯 가지(`get`, `update`, `runNow`, `validate`, `delete`): 403 "Forbidden, user does not have access to this
  resource or action". 저장된 설정은 바뀌지 않았습니다.

### 파일에 들어가는 이벤트

05단계에서는 작업을 하나씩 따로 실행하고, 그때 `audit_logs`에 새로 생긴 행을 그 작업의 이벤트로 기록했습니다
([results/events.tsv](results/events.tsv)). 07단계에서 그 id를 내보낸 파일에서 찾았습니다. 22건 모두 첫 번째 구간의 파일에 한 번씩
있었고, 다음 두 구간에는 하나도 없었습니다.

**변경은 항상 기록됩니다.** 프로젝트 생성·수정, 프롬프트 생성·삭제, Access Logging 전환, 내보내기 설정, "Run now", "Validate"가 여기에
해당합니다. **조회는 Access Logging을 켜야 기록됩니다.** 조직의 Audit Logs 페이지에 있는 스위치이고 기본값은 꺼짐입니다. 꺼진 상태에서는
트레이싱 표, trace 화면, `GET /api/public/v2/observations` 모두 이벤트가 없었습니다. 켠 뒤의 결과는 다음과 같습니다.

| 작업 | 남은 이벤트 | 파일에 있음 |
|---|---|---|
| 트레이싱 표 열기 | `observation.list`, `observation.read`(`trpc`) | 예 |
| trace 하나 열기 | 5건: `trace.read` ×2, `observation.read` ×2, `score.list`(`trpc`) | 예 |
| trace를 JSON으로 다운로드 | `trace.download`(`internal-api`) | 예 |
| `GET /api/public/v2/observations` | `observation.list`(`public-api`) | 예 |
| `GET /api/public/v3/scores` | `score.list`(`public-api`) | 예 |
| `GET /api/public/experiments` | `experiment.list`(`public-api`) | 예 |
| MCP 도구 `listObservations` | `observation.list`(`mcp`) | 예 |
| 권한 없는 trace를 UI로 조회 | `trace.read`, `outcome = denied`, `outcome_reason = UNAUTHORIZED` | 예 |
| 배치 내보내기 시작 | `batchExport.export`(조회)와 `batchExport.create`(변경) | 예 |
| 배치 내보내기 파일 다운로드 | `batchExport.download`, **변경** 이벤트 | 예 |
| 조직 감사 로그 다운로드 | `organization.downloadAuditLogs`, **변경** 이벤트 | 예 |
| 조직 또는 프로젝트의 감사 로그 화면 열기 | 없음 | 아니요 |
| 프롬프트 화면, `GET /api/public/v2/prompts` | 없음 | 아니요 |
| `GET /api/public/v2/datasets`, `GET /api/public/v2/metrics` | 없음 | 아니요 |
| 내보내기 설정 `GET`, 조직 멤버 목록 `GET` | 없음 | 아니요 |
| 잘못된 키로 API 호출(401) | 없음 | 아니요 |
| 예약 내보내기가 파일을 쓰는 것 | 없음 | 아니요 |

화면을 한 번 열어도 이벤트는 여러 건 남습니다. 행 수가 아니라 사용자와 리소스를 기준으로 세세요.

**컬럼.** *Change snapshots*와 *Query details* 두 설정이 컬럼 다섯 개를 좌우합니다.

| 설정 | 컬럼 |
|---|---|
| 항상 | `id` `timestamp` `org_id` `project_id` `event_kind` `outcome` `outcome_reason` `actor_type` `user_id` `api_key_id` `actor_name` `actor_email` `user_org_role` `user_project_role` `resource_type` `resource_id` `action` `surface` `route` (19개) |
| Change snapshots(`audit_snapshots`) | + `before` `after` |
| Query details(`audit_query_details`) | + `params` `resource_refs` `result_count` |
| 내보내지 않음 | `ip` `user_agent` `request_id` `support_access` `inserted_at` |

테이블에는 그때까지 저장된 44건 가운데 IP 주소가 11건, user agent와 request ID가 27건에 있습니다. 파일에는 없습니다.

**인스턴스 밖으로 나가는 내용.** 스냅샷을 켜면 `before`와 `after`에 프롬프트 전문이 들어갑니다. 이미 삭제한 프롬프트도 마찬가지입니다. 기본
컬럼에는 사용자의 이름과 이메일 주소가 있습니다. 버킷의 secret, API secret key, 조회한 trace의 입력 내용은 어느 행에도 없었습니다. 조회
이벤트에는 어떤 trace와 observation을 돌려줬는지만 남고(`resource_refs`) 내용은 남지 않습니다.

### 파일, 매니페스트, 구간

```
langfuse/<orgId>/audit_logs/2026-12-25T13-40-00.parquet     실행마다 파일 하나, 이름은 구간의 끝 시각
langfuse/<orgId>/manifests/2026-12-25T13-40-00.json         파일을 쓴 다음에 기록
```

매니페스트에는 구간, 파일, 크기, 행 수가 있습니다(원본 출력: [results/run/07-files.txt](results/run/07-files.txt)).

```json
{
  "version": 1,
  "orgId": "audit-lab-org",
  "windowColumn": "inserted_at",
  "exportSource": "AUDIT_LOGS",
  "window": {
    "minTimestamp": "2026-12-25T13:23:58.141Z",
    "maxTimestamp": "2026-12-25T13:40:00.065Z"
  },
  "maxTimestamp": "2026-12-25T13:40:00.065Z",
  "createdAt": "2026-12-25T14:00:00.103Z",
  "tables": [
    "audit_logs"
  ],
  "files": [
    { "key": "langfuse/audit-lab-org/audit_logs/2026-12-25T13-40-00.parquet", "table": "audit_logs",
      "fileType": "PARQUET", "format": "parquet", "compressed": false, "contentType": "application/vnd.apache.parquet",
      "sizeBytes": 16626, "rowCount": 32 }
  ]
}
```

`windowColumn`은 `inserted_at`입니다. 이벤트에 적힌 시각과 관계없이 그 구간에 **저장된** 이벤트가 파일에 들어갑니다. 네 구간은 일부러
조건을 다르게 했습니다.

| 구간 | 시작한 것 | 설정 | 범위(UTC) | 행 수 | 확인하는 것 |
|---|---|---|---|---|---|
| 1 | 스케줄러 | Parquet, 두 그룹 모두 | 13:23:58 – 13:40:00 | 32 | 02–05단계의 이벤트 |
| 2 | "Run now" | Parquet, 두 그룹 모두 끔 | 13:40:00 – 13:41:01 | 4 | 늦게 들어온 행, 두 번 저장한 행, 지원 접근 행 |
| 3 | 스케줄러 | JSONL + gzip, query details만 | 13:41:01 – 14:00:00 | 2 | 다른 형식과 컬럼 구성 |
| 4 | "Run now" | Parquet, 두 그룹 모두 | 14:00:00 – 14:00:36 | 2 | 첫 번째 구간의 이벤트를 다시 저장한 것 |

- 각 구간은 앞 구간이 끝난 시각에서 정확히 시작합니다.
- **늦게 들어온 행:** `timestamp`가 5일 전이지만 두 번째 구간에 저장된 이벤트는 두 번째 구간의 파일에 있습니다. 이벤트 시각으로 파일을 고르면
  놓치게 됩니다.
- **한 구간 안의 중복**은 한 번만 내보냅니다. 두 번째 구간에서는 ClickHouse가 두 행을 이미 병합한 뒤여서, 09단계에서 병합을 멈추고 다시
  확인했습니다. **구간을 넘는 중복**은 그대로 나옵니다. 첫 번째 구간의 이벤트를 나중에 한 번 더 저장했더니 1번과
  4번 구간에 모두 있었습니다.
- **지난 구간에 들어온 행:** 이미 내보낸 구간에 해당하는 `inserted_at`으로 저장된 행은 네 파일 어디에도 없었습니다. 20분의 여유는 이런 일을
  드물게 하려고 둔 것이고, 여기서는 행을 직접 만들어 넣었습니다.
- **지원 접근:** `support_access` 표시가 있는 행은 테이블에만 있고 내보내지 않습니다.
- **빈 구간**에도 0행짜리 파일과 매니페스트가 생깁니다(10단계).

**실행 시각.** 스케줄러는 매시 0·20·40분에 확인합니다. 구간은 실행 시각의 20분 전에 끝나고, 한 번의 실행은 최대 한 주기만 다룹니다. 밀린 구간이
있으면 실행이 차례로 이어집니다. 첫 예약 실행은 14:00에 있었고 13:40까지 내보냈습니다.

![첫 예약 실행 뒤의 내보내기 페이지: 내보낸 시점, 다음 실행, 상태 Active](results/screens/029-owner-after-window-1-opened.jpg)

**Reset**은 설정만 지우고 파일은 남겨 둡니다. *Full history*로 다시 설정하고 "Run now"를 한 번 누르자 가장 오래된 이벤트부터 구간 2개가
새로 기록됐습니다. 모든 이벤트가 한 번 더 왔고, 지난 구간에 저장돼 빠졌던 행도 이때 들어왔습니다.

### ClickHouse로 읽고 적재하기

`s3()`로 파일을 바로 읽을 수 있습니다. 압축 여부는 파일 이름으로 판단합니다.

```sql
SELECT _file, count(), uniqExact(id)
FROM s3('http://minio:9000/audit-archive/langfuse/audit-lab-org/audit_logs/*.parquet', '…', '…', 'Parquet')
GROUP BY _file;
```

처리해야 할 것이 두 가지 있습니다. 모두 08단계에서 측정했습니다.

- **컬럼이 다른 파일.** 두 번째 구간의 파일에서 `before`를 읽으면 `Code 47: Unknown expression or function identifier 'before'`로 끝납니다.
  네 번째 인자로 스키마를 지정하면 없는 컬럼은 NULL이 되고 모든 행을 읽습니다.
- **매니페스트가 없는 파일.** 두 번의 업로드 사이에서 멈춘 실행이 남깁니다. glob은 이 파일도 읽지만, 파일 목록을 매니페스트에서 가져오면 읽지
  않습니다.

[`sql/02-load.sql`](sql/02-load.sql)은 둘 다 처리해 [`audit.audit_archive`](sql/01-archive.sql)에 적재합니다. 이 테이블은
`(org_id, timestamp, id)`로 정렬한 `ReplacingMergeTree(exported_at)`입니다.

| | `count()` | `FINAL`을 붙인 `count()` |
|---|---|---|
| 첫 적재 뒤 | 39 | 39 |
| 같은 파일을 다시 적재한 뒤 | 78 | 39 |
| `OPTIMIZE … FINAL` 뒤 | 39 | 39 |
| Reset, 전체 내보내기, 세 번째 적재 뒤(09단계) | 측정 안 함 | 40 |

`audit_logs`와 비교하면 아카이브에 없는 이벤트는 두 건, 지원 접근 행과 지난 구간에 저장된 행이었습니다. Reset 뒤 전체를 다시 내보내자 두 번째 행은
들어왔습니다. 스냅샷 없이 먼저 나갔던 두 번째 구간의 변경에도 이제 스냅샷이 있습니다. 같은 이벤트는 가장 최근에 내보낸 행이 남기 때문입니다.
감사 담당자가 물을 만한 쿼리(누가 무엇을 바꿨는지, trace 하나를 누가 봤는지, 거부된 조회, 거부된 변경, 내보내기 설정을 누가 바꿨는지)는
[`sql/03-questions.sql`](sql/03-questions.sql)에, 실행 결과는 [results/run/08-clickhouse.txt](results/run/08-clickhouse.txt)에 있습니다.

### 운영 전에 알아둘 점

- **거부된 변경도 `outcome = success`입니다.** member의 `runNow`와 `validate`는 403을 받았습니다. 파일에는 둘 다 `change` 이벤트로 있고
  `outcome = success`, `after = {"outcome":"failure","error":"FORBIDDEN"}`입니다. `outcome != 'success'` 조건의 알림은 거부된 조회만 찾습니다.
  `after` 안의 값도 함께 확인하고, 그러려면 *Change snapshots*를 켜 두세요. 거부된 `get`, `update`, `delete`는 이벤트가 없었습니다.
- **Access Logging을 먼저 켜세요.** 켜기 전의 조회는 기록되지 않으므로 나중에 내보낼 수도 없습니다.
- **`lastSyncAt`을 지켜보세요.** API는 `syncStatus`, `lastSyncAt`, `nextSyncAt`, `lastError`를 돌려줍니다. `lastSyncAt`이 더 움직이지 않으면
  예약 실행이 멈춘 것입니다. 소스 코드에 따르면 실행이 실패하면 관리자에게 메일을 보내고, 버킷이나 자격 증명이 원인이면 내보내기를 끕니다. 두 동작은
  여기서 실행해 보지 않았습니다.
- **파일에는 IP 주소가 없습니다.** 감사에 필요하면 테이블에서 읽으세요.

### 실행 방법

Docker(Compose 포함), `python3`(표준 라이브러리만 사용), 화면 캡처용 Node와 [Playwright](https://playwright.dev), `_base/.env`의
`LANGFUSE_EE_LICENSE_KEY`가 필요합니다. 약 60분이 걸리고 대부분은 구간이 지나기를 기다리는 시간입니다.

```bash
export PLAYWRIGHT=/path/to/node_modules/playwright/index.mjs
# export LF_ENV_FILE=/path/to/.env        # 라이선스 키가 _base/.env에 없을 때
./01-up.sh
for s in 02-setup 03-public-api 04-ui 05-events 06-windows 07-files 08-clickhouse 09-reset 10-empty-window; do python3 $s.py || break; done
./99-down.sh --purge                      # 컨테이너, 볼륨, 생성한 키 삭제
```

각 단계는 앞 단계가 남긴 상태를 전제로 하므로, 다시 실행할 때는 빈 볼륨에서 시작하세요.

### 확인하지 않은 것

- Amazon S3, Azure Blob Storage, Google Cloud Storage. MinIO만 사용했습니다.
- CSV와 JSON 파일, 압축하지 않은 JSONL, 시간·일·주 단위 주기, "오늘부터"와 "지정한 날짜부터" 모드, 여러 조직의 동시 내보내기.
- 대용량. 가장 큰 파일이 38행이었습니다.
- 스토리지 장애나 실패한 실행, 그때 Langfuse가 알리는 내용. 매니페스트 없는 파일은 직접 만들었습니다.
- UI의 세션·댓글·미디어, 나머지 MCP 도구, `LANGFUSE_AUDIT_LOG_ACCESS_EVENTS=enforced`.
- 실제 지원 접근. 복사한 행에 표시만 붙였습니다.
- Langfuse Cloud.

### 파일 목록

| 파일 | 하는 일 |
|---|---|
| [`01-up.sh`](01-up.sh) · [`99-down.sh`](99-down.sh) | 시작, 종료(`--purge`는 볼륨과 생성한 키까지 삭제) |
| [`02-setup.py`](02-setup.py) | 계정, 조직 키, score가 있는 trace 하나 |
| [`03-public-api.py`](03-public-api.py) · [`04-ui.py`](04-ui.py) | API와 UI로 설정, 거부되는 경우 포함 |
| [`05-events.py`](05-events.py) | 정해진 작업과 그때 남는 이벤트 |
| [`06-windows.py`](06-windows.py) · [`07-files.py`](07-files.py) | 네 구간, 파일·매니페스트와 테이블 비교 |
| [`08-clickhouse.py`](08-clickhouse.py) · [`sql/`](sql/) | 읽기, 두 번 적재, 조회 |
| [`09-reset.py`](09-reset.py) · [`10-empty-window.py`](10-empty-window.py) | Reset, 전체 내보내기, 다시 적재, 이벤트가 없는 구간 |
| [`lablib.py`](lablib.py) · [`lib.sh`](lib.sh) · [`ui.mjs`](ui.mjs) · [`docker-compose.yml`](docker-compose.yml) | 공용 함수, 브라우저 드라이버, 스택 |
| [`results/`](results/) | 단계별 원본 출력, 검사, 단계 표, 화면 |

### 출처

- Langfuse 문서: [audit logs](https://langfuse.com/docs/administration/audit-logs)
- Langfuse PR [#22565](https://github.com/langfuse/langfuse/pull/22565), [#22586](https://github.com/langfuse/langfuse/pull/22586). 소스는
  [v4.105.0](https://github.com/langfuse/langfuse/tree/v4.105.0) 태그를 읽었습니다.
- ClickHouse 문서: [`s3` 테이블 함수](https://clickhouse.com/docs/sql-reference/table-functions/s3),
  [ReplacingMergeTree](https://clickhouse.com/docs/engines/table-engines/mergetree-family/replacingmergetree)
