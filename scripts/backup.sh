#!/usr/bin/env sh
set -eu

: "${DATABASE_URL:?DATABASE_URL must be set}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
mkdir -p "$BACKUP_DIR"

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
FILE="$BACKUP_DIR/members-register-$STAMP.dump"

PG_DUMP_URL="$(printf '%s' "$DATABASE_URL" | sed 's#^postgresql+psycopg://#postgresql://#')"
pg_dump "$PG_DUMP_URL" --format=custom --no-owner --file="$FILE"
find "$BACKUP_DIR" -type f -name 'members-register-*.dump' -mtime +"$RETENTION_DAYS" -delete

echo "Backup created: $FILE"
