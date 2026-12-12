#!/usr/bin/env bash
# ContainerLite — DB setup runner
# Usage: PBL_DB_USER=pbl PBL_DB_PASS=pbl PBL_DB_DSN=localhost:1521/XEPDB1 ./scripts/setup_db.sh
set -euo pipefail

SQLPLUS="${SQLPLUS:-sqlplus}"
USER="${PBL_DB_USER:-pbl}"
PASS="${PBL_DB_PASS:-pbl}"
DSN="${PBL_DB_DSN:-localhost:1521/XEPDB1}"

cd "$(dirname "$0")/../db"
"$SQLPLUS" -S "$USER/$PASS@$DSN" @"schema.sql"
"$SQLPLUS" -S "$USER/$PASS@$DSN" @"seed.sql"
echo "Done. Run db/queries.sql for the demo."
