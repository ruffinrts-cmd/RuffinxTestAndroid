import os
import shutil
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SEED_DB = BASE_DIR / "assets" / "database" / "ruffinx.db"

ANDROID_PRIVATE = os.environ.get("ANDROID_PRIVATE")
ANDROID_ARGUMENT = os.environ.get("ANDROID_ARGUMENT")

if ANDROID_PRIVATE:
    DB_PATH = Path(ANDROID_PRIVATE) / "ruffinx.db"
elif ANDROID_ARGUMENT:
    from android.storage import app_storage_path
    DB_PATH = Path(app_storage_path()) / "ruffinx.db"
else:
    DB_PATH = BASE_DIR / "data" / "ruffinx.db"


def _create_tables(db):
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

    db.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            duration_months INTEGER NOT NULL DEFAULT 4,
            registration_fee INTEGER NOT NULL DEFAULT 20000,
            monthly_fee INTEGER NOT NULL DEFAULT 99000,
            status TEXT NOT NULL DEFAULT 'active'
                CHECK(status IN ('active', 'completed', 'cancelled')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            created_by TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)

    db.execute("""
        CREATE INDEX IF NOT EXISTS idx_enrollments_student
        ON enrollments(student_id)
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enrollment_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            amount INTEGER NOT NULL CHECK(amount > 0),
            payment_type TEXT NOT NULL
                CHECK(payment_type IN ('inscription', 'mensualite')),
            month_number INTEGER,
            paid_at TEXT NOT NULL,
            receipt_no TEXT NOT NULL UNIQUE,
            reference TEXT,
            note TEXT,
            recorded_by TEXT,
            status TEXT NOT NULL DEFAULT 'valid'
                CHECK(status IN ('valid', 'reversed')),
            reversed_at TEXT,
            reversal_reason TEXT,
            reversed_by TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(enrollment_id) REFERENCES enrollments(id),
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)

    db.execute("""
        CREATE INDEX IF NOT EXISTS idx_payments_enrollment
        ON payments(enrollment_id)
    """)

    db.execute("""
        CREATE INDEX IF NOT EXISTS idx_payments_student
        ON payments(student_id)
    """)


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
        db.execute("PRAGMA foreign_keys = ON")
        _create_tables(db)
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
    print("Base Ruffinx Académie Culinaire prête :", DB_PATH)


if __name__ == "__main__":
    initialize_database()
