from database import connect

CATEGORIES = (
    "Cuisine",
    "Pâtisserie",
    "Hôtellerie",
    "Restauration"
)


def can_manage(user):
    return bool(
        user and user.get("role") in ("admin", "formateur")
    )


def can_view(user):
    return bool(
        user and user.get("role") in (
            "admin", "formateur", "apprenti"
        )
    )


def add_course(
    user, title, category, content,
    content_mg="", objectives="", duration=""
):
    if not can_manage(user):
        return False, "Accès refusé."

    title = (title or "").strip()
    content = (content or "").strip()
    content_mg = (content_mg or "").strip()
    objectives = (objectives or "").strip()
    duration = (duration or "").strip()

    if not title or not content:
        return False, "Le titre et le contenu français sont obligatoires."

    if category not in CATEGORIES:
        return False, "Catégorie invalide."

    db = connect()
    try:
        db.execute("""
            INSERT INTO courses (
                title, category, content,
                content_mg, objectives, duration
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            title, category, content,
            content_mg, objectives, duration
        ))
        db.commit()
        return True, "Cours ajouté avec succès."

    except Exception as e:
        return False, f"Erreur : {e}"

    finally:
        db.close()


def list_courses(user, include_details=False):
    if not can_view(user):
        return []

    db = connect()
    try:
        if include_details:
            return db.execute("""
                SELECT id, title, category, content,
                       content_mg, objectives, duration
                FROM courses
                ORDER BY category, title
            """).fetchall()

        # Compatibilité avec les anciens modules
        return db.execute("""
            SELECT id, title, category, content
            FROM courses
            ORDER BY category, title
        """).fetchall()

    finally:
        db.close()


def update_course(
    user, course_id, title, category, content,
    content_mg="", objectives="", duration=""
):
    if not can_manage(user):
        return False, "Accès refusé."

    title = (title or "").strip()
    content = (content or "").strip()
    content_mg = (content_mg or "").strip()
    objectives = (objectives or "").strip()
    duration = (duration or "").strip()

    if not title or not content:
        return False, "Le titre et le contenu français sont obligatoires."

    if category not in CATEGORIES:
        return False, "Catégorie invalide."

    db = connect()
    try:
        cursor = db.execute("""
            UPDATE courses
            SET title = ?,
                category = ?,
                content = ?,
                content_mg = ?,
                objectives = ?,
                duration = ?
            WHERE id = ?
        """, (
            title, category, content,
            content_mg, objectives, duration,
            course_id
        ))

        db.commit()

        if cursor.rowcount == 0:
            return False, "Cours introuvable."

        return True, "Cours modifié avec succès."

    except Exception as e:
        return False, f"Erreur : {e}"

    finally:
        db.close()


def delete_course(user, course_id):
    if not can_manage(user):
        return False, "Accès refusé."

    db = connect()
    try:
        linked = db.execute("""
            SELECT COUNT(*)
            FROM progress
            WHERE course_id = ?
        """, (course_id,)).fetchone()[0]

        if linked > 0:
            return False, (
                "Suppression impossible : ce cours possède "
                "déjà des données de progression."
            )

        cursor = db.execute("""
            DELETE FROM courses WHERE id = ?
        """, (course_id,))

        db.commit()

        if cursor.rowcount == 0:
            return False, "Cours introuvable."

        return True, "Cours supprimé avec succès."

    except Exception as e:
        return False, f"Erreur : {e}"

    finally:
        db.close()
