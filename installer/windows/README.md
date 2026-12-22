# Windows MySQL detection and database setup

This is the first Windows installer foundation. It detects existing MySQL services and can provision a new Retail POS database on a compatible MySQL 8.0+ server.

## Safety behaviour

- Detection is read-only. It does not start, stop, install, upgrade, or reconfigure a service.
- The setup helper connects only after an administrator supplies a MySQL account and password.
- It requires MySQL 8.0 or newer. MariaDB and unverified versions are not accepted in this first version.
- It stops if the retail_pos database already exists.
- It asks for an exact confirmation before creating anything.
- It never drops or overwrites a database.
- It creates a separate retail_app account with access limited to retail_pos.
- The application account is restricted to localhost because the Flask server, not cashier/manager PCs, connects to MySQL.
- It does not store the administrator password.
- It stops before database changes if a .env file already exists.

## Step 1 - Detect MySQL on Windows

Open PowerShell in the project folder and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\installer\windows\detect_mysql.ps1
```

The output lists matching Windows services, their state, executable path and version where available. This does not prove the server accepts connections; the setup helper verifies the connection separately.

## Step 2 - Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

## Step 3 - Provision the Retail POS database

```powershell
python .\installer\windows\setup_database.py
```

Enter the MySQL host, port and an administrator account authorised to create a database and user. The password is not displayed. Review the confirmation carefully before typing CREATE RETAIL POS DATABASE.

## If MySQL is missing or incompatible

The full Windows installer should offer the administrator a choice to install a supported MySQL 8.x server as a separate instance, or cancel and ask IT to configure a supported server. A separate instance must have its own service name, data directory, configuration file and port. It must not replace or upgrade another application's MySQL service.

Automatic download and unattended installation of MySQL are not included yet. That requires a separately tested, administrator-approved installer package and explicit service/port conflict checks.

## Deployment notes

- This is an installation helper, not a complete production installer.
- Keep MySQL bound to localhost on the central POS host. Client PCs should access the application server, not the MySQL port.
- Protect the generated .env file with Windows permissions. It contains the application database password and is excluded by .gitignore.
- The current schema is an early development schema. Back up data before future schema migrations.
- Production deployment still needs a WSGI server such as Waitress, authentication, backend role checks, audit logging and tested backups.
