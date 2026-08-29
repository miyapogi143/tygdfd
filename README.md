# StockFlow — Automatic Django Inventory Management System

## Automatic features
- SKU is generated automatically when a product is saved.
- Stock In automatically increases quantity.
- Stock Out automatically decreases quantity and blocks insufficient stock.
- Adjustment automatically sets the exact quantity.
- Previous quantity and new quantity are saved automatically for every transaction.
- Logged-in user and date/time are recorded automatically.
- Low-stock status is calculated automatically from the reorder level.
- Dashboard statistics and inventory value are calculated from the database.
- SQLite database is managed by Django ORM.
- `start_stockflow.bat` can automate setup/migration/server startup.

## First-time PowerShell deployment
```powershell
cd "C:\Users\tabub\Downloads\StockFlow_Automatic"
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Easy startup after installation
Double-click `start_stockflow.bat`, or run:
```powershell
.\start_stockflow.bat
```

Do not type Python statements directly into PowerShell.

## Deploying to Vercel (SQLite demo)

⚠️ **Important limitation:** Vercel's serverless filesystem is read-only except `/tmp`,
which is wiped on every cold start. This project is wired so it *will* deploy and run
correctly with SQLite, but any data written after deploy (new products, transactions,
new logins) is temporary — it disappears the next time the function cold-starts
(usually within minutes of inactivity, and always on redeploy). Treat this as a
demo/showcase deployment, not a production one. For persistence, swap the sqlite
`DATABASES` setting for a hosted Postgres (e.g. Vercel Postgres, Neon, Supabase) or
Turso (hosted SQLite) — the rest of this setup stays the same.

A demo login is already seeded into the committed `db.sqlite3`:
- username: `admin`
- password: `StockFlow2026!`

**Change this password (or create your own superuser) before deploying**, see commands below.
# tygdfd
