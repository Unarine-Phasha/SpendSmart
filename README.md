# SpendSmart

SpendSmart is a responsive personal finance tracker built for the project requirements. It provides private accounts, income and expense tracking, category budgets, dashboard summaries and spending insights.

## Stack

- Python 3.11+ and FastAPI REST API
- PostgreSQL, SQLAlchemy 2 and Alembic migrations
- JWT bearer authentication and bcrypt password hashing
- HTML, CSS and JavaScript frontend with Chart.js visualizations

## Requirements

Install Python 3.11 or later, PostgreSQL, and Git on Windows. PostgreSQL must be running and reachable on `localhost:5432`.

## Setup on Windows

1. Create a PostgreSQL database and login. For a local development database, open psql or pgAdmin and run:

   ```sql
   CREATE USER spendsmart WITH PASSWORD 'replace-with-a-unique-strong-password';
   CREATE DATABASE spendsmart OWNER spendsmart;
   ```

   Replace the sample password with a unique strong password and use the same password in `DATABASE_URL` in `backend/.env`. The application database name is `SpendSartdb`.

2. From the SpendSmart folder, run `scripts\setup.bat`. It creates the Python virtual environment at `backend\.venv`, installs the dependencies, and copies the environment template.

3. The setup script creates `backend\.env` with a fresh secret key. Keep that file private and out of Git. If you need to rotate the key later, you can generate a replacement in PowerShell:

   ```powershell
   py -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

4. Run `scripts\start.bat`. It applies the Alembic database migration and opens the API and frontend in separate terminal windows.

5. Visit [http://localhost:5500](http://localhost:5500). API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

The first account receives starter income and expense categories. Register with a password of at least 10 characters. Login uses your email address and password.

## Manual startup

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
python -m uvicorn app.main:app --reload
```

In a second PowerShell window:

```powershell
python -m http.server 5500 --directory frontend
```

Then visit `http://localhost:5500`.

## Features

- Register, log in, log out and update profile; passwords are hashed and API records are scoped to the authenticated user.
- Create, edit, search, filter and delete income and expense transactions. Amounts are validated and stored as PostgreSQL `NUMERIC(12, 2)`.
- Create monthly category budgets, review usage and remaining amounts, and see warnings at 80% and 100%.
- Review income, expenses, net balance, planned budget, recent activity, category breakdown and six-month comparisons.
- Responsive layout for desktop, tablet and mobile screens.

## Project layout

```text
SpendSmart/
├── backend/       FastAPI application, SQLAlchemy models, Alembic and environment config
├── frontend/      Static HTML, CSS and JavaScript app
├── scripts/       Windows setup and startup helpers
└── README.md
```

`backend/.env` contains local secrets and is excluded from Git. Do not commit production credentials. Chart.js and Google Fonts are loaded from CDNs, so those visual assets need an internet connection in the browser.

## Database migrations

The initial schema is in `backend/alembic/versions/0001_initial.py`. To apply later migrations, run `alembic upgrade head` from `backend` with its virtual environment active.


