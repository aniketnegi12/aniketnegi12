#!/usr/bin/env python3
"""clite — ContainerLite CLI (OS + DBMS PBL, Sem-5).

Thin presentation tier over the Oracle state store and the C runtime core.
Implemented now: list / inspect / logs (read paths).
TODO(PBL): start/stop/restart/remove wire the runtime bridge + procedures.
"""
import argparse
import sys

from db import fetch_all


def cmd_list(_args):
    rows = fetch_all(
        "SELECT container_name, owner, image_ref, status, pid, "
        "       uptime_seconds FROM v_container_overview ORDER BY container_id"
    )
    print(f"{'NAME':<16}{'OWNER':<12}{'IMAGE':<24}{'STATUS':<10}{'PID':>7}  UPTIME(s)")
    for r in rows:
        print(f"{r['container_name']:<16}{r['owner']:<12}{r['image_ref']:<24}"
              f"{r['status']:<10}{r['pid'] or '-':>7}  {r['uptime_seconds'] or '-'}")


def cmd_inspect(args):
    rows = fetch_all(
        "SELECT * FROM v_container_overview WHERE container_name = :n",
        {"n": args.container},
    )
    if not rows:
        sys.exit(f"clite: no such container '{args.container}'")
    for k, v in rows[0].items():
        print(f"{k:>20}: {v if v is not None else '-'}")


def cmd_logs(args):
    rows = fetch_all(
        """SELECT l.logged_at, l.stream, l.line_text
           FROM logs l
           JOIN processes p ON p.process_id = l.process_id
           JOIN containers c ON c.container_id = p.container_id
           WHERE c.container_name = :n
           ORDER BY l.logged_at""",
        {"n": args.container},
    )
    for r in rows:
        print(f"[{r['logged_at']:%H:%M:%S}] {r['stream']}: {r['line_text']}")


def cmd_start(args):
    # TODO(PBL): call runtime core (unshare+cgroups+fork/exec), then
    # UPDATE containers SET status='RUNNING', pid=:os_pid WHERE ...
    print(f"TODO: start {args.container} (see runtime/src/main.c + db.py)")


def cmd_stop(args):
    # TODO(PBL): BEGIN prc_stop_container(:id, :code, 'user'); END;
    print(f"TODO: stop {args.container} via prc_stop_container")


def main():
    ap = argparse.ArgumentParser(prog="clite", description="ContainerLite CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(func=cmd_list)
    p = sub.add_parser("inspect"); p.add_argument("container"); p.set_defaults(func=cmd_inspect)
    p = sub.add_parser("logs");    p.add_argument("container"); p.set_defaults(func=cmd_logs)
    p = sub.add_parser("start");   p.add_argument("container"); p.set_defaults(func=cmd_start)
    p = sub.add_parser("stop");    p.add_argument("container"); p.set_defaults(func=cmd_stop)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
