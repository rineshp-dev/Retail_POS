# Retail POS terminal data layer

Each cashier computer runs a small local terminal service and owns its own
SQLite database. The browser-based cashier screen on that computer connects
to the local service at `http://127.0.0.1:8765`. This keeps local checkout
available when the central shop server or LAN connection is unavailable.

The local database is stored under
`%PROGRAMDATA%\\RetailPOS\\Terminal\\terminal.sqlite3` on Windows.
It is not stored in the application install directory, so application
upgrades should not overwrite terminal sales data.

## Initialise and test a terminal

From the repository root:

```powershell
python -m pip install -r requirements.txt
python -m retail_pos.local_database
python -m retail_pos.terminal_service
```

Open `http://127.0.0.1:8765/health` on that same computer to see its terminal
ID and local database path.

## Synchronisation design

See [SYNCHRONISATION.md](SYNCHRONISATION.md). The central MySQL inbox and
terminal registry tables are in [central_sync_schema.sql](central_sync_schema.sql).

The local service currently provides only a health endpoint and database
initialisation. Checkout, sale persistence, the authenticated sync API,
background retries, central import and the cashier browser integration are
not implemented yet. Do not use this foundation for live sales.
