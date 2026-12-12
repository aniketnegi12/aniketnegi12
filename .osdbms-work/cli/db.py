"""ContainerLite — Oracle connectivity (python-oracledb, thin mode).

Env vars:
  PBL_DB_USER (default pbl) · PBL_DB_PASS (default pbl)
  PBL_DB_DSN  (default localhost:1521/XEPDB1)
"""
import os

import oracledb  # pip install oracledb


def connect():
    return oracledb.connect(
        user=os.getenv("PBL_DB_USER", "pbl"),
        password=os.getenv("PBL_DB_PASS", "pbl"),
        dsn=os.getenv("PBL_DB_DSN", "localhost:1521/XEPDB1"),
    )


def fetch_all(sql, params=None):
    """Run a query and return list of dict rows."""
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or {})
            cols = [d[0].lower() for d in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]


def execute(sql, params=None):
    """Run one DML statement; caller owns commit semantics."""
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or {})
        conn.commit()


# TODO(PBL): wrap prc_stop_container via cur.callproc for the stop command.
