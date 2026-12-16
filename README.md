# Members Register

A private, single-administrator member register built with HTML, CSS, JavaScript, FastAPI and PostgreSQL.

## Features

- Private administrator login with a signed session cookie.
- Add, edit and delete member records.
- Store full name, phone number, address, joining date and additional notes.
- Search members by name or phone number.
- Dashboard showing total members and members who joined this month.
- Responsive layout for desktop and mobile.
- PostgreSQL persistence through SQLAlchemy.
- Docker Compose setup for the application and PostgreSQL.
- PostgreSQL backup script with configurable retention.

## Technology

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python FastAPI |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2 |
| API | REST |
| Local deployment | Docker Compose |

## Run locally with Docker

1. Install Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Edit `.env`. Set a unique `ADMIN_PASSWORD`, a long random `SESSION_SECRET`, and a strong alphanumeric `POSTGRES_PASSWORD`.
4. Start the application:

```bash
docker compose up --build -d
```

5. Open [http://localhost:8000](http://localhost:8000).

PostgreSQL data is stored in the Docker volume named `postgres_data`, so it survives normal container restarts and application rebuilds.

## Run without Docker

You need Python 3.12+ and PostgreSQL installed.

1. Create a PostgreSQL database and user.
2. Create and activate a virtual environment.
3. Install dependencies:

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env`. Set `DATABASE_URL`, `ADMIN_USERNAME`, `ADMIN_PASSWORD` and `SESSION_SECRET`.
5. Start the server:

```bash
uvicorn app.main:app --reload
```

Open [http://localhost:8000](http://localhost:8000).

## Environment variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL SQLAlchemy connection URL |
| `POSTGRES_PASSWORD` | Password for the PostgreSQL container |
| `ADMIN_USERNAME` | Administrator username |
| `ADMIN_PASSWORD` | Administrator password; keep it out of Git |
| `SESSION_SECRET` | Random secret used to sign session cookies |
| `APP_ENV` | Set to `production` when deployed behind HTTPS |

Use strong, unique secrets. Never commit the real `.env` file.

## Database backup

Install PostgreSQL client tools so `pg_dump` is available, then set `DATABASE_URL` and run:

```bash
sh scripts/backup.sh
```

Backups are written to `./backups` by default. Configure `BACKUP_DIR` and `RETENTION_DAYS` to change the destination and retention period. Store production backups outside the application server as well, and periodically test restoring one.

For a Docker-based database, create a manual backup with:

```bash
docker compose exec -T db pg_dump -U members -d membersregister -Fc > members-register.dump
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login` | Administrator login |
| POST | `/api/auth/logout` | Administrator logout |
| GET | `/api/auth/me` | Check current session |
| GET | `/api/dashboard` | Dashboard counts |
| GET | `/api/members?q=` | List and search members |
| POST | `/api/members` | Create a member |
| GET | `/api/members/{id}` | Get one member |
| PUT | `/api/members/{id}` | Update a member |
| DELETE | `/api/members/{id}` | Delete a member |
| GET | `/api/health` | Health check |

All member and dashboard endpoints require an authenticated administrator session.

## Production notes

- Deploy behind HTTPS and set `APP_ENV=production` so the session cookie is marked Secure.
- Set secrets through the hosting provider's environment-variable settings.
- Do not expose PostgreSQL's port publicly.
- Use persistent database storage and off-server backups.
- Restrict server access and keep the operating system, PostgreSQL and Python dependencies updated.
- The application creates its initial tables on startup. Introduce Alembic migrations before making future production schema changes.
