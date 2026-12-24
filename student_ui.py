import pygame
from datetime import date

from students import (
    create_student,
    list_students,
    set_student_status,
    create_enrollment,
    list_enrollments,
    get_finance_summary,
    record_payment,
)


def run_student_management(user):

    if not user or user.get("role") != "admin":
        return "back"

    screen = pygame.display.get_surface()
    W, H = screen.get_size()

    BG = (15, 22, 35)
    CARD = (30, 42, 60)
    BLUE = (55, 125, 220)
    WHITE = (245, 245, 245)
    GREY = (165, 175, 190)
    GREEN = (40, 180, 120)
    RED = (190, 55, 65)
    ORANGE = (225, 155, 55)

    font = pygame.font.Font(None, max(22, int(H * 0.027)))
    small = pygame.font.Font(None, max(17, int(H * 0.021)))
    tiny = pygame.font.Font(None, max(15, int(H * 0.018)))
    title = pygame.font.Font(None, max(28, min(43, int(W * 0.070))))

    clock = pygame.time.Clock()
    margin = int(W * 0.055)
    content_w = W - 2 * margin

    page = "list"
    running = True

    name = ""
    code = ""
    pin = ""
    amount = ""
    focus = "name"

    payment_type = "inscription"
    selected_month = 1

    learners = []
    enrollments = []
    selected_student = None
    selected_enrollment = None
    summary = None

    scroll = 0
    message = ""
    message_color = GREY

    pygame.display.set_caption("Ruffinx Académie Culinaire - Apprentis")

    def draw_text(value, selected_font, color, center):
        image = selected_font.render(str(value), True, color)
        screen.blit(image, image.get_rect(center=center))

    def draw_left(value, selected_font, color, pos):
        image = selected_font.render(str(value), True, color)
        screen.blit(image, pos)

    def button(rect, label, color=BLUE, selected_font=small):
        pygame.draw.rect(screen, color, rect, border_radius=10)
        draw_text(label, selected_font, WHITE, rect.center)

    def touch_position(event):
        if event.type == pygame.FINGERDOWN:
            return int(event.x * W), int(event.y * H)
        return event.pos

    def refresh():
        nonlocal learners, enrollments, scroll
        learners = list_students(user)
        enrollments = list_enrollments(user)
        scroll = min(scroll, max(0, len(learners) - 1))

    def active_enrollment_for(student_id):
        for enrollment in enrollments:
            if enrollment[1] == student_id and enrollment[6] == "active":
                return enrollment
        return None

    def open_finance(student):
        nonlocal page, selected_student
        nonlocal selected_enrollment, summary
        nonlocal amount, payment_type, selected_month
        nonlocal message, message_color

        selected_student = student
        enrollment = active_enrollment_for(student[0])

        selected_enrollment = enrollment
        summary = None
        amount = ""
        payment_type = "inscription"
        selected_month = 1
        message = ""

        if enrollment:
            summary = get_finance_summary(user, enrollment[0])

        page = "finance"

    def create_learner():
        nonlocal name, code, pin, message, message_color

        success, result = create_student(user, name, code, pin)
        message = result
        message_color = GREEN if success else RED

        if success:
            name = ""
            code = ""
            pin = ""
            refresh()

    def create_training():
        nonlocal selected_enrollment, summary
        nonlocal message, message_color

        if not selected_student:
            return

        success, result = create_enrollment(
            user,
            selected_student[0],
            date.today().isoformat()
        )

        message = result
        message_color = GREEN if success else RED

        if success:
            refresh()
            enrollment = active_enrollment_for(selected_student[0])
            selected_enrollment = enrollment

            if enrollment:
                summary = get_finance_summary(user, enrollment[0])

    def save_payment():
        nonlocal amount, summary, message, message_color

        if not selected_enrollment:
            message = "Créez d'abord une inscription."
            message_color = RED
            return

        if not amount.strip().isdigit():
            message = "Saisissez un montant numérique."
            message_color = RED
            return

        success, result = record_payment(
            user,
            selected_enrollment[0],
            int(amount),
            payment_type,
            selected_month if payment_type == "mensualite" else None
        )

        message = result
        message_color = GREEN if success else RED

        if success:
            amount = ""
            summary = get_finance_summary(
                user, selected_enrollment[0]
            )

    def draw_header(label):
        draw_text(
            "RUFFINX ACADEMIE CULINAIRE",
            small, BLUE,
            (W // 2, int(H * 0.045))
        )

        draw_text(
            label,
            title, WHITE,
            (W // 2, int(H * 0.105))
        )

    def draw_field(label, value, rect, field, hidden=False):
        draw_left(
            label,
            tiny,
            GREY,
            (rect.x + 3, rect.y - int(H * 0.023))
        )

        pygame.draw.rect(
            screen, CARD, rect, border_radius=9
        )

        pygame.draw.rect(
            screen,
            BLUE if focus == field else GREY,
            rect, 2, border_radius=9
        )

        displayed = "*" * len(value) if hidden else value

        if not displayed:
            displayed = "Toucher pour saisir"

        draw_text(
            displayed,
            small,
            WHITE if value else GREY,
            rect.center
        )

    def draw_add():
        draw_header("NOUVEL APPRENTI")

        field_h = int(H * 0.075)

        name_rect = pygame.Rect(
            margin, int(H * 0.29), content_w, field_h
        )
        code_rect = pygame.Rect(
            margin, int(H * 0.43), content_w, field_h
        )
        pin_rect = pygame.Rect(
            margin, int(H * 0.57), content_w, field_h
        )

        draw_field("NOM COMPLET", name, name_rect, "name")
        draw_field("CODE APPRENTI", code, code_rect, "code")
        draw_field("PIN DE 4 A 8 CHIFFRES", pin, pin_rect, "pin", True)

        create_rect = pygame.Rect(
            margin, int(H * 0.73), content_w, int(H * 0.075)
        )
        button(create_rect, "CREER LE COMPTE", GREEN, font)

        draw_text(
            message, small, message_color,
            (W // 2, int(H * 0.85))
        )

    def draw_list():
        draw_header("GESTION DES APPRENTIS")

        add_rect = pygame.Rect(
            margin, int(H * 0.17),
            int(content_w * 0.48), int(H * 0.065)
        )
        refresh_rect = pygame.Rect(
            margin + int(content_w * 0.52), int(H * 0.17),
            int(content_w * 0.48), int(H * 0.065)
        )

        button(add_rect, "AJOUTER", GREEN)
        button(refresh_rect, "ACTUALISER", BLUE)

        draw_text(
            "Touchez un apprenti pour ouvrir sa fiche financière.",
            tiny, GREY,
            (W // 2, int(H * 0.275))
        )

        row_y = int(H * 0.32)
        row_h = int(H * 0.095)
        gap = int(H * 0.012)

        visible = max(
            1,
            int((H * 0.48) / (row_h + gap))
        )

        if not learners:
            draw_text(
                "Aucun apprenti enregistré.",
                font, GREY,
                (W // 2, int(H * 0.48))
            )

        for index, learner in enumerate(
            learners[scroll:scroll + visible]
        ):
            learner_id, full_name, student_code, active = learner

            rect = pygame.Rect(
                margin, row_y + index * (row_h + gap),
                content_w, row_h
            )

            pygame.draw.rect(
                screen, CARD, rect, border_radius=10
            )

            draw_left(
                full_name,
                small,
                WHITE,
                (rect.x + 10, rect.y + 9)
            )

            draw_left(
                student_code,
                tiny,
                GREY,
                (rect.x + 10, rect.y + int(row_h * 0.58))
            )

            status_rect = pygame.Rect(
                rect.right - int(rect.width * 0.29) - 7,
                rect.y + 7,
                int(rect.width * 0.29),
                rect.height - 14
            )

            button(
                status_rect,
                "ACTIF" if active else "INACTIF",
                GREEN if active else RED,
                tiny
            )

        if scroll > 0:
            draw_text("▲", font, WHITE, (W // 2, int(H * 0.30)))

        if scroll + visible < len(learners):
            draw_text("▼", font, WHITE, (W // 2, int(H * 0.82)))

        draw_text(
            "Nombre d'apprentis : " + str(len(learners)),
            tiny, GREY,
            (W // 2, int(H * 0.86))
        )

    def draw_finance():
        if not selected_student:
            return

        draw_header("FICHE APPRENTI")

        draw_text(
            selected_student[1],
            font, WHITE,
            (W // 2, int(H * 0.17))
        )

        draw_text(
            "Code : " + selected_student[2],
            small, GREY,
            (W // 2, int(H * 0.205))
        )

        if not selected_enrollment:
            draw_text(
                "Aucune inscription active.",
                font, ORANGE,
                (W // 2, int(H * 0.34))
            )

            draw_text(
                "Formation de 4 mois",
                small, WHITE,
                (W // 2, int(H * 0.41))
            )

            draw_text(
                "Inscription : 20 000 Ar",
                small, GREY,
                (W // 2, int(H * 0.46))
            )

            draw_text(
                "Mensualité : 99 000 Ar",
                small, GREY,
                (W // 2, int(H * 0.50))
            )

            draw_text(
                "Total : 416 000 Ar",
                font, GREEN,
                (W // 2, int(H * 0.56))
            )

            create_rect = pygame.Rect(
                margin, int(H * 0.65),
                content_w, int(H * 0.075)
            )

            button(
                create_rect,
                "CREER L'INSCRIPTION",
                GREEN,
                font
            )

        else:
            s = summary

            draw_text(
                "TOTAL : {:,} Ar".format(s["total_due"]).replace(",", " "),
                small, WHITE,
                (W // 2, int(H * 0.255))
            )

            draw_text(
                "PAYE : {:,} Ar".format(s["total_paid"]).replace(",", " "),
                small, GREEN,
                (W // 2, int(H * 0.29))
            )

            draw_text(
                "RESTE : {:,} Ar".format(s["balance"]).replace(",", " "),
                font, ORANGE,
                (W // 2, int(H * 0.33))
            )

            draw_text(
                "INSCRIPTION : {:,} / {:,} Ar".format(
                    s["registration_paid"], s["registration_fee"]
                ).replace(",", " "),
                tiny, GREY,
                (W // 2, int(H * 0.385))
            )

            for i, month in enumerate(s["months"]):
                y = int(H * 0.43) + i * int(H * 0.043)

                label = "MOIS {} : {:,}/{:,} Ar".format(
                    month["month"],
                    month["paid"],
                    month["due"]
                ).replace(",", " ")

                color = GREEN if month["remaining"] == 0 else GREY

                draw_text(
                    label, tiny, color,
                    (W // 2, y)
                )

            draw_text(
                "TYPE DE VERSEMENT",
                tiny, BLUE,
                (W // 2, int(H * 0.625))
            )

            reg_rect = pygame.Rect(
                margin, int(H * 0.65),
                int(content_w * 0.48), int(H * 0.06)
            )

            month_rect = pygame.Rect(
                margin + int(content_w * 0.52),
                int(H * 0.65),
                int(content_w * 0.48), int(H * 0.06)
            )

            button(
                reg_rect,
                "INSCRIPTION",
                GREEN if payment_type == "inscription" else CARD
            )

            button(
                month_rect,
                "MENSUALITE",
                GREEN if payment_type == "mensualite" else CARD
            )

            if payment_type == "mensualite":
                for i in range(4):
                    rect = pygame.Rect(
                        margin + i * (int(content_w / 4)),
                        int(H * 0.725),
                        int(content_w / 4) - 5,
                        int(H * 0.05)
                    )

                    button(
                        rect,
                        "M{}".format(i + 1),
                        BLUE if selected_month == i + 1 else CARD,
                        tiny
                    )

            amount_rect = pygame.Rect(
                margin, int(H * 0.80),
                content_w, int(H * 0.06)
            )

            draw_field(
                "MONTANT VERSE EN ARIARY",
                amount,
                amount_rect,
                "amount"
            )

            pay_rect = pygame.Rect(
                margin, int(H * 0.875),
                content_w, int(H * 0.065)
            )

            button(pay_rect, "ENREGISTRER LE PAIEMENT", GREEN)

            if s["payments"]:
                last = s["payments"][0]
                draw_text(
                    "Dernier reçu : " + last[5],
                    tiny, GREY,
                    (W // 2, int(H * 0.955))
                )

        draw_text(
            message,
            tiny, message_color,
            (W // 2, int(H * 0.985))
        )

    def back_button():
        rect = pygame.Rect(
            margin, int(H * 0.015),
            int(W * 0.22), int(H * 0.05)
        )
        button(rect, "RETOUR", BLUE, tiny)
        return rect

    refresh()

    pygame.key.start_text_input()

    while running:

        screen.fill(BG)

        back = back_button()

        if page == "list":
            draw_list()
        elif page == "add":
            draw_add()
        elif page == "finance":
            draw_finance()

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.key.stop_text_input()
                return "quit"

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    if page == "finance":
                        page = "list"
                        message = ""
                    elif page == "add":
                        page = "list"
                        message = ""
                    else:
                        running = False

                elif event.key == pygame.K_BACKSPACE:
                    if focus == "name":
                        name = name[:-1]
                    elif focus == "code":
                        code = code[:-1]
                    elif focus == "pin":
                        pin = pin[:-1]
                    elif focus == "amount":
                        amount = amount[:-1]

                elif event.key == pygame.K_RETURN:
                    if page == "add":
                        create_learner()
                    elif page == "finance":
                        save_payment()

            if event.type == pygame.TEXTINPUT:

                if page == "add":
                    if focus == "name":
                        name += event.text
                    elif focus == "code":
                        code += event.text.upper()
                    elif focus == "pin" and event.text.isdigit():
                        if len(pin) < 8:
                            pin += event.text

                elif page == "finance" and focus == "amount":
                    if event.text.isdigit() and len(amount) < 10:
                        amount += event.text

            if event.type not in (
                pygame.MOUSEBUTTONDOWN,
                pygame.FINGERDOWN
            ):
                continue

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 4:
                    scroll = max(0, scroll - 1)
                    continue
                if event.button == 5:
                    scroll = min(max(0, len(learners) - 1), scroll + 1)
                    continue

            pos = touch_position(event)

            if back.collidepoint(pos):
                if page == "finance" or page == "add":
                    page = "list"
                    message = ""
                else:
                    running = False
                continue

            if page == "list":

                add_rect = pygame.Rect(
                    margin, int(H * 0.17),
                    int(content_w * 0.48), int(H * 0.065)
                )

                refresh_rect = pygame.Rect(
                    margin + int(content_w * 0.52),
                    int(H * 0.17),
                    int(content_w * 0.48), int(H * 0.065)
                )

                if add_rect.collidepoint(pos):
                    page = "add"
                    focus = "name"
                    message = ""
                    continue

                if refresh_rect.collidepoint(pos):
                    refresh()
                    message = "Liste actualisée."
                    message_color = GREEN
                    continue

                row_y = int(H * 0.32)
                row_h = int(H * 0.095)
                gap = int(H * 0.012)
                visible = max(1, int((H * 0.48) / (row_h + gap)))

                for index, learner in enumerate(
                    learners[scroll:scroll + visible]
                ):
                    learner_id, full_name, student_code, active = learner

                    rect = pygame.Rect(
                        margin,
                        row_y + index * (row_h + gap),
                        content_w,
                        row_h
                    )

                    status_rect = pygame.Rect(
                        rect.right - int(rect.width * 0.29) - 7,
                        rect.y + 7,
                        int(rect.width * 0.29),
                        rect.height - 14
                    )

                    if status_rect.collidepoint(pos):
                        success = set_student_status(
                            user, learner_id, 0 if active else 1
                        )
                        refresh()
                        message = (
                            "Statut modifié."
                            if success else "Modification impossible."
                        )
                        message_color = GREEN if success else RED
                        break

                    if rect.collidepoint(pos):
                        open_finance(learner)
                        break

            elif page == "add":

                field_rects = [
                    ("name", int(H * 0.29)),
                    ("code", int(H * 0.43)),
                    ("pin", int(H * 0.57))
                ]

                for field, y in field_rects:
                    rect = pygame.Rect(
                        margin, y, content_w, int(H * 0.075)
                    )
                    if rect.collidepoint(pos):
                        focus = field

                create_rect = pygame.Rect(
                    margin, int(H * 0.73),
                    content_w, int(H * 0.075)
                )

                if create_rect.collidepoint(pos):
                    create_learner()

            elif page == "finance":

                if not selected_enrollment:
                    create_rect = pygame.Rect(
                        margin, int(H * 0.65),
                        content_w, int(H * 0.075)
                    )

                    if create_rect.collidepoint(pos):
                        create_training()

                else:
                    reg_rect = pygame.Rect(
                        margin, int(H * 0.65),
                        int(content_w * 0.48), int(H * 0.06)
                    )

                    month_rect = pygame.Rect(
                        margin + int(content_w * 0.52),
                        int(H * 0.65),
                        int(content_w * 0.48), int(H * 0.06)
                    )

                    if reg_rect.collidepoint(pos):
                        payment_type = "inscription"
                        message = ""
                        continue

                    if month_rect.collidepoint(pos):
                        payment_type = "mensualite"
                        message = ""
                        continue

                    if payment_type == "mensualite":
                        for i in range(4):
                            rect = pygame.Rect(
                                margin + i * int(content_w / 4),
                                int(H * 0.725),
                                int(content_w / 4) - 5,
                                int(H * 0.05)
                            )
                            if rect.collidepoint(pos):
                                selected_month = i + 1

                    amount_rect = pygame.Rect(
                        margin, int(H * 0.80),
                        content_w, int(H * 0.06)
                    )

                    if amount_rect.collidepoint(pos):
                        focus = "amount"

                    pay_rect = pygame.Rect(
                        margin, int(H * 0.875),
                        content_w, int(H * 0.065)
                    )

                    if pay_rect.collidepoint(pos):
                        save_payment()

        clock.tick(30)

    pygame.key.stop_text_input()
    pygame.display.set_caption(
        "Ruffinx Académie Culinaire - Tableau de bord"
    )
    return "back"
