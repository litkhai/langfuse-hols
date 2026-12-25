"""08-clickhouse.py — read the files with s3(), then load them with one row per event id.

The statements are in sql/. First reading straight from the bucket, with the two things that go wrong
there (files with different columns, a file without a manifest), then the load, twice.
"""

import lablib as L

log = L.Log("08-clickhouse", "read and load with ClickHouse")
s = L.state()
D = f"{L.PREFIX}{L.ORG}/audit_logs"
ALL = L.s3(f"{D}/*.parquet")

L.ch("DROP DATABASE IF EXISTS audit SYNC")

# ── straight from the bucket ────────────────────────────────────────────────────────────────────
log.say("  rows per file, from s3():")
for r in L.ch(f"SELECT _file, count() AS n, uniqExact(id) AS ids FROM {ALL} GROUP BY _file ORDER BY _file"):
    log.say(f"    {r['_file']}  {r['n']} rows, {r['ids']} ids")
gz = L.ch(f"SELECT _file, count() AS n FROM {L.s3(f'{D}/*.jsonl.gz', 'JSONEachRow')} GROUP BY _file")
log.say(f"    {gz[0]['_file']}  {gz[0]['n']} rows (JSONL, gunzipped by s3() from the file name)")

core = s["windows"]["window 2"][-1]["files"][0]["key"]
err = L.ch_error(f"SELECT count(before) FROM {L.s3(core)}")
log.check("reading `before` from the file written without the group", True, "UNKNOWN_IDENTIFIER" in err or "Unknown expression" in err or "Code: 47" in err or err.startswith("Code 47"))
log.say(f"    {err}")
for mode in ("default", "union"):
    q = f"SELECT count() AS n, count(before) AS with_before FROM {ALL} SETTINGS schema_inference_mode = '{mode}'"
    e = L.ch_error(q)
    log.say(f"    all Parquet files, schema_inference_mode = {mode}: {e or L.ch(q)[0]}")
typed = L.s3(f"{D}/*.parquet", structure="id String, before Nullable(String)")
r = L.ch(f"SELECT count() AS n, count(before) AS with_before FROM {typed}")[0]
log.say(f"    all Parquet files, structure given: {r}")
full = sum(m["files"][0]["rowCount"] for w in s["windows"].values() for m in w if m["files"][0]["fileType"] == "PARQUET")
log.check("rows of all Parquet files with the structure given", full, r["n"])

# ── a file without a manifest, as a run leaves it that stops between the two uploads ────────────
orphan = f"{D}/2026-01-01T00-00-00.parquet"
L.ch(f"INSERT INTO FUNCTION {L.s3(orphan)} SELECT * REPLACE ('orphan' AS id) FROM {L.s3(core)} LIMIT 1")
log.check("a glob over audit_logs/ reads the file without a manifest", 1, L.ch(f"SELECT countIf(id = 'orphan') AS n FROM {L.s3(f'{D}/*.parquet', structure='id String')}")[0]["n"])

# ── the load ────────────────────────────────────────────────────────────────────────────────────
L.sql_file("01-archive.sql")
L.sql_file("02-load.sql")


def counts():
    return L.ch("SELECT (SELECT count() FROM audit.audit_archive) AS plain, (SELECT count() FROM audit.audit_archive FINAL) AS final, "
                "(SELECT uniqExact(id) FROM audit.audit_archive) AS ids, (SELECT countIf(id = 'orphan') FROM audit.audit_archive) AS orphans")[0]


c = counts()
log.say(f"  first load: {c}")
log.check("archive FINAL = distinct ids in the files", s["distinct_ids"], c["final"])
log.check("rows from the file without a manifest", 0, c["orphans"])
L.sql_file("02-load.sql")
c2 = counts()
log.say(f"  second load of the same files: {c2}")
log.check("FINAL after loading everything a second time", s["distinct_ids"], c2["final"])
log.check("count() without FINAL counts repeats until a merge removes them", True, c2["plain"] > c2["final"])
L.ch("OPTIMIZE TABLE audit.audit_archive FINAL")
log.check("count() after OPTIMIZE … FINAL", s["distinct_ids"], counts()["plain"])
end = L.ch_time(s["windows"]["window 4"][-1]["window"]["maxTimestamp"])
r = L.ch(f"""SELECT (SELECT count() FROM audit_logs FINAL WHERE org_id = '{L.ORG}' AND inserted_at < {end} AND id NOT IN (SELECT id FROM audit.audit_archive)) AS missing,
    (SELECT count() FROM audit.audit_archive FINAL WHERE id NOT IN (SELECT id FROM audit_logs)) AS extra""")[0]
log.check("against audit_logs: events missing in the archive (support access, stored behind the window), events only in the archive", (2, 0), (r["missing"], r["extra"]))
snap = L.ch(f"SELECT countIf(after != '') AS n FROM audit.audit_archive FINAL WHERE id = '{s['ids2'][0]}'")[0]["n"]
log.check("the change of window 2 has its snapshot in the archive (the group was off)", 0, snap)

log.say("  sql/03-questions.sql:")
for line in L.sql_file("03-questions.sql", "PrettyCompactMonoBlock").splitlines():
    log.say("    " + line)
import subprocess  # noqa: E402

subprocess.run(["docker", "exec", f"{L.PROJECT_NAME}-minio-1", "rm", "-rf", f"/data/{L.BUCKET}/{orphan}"], check=True)
log.done()
