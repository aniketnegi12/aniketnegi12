# ContainerLite — OS + DBMS PBL (Sem-5)

**A Lightweight Container Runtime with OS-Level Process Management and an
Oracle-Backed State Store** — a mini-Docker: Linux kernel primitives
(namespaces, cgroups, fork/exec/waitpid, setrlimit) supervised by a Python
CLI, with Oracle as the crash-safe state store.

## Project structure

```
containerlite/
├── README.md                  ← this file
├── db/                        ← THE DBMS DELIVERABLE
│   ├── schema.sql             9 tables · sequences · 11 triggers · 4 views · proc+fn
│   ├── seed.sql               demo data; lifecycle UPDATES fire audit triggers live
│   ├── queries.sql            12 demo/report queries (process tree, uptime, headroom…)
│   └── drop.sql               clean teardown in reverse dependency order
├── docs/
│   ├── er-diagram.md          Mermaid ER source + cardinality table
│   ├── er-diagram.html        self-contained dark viewer (works offline*)
│   ├── er-diagram.png         rendered snapshot for the report
│   └── architecture.md        3-tier diagram + command→data flow
├── cli/                       PRESENTATION TIER (Python)
│   ├── containerlite.py       argparse CLI: start/stop/restart/list/inspect/logs
│   └── db.py                  python-oracledb thin connector (env-configured)
├── runtime/                   PROCESSING TIER (C, Linux-only)
│   └── src/main.c             namespaces + cgroups + fork/exec/waitpid skeleton
└── scripts/
    └── setup_db.sh            sqlplus runner for schema→seed→queries
```

*diagram render needs internet once for the Mermaid CDN.

## Entity model (9 tables)

`users ─< containers ─< processes ─< logs`, plus `containers ─<
namespaces / metrics / events`, `containers ─ resource_limits` (1:1),
`images ─< containers`, and a self-FK on `processes` for the OS process
tree. Full model: [docs/er-diagram.md](docs/er-diagram.md).

## DBMS features graded here

| Feature | Where |
|---|---|
| PK/FK/UK + CHECK constraints (enums, ranges, swap ≥ memory) | `db/schema.sql` |
| Sequences + 11g-compatible BEFORE-INSERT triggers | `trg_*_bir` |
| Lifecycle state machine enforced in triggers (ORA-20010…-20013) | `trg_containers_biu` |
| Auto audit trail: every status change → `events` | `trg_containers_au`, `_ai` |
| Cascading deletes, protected image deletes | FK clauses |
| Views: overview, latest metrics (analytic), CONNECT BY process tree | `v_*` |
| Stored procedure with row lock + function | `prc_stop_container`, `fn_uptime_seconds` |
| Comments on tables/columns | end of `schema.sql` |

## Run it

```bash
# 1. Oracle XE/Free up (user: pbl) — then:
sqlplus pbl/pbl@localhost:1521/XEPDB1 @db/schema.sql
sqlplus pbl/pbl@localhost:1521/XEPDB1 @db/seed.sql
sqlplus pbl/pbl@localhost:1521/XEPDB1 @db/queries.sql   # the demo

# 2. CLI (needs python -m pip install oracledb)
export PBL_DB_USER=pbl PBL_DB_PASS=pbl PBL_DB_DSN=localhost:1521/XEPDB1
python cli/containerlite.py list
```

`cli/` and `runtime/` are implementation stubs with TODOs — the DB layer
and design docs are complete and demo-ready.

## Phase-1 objectives → coverage

| Draft objective | Delivered by |
|---|---|
| Process isolation via namespaces | `namespaces` table + runtime core, ER §NAMESPACES |
| Resource limits (cgroups/setrlimit) | `resource_limits` 1:1 + CHECKs + runtime core |
| CLI lifecycle commands | `cli/containerlite.py` + `prc_stop_container` |
| Process-tree tracking | `processes` self-FK + `v_process_tree` (CONNECT BY) |
| Monitoring & reporting | `metrics`, `v_latest_metrics`, `events` audit, queries.sql |
