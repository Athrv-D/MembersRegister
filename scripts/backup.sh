#!/usr/bin/env sh
set -eu

# Keep the shell entry point for Unix-like environments; backup.py detects
# whether DATABASE_URL points to SQLite or PostgreSQL.
python scripts/backup.py
