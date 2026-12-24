
import hashlib
import hmac
import os
import sqlite3

from database import connect


def hash_password(password):
    salt = os.urandom(16)

    key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        200000
    )

    return salt.hex() + ":" + key.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, key_hex = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)

        new_key = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            200000
        )

        return hmac.compare_digest(
            new_key.hex(),
            key_hex
        )
    except (ValueError, TypeError):
        return False


def create_staff_user(full_name, username, password, role):
    if role not in ("admin", "formateur"):
        raise ValueError("Role invalide.")

    if len(password) < 8:
        raise ValueError("Mot de passe : 8 caracteres minimum.")

    db = connect()

    try:
        db.execute("""
            INSERT INTO staff_users
            (full_name, username, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (
            full_name,
            username,
            hash_password(password),
            role
        ))

        db.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        db.close()


def login(username, password, role):
    if role in ("admin", "formateur"):
        db = connect()

        try:
            user = db.execute("""
                SELECT id, full_name, username,
                       password_hash, role
                FROM staff_users
                WHERE username = ?
                AND role = ?
                AND active = 1
            """, (username, role)).fetchone()

            if user and verify_password(password, user[3]):
                return {
                    "id": user[0],
                    "name": user[1],
                    "username": user[2],
                    "role": user[4]
                }

            return None

        finally:
            db.close()

    elif role == "apprenti":
        from students import login_student

        student = login_student(username, password)

        if student:
            return {
                "id": student[0],
                "name": student[1],
                "username": username,
                "role": "apprenti"
            }

    return None



def admin_exists():
    db = connect()
    try:
        result = db.execute("""
            SELECT COUNT(*)
            FROM staff_users
            WHERE role = 'admin' AND active = 1
        """).fetchone()
        return result[0] > 0
    finally:
        db.close()


def create_first_admin(full_name, username, password):
    if admin_exists():
        raise ValueError("Un administrateur existe déjà.")

    if not full_name.strip() or not username.strip():
        raise ValueError("Nom et identifiant obligatoires.")

    return create_staff_user(
        full_name.strip(),
        username.strip(),
        password,
        "admin"
    )

def has_permission(user, permission):
    permissions = {
        "admin": [
            "manage_users",
            "manage_students",
            "manage_courses",
            "manage_recipes",
            "view_results"
        ],
        "formateur": [
            "view_students",
            "manage_courses",
            "manage_recipes",
            "manage_exams",
            "view_results"
        ],
        "apprenti": [
            "view_courses",
            "view_recipes",
            "take_exams",
            "view_own_results"
        ]
    }

    if not user:
        return False

    return permission in permissions.get(user["role"], [])
