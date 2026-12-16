#!/usr/bin/env python3
"""Create a timestamped SQLite or PostgreSQL database backup."""

import os
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import make_url

load_dotenv()

database_url = make_url(os.getenv("DATABASE_URL", "sqlite:///./membersregister.db"))
backup_dir = Path(os.getenv("BACKUP_DIR", "./backups"))
retention_days = int(os.getenv("RETENTION_DAYS", "14"))
backup_dir.mkdir(parents=True, exist_ok=True)

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backend = database_url.get_backend_name()

if backend == "sqlite":
    import sqlite3

    if database_url.database in (None, "", ":memory:"):
        raise SystemExit("A file-based SQLite database is required for backups.")

    source_path = Path(database_url.database)
    if not source_path.is_absolute():
        source_path = Path.cwd() / source_path
    if not source_path.is_file():
        raise SystemExit(f"SQLite database file not found: {source_path}")

    destination = backup_dir / f"members-register-{stamp}.db"
    with sqlite3.connect(source_path) as source, sqlite3.connect(destination) as target:
        source.backup(target)

elif backend == "postgresql":
    destination = backup_dir / f"members-register-{stamp}.dump"
    dump_url = database_url.set(drivername="postgresql").render_as_string(hide_password=False)
    with destination.open("wb") as output:
        subprocess.run(
            ["pg_dump", dump_url, "--format=custom", "--no-owner"],
            stdout=output,
            check=True,
        )
else:
    raise SystemExit(f"Backup is not configured for database backend: {backend}")

cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
for old_backup in backup_dir.glob("members-register-*"):
    if old_backup == destination or not old_backup.is_file():
        continue
    modified = datetime.fromtimestamp(old_backup.stat().st_mtime, timezone.utc)
    if modified < cutoff:
        old_backup.unlink()

print(f"Backup created: {destination}")
