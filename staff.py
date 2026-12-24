
from database import connect
from auth import create_staff_user


def create_trainer(admin, name, username, password):

    if not admin or admin["role"] != "admin":
        print("Acces refuse.")
        return False

    return create_staff_user(
        name,
        username,
        password,
        "formateur"
    )


def list_trainers(admin):

    if not admin or admin["role"] != "admin":
        print("Acces refuse.")
        return []

    db = connect()

    trainers = db.execute("""
        SELECT id, full_name, username, active
        FROM staff_users
        WHERE role = 'formateur'
        ORDER BY full_name
    """).fetchall()

    db.close()

    return trainers


def set_trainer_status(admin, trainer_id, active):

    if not admin or admin["role"] != "admin":
        print("Acces refuse.")
        return False

    if active not in (0, 1):
        return False

    db = connect()

    cursor = db.execute("""
        UPDATE staff_users
        SET active = ?
        WHERE id = ?
        AND role = 'formateur'
    """, (active, trainer_id))

    db.commit()
    success = cursor.rowcount > 0
    db.close()

    return success
