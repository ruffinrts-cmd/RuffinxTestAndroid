import hashlib
import secrets
import sqlite3
from datetime import date, datetime

from database import connect


REGISTRATION_FEE = 20000
MONTHLY_FEE = 99000
DURATION_MONTHS = 4
TOTAL_TUITION = REGISTRATION_FEE + MONTHLY_FEE * DURATION_MONTHS


def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()


def _is_admin(user):
    return bool(user and user.get("role") == "admin")


def _actor_name(user):
    if not user:
        return "Administrateur"
    return str(user.get("name") or user.get("full_name") or "Administrateur")


def add_student(name, code, pin):
    """Fonction historique conservée pour compatibilité."""
    db = connect()
    try:
        db.execute("""
            INSERT INTO students
            (full_name, student_code, pin_hash)
            VALUES (?, ?, ?)
        """, (name.strip(), code.strip().upper(), hash_pin(pin)))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close()


def create_student(admin, name, code, pin):
    if not _is_admin(admin):
        return False, "Accès refusé."

    name = name.strip()
    code = code.strip().upper()
    pin = pin.strip()

    if not name or not code or not pin:
        return False, "Tous les champs sont obligatoires."

    if len(pin) < 4 or not pin.isdigit():
        return False, "Le PIN doit contenir au moins 4 chiffres."

    if len(pin) > 8:
        return False, "Le PIN ne doit pas dépasser 8 chiffres."

    db = connect()
    try:
        db.execute("""
            INSERT INTO students
            (full_name, student_code, pin_hash)
            VALUES (?, ?, ?)
        """, (name, code, hash_pin(pin)))
        db.commit()
        return True, "Apprenti créé avec succès."
    except sqlite3.IntegrityError:
        return False, "Ce code apprenti existe déjà."
    finally:
        db.close()


def list_students(admin):
    if not _is_admin(admin):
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
    if not _is_admin(admin) or active not in (0, 1):
        return False

    db = connect()
    try:
        cursor = db.execute("""
            UPDATE students SET active = ?
            WHERE id = ?
        """, (active, student_id))
        db.commit()
        return cursor.rowcount > 0
    finally:
        db.close()


def login_student(code, pin):
    db = connect()
    try:
        return db.execute("""
            SELECT id, full_name
            FROM students
            WHERE student_code = ?
              AND pin_hash = ?
              AND active = 1
        """, (code.strip().upper(), hash_pin(pin))).fetchone()
    finally:
        db.close()


def create_enrollment(admin, student_id, start_date=None):
    """Crée une inscription de quatre mois pour un apprenti."""
    if not _is_admin(admin):
        return False, "Accès refusé."

    start_date = start_date or date.today().isoformat()

    try:
        datetime.strptime(start_date, "%Y-%m-%d")
    except (TypeError, ValueError):
        return False, "Date invalide. Format attendu : AAAA-MM-JJ."

    db = connect()
    try:
        db.execute("BEGIN IMMEDIATE")

        student = db.execute("""
            SELECT id FROM students WHERE id = ?
        """, (student_id,)).fetchone()

        if not student:
            db.rollback()
            return False, "Apprenti introuvable."

        existing = db.execute("""
            SELECT id FROM enrollments
            WHERE student_id = ? AND status = 'active'
        """, (student_id,)).fetchone()

        if existing:
            db.rollback()
            return False, "Cet apprenti possède déjà une inscription active."

        cursor = db.execute("""
            INSERT INTO enrollments (
                student_id, start_date, duration_months,
                registration_fee, monthly_fee, status, created_by
            )
            VALUES (?, ?, ?, ?, ?, 'active', ?)
        """, (
            student_id,
            start_date,
            DURATION_MONTHS,
            REGISTRATION_FEE,
            MONTHLY_FEE,
            _actor_name(admin)
        ))

        enrollment_id = cursor.lastrowid
        db.commit()
        return True, f"Inscription créée. Référence : {enrollment_id}"

    except sqlite3.Error as exc:
        db.rollback()
        return False, f"Erreur base de données : {exc}"
    finally:
        db.close()


def list_enrollments(admin):
    if not _is_admin(admin):
        return []

    db = connect()
    try:
        return db.execute("""
            SELECT
                e.id, e.student_id, s.full_name, s.student_code,
                e.start_date, e.duration_months, e.status,
                e.registration_fee, e.monthly_fee
            FROM enrollments e
            JOIN students s ON s.id = e.student_id
            ORDER BY e.id DESC
        """).fetchall()
    finally:
        db.close()


def get_finance_summary(admin, enrollment_id):
    """Retourne les montants dus, encaissés et restants."""
    if not _is_admin(admin):
        return None

    db = connect()
    try:
        row = db.execute("""
            SELECT
                e.id, e.student_id, s.full_name, s.student_code,
                e.start_date, e.duration_months,
                e.registration_fee, e.monthly_fee, e.status
            FROM enrollments e
            JOIN students s ON s.id = e.student_id
            WHERE e.id = ?
        """, (enrollment_id,)).fetchone()

        if not row:
            return None

        payments = db.execute("""
            SELECT id, amount, payment_type, month_number,
                   paid_at, receipt_no, reference, note,
                   recorded_by, status, reversal_reason
            FROM payments
            WHERE enrollment_id = ?
            ORDER BY id DESC
        """, (enrollment_id,)).fetchall()

        valid = [p for p in payments if p[9] == "valid"]
        registration_paid = sum(
            p[1] for p in valid if p[2] == "inscription"
        )

        monthly_paid = {}
        for p in valid:
            if p[2] == "mensualite":
                month = p[3]
                monthly_paid[month] = monthly_paid.get(month, 0) + p[1]

        registration_due = max(0, row[6] - registration_paid)
        months = []
        total_monthly_paid = 0

        for month in range(1, row[5] + 1):
            paid = monthly_paid.get(month, 0)
            total_monthly_paid += paid
            months.append({
                "month": month,
                "due": row[7],
                "paid": paid,
                "remaining": max(0, row[7] - paid)
            })

        total_due = row[6] + row[7] * row[5]
        total_paid = registration_paid + total_monthly_paid

        return {
            "enrollment_id": row[0],
            "student_id": row[1],
            "name": row[2],
            "code": row[3],
            "start_date": row[4],
            "duration": row[5],
            "registration_fee": row[6],
            "monthly_fee": row[7],
            "status": row[8],
            "total_due": total_due,
            "total_paid": total_paid,
            "balance": max(0, total_due - total_paid),
            "registration_paid": registration_paid,
            "registration_remaining": registration_due,
            "months": months,
            "payments": payments
        }
    finally:
        db.close()


def record_payment(
    admin,
    enrollment_id,
    amount,
    payment_type,
    month_number=None,
    paid_at=None,
    reference="",
    note=""
):
    """Enregistre un versement total ou partiel sans dépasser le dû."""
    if not _is_admin(admin):
        return False, "Accès refusé."

    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False, "Montant invalide."

    if amount <= 0:
        return False, "Le montant doit être supérieur à zéro."

    if payment_type not in ("inscription", "mensualite"):
        return False, "Type de paiement invalide."

    if payment_type == "mensualite":
        try:
            month_number = int(month_number)
        except (TypeError, ValueError):
            return False, "Choisissez un mois valide."

        if month_number not in (1, 2, 3, 4):
            return False, "Le mois doit être compris entre 1 et 4."
    else:
        month_number = None

    paid_at = paid_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    db = connect()
    try:
        db.execute("BEGIN IMMEDIATE")

        enrollment = db.execute("""
            SELECT student_id, registration_fee, monthly_fee,
                   duration_months, status
            FROM enrollments WHERE id = ?
        """, (enrollment_id,)).fetchone()

        if not enrollment:
            db.rollback()
            return False, "Inscription introuvable."

        if enrollment[4] != "active":
            db.rollback()
            return False, "Cette inscription n'est pas active."

        student_id = enrollment[0]

        if payment_type == "inscription":
            target = enrollment[1]
            paid = db.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM payments
                WHERE enrollment_id = ?
                  AND payment_type = 'inscription'
                  AND status = 'valid'
            """, (enrollment_id,)).fetchone()[0]
        else:
            if month_number > enrollment[3]:
                db.rollback()
                return False, "Numéro de mensualité invalide."

            target = enrollment[2]
            paid = db.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM payments
                WHERE enrollment_id = ?
                  AND payment_type = 'mensualite'
                  AND month_number = ?
                  AND status = 'valid'
            """, (enrollment_id, month_number)).fetchone()[0]

        remaining = target - paid

        if remaining <= 0:
            db.rollback()
            return False, "Cette échéance est déjà réglée."

        if amount > remaining:
            db.rollback()
            return False, f"Montant trop élevé. Reste à payer : {remaining} Ar."

        receipt = "RAC-" + datetime.now().strftime("%Y%m%d") + "-" + secrets.token_hex(3).upper()

        db.execute("""
            INSERT INTO payments (
                enrollment_id, student_id, amount, payment_type,
                month_number, paid_at, receipt_no, reference,
                note, recorded_by, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'valid')
        """, (
            enrollment_id, student_id, amount, payment_type,
            month_number, paid_at, receipt,
            reference.strip(), note.strip(), _actor_name(admin)
        ))

        db.commit()
        return True, f"Paiement enregistré. Reçu : {receipt}"

    except sqlite3.Error as exc:
        db.rollback()
        return False, f"Erreur base de données : {exc}"
    finally:
        db.close()


def reverse_payment(admin, payment_id, reason):
    """Annule un paiement en conservant sa trace dans l'historique."""
    if not _is_admin(admin):
        return False, "Accès refusé."

    reason = (reason or "").strip()
    if len(reason) < 5:
        return False, "Indiquez un motif d'au moins 5 caractères."

    db = connect()
    try:
        cursor = db.execute("""
            UPDATE payments
            SET status = 'reversed',
                reversed_at = CURRENT_TIMESTAMP,
                reversal_reason = ?,
                reversed_by = ?
            WHERE id = ? AND status = 'valid'
        """, (reason, _actor_name(admin), payment_id))

        db.commit()

        if cursor.rowcount == 0:
            return False, "Paiement introuvable ou déjà annulé."

        return True, "Paiement annulé. Son historique est conservé."

    finally:
        db.close()
