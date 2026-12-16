#!/usr/bin/env sh
set -eu

: "${DATABASE_URL:?DATABASE_URL must be set}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
mkdir -p "$BACKUP_DIR"

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
FILE="$BACKUP_DIR/members-register-$STAMP.dump"

pg_dump "$DATABASE_URL" --format=custom --no-owner --file="$FILE"
find "$BACKUP_DIR" -type f -name 'members-register-*.dump' -mtime +"$RETENTION_DAYS" -delete

echo "Backup created: $FILE"
