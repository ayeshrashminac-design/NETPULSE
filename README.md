# NETPULSE — Campus Network Performance Demonstrator

A Flask-based web application for the TICT3153 individual project. NETPULSE demonstrates campus network performance monitoring, statistical anomaly detection, and correlation of student-reported incidents with recorded alerts.

**Live demonstration:** https://netpulse-peach-iota.vercel.app/

## Important scope and permission boundary

NETPULSE does **not** connect to University of Vavuniya routers, switches, wireless access points, or the university network. It does not scan devices or collect live campus telemetry. Measurements entered by an administrator are labelled `SIMULATED` and are controlled demonstration data. Correlations indicate a possible relationship based on location and time; they do not prove that an alert caused a reported issue. Use real network measurements only after obtaining explicit written authorization and an agreed measurement point.

## Technology stack

- Python and Flask — application backend
- PostgreSQL — relational database
- Supabase — hosted PostgreSQL database
- HTML/CSS/Jinja templates — user interface
- Vercel — hosted web deployment
- Git and GitHub — source control

XAMPP, Apache, and MySQL/MariaDB are **not required** by the current PostgreSQL version.

## Main features

- Student registration and login
- Administrator login and dashboard
- Administrator-entered simulated network measurements
- Statistical / rule-based anomaly detection for latency, jitter, packet loss, and DNS response time
- Anomaly alert listing with severity and metric explanation
- Student network-issue reports and status tracking
- Correlation of reports and alerts at the same location within 24 hours
- CSV export of network measurements
- Audit log recording for key actions

## Requirements

- Windows 10/11 (for the local setup below)
- Python 3.10 or later
- VS Code (recommended)
- A Supabase project with a PostgreSQL database

## Database setup (Supabase PostgreSQL)

The application expects a PostgreSQL database connection string in the `DATABASE_URL` environment variable.

For a **new, empty database**:

1. Create or open a Supabase project.
2. Open **SQL Editor** in the Supabase dashboard.
3. Open `schema.sql` from this repository, copy its SQL, and run it in the SQL Editor.
4. Configure the application's `DATABASE_URL` with the PostgreSQL connection string supplied by Supabase.

**Important:** The deployed NETPULSE project already has its tables and demonstration data. Do not re-run `schema.sql` against the existing live database as part of normal use. The file is included to document and recreate the schema for a fresh database; it does not contain the existing database records.

## Environment variables

Create a local file named `.env` in the project root. Use `.env.example` as the template:

```env
DATABASE_URL=your-supabase-postgresql-connection-string
FLASK_SECRET_KEY=replace-with-a-long-random-secret-key
```

Replace both placeholder values with your own private values. Do not add quotation marks around the values unless they are part of the actual connection string. Never commit or share `.env`; it is excluded by `.gitignore`. Use the same variable names in the Vercel project's Environment Variables settings. If a database password or secret key has been exposed, rotate it and update the relevant environment variable.

## Local installation and run

Open the NETPULSE project folder in VS Code and run these commands in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python run.py
```

If PowerShell blocks virtual-environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Then open http://127.0.0.1:5000 in a browser. Stop the local Flask server with `Ctrl+C`.

The database connection is made to Supabase PostgreSQL; XAMPP does not need to be started.

## Administrator account

The `create_admin.py` utility can create or update an administrator account in the configured PostgreSQL database:

```powershell
python create_admin.py
```

Enter the administrator name, email, and password when prompted. Passwords are stored as password hashes. Keep the password private. Do not run this utility against a database unless you intend to create or update an administrator account.

## Suggested demonstration flow

1. Sign in as an administrator and open **Add Measurement**.
2. Add at least five normal simulated readings for one location (for example, `Library`).
3. Add a higher simulated reading for the same location.
4. Open **Alerts** and review the generated anomaly and its explanation.
5. Sign in as a student and submit an issue report using the same location label.
6. Sign in as an administrator and open **Correlations** to review possible report–alert matches.
7. Open **Reports** and update a report's status.
8. Export measurements as a CSV file from the Measurements page.

## Detection and correlation logic

- **Historical statistical baseline:** for each metric and location, the application examines up to the latest 30 earlier measurements. With at least five prior samples, it calculates the historical mean and population standard deviation (SD). A value greater than mean + 2 SD is flagged as an anomaly. A value greater than mean + 3 SD is marked High; otherwise it is Medium. If SD is zero, a value above the mean is flagged High.
- **Fallback demonstration thresholds:** when fewer than five prior samples exist, the application uses latency 150 ms, jitter 30 ms, packet loss 3%, and DNS response 250 ms. A measurement marked unavailable creates a High connectivity alert.
- **Report–alert correlation:** a match is created when a report and alert have the same location label (case-insensitive) and are within 24 hours of each other. A match is an indication for administrator review, not proof of causation.
- **Evaluation:** the evaluation scripts use labelled simulated measurements. Any reported TP, FP, TN, FN, precision, recall, or accuracy must be described as results from simulated test data, not live University of Vavuniya network traffic.

## Limitations and future improvements

This is a demonstration prototype. It does not implement live background polling, a live campus heatmap, PDF reports, technician workflows, or a production-grade anomaly model. It relies on manually entered controlled/simulated measurements. Before any production use, the application would need a security review, CSRF protection, secure cookie settings, least-privilege database credentials, monitoring, backups, and deployment hardening. The Flask development server must not be used as a production server.

## Troubleshooting

- **`DATABASE_URL is not configured`:** confirm that `.env` exists in the project root for local use and contains `DATABASE_URL`, or that the variable is configured in the hosting platform.
- **Database connection error:** verify the Supabase PostgreSQL connection string, database password, network access, and SSL requirements. Do not paste credentials into public issues or chat messages.
- **`ModuleNotFoundError`:** activate the virtual environment and run `pip install -r requirements.txt`.
- **Port 5000 is already in use:** stop the other local Flask process or change the local development port in the run command/code.

## Repository contents

- `backend/` — Flask configuration, database access, routes, and monitoring logic
- `frontend/templates/` — Jinja HTML templates
- `schema.sql` — PostgreSQL schema for a fresh database
- `requirements.txt` — Python dependencies
- `.env.example` — environment-variable template (no credentials)
- `run.py` — local development entry point
- `app.py` — deployment entry point
- `create_admin.py` — administrator account utility
- `evaluate_*.py` — demonstration evaluation scripts
