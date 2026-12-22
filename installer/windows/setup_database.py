"""Safely create the Retail POS database on a confirmed MySQL 8+ server.

Run from the project root:
    python installer/windows/setup_database.py

This helper does not install or reconfigure MySQL and never drops databases.
"""
from __future__ import annotations

import getpass
import os
import secrets
import subprocess
import sys
from pathlib import Path

import mysql.connector
from mysql.connector import Error

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = PROJECT_ROOT / "schema.sql"
ENV_FILE = PROJECT_ROOT / ".env"
DATABASE_NAME = "retail_pos"
APP_USERNAME = "retail_app"


def ask_non_empty(prompt: str, default: str | None = None) -> str:
    while True:
        suffix = f" [{default}]" if default else ""
        value = input(f"{prompt}{suffix}: ").strip()
        value = value or (default or "")
        if value:
            return value
        print("Please enter a value.")


def read_schema_statements() -> list[str]:
    if not SCHEMA_FILE.is_file():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_FILE}")

    raw = SCHEMA_FILE.read_text(encoding="utf-8")
    statements = []
    for part in raw.split(";"):
        lines = [
            line for line in part.splitlines()
            if line.strip() and not line.lstrip().startswith("--")
        ]
        statement = "\n".join(lines).strip()
        if not statement:
            continue
        if statement.upper().startswith("CREATE DATABASE"):
            continue
        if statement.upper().startswith("USE "):
            continue
        statements.append(statement)
    return statements


def main() -> int:
    print("\nRetail POS - MySQL database setup")
    print("----------------------------------")
    print("This helper will not install, stop, upgrade, or reconfigure MySQL.")
    print("It will not delete or overwrite an existing database.\n")

    if ENV_FILE.exists():
        print("An existing .env file was found.")
        print("Setup stopped before making changes so existing settings are protected.")
        print("Back up the file and ask an administrator to review its database settings.")
        return 1

    host = ask_non_empty("MySQL server host", "127.0.0.1")
    try:
        port = int(ask_non_empty("MySQL port", "3306"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        print("Invalid port. Enter a number from 1 to 65535.")
        return 1

    admin_user = ask_non_empty("MySQL administrator username", "root")
    admin_password = getpass.getpass("MySQL administrator password: ")

    connection = None
    cursor = None
    try:
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=admin_user,
            password=admin_password,
            connection_timeout=5,
            autocommit=True,
        )
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        server_version = str(cursor.fetchone()[0])

        if "mariadb" in server_version.lower():
            print(f"Detected MariaDB ({server_version}), not MySQL 8+. No changes made.")
            return 2

        try:
            version_parts = server_version.split("-")[0].split(".")
            major, minor = int(version_parts[0]), int(version_parts[1])
        except (ValueError, IndexError):
            print(f"Could not verify MySQL version ({server_version}). No changes made.")
            return 2

        if (major, minor) < (8, 0):
            print(f"MySQL 8.0 or newer is required. Found {server_version}. No changes made.")
            return 2

        cursor.execute(
            "SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = %s",
            (DATABASE_NAME,),
        )
        if cursor.fetchone():
            print(
                f"The database '{DATABASE_NAME}' already exists. "
                "Setup stopped to protect existing data. Nothing was changed."
            )
            print("Have an administrator inspect it and take a verified backup first.")
            return 3

        cursor.execute(
            "SELECT COUNT(*) FROM mysql.user WHERE user = %s AND host = 'localhost'",
            (APP_USERNAME,),
        )
        if cursor.fetchone()[0]:
            print(
                f"The MySQL account '{APP_USERNAME}'@'localhost' already exists. "
                "Setup stopped before making changes to avoid altering an existing account."
            )
            return 3

        print(f"\nConnected to MySQL {server_version} at {host}:{port}.")
        print(f"A new database named '{DATABASE_NAME}' will be created.")
        confirmation = input("Type CREATE RETAIL POS DATABASE to continue: ").strip()
        if confirmation != "CREATE RETAIL POS DATABASE":
            print("Cancelled. No changes made.")
            return 0

        app_password = secrets.token_urlsafe(32)
        cursor.execute(
            "CREATE DATABASE retail_pos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cursor.execute("USE retail_pos")

        for statement in read_schema_statements():
            cursor.execute(statement)

        cursor.execute(
            "CREATE USER %s@'localhost' IDENTIFIED BY %s",
            (APP_USERNAME, app_password),
        )
        cursor.execute(
            "GRANT SELECT, INSERT, UPDATE, DELETE ON retail_pos.* TO 'retail_app'@'localhost'"
        )

        env_content = (
            "SECRET_KEY=" + secrets.token_urlsafe(48) + "\n"
            "HOST=127.0.0.1\nPORT=5000\nFLASK_DEBUG=false\n"
            f"DB_HOST=127.0.0.1\nDB_PORT={port}\nDB_NAME={DATABASE_NAME}\n"
            f"DB_USER={APP_USERNAME}\nDB_PASSWORD={app_password}\n"
        )
        ENV_FILE.write_text(env_content, encoding="utf-8")

        # Restrict the generated credentials file to the current Windows user,
        # SYSTEM and local Administrators. Never print the generated password.
        windows_user = os.environ.get("USERNAME")
        permissions_secured = False
        if windows_user:
            try:
                subprocess.run(
                    [
                        "icacls", str(ENV_FILE), "/inheritance:r", "/grant:r",
                        f"{windows_user}:(R,W)", "SYSTEM:(F)", "Administrators:(F)",
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                permissions_secured = True
            except (OSError, subprocess.CalledProcessError):
                permissions_secured = False

        print(f"\nCreated database '{DATABASE_NAME}' and its initial tables.")
        print(f"Created restricted application account '{APP_USERNAME}'@'localhost'.")
        print(f"Created settings file: {ENV_FILE}")
        if permissions_secured:
            print("Restricted .env file permissions to the current Windows user, SYSTEM and Administrators.")
        else:
            print("WARNING: Could not restrict .env file permissions automatically. Ask IT to secure this file.")
        print("Other databases and MySQL service settings were not modified.")
        return 0

    except Error as exc:
        print(f"\nMySQL setup failed: {exc}")
        print("No existing database was deleted. Check server access and account permissions.")
        print("If failure occurred after database creation, have an administrator inspect it.")
        return 4
    except (OSError, ValueError) as exc:
        print(f"\nSetup failed: {exc}")
        return 5
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    sys.exit(main())
