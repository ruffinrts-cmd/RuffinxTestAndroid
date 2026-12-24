import pygame

from students import (
    create_student,
    list_students,
    set_student_status
)


def run_student_management(user):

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

    tab_add = pygame.Rect(margin, tab_y, tab_w, tab_h)
    tab_list = pygame.Rect(
        margin + tab_w + tab_gap,
        tab_y, tab_w, tab_h
    )

    name = ""
    code = ""
    pin = ""
    focus = "name"

    page = "add"
    message = "Remplissez les trois champs."
    message_color = GREY

    learners = []
    scroll = 0
    running = True

    def draw_text(msg, selected_font, color, center):
        image = selected_font.render(str(msg), True, color)
        screen.blit(image, image.get_rect(center=center))

    def touch_position(event):
        if event.type == pygame.FINGERDOWN:
            return int(event.x * W), int(event.y * H)
        return event.pos

    def refresh():
        nonlocal learners, scroll
        learners = list_students(user)
        scroll = min(scroll, max(0, len(learners) - 1))

    def draw_field(label, value, field, y, hidden=False):

        draw_text(
            label, small, GREY,
            (margin + 5, y - int(H * 0.018))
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

    def add_learner():

        nonlocal name, code, pin
        nonlocal message, message_color

        success, result = create_student(
            user, name, code, pin
        )

        message = result
        message_color = GREEN if success else RED

        if success:
            name = ""
            code = ""
            pin = ""
            refresh()

    def draw():

        screen.fill(BG)

        pygame.draw.rect(
            screen, BLUE, back,
            border_radius=10
        )
        draw_text("RETOUR", small, WHITE, back.center)

        draw_text(
            "GESTION DES APPRENTIS",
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
                "NOUVEL APPRENTI",
                font, BLUE,
                (W // 2, int(H * 0.35))
            )

            draw_field(
                "NOM COMPLET", name, "name",
                int(H * 0.43)
            )

            draw_field(
                "CODE APPRENTI", code, "code",
                int(H * 0.56)
            )

            draw_field(
                "PIN (4 A 8 CHIFFRES)", pin, "pin",
                int(H * 0.69), True
            )

            create_button = pygame.Rect(
                margin + 12,
                int(H * 0.80),
                content_w - 24,
                int(H * 0.065)
            )

            pygame.draw.rect(
                screen, GREEN, create_button,
                border_radius=10
            )

            draw_text(
                "CREER LE COMPTE",
                font, WHITE,
                create_button.center
            )

        else:

            draw_text(
                "APPRENTIS ENREGISTRES",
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

            if not learners:
                draw_text(
                    "Aucun apprenti enregistre.",
                    small, GREY,
                    (W // 2, int(H * 0.52))
                )

            for index, learner in enumerate(
                learners[scroll:scroll + visible_count]
            ):

                learner_id, full_name, student_code, active = learner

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
                while (
                    name_font.size(full_name)[0] > available_w
                    and name_font.get_height() > 12
                ):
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
                    student_code,
                    small, GREY,
                    (
                        text_x + available_w // 2,
                        rect.y + int(rect.height * 0.72)
                    )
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
                    "▲", font, WHITE,
                    (W // 2, int(H * 0.415))
                )

            if scroll + visible_count < len(learners):
                draw_text(
                    "▼", font, WHITE,
                    (W // 2, int(H * 0.86))
                )

            draw_text(
                "Total : " + str(len(learners)),
                small, GREY,
                (W // 2, int(H * 0.865))
            )

        draw_text(
            message, small, message_color,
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
                        "name": "code",
                        "code": "pin",
                        "pin": "name"
                    }[focus]

                elif event.key == pygame.K_BACKSPACE:

                    if focus == "name":
                        name = name[:-1]
                    elif focus == "code":
                        code = code[:-1]
                    else:
                        pin = pin[:-1]

                elif event.key == pygame.K_RETURN and page == "add":
                    add_learner()

            elif event.type == pygame.TEXTINPUT and page == "add":

                if focus == "name":
                    name += event.text

                elif focus == "code":
                    code += event.text.upper()

                elif focus == "pin" and event.text.isdigit():
                    if len(pin) < 8:
                        pin += event.text

            elif event.type in (
                pygame.MOUSEBUTTONDOWN,
                pygame.FINGERDOWN
            ):

                pos = touch_position(event)

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 4:
                        scroll = max(0, scroll - 1)
                        continue
                    elif event.button == 5:
                        scroll = min(
                            max(0, len(learners) - 1),
                            scroll + 1
                        )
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

                    fields = [
                        ("name", int(H * 0.43)),
                        ("code", int(H * 0.56)),
                        ("pin", int(H * 0.69))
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
                        add_learner()

                elif page == "list":

                    row_y = int(H * 0.43)
                    row_h = int(H * 0.085)
                    row_gap = int(H * 0.012)

                    visible_count = max(
                        1,
                        int((int(H * 0.42)) / (row_h + row_gap))
                    )

                    for index, learner in enumerate(
                        learners[scroll:scroll + visible_count]
                    ):

                        learner_id, full_name, student_code, active = learner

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

                            success = set_student_status(
                                user,
                                learner_id,
                                0 if active else 1
                            )

                            if success:
                                refresh()
                                message = "Statut de l'apprenti modifie."
                                message_color = GREEN
                            else:
                                message = "Modification impossible."
                                message_color = RED

                            break

        clock.tick(30)

    pygame.key.stop_text_input()
    pygame.display.set_caption("RuffinxFormation - Tableau de bord")

    return "back"
