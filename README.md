# Retail POS

A modern retail management and point-of-sale application. The project is being developed in small, testable modules.

## Current foundation

- Flask application entry point and health endpoint
- Responsive back-office dashboard shell
- Navigation for POS, sales, products, inventory, staff, customers, suppliers, reports and settings
- Initial MySQL schema for roles, staff, products, categories, customers, suppliers, sales, payments and stock movements
- Environment variable template and Git ignore rules

The dashboard currently uses illustrative sample figures. POS checkout, authentication, database-backed CRUD, payment integrations and receipt printing are not implemented yet.

## Requirements

- Python 3.10+
- MySQL 8+

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Create the database using MySQL Workbench or the MySQL CLI:

   ```sql
   SOURCE schema.sql;
   ```

4. Copy `.env.example` to `.env` and set a strong secret and database credentials.
5. Start the application:

   ```powershell
   python app.py
   ```

6. Open http://127.0.0.1:5000

## Planned modules

1. Authentication and role-based permissions
2. Product catalogue and inventory management
3. POS cart, checkout, payments and receipts
4. Staff, customers and suppliers
5. Purchasing, refunds and stock movement audit trail
6. Sales, tax and operational reports

## Important

This is an early development foundation, not a production-ready checkout system. Do not process real customer payments or store real customer data until authentication, validation, audit logging, database transactions, backups and payment-provider integration have been implemented and tested.


## Windows MySQL detection foundation

The first Windows database setup helpers are in `installer/windows/`:

- `detect_mysql.ps1` checks for existing MySQL Windows services without changing them.
- `setup_database.py` connects to a MySQL 8.0+ server, checks that `retail_pos` does not already exist, asks for explicit confirmation, creates the database and schema, and creates a restricted local application account.
- `installer/windows/README.md` explains the steps and safety rules.

Run the detection script from PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\installer\windows\detect_mysql.ps1
```

Then, after reviewing the result and installing the Python dependencies:

```powershell
python .\installer\windows\setup_database.py
```

These are development helpers, not the finished one-click installer. Automatic MySQL installation is deliberately not enabled yet: the final installer must first check service names, ports and data directories and ask an administrator before installing a separate server. It must never replace or upgrade another application's database server.
