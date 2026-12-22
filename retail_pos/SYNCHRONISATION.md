# Offline-first POS terminal databases and synchronisation

## Architecture

- Every cashier terminal owns a private SQLite database at
  `%PROGRAMDATA%\\RetailPOS\\Terminal\\terminal.sqlite3`.
- The central shop server remains the source of truth for shared catalogue,
  staff permissions, consolidated reporting and central inventory.
- The central server uses the existing MySQL database.
- Terminals never connect directly to MySQL. They communicate with the
  application server over authenticated HTTPS on the shop network.
- Each terminal has a stable UUID. Every sale and sync event also has a UUID,
  so IDs generated on different machines cannot collide.

## Local data

The terminal database stores a cached product catalogue, local sales, sale
lines, payment status, a sync outbox and a sync cursor. SQLite WAL mode and
foreign-key enforcement are enabled. The outbox is the durable queue of
changes waiting for the central server.

A completed cash sale and its outbox event must be written in the same local
SQLite transaction. If either write fails, the sale must not be reported as
saved. Store monetary and quantity values as decimal strings and use Python
Decimal for calculations, not binary floating point.

## Synchronisation rules

1. The terminal sends pending outbox events in small batches over HTTPS.
2. The server authenticates the terminal and validates every field and total.
3. The server records each event ID in a central inbox table with a UNIQUE
   constraint. Repeated delivery of the same event returns the original result
   instead of creating a duplicate sale.
4. The server commits the sale and inbox receipt in one MySQL transaction.
5. Only after a confirmed server acknowledgement does the terminal mark the
   outbox event as synced.
6. If the connection drops before acknowledgement, the terminal retries the
   same event ID. The server's unique constraint makes this safe.
7. The server sends catalogue updates using a version/cursor. The terminal
   applies updates locally and advances its cursor only after the local
   transaction commits.

## Conflict handling

- Sales are append-only events. Do not overwrite one terminal's sale with
  another terminal's sale.
- Product descriptions and prices are centrally managed. A terminal uses its
  last downloaded catalogue while offline and records the product/price/tax
  snapshot on each sale.
- Stock is shared. Offline terminals cannot know what other terminals have
  sold. The central server must reconcile stock after sync and flag negative
  stock or overselling for manager review. Do not silently reject or delete a
  valid recorded cash sale during sync.
- Refunds, voids and stock adjustments must be separate auditable events.
- Card/EFTPOS payments must follow the payment provider's approved terminal
  workflow. Do not store card numbers, CVV or sensitive authentication data.
  A locally recorded payment intent is not proof that a card payment succeeded.

## Security and recovery requirements before live use

- Give every terminal its own revocable device credential; store it using
  Windows-protected secret storage, not in source code or a plain config file.
- Use HTTPS, authentication, role checks, request validation and audit logs.
- Back up the central MySQL database and local SQLite databases.
- Provide a manager view of unsynchronised terminals and failed events.
- Test power loss, network loss during upload, repeated retries, clock drift,
  disk-full conditions, restore and duplicate delivery.
- Do not delete local outbox records until central acknowledgement and backup
  retention requirements are met.

## Current implementation status

Implemented in this branch:
- Per-terminal SQLite schema.
- Stable terminal UUID initialisation.
- Local database stored outside the application folder.
- Durable outbox table and sync cursor foundation.

Not implemented yet:
- Cashier checkout writing sales and outbox events atomically.
- Authenticated HTTPS sync API on the central server.
- Central MySQL inbox/idempotency table and sale import transaction.
- Catalogue download/update endpoint.
- Automatic background retry and sync status screen.
- Secure terminal credential provisioning and backup/restore UI.

This is a development foundation, not yet safe for live retail transactions.
