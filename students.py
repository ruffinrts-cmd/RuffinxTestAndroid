import hashlib
import sqlite3

from database import connect


def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()


def add_student(name, code, pin):
    """Fonction historique de création d'un apprenti."""
    db = connect()

    try:
        db.execute("""
            INSERT INTO students
            (full_name, student_code, pin_hash)
            VALUES (?, ?, ?)
        """, (name.strip(), code.strip(), hash_pin(pin)))

        db.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        db.close()


def create_student(admin, name, code, pin):

    if not admin or admin.get("role") != "admin":
        return False, "Acces refuse."

    name = name.strip()
    code = code.strip().upper()
    pin = pin.strip()

    if not name or not code or not pin:
        return False, "Tous les champs sont obligatoires."

    if len(pin) < 4 or not pin.isdigit():
        return False, "Le PIN doit contenir au moins 4 chiffres."

    if len(pin) > 8:
        return False, "Le PIN ne doit pas depasser 8 chiffres."

    db = connect()

    try:
        db.execute("""
            INSERT INTO students
            (full_name, student_code, pin_hash)
            VALUES (?, ?, ?)
        """, (name, code, hash_pin(pin)))

        db.commit()
        return True, "Apprenti cree avec succes."

    except sqlite3.IntegrityError:
        return False, "Ce code apprenti existe deja."

    finally:
        db.close()


def list_students(admin):

    if not admin or admin.get("role") != "admin":
        return []

    db = connect()

    try:
        return db.execute("""
            SELECT id, full_name, student_code, active
            FROM students
            ORDER BY full_name
        """).fetchall()

    finally:
        db.close()


def set_student_status(admin, student_id, active):

    if not admin or admin.get("role") != "admin":
        return False

    if active not in (0, 1):
        return False

    db = connect()

    try:
        cursor = db.execute("""
            UPDATE students
            SET active = ?
            WHERE id = ?
        """, (active, student_id))

        db.commit()
        return cursor.rowcount > 0

    finally:
        db.close()


def login_student(code, pin):

    db = connect()

    try:
        student = db.execute("""
            SELECT id, full_name
            FROM students
            WHERE student_code = ?
            AND pin_hash = ?
            AND active = 1
        """, (code.strip().upper(), hash_pin(pin))).fetchone()

        return student

    finally:
        db.close()
