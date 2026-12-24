import os
import shutil
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SEED_DB = BASE_DIR / "assets" / "database" / "ruffinx.db"

# Stockage privé de l'application Android
ANDROID_PRIVATE = os.environ.get("ANDROID_PRIVATE")
ANDROID_ARGUMENT = os.environ.get("ANDROID_ARGUMENT")

if ANDROID_PRIVATE:
    DB_PATH = Path(ANDROID_PRIVATE) / "ruffinx.db"
elif ANDROID_ARGUMENT:
    from android.storage import app_storage_path
    DB_PATH = Path(app_storage_path()) / "ruffinx.db"
else:
    DB_PATH = BASE_DIR / "data" / "ruffinx.db"


def prepare_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not DB_PATH.exists():
        if not SEED_DB.is_file():
            raise FileNotFoundError(
                f"Base pédagogique introuvable : {SEED_DB}"
            )
        shutil.copy2(SEED_DB, DB_PATH)

    db = sqlite3.connect(DB_PATH)

    try:
        db.execute("""
            CREATE TABLE IF NOT EXISTS staff_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                student_code TEXT NOT NULL UNIQUE,
                pin_hash TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)

        db.commit()

        result = db.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        if result != "ok":
            raise RuntimeError(f"Base SQLite invalide : {result}")

    finally:
        db.close()


def connect():
    prepare_database()
    db = sqlite3.connect(DB_PATH)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialize_database():
    prepare_database()
    print("Base RuffinxFormation prête :", DB_PATH)


if __name__ == "__main__":
    initialize_database()
