# Members Register

A private, single-administrator member register built with HTML, CSS, JavaScript, FastAPI and SQLAlchemy. It uses SQLite by default, so no separate database server or manual database creation is required. The application runs directly on your computer or server; Docker is not required.

## Features

- Private administrator login with a signed session cookie.
- Add, edit and delete member records.
- Store full name, phone number, address, joining date and additional notes.
- Search members by name or phone number.
- Dashboard showing total members and members who joined this month.
- Responsive layout for desktop and mobile.
- SQLite persistence by default, with PostgreSQL also supported through configuration.
- Database backup script with configurable retention.

## Technology

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python FastAPI |
| Database | SQLite (default) or PostgreSQL |
| ORM | SQLAlchemy 2 |
| API | REST |

## Requirements

- Python 3.12 or newer
- Git (to clone the repository)
- PostgreSQL 15+ only if you choose PostgreSQL instead of the default SQLite

## Setup on Windows (without Docker)

### 1. Clone the project

```powershell
git clone https://github.com/Athrv-D/MembersRegister.git
cd MembersRegister
```

### 2. Create a Python virtual environment and install dependencies

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, use the environment's Python directly with `.venv\Scripts\python.exe`.

### 3. Configure environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

The example is already configured for SQLite:

```env
DATABASE_URL=sqlite:///./membersregister.db
ADMIN_USERNAME=admin
ADMIN_PASSWORD=choose-a-strong-admin-password
SESSION_SECRET=replace-with-a-long-random-secret
APP_ENV=development
```

Change the administrator password and session secret before starting the application. The SQLite database file is created automatically in the project directory when the application starts; you do not need to create a database manually.

### 4. Start the application

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 in your browser. Keep the terminal window running while using the application. Press Ctrl+C to stop the development server.

The application creates its initial database tables automatically on startup.

## Using PostgreSQL instead (optional)

If you later need PostgreSQL, install and start PostgreSQL, create the database, and change `DATABASE_URL` in `.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/membersregister
```

The PostgreSQL driver is included in the dependencies. URL-encode reserved characters in the password if needed. Existing SQLite data is not automatically migrated to PostgreSQL; use a deliberate data migration if switching databases.

## Database backup

Run the backup utility from the project root:

```powershell
.venv\Scripts\python.exe scripts/backup.py
```

For SQLite, it creates a consistent timestamped `.db` backup using SQLite's backup API. For PostgreSQL, it uses `pg_dump`, which must be installed and available on PATH.

Backups are written to `./backups` by default. Set `BACKUP_DIR` and `RETENTION_DAYS` in the environment to configure the destination and retention period (14 days by default). Keep important backups in a separate location and periodically test restoring one.

## Running on another server

Install Python, configure environment variables, install `requirements.txt`, and run the FastAPI application with a production ASGI server process. Put a reverse proxy with HTTPS in front of the application. Set `APP_ENV=production` so session cookies are marked Secure.

SQLite is suitable for a small, single-admin deployment with modest write concurrency. Keep the database file on persistent local storage, ensure the application process can write to its directory, and back it up regularly. Use PostgreSQL if the application grows to require substantial concurrent writes or a multi-user deployment.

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

- Deploy behind HTTPS and set `APP_ENV=production`.
- Store secrets in the server's environment configuration, not in Git.
- Keep the SQLite database file on persistent storage and restrict filesystem access.
- Schedule regular database backups and test restores.
- Introduce Alembic migrations before making future production schema changes.
