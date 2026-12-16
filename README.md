# Members Register

A private, single-administrator member register built with HTML, CSS, JavaScript, FastAPI and PostgreSQL. The application runs directly on your computer or server; Docker is not required.

## Features

- Private administrator login with a signed session cookie.
- Add, edit and delete member records.
- Store full name, phone number, address, joining date and additional notes.
- Search members by name or phone number.
- Dashboard showing total members and members who joined this month.
- Responsive layout for desktop and mobile.
- PostgreSQL persistence through SQLAlchemy.
- PostgreSQL backup script with configurable retention.

## Technology

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2 |
| API | REST |

## Requirements

- Python 3.12 or newer
- PostgreSQL 15 or newer installed and running
- Git (to clone the repository)

## Setup on Windows (without Docker)

### 1. Install PostgreSQL

Install PostgreSQL directly on Windows using the official PostgreSQL installer: https://www.postgresql.org/download/windows/

During installation, remember the PostgreSQL password you set for the `postgres` user. You can use pgAdmin to create the application database.

Create a database named `membersregister`. You can do this in pgAdmin, or in the SQL tool:

```sql
CREATE DATABASE membersregister;
```

### 2. Clone the project

```powershell
git clone https://github.com/Athrv-D/MembersRegister.git
cd MembersRegister
```

### 3. Create a Python virtual environment

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, you can run the environment's Python directly using `.venv\\Scripts\\python.exe`.

### 4. Configure environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and set the values for your local PostgreSQL database and administrator login. For example:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/membersregister
ADMIN_USERNAME=admin
ADMIN_PASSWORD=choose-a-strong-admin-password
SESSION_SECRET=replace-with-a-long-random-secret
APP_ENV=development
```

Replace the example passwords and secret with your own values. If your PostgreSQL password contains URL-reserved characters, URL-encode them in the connection string. Never commit your real `.env` file.

### 5. Start the application

```powershell
.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 in your browser. Keep the terminal window running while using the application. Press Ctrl+C to stop the development server.

The application creates its initial database tables automatically when it starts.

## Running on another server

Install Python and PostgreSQL directly on the server, configure the environment variables, install `requirements.txt`, and run the FastAPI application with a production ASGI server process. Put a reverse proxy with HTTPS in front of the application. Set `APP_ENV=production` so session cookies are marked Secure.

Do not expose the PostgreSQL port publicly. Use a strong administrator password and session secret, and configure persistent database storage.

## Database backup

The backup script requires PostgreSQL client tools (including `pg_dump`) to be installed and available on PATH.

Set `DATABASE_URL`, then run from a shell:

```bash
sh scripts/backup.sh
```

Backups are written to `./backups` by default. Configure `BACKUP_DIR` and `RETENTION_DAYS` to change the destination and retention period. Keep production backups in a separate location and periodically test restoring one.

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
- Keep PostgreSQL private and restrict server access.
- Schedule regular database backups and test restores.
- Introduce Alembic migrations before making future production schema changes.
