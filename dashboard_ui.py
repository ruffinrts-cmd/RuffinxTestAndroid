import pygame
from recipe_ui import run_recipe_management

from staff import (
    create_trainer,
    list_trainers,
    set_trainer_status
)

from student_ui import run_student_management
from course_ui import run_course_management
from student_portal_ui import run_student_profile, run_student_exercises


def run_dashboard(user):

    screen = pygame.display.get_surface()
    W, H = screen.get_size()

    BG = (15, 22, 35)
    CARD = (30, 42, 60)
    BLUE = (55, 125, 220)
    WHITE = (245, 245, 245)
    GREY = (165, 175, 190)
    GREEN = (40, 180, 120)
    RED = (190, 55, 65)

    font = pygame.font.Font(None, max(23, int(H * 0.030)))
    small = pygame.font.Font(None, max(18, int(H * 0.023)))
    title = pygame.font.Font(None, max(30, min(46, int(W * 0.075))))

    clock = pygame.time.Clock()

    def draw_text(msg, f, color, center):
        image = f.render(str(msg), True, color)
        screen.blit(image, image.get_rect(center=center))

    def touch_position(event):
        if event.type == pygame.FINGERDOWN:
            return int(event.x * W), int(event.y * H)
        return event.pos

    def trainer_management():

        pygame.display.set_caption("Ruffinx Académie Culinaire - Formateurs")

        margin = int(W * 0.06)
        content_w = W - 2 * margin

        back = pygame.Rect(
            margin, int(H * 0.035),
            int(W * 0.25), int(H * 0.065)
        )

        tab_y = int(H * 0.20)
        tab_h = int(H * 0.075)
        tab_gap = 8
        tab_w = (content_w - tab_gap) // 2

        tab_add = pygame.Rect(
            margin, tab_y, tab_w, tab_h
        )
        tab_list = pygame.Rect(
            margin + tab_w + tab_gap,
            tab_y, tab_w, tab_h
        )

        name = ""
        username = ""
        password = ""
        focus = "name"

        page = "add"
        message = "Remplissez les trois champs."
        message_color = GREY

        trainers = []
        scroll = 0
        running = True

        def refresh():
            nonlocal trainers, scroll
            trainers = list_trainers(user)
            scroll = min(scroll, max(0, len(trainers) - 1))

        def draw_field(label, value, field, y, hidden=False):

            label_y = y - int(H * 0.018)

            draw_text(
                label, small, GREY,
                (margin + 5, label_y)
            )

            rect = pygame.Rect(
                margin, y,
                content_w, int(H * 0.075)
            )

            pygame.draw.rect(
                screen, CARD, rect,
                border_radius=10
            )

            pygame.draw.rect(
                screen,
                BLUE if focus == field else GREY,
                rect, 2, border_radius=10
            )

            displayed = "*" * len(value) if hidden else value

            if not displayed:
                displayed = "Toucher pour saisir"

            draw_text(
                displayed, small,
                WHITE if value else GREY,
                rect.center
            )

            return rect

        def add_trainer():

            nonlocal name, username, password
            nonlocal message, message_color

            if not name.strip() or not username.strip() or not password:
                message = "Tous les champs sont obligatoires."
                message_color = RED
                return

            if len(password) < 8:
                message = "Mot de passe : 8 caracteres minimum."
                message_color = RED
                return

            try:
                success = create_trainer(
                    user,
                    name.strip(),
                    username.strip(),
                    password
                )

                if success:
                    name = ""
                    username = ""
                    password = ""
                    focus = "name"

                    message = "Compte formateur cree avec succes."
                    message_color = GREEN
                    refresh()
                else:
                    message = "Identifiant deja utilise."
                    message_color = RED

            except Exception as error:
                print("Erreur :", error)
                message = "Erreur : " + str(error)[:45]
                message_color = RED

        def draw():

            screen.fill(BG)

            pygame.draw.rect(
                screen, BLUE, back,
                border_radius=10
            )
            draw_text("RETOUR", small, WHITE, back.center)

            draw_text(
                "GESTION DES FORMATEURS",
                title, WHITE,
                (W // 2, int(H * 0.14))
            )

            pygame.draw.rect(
                screen, BLUE if page == "add" else CARD,
                tab_add, border_radius=10
            )
            pygame.draw.rect(
                screen, BLUE if page == "list" else CARD,
                tab_list, border_radius=10
            )

            draw_text("AJOUTER", small, WHITE, tab_add.center)
            draw_text("LISTE", small, WHITE, tab_list.center)

            panel = pygame.Rect(
                margin, int(H * 0.30),
                content_w, int(H * 0.58)
            )

            pygame.draw.rect(
                screen, CARD, panel,
                border_radius=15
            )

            if page == "add":

                draw_text(
                    "NOUVEAU FORMATEUR",
                    font, BLUE,
                    (W // 2, int(H * 0.35))
                )

                y1 = int(H * 0.43)
                y2 = int(H * 0.56)
                y3 = int(H * 0.69)

                draw_field("NOM COMPLET", name, "name", y1)
                draw_field("IDENTIFIANT", username, "username", y2)
                draw_field("MOT DE PASSE", password, "password", y3, True)

                create_button = pygame.Rect(
                    margin + 12,
                    int(H * 0.80),
                    content_w - 24,
                    int(H * 0.065)
                )

                pygame.draw.rect(
                    screen, GREEN,
                    create_button,
                    border_radius=10
                )

                draw_text(
                    "CREER LE COMPTE",
                    font, WHITE,
                    create_button.center
                )

            else:

                draw_text(
                    "FORMATEURS ENREGISTRES",
                    font, BLUE,
                    (W // 2, int(H * 0.35))
                )

                draw_text(
                    "Touchez le statut pour le modifier.",
                    small, GREY,
                    (W // 2, int(H * 0.39))
                )

                row_y = int(H * 0.43)
                row_h = int(H * 0.085)
                row_gap = int(H * 0.012)

                visible_count = max(
                    1,
                    int((int(H * 0.42)) / (row_h + row_gap))
                )

                if not trainers:
                    draw_text(
                        "Aucun formateur enregistre.",
                        small, GREY,
                        (W // 2, int(H * 0.52))
                    )

                for index, trainer in enumerate(
                    trainers[scroll:scroll + visible_count]
                ):

                    tid, full_name, login_name, active = trainer

                    y = row_y + index * (row_h + row_gap)

                    rect = pygame.Rect(
                        margin + 10, y,
                        content_w - 20, row_h
                    )

                    pygame.draw.rect(
                        screen, (40, 54, 74),
                        rect, border_radius=9
                    )

                    status_w = int(rect.width * 0.29)

                    status_rect = pygame.Rect(
                        rect.right - status_w - 7,
                        rect.y + 7,
                        status_w,
                        rect.height - 14
                    )

                    text_x = rect.x + 10
                    available_w = status_rect.x - text_x - 8

                    name_font = small
                    while name_font.size(full_name)[0] > available_w and name_font.get_height() > 12:
                        name_font = pygame.font.Font(
                            None, name_font.get_height() - 1
                        )

                    name_image = name_font.render(
                        full_name, True, WHITE
                    )
                    screen.blit(
                        name_image,
                        (text_x, rect.y + 7)
                    )

                    draw_text(
                        login_name,
                        small, GREY,
                        (text_x + available_w // 2,
                         rect.y + int(rect.height * 0.72))
                    )

                    pygame.draw.rect(
                        screen,
                        GREEN if active else RED,
                        status_rect,
                        border_radius=8
                    )

                    draw_text(
                        "ACTIF" if active else "INACTIF",
                        small, WHITE,
                        status_rect.center
                    )

                if scroll > 0:
                    draw_text(
                        "▲",
                        font, WHITE,
                        (W // 2, int(H * 0.415))
                    )

                if scroll + visible_count < len(trainers):
                    draw_text(
                        "▼",
                        font, WHITE,
                        (W // 2, int(H * 0.86))
                    )

                draw_text(
                    "Total : " + str(len(trainers)),
                    small, GREY,
                    (W // 2, int(H * 0.865))
                )

            draw_text(
                message,
                small, message_color,
                (W // 2, int(H * 0.925))
            )

            pygame.display.flip()

        refresh()
        pygame.key.start_text_input()

        while running:

            draw()

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    pygame.key.stop_text_input()
                    return "quit"

                elif event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_ESCAPE:
                        running = False

                    elif event.key == pygame.K_TAB:
                        focus = {
                            "name": "username",
                            "username": "password",
                            "password": "name"
                        }[focus]

                    elif event.key == pygame.K_BACKSPACE:
                        if focus == "name":
                            name = name[:-1]
                        elif focus == "username":
                            username = username[:-1]
                        else:
                            password = password[:-1]

                    elif event.key == pygame.K_RETURN and page == "add":
                        add_trainer()

                elif event.type == pygame.TEXTINPUT and page == "add":

                    if focus == "name":
                        name += event.text
                    elif focus == "username":
                        username += event.text
                    elif focus == "password":
                        password += event.text

                elif event.type in (
                    pygame.MOUSEBUTTONDOWN,
                    pygame.FINGERDOWN
                ):

                    pos = touch_position(event)

                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 4:
                        scroll = max(0, scroll - 1)
                        continue

                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 5:
                        scroll = min(max(0, len(trainers) - 1), scroll + 1)
                        continue

                    if back.collidepoint(pos):
                        running = False
                        continue

                    if tab_add.collidepoint(pos):
                        page = "add"
                        continue

                    if tab_list.collidepoint(pos):
                        page = "list"
                        refresh()
                        continue

                    if page == "add":

                        y1 = int(H * 0.43)
                        y2 = int(H * 0.56)
                        y3 = int(H * 0.69)

                        fields = [
                            ("name", y1),
                            ("username", y2),
                            ("password", y3)
                        ]

                        for field, y in fields:

                            rect = pygame.Rect(
                                margin, y,
                                content_w, int(H * 0.075)
                            )

                            if rect.collidepoint(pos):
                                focus = field

                        create_button = pygame.Rect(
                            margin + 12,
                            int(H * 0.80),
                            content_w - 24,
                            int(H * 0.065)
                        )

                        if create_button.collidepoint(pos):
                            add_trainer()

                    elif page == "list":

                        row_y = int(H * 0.43)
                        row_h = int(H * 0.085)
                        row_gap = int(H * 0.012)

                        visible_count = max(
                            1,
                            int((int(H * 0.42)) / (row_h + row_gap))
                        )

                        for index, trainer in enumerate(
                            trainers[scroll:scroll + visible_count]
                        ):

                            tid, full_name, login_name, active = trainer

                            y = row_y + index * (row_h + row_gap)

                            rect = pygame.Rect(
                                margin + 10, y,
                                content_w - 20, row_h
                            )

                            status_w = int(rect.width * 0.29)

                            status_rect = pygame.Rect(
                                rect.right - status_w - 7,
                                rect.y + 7,
                                status_w,
                                rect.height - 14
                            )

                            if status_rect.collidepoint(pos):

                                if set_trainer_status(
                                    user, tid, 0 if active else 1
                                ):
                                    refresh()
                                    message = "Statut modifie."
                                    message_color = GREEN
                                else:
                                    message = "Modification impossible."
                                    message_color = RED

                                break

            clock.tick(30)

        pygame.key.stop_text_input()
        pygame.display.set_caption("Ruffinx Académie Culinaire - Tableau de bord")
        return "back"

    menus = {
        "admin": [
            "APPRENTIS",
            "FORMATEURS",
            "COURS",
            "RECETTES",
        ],
        "formateur": [
            "MES COURS",
            "RECETTES",
        ],
        "apprenti": [
            "MES COURS",
            "RECETTES",
            "EXERCICES",
            "MON PROFIL",
        ]
    }

    role_names = {
        "admin": "ADMINISTRATEUR",
        "formateur": "FORMATEUR",
        "apprenti": "APPRENTI"
    }

    items = menus.get(user["role"], [])
    selected = None
    running = True
    result = False

    margin = int(W * 0.055)
    gap = int(W * 0.035)
    card_w = (W - 2 * margin - gap) // 2
    card_h = int(H * 0.105)
    start_y = int(H * 0.36)

    logout = pygame.Rect(
        margin, int(H * 0.88),
        W - 2 * margin, int(H * 0.075)
    )

    while running:

        screen.fill(BG)

        draw_text(
            "RUFFINX ACADEMIE CULINAIRE", title, WHITE,
            (W // 2, int(H * 0.09))
        )

        draw_text(
            "TABLEAU DE BORD", font, BLUE,
            (W // 2, int(H * 0.17))
        )

        draw_text(
            "Bienvenue " + user["name"], font, WHITE,
            (W // 2, int(H * 0.24))
        )

        draw_text(
            role_names.get(user["role"], "UTILISATEUR"),
            small, GREEN,
            (W // 2, int(H * 0.29))
        )

        for i, item in enumerate(items):

            col = i % 2
            row = i // 2

            rect = pygame.Rect(
                margin + col * (card_w + gap),
                start_y + row * (card_h + gap),
                card_w, card_h
            )

            pygame.draw.rect(
                screen, CARD, rect,
                border_radius=16
            )

            draw_text(item, font, WHITE, rect.center)

        pygame.draw.rect(
            screen, RED, logout,
            border_radius=12
        )

        draw_text(
            "DECONNEXION", font, WHITE,
            logout.center
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                result = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                    result = True

            elif event.type in (
                pygame.MOUSEBUTTONDOWN,
                pygame.FINGERDOWN
            ):

                pos = touch_position(event)

                if logout.collidepoint(pos):
                    running = False
                    result = True
                    continue

                for i, item in enumerate(items):

                    col = i % 2
                    row = i // 2

                    rect = pygame.Rect(
                        margin + col * (card_w + gap),
                        start_y + row * (card_h + gap),
                        card_w, card_h
                    )

                    if rect.collidepoint(pos):

                        if user["role"] == "admin" and item == "FORMATEURS":

                            action = trainer_management()

                            if action == "quit":
                                return False

                            selected = None

                        elif user["role"] == "admin" and item == "APPRENTIS":

                            action = run_student_management(user)

                            if action == "quit":
                                return False

                            selected = None

                        elif item == "RECETTES":

                            action = run_recipe_management(user)

                            if action == "quit":
                                return False

                            selected = None

                        elif item in ("COURS", "MES COURS"):

                            action = run_course_management(user)

                            if action == "quit":
                                return False

                            selected = None

                        elif user["role"] == "apprenti" and item == "MON PROFIL":
                            action = run_student_profile(user)
                            if action == "quit":
                                return False
                            selected = None

                        elif user["role"] == "apprenti" and item == "EXERCICES":
                            action = run_student_exercises(user)
                            if action == "quit":
                                return False
                            selected = None

        clock.tick(30)

    return result
