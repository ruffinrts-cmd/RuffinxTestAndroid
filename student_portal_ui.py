import pygame
from datetime import date
from database import connect


QUESTIONS = [
    ("Hygiène", "Quel est le premier geste avant de manipuler des aliments ?",
     ["Se laver les mains", "Allumer le four", "Goûter la préparation", "Laver le sol"], 0,
     "Le lavage des mains limite les contaminations."),
    ("Hygiène", "Que signifie HACCP ?",
     ["Une méthode de décoration", "Une méthode de maîtrise des dangers alimentaires",
      "Une technique de cuisson", "Un type de couteau"], 1,
     "HACCP sert à identifier et maîtriser les dangers alimentaires."),
    ("Hygiène", "Comment éviter une contamination croisée ?",
     ["Utiliser la même planche", "Mélanger cru et cuit",
      "Séparer les aliments crus et cuits", "Laisser les aliments ouverts"], 2,
     "Il faut séparer les aliments et le matériel utilisés pour le cru et le cuit."),
    ("Cuisine", "Quel est le rôle principal du sel en cuisine ?",
     ["Donner du goût", "Refroidir les aliments", "Remplacer l'eau", "Épaissir toujours une sauce"], 0,
     "Le sel sert principalement à assaisonner."),
    ("Cuisine", "Que signifie le terme émincer ?",
     ["Couper en gros morceaux", "Couper en fines tranches", "Écraser", "Faire bouillir"], 1,
     "Émincer consiste à couper en tranches fines et régulières."),
    ("Cuisine", "Quel est l'objectif d'une mise en place ?",
     ["Décorer la salle", "Préparer et organiser le poste avant le service",
      "Nettoyer après le service", "Servir sans préparation"], 1,
     "La mise en place permet de travailler efficacement et proprement."),
    ("Pâtisserie", "Quel ingrédient aide généralement une pâte à lever ?",
     ["Levure", "Sel uniquement", "Vinaigre uniquement", "Huile uniquement"], 0,
     "La levure produit un gaz qui contribue au développement de la pâte."),
    ("Pâtisserie", "Pourquoi tamiser la farine ?",
     ["La rendre plus salée", "Éliminer les grumeaux et l'aérer",
      "La refroidir", "La rendre liquide"], 1,
     "Le tamisage aère la farine et facilite le mélange."),
    ("Sécurité", "Que faire en cas de sol mouillé en cuisine ?",
     ["Ignorer le problème", "Courir", "Nettoyer et signaler le danger", "Cacher la zone"], 2,
     "Un sol mouillé présente un risque de chute."),
    ("Conservation", "Comment conserver correctement un aliment réfrigéré ?",
     ["Le laisser au soleil", "Respecter la température et les règles de stockage",
      "Le laisser ouvert", "Le poser au sol"], 1,
     "La chaîne du froid et les conditions de stockage doivent être respectées."),
    ("Cuisine", "Que signifie blanchir un légume ?",
     ["Le brûler", "Le cuire brièvement dans l'eau bouillante",
      "Le congeler", "Le faire frire longtemps"], 1,
     "Blanchir consiste à cuire brièvement dans un liquide bouillant."),
    ("Service", "Quelle attitude adopter face à un client ?",
     ["L'ignorer", "Être poli et attentif", "L'interrompre", "Répondre agressivement"], 1,
     "Un bon service repose sur la politesse et l'écoute.")
]


def _text(screen, message, font, color, center):
    surface = font.render(str(message), True, color)
    screen.blit(surface, surface.get_rect(center=center))


def _position(event, width, height):
    if event.type == pygame.FINGERDOWN:
        return int(event.x * width), int(event.y * height)
    return event.pos


def _button(screen, rect, label, font, color=(45, 105, 180)):
    pygame.draw.rect(screen, color, rect, border_radius=12)
    _text(screen, label, font, (255, 255, 255), rect.center)


def _get_questions():
    db = connect()
    try:
        db.execute("""
            CREATE TABLE IF NOT EXISTS quiz_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                question TEXT NOT NULL,
                a TEXT NOT NULL,
                b TEXT NOT NULL,
                c TEXT NOT NULL,
                d TEXT NOT NULL,
                correct_index INTEGER NOT NULL,
                explanation TEXT
            )
        """)

        count = db.execute(
            "SELECT COUNT(*) FROM quiz_questions"
        ).fetchone()[0]

        if count == 0:
            db.executemany("""
                INSERT INTO quiz_questions
                (category, question, a, b, c, d, correct_index, explanation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                (category, question, *answers, correct, explanation)
                for category, question, answers, correct, explanation in QUESTIONS
            ])
        db.commit()

        return db.execute("""
            SELECT category, question, a, b, c, d,
                   correct_index, explanation
            FROM quiz_questions ORDER BY id
        """).fetchall()
    finally:
        db.close()


def run_student_profile(user):
    screen = pygame.display.get_surface()
    width, height = screen.get_size()
    pygame.display.set_caption("Ruffinx Académie Culinaire - Mon profil")

    db = connect()
    try:
        student = db.execute("""
            SELECT full_name, student_code, active
            FROM students WHERE id = ?
        """, (user["id"],)).fetchone()

        progress = db.execute("""
            SELECT COUNT(*), COALESCE(SUM(completed), 0)
            FROM progress WHERE student_id = ?
        """, (user["id"],)).fetchone()

        course_count = db.execute(
            "SELECT COUNT(*) FROM courses"
        ).fetchone()[0]

        results = db.execute("""
            SELECT score, date FROM quiz_results
            WHERE student_id = ?
            ORDER BY id DESC LIMIT 3
        """, (user["id"],)).fetchall()

        enrollment = db.execute("""
            SELECT start_date, duration_months, status
            FROM enrollments
            WHERE student_id = ?
            ORDER BY id DESC LIMIT 1
        """, (user["id"],)).fetchone()

    finally:
        db.close()

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, max(23, int(height * 0.030)))
    small = pygame.font.Font(None, max(19, int(height * 0.024)))
    title = pygame.font.Font(None, max(32, int(height * 0.045)))

    margin = int(width * 0.07)
    back = pygame.Rect(margin, int(height * .88), int(width * .38), int(height * .07))
    running = True

    while running:
        screen.fill((15, 22, 35))
        _text(screen, "MON PROFIL", title, (255, 255, 255),
              (width // 2, int(height * .09)))

        name = student[0] if student else user.get("name", "Apprenti")
        code = student[1] if student else "Non disponible"
        active = bool(student[2]) if student else False

        lines = [
            ("Nom :", name),
            ("Code apprenti :", code),
            ("Compte :", "Actif" if active else "Inactif"),
            ("Cours disponibles :", str(course_count)),
            ("Cours commencés :", str(progress[0])),
            ("Cours terminés :", str(progress[1])),
        ]

        if enrollment:
            lines.extend([
                ("Début de formation :", enrollment[0]),
                ("Durée :", str(enrollment[1]) + " mois"),
                ("Inscription :", enrollment[2]),
            ])
        else:
            lines.append(("Inscription :", "Aucune inscription enregistrée"))

        y = int(height * .20)
        for label, value in lines:
            _text(screen, label, small, (120, 190, 245),
                  (width // 2, y))
            y += int(height * .027)
            _text(screen, value, font, (245, 245, 245),
                  (width // 2, y))
            y += int(height * .060)

        _text(screen, "DERNIERS SCORES", font, (70, 200, 145),
              (width // 2, y))
        y += int(height * .045)

        if results:
            for score, result_date in results:
                _text(screen, f"{score:g} %  -  {result_date}",
                      small, (245, 245, 245), (width // 2, y))
                y += int(height * .035)
        else:
            _text(screen, "Aucun exercice effectué",
                  small, (190, 190, 190), (width // 2, y))

        _button(screen, back, "RETOUR", font)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "back"
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                if back.collidepoint(_position(event, width, height)):
                    return "back"

        clock.tick(30)

    return "back"


def run_student_exercises(user):
    screen = pygame.display.get_surface()
    width, height = screen.get_size()
    pygame.display.set_caption("Ruffinx Académie Culinaire - Exercices")

    questions = _get_questions()
    if not questions:
        return "back"

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, max(23, int(height * .030)))
    small = pygame.font.Font(None, max(19, int(height * .024)))
    title = pygame.font.Font(None, max(31, int(height * .043)))

    margin = int(width * .06)
    index = 0
    selected = None
    score = 0
    finished = False
    saved = False
    feedback = ""

    answer_rects = []
    for i in range(4):
        answer_rects.append(pygame.Rect(
            margin, int(height * (.39 + i * .105)),
            width - 2 * margin, int(height * .085)
        ))

    next_rect = pygame.Rect(
        margin, int(height * .84),
        width - 2 * margin, int(height * .075)
    )

    back_rect = pygame.Rect(
        margin, int(height * .93),
        width - 2 * margin, int(height * .055)
    )

    while True:
        screen.fill((15, 22, 35))

        if finished:
            if not saved:
                db = connect()
                try:
                    db.execute("""
                        INSERT INTO quiz_results (student_id, score, date)
                        VALUES (?, ?, ?)
                    """, (
                        user["id"],
                        round(score * 100 / len(questions), 2),
                        date.today().isoformat()
                    ))
                    db.commit()
                finally:
                    db.close()
                saved = True

            _text(screen, "EXERCICE TERMINE", title,
                  (255, 255, 255), (width // 2, int(height * .20)))
            _text(screen, f"Résultat : {score} / {len(questions)}",
                  title, (70, 200, 145), (width // 2, int(height * .40)))
            _text(screen, f"Score : {round(score * 100 / len(questions))} %",
                  font, (255, 255, 255), (width // 2, int(height * .50)))
            _text(screen, "Score enregistré dans votre profil",
                  small, (190, 200, 215), (width // 2, int(height * .61)))
            _button(screen, back_rect, "RETOUR AU TABLEAU DE BORD", font)

        else:
            q = questions[index]
            _text(screen, "EXERCICES CULINAIRES", title,
                  (255, 255, 255), (width // 2, int(height * .08)))
            _text(screen, f"Question {index + 1} / {len(questions)}",
                  font, (70, 190, 245), (width // 2, int(height * .16)))
            _text(screen, str(q[0]), small, (70, 200, 145),
                  (width // 2, int(height * .23)))

            question_surface = font.render(str(q[1]), True, (255, 255, 255))
            screen.blit(question_surface, question_surface.get_rect(
                center=(width // 2, int(height * .31))
            ))

            for i, rect in enumerate(answer_rects):
                color = (45, 105, 180)
                if selected == i:
                    color = (35, 145, 100) if i == q[6] else (170, 65, 65)
                _button(screen, rect, q[i + 2], small, color)

            if selected is not None:
                _text(screen, feedback, small, (255, 220, 120),
                      (width // 2, int(height * .82)))
                _button(screen, next_rect,
                        "TERMINER" if index == len(questions) - 1 else "QUESTION SUIVANTE",
                        small, (35, 145, 100))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "back"

            if event.type not in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                continue

            pos = _position(event, width, height)

            if finished:
                if back_rect.collidepoint(pos):
                    return "back"
                continue

            if selected is None:
                for i, rect in enumerate(answer_rects):
                    if rect.collidepoint(pos):
                        selected = i
                        if selected == q[6]:
                            score += 1
                            feedback = "Bonne réponse !"
                        else:
                            feedback = "Réponse incorrecte. " + str(q[7] or "")
                        break

            elif next_rect.collidepoint(pos):
                index += 1
                selected = None
                feedback = ""
                if index >= len(questions):
                    finished = True

        clock.tick(30)
