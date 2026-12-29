# NETPULSE — Campus Network Performance Demonstrator

A Flask + MySQL prototype for the TICT3153 individual project. It focuses on the revised priority from the lecturer's feedback: network performance monitoring, statistical anomaly detection, and correlation of alerts with student reports.

**Permission boundary:** This package does not connect to UOV routers, switches, access points, or the university network. It does not run scans or collect real campus telemetry. Every administrator-entered measurement is labelled `SIMULATED`. Only use real measurements if you later receive explicit written authorization and an agreed measurement point.

## 1. Requirements
- Windows 10/11, Python 3.10+, VS Code (recommended)
- XAMPP with MySQL/MariaDB running (Apache is not required)

## 2. Database setup
1. Start **MySQL** in XAMPP Control Panel.
2. Open `http://localhost/phpmyadmin`.
3. Select **Import**, choose `schema.sql` from this project folder, then click **Import**.
4. The script creates `netpulse_expo_db` and all required tables.
5. Default connection settings are host `127.0.0.1`, port `3306`, user `root`, blank password. If yours differ, edit `backend/config.py` or set environment variables. (The project does not automatically load a `.env` file.)

## 3. Install Python packages
Open the NETPULSE folder in VS Code, then Terminal → New Terminal:
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
If activation is blocked, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 4. Create an administrator
```powershell
python create_admin.py
```
Enter the admin name, email and password when prompted. The password is stored as a hash. Keep the password private.

## 5. Run
```powershell
python run.py
```
Open `http://127.0.0.1:5000`. Register a student account, then sign in with the administrator account you created. Stop the server with `Ctrl+C`.

## 6. Suggested demonstration flow
1. Sign in as admin and open **Add Measurement**.
2. Add five or more normal simulated readings for the same location (e.g. `Library`).
3. Add an unusually high reading for that location.
4. Open **Alerts** and review the generated anomaly and explanation.
5. Register/sign in as a student and submit an issue report using the exact same location label.
6. Sign in as admin and open **Correlations**. A match is created when the report and alert have the same location and are within 24 hours.
7. Open **Reports** to update report status. Export measurements to CSV from the Measurements page.

## 7. Detection and correlation definitions
- **Statistical baseline:** for each metric and location, use up to the latest 30 earlier measurements. With at least five prior samples, calculate historical mean and population standard deviation (SD). Flag a value greater than mean + 2 SD. Mark it High if greater than mean + 3 SD; otherwise Medium. If SD is zero, a value above the mean is flagged High.
- **Fallback:** until five historical samples exist, use the displayed demonstration limits: latency 150 ms, jitter 30 ms, packet loss 3%, DNS 250 ms. A connectivity-unavailable reading creates a High alert.
- **Correlation:** same case-insensitive location label and an absolute time difference no greater than 24 hours. A match is a possible relationship, not proof of causation; manual review is required.
- **Evaluation:** prepare labelled normal and abnormal simulated measurements. Record TP, FP, TN and FN. Precision = TP/(TP+FP), recall = TP/(TP+FN), accuracy = (TP+TN)/(TP+FP+TN+FN). State clearly that evaluation is based on simulated test data, not UOV traffic.

## 8. Limitations / future improvements
This is a prototype. It does not yet implement live background polling, an interactive campus heatmap, PDF reports, technician workflows, or a production-grade model. It uses manually entered controlled/simulated data. It includes student and administrator roles; the technician role is deferred to keep the implementation focused. Before any production deployment, add CSRF protection, secure cookie settings, HTTPS, least-privilege DB credentials, and disable the Flask debug server.

## Troubleshooting
- **Can't connect to MySQL:** confirm XAMPP MySQL is running and check connection settings in `backend/config.py`.
- **Unknown database:** import `schema.sql` in phpMyAdmin.
- **Module not found:** activate `venv` and run `pip install -r requirements.txt`.
- **Port 5000 in use:** stop the other Flask process or change the final `app.run` line to `app.run(debug=True, port=5001)`.
