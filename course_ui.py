import pygame

from courses import (
    CATEGORIES,
    add_course,
    list_courses,
    update_course,
    delete_course
)


def run_course_management(user):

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
    title_font = pygame.font.Font(
        None, max(30, min(46, int(W * 0.075)))
    )

    clock = pygame.time.Clock()

    margin = int(W * 0.06)
    content_w = W - 2 * margin

    manager = user.get("role") in ("admin", "formateur")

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

    page = "list" if not manager else "add"

    title = ""
    category = CATEGORIES[0]
    content = ""
    content_mg = ""
    objectives = ""
    duration = ""
    language = "fr"
    focus = "title"

    selected_id = None
    courses = []
    scroll = 0
    content_scroll = 0

    message = "Consultez les cours disponibles."
    message_color = GREY

    running = True

    def draw_text(msg, selected_font, color, center):
        image = selected_font.render(str(msg), True, color)
        screen.blit(image, image.get_rect(center=center))

    def touch_position(event):
        if event.type == pygame.FINGERDOWN:
            return int(event.x * W), int(event.y * H)
        return event.pos

    all_courses = []
    selected_category = None

    display_categories = (
        "Cuisine",
        "Pâtisserie",
        "Restauration",
        "Hôtellerie"
    )

    def category_card_rects():
        card_x = margin + 10
        card_y = int(H * 0.43)
        gap_x = 10
        gap_y = int(H * 0.025)
        card_w = (content_w - 20 - gap_x) // 2
        card_h = int(H * 0.145)

        return [
            (
                category,
                pygame.Rect(
                    card_x + col * (card_w + gap_x),
                    card_y + row * (card_h + gap_y),
                    card_w,
                    card_h
                )
            )
            for category, (col, row) in zip(
                display_categories,
                ((0, 0), (1, 0), (0, 1), (1, 1))
            )
        ]

    def refresh():
        nonlocal courses, scroll, all_courses
        all_courses = list_courses(user, include_details=True)

        if selected_category is None:
            courses = all_courses
        else:
            courses = [
                course for course in all_courses
                if course[2] == selected_category
            ]

        scroll = min(scroll, max(0, len(courses) - 1))

    def wrap_text(text, selected_font, max_width):
        lines = []

        for paragraph in str(text).split("\n"):
            words = paragraph.split()
            line = ""

            if not words:
                lines.append("")
                continue

            for word in words:
                candidate = word if not line else line + " " + word

                if selected_font.size(candidate)[0] <= max_width:
                    line = candidate
                else:
                    if line:
                        lines.append(line)
                    line = word

            if line:
                lines.append(line)

        return lines

    def open_course(course):
        nonlocal selected_id, title, category, content
        nonlocal content_mg, objectives, duration
        nonlocal page, focus, content_scroll, message, language

        (
            selected_id, title, category, content,
            content_mg, objectives, duration
        ) = course

        page = "form" if manager else "detail"
        focus = "title"
        content_scroll = 0
        language = "fr"
        message = ""

    def save_course():
        nonlocal message, message_color
        nonlocal title, content, page, selected_id
        nonlocal content_mg, objectives, duration

        if selected_id is None:
            success, result = add_course(
                user, title, category, content,
                content_mg, objectives, duration
            )
        else:
            success, result = update_course(
                user, selected_id, title, category, content,
                content_mg, objectives, duration
            )

        message = result
        message_color = GREEN if success else RED

        if success:
            title = ""
            content = ""
            content_mg = ""
            objectives = ""
            duration = ""
            selected_id = None
            page = "list"
            refresh()

    def remove_course():
        nonlocal message, message_color
        nonlocal page, selected_id, title, content

        if selected_id is None:
            return

        success, result = delete_course(user, selected_id)

        message = result
        message_color = GREEN if success else RED

        if success:
            selected_id = None
            title = ""
            content = ""
            page = "list"
            refresh()

    def draw_field(label, value, field, rect, multiline=False):

        draw_text(
            label, small, GREY,
            (rect.x + 5, rect.y - int(H * 0.018))
        )

        pygame.draw.rect(
            screen, CARD, rect, border_radius=10
        )

        pygame.draw.rect(
            screen,
            BLUE if focus == field else GREY,
            rect, 2, border_radius=10
        )

        if multiline:
            lines = wrap_text(
                value if value else "Toucher pour saisir le contenu",
                small, rect.width - 18
            )

            line_h = small.get_height() + 4
            max_lines = max(1, (rect.height - 16) // line_h)

            visible = lines[-max_lines:]

            for index, line in enumerate(visible):
                image = small.render(
                    line, True, WHITE if value else GREY
                )
                screen.blit(
                    image,
                    (rect.x + 9, rect.y + 8 + index * line_h)
                )
        else:
            displayed = value if value else "Toucher pour saisir"
            image = small.render(displayed, True, WHITE if value else GREY)
            screen.blit(
                image,
                image.get_rect(
                    midleft=(rect.x + 10, rect.centery)
                )
            )

    def draw():

        screen.fill(BG)

        pygame.draw.rect(
            screen, BLUE, back, border_radius=10
        )
        draw_text("RETOUR", small, WHITE, back.center)

        draw_text(
            "GESTION DES COURS",
            title_font, WHITE,
            (W // 2, int(H * 0.14))
        )

        if manager:
            pygame.draw.rect(
                screen, BLUE if page in ("add", "form") else CARD,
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
            screen, CARD, panel, border_radius=15
        )

        if page in ("add", "form"):

            draw_text(
                "NOUVEAU COURS" if page == "add" else "MODIFIER LE COURS",
                font, BLUE,
                (W // 2, int(H * 0.35))
            )

            title_rect = pygame.Rect(
                margin + 10, int(H * 0.43),
                content_w - 20, int(H * 0.065)
            )

            category_rect = pygame.Rect(
                margin + 10, int(H * 0.55),
                content_w - 20, int(H * 0.065)
            )

            content_rect = pygame.Rect(
                margin + 10, int(H * 0.68),
                content_w - 20, int(H * 0.115)
            )

            draw_field(
                "TITRE DU COURS", title, "title", title_rect
            )

            draw_text(
                "CATEGORIE", small, GREY,
                (category_rect.x + 5, category_rect.y - int(H * 0.018))
            )

            pygame.draw.rect(
                screen, CARD, category_rect,
                border_radius=10
            )
            pygame.draw.rect(
                screen, BLUE, category_rect,
                2, border_radius=10
            )

            draw_text(
                category + "     ▼",
                small, WHITE, category_rect.center
            )

            draw_field(
                "CONTENU PEDAGOGIQUE",
                content, "content",
                content_rect, True
            )

            if page == "add":
                save_button = pygame.Rect(
                    margin + 12, int(H * 0.82),
                    content_w - 24, int(H * 0.055)
                )

                pygame.draw.rect(
                    screen, GREEN, save_button,
                    border_radius=10
                )

                draw_text(
                    "ENREGISTRER LE COURS",
                    small, WHITE, save_button.center
                )

            else:
                delete_button = pygame.Rect(
                    margin + 12, int(H * 0.82),
                    (content_w - 30) // 2, int(H * 0.055)
                )

                save_button = pygame.Rect(
                    delete_button.right + 6, int(H * 0.82),
                    (content_w - 30) // 2, int(H * 0.055)
                )

                pygame.draw.rect(
                    screen, RED, delete_button,
                    border_radius=10
                )
                pygame.draw.rect(
                    screen, GREEN, save_button,
                    border_radius=10
                )

                draw_text(
                    "SUPPRIMER", small, WHITE,
                    delete_button.center
                )
                draw_text(
                    "MODIFIER", small, WHITE,
                    save_button.center
                )

        elif page == "list":

            if selected_category is None:
                draw_text(
                    "CHOISIR UNE FILIERE",
                    font, BLUE,
                    (W // 2, int(H * 0.35))
                )

                for category_name, rect in category_card_rects():
                    count = sum(
                        1 for course in all_courses
                        if course[2] == category_name
                    )

                    pygame.draw.rect(
                        screen, (40, 54, 74),
                        rect, border_radius=12
                    )
                    pygame.draw.rect(
                        screen, BLUE,
                        rect, 2, border_radius=12
                    )

                    draw_text(
                        category_name.upper(),
                        small, WHITE,
                        (rect.centerx, rect.centery - int(H * 0.018))
                    )
                    draw_text(
                        str(count) + " cours",
                        small, GREY,
                        (rect.centerx, rect.centery + int(H * 0.025))
                    )

                draw_text(
                    "Total : " + str(len(all_courses)),
                    small, GREY,
                    (W // 2, int(H * 0.865))
                )

            else:
                draw_text(
                    selected_category.upper(),
                    font, BLUE,
                    (W // 2, int(H * 0.35))
                )

                row_y = int(H * 0.42)
                row_h = int(H * 0.105)
                row_gap = int(H * 0.012)

                visible_count = max(
                    1,
                    int((H * 0.42) / (row_h + row_gap))
                )

                if not courses:
                    draw_text(
                        "Aucun cours dans cette filiere.",
                        small, GREY,
                        (W // 2, int(H * 0.55))
                    )

                for index, course in enumerate(
                    courses[scroll:scroll + visible_count]
                ):
                    course_id, course_title, course_category, course_content = course[:4]

                    y = row_y + index * (row_h + row_gap)

                    rect = pygame.Rect(
                        margin + 10, y,
                        content_w - 20, row_h
                    )

                    pygame.draw.rect(
                        screen, (40, 54, 74),
                        rect, border_radius=9
                    )

                    draw_text(
                        course_title[:35],
                        small, WHITE,
                        (rect.centerx, rect.y + int(rect.height * 0.35))
                    )

                    draw_text(
                        course_category,
                        small, GREY,
                        (rect.centerx, rect.y + int(rect.height * 0.72))
                    )

                if scroll > 0:
                    draw_text(
                        "▲", font, WHITE,
                        (W // 2, int(H * 0.405))
                    )

                if scroll + visible_count < len(courses):
                    draw_text(
                        "▼", font, WHITE,
                        (W // 2, int(H * 0.85))
                    )

                draw_text(
                    "Total : " + str(len(courses)),
                    small, GREY,
                    (W // 2, int(H * 0.865))
                )

        elif page == "detail":

            draw_text(
                title, font, BLUE,
                (W // 2, int(H * 0.35))
            )

            draw_text(
                category, small, GREY,
                (W // 2, int(H * 0.40))
            )

            language_button = pygame.Rect(
                margin + 12, int(H * 0.435),
                content_w - 24, int(H * 0.055)
            )

            pygame.draw.rect(
                screen, BLUE, language_button,
                border_radius=9
            )

            language_label = (
                "LANGUE : FRANCAIS"
                if language == "fr"
                else "LANGUE : MALAGASY"
            )

            draw_text(
                language_label + "  -  TOUCHER POUR CHANGER",
                small, WHITE, language_button.center
            )

            duration_label = "Durée : " + (duration or "Non précisée")
            draw_text(
                duration_label, small, GREY,
                (W // 2, int(H * 0.505))
            )

            objective_lines = wrap_text(
                "Objectifs : " + (objectives or "Non précisés"),
                small, content_w - 30
            )

            for index, line in enumerate(objective_lines[:2]):
                draw_text(
                    line, small, WHITE,
                    (W // 2, int(H * 0.535) + index * (small.get_height() + 2))
                )

            text_rect = pygame.Rect(
                margin + 12, int(H * 0.595),
                content_w - 24, int(H * 0.245)
            )

            pygame.draw.rect(
                screen, (40, 54, 74),
                text_rect, border_radius=10
            )

            displayed_content = (
                content if language == "fr"
                else content_mg or "Traduction malgache non disponible."
            )

            lines = wrap_text(
                displayed_content, small, text_rect.width - 20
            )

            line_h = small.get_height() + 5
            visible_count = max(
                1, (text_rect.height - 16) // line_h
            )

            visible = lines[
                content_scroll:content_scroll + visible_count
            ]

            for index, line in enumerate(visible):
                image = small.render(line, True, WHITE)
                screen.blit(
                    image,
                    (text_rect.x + 10, text_rect.y + 8 + index * line_h)
                )

            draw_text(
                "Utilisez le défilement pour lire le contenu.",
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
                pygame.display.set_caption(
                    "RuffinxFormation - Tableau de bord"
                )
                return "quit"

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    if page == "form" and selected_id is not None:
                        page = "list"
                        selected_id = None
                    else:
                        running = False

                elif event.key == pygame.K_TAB and page in ("add", "form"):
                    focus = (
                        "content" if focus == "title"
                        else "title" if focus == "content"
                        else "content"
                    )

                elif event.key == pygame.K_BACKSPACE:
                    if focus == "title":
                        title = title[:-1]
                    elif focus == "content":
                        content = content[:-1]

                elif event.key == pygame.K_RETURN and page in ("add", "form"):
                    if focus == "content":
                        content += "\n"
                    else:
                        focus = "content"

                elif event.key == pygame.K_UP and page == "detail":
                    content_scroll = max(0, content_scroll - 1)

                elif event.key == pygame.K_DOWN and page == "detail":
                    content_scroll += 1

            elif event.type == pygame.TEXTINPUT and page in ("add", "form"):

                if focus == "title":
                    title += event.text
                elif focus == "content":
                    content += event.text

            elif event.type in (
                pygame.MOUSEBUTTONDOWN,
                pygame.FINGERDOWN
            ):

                pos = touch_position(event)

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 4:
                        if page == "list":
                            scroll = max(0, scroll - 1)
                        elif page == "detail":
                            content_scroll = max(0, content_scroll - 2)
                        continue

                    elif event.button == 5:
                        if page == "list":
                            scroll = min(
                                max(0, len(courses) - 1),
                                scroll + 1
                            )
                        elif page == "detail":
                            content_scroll += 2
                        continue

                if back.collidepoint(pos):
                    if page == "form" and selected_id is not None:
                        page = "list"
                        selected_id = None
                    elif page == "detail":
                        page = "list"
                    elif page == "list" and selected_category is not None:
                        selected_category = None
                        refresh()
                    else:
                        running = False
                    continue

                if manager and tab_add.collidepoint(pos):
                    page = "add"
                    selected_id = None
                    selected_category = None
                    title = ""
                    content = ""
                    category = CATEGORIES[0]
                    focus = "title"
                    message = ""
                    continue

                if manager and tab_list.collidepoint(pos):
                    page = "list"
                    selected_id = None
                    selected_category = None
                    refresh()
                    continue

                if page == "detail":
                    language_button = pygame.Rect(
                        margin + 12, int(H * 0.435),
                        content_w - 24, int(H * 0.055)
                    )

                    if language_button.collidepoint(pos):
                        language = "mg" if language == "fr" else "fr"
                        content_scroll = 0
                        message = ""
                        continue

                if page in ("add", "form"):

                    title_rect = pygame.Rect(
                        margin + 10, int(H * 0.43),
                        content_w - 20, int(H * 0.065)
                    )

                    category_rect = pygame.Rect(
                        margin + 10, int(H * 0.55),
                        content_w - 20, int(H * 0.065)
                    )

                    content_rect = pygame.Rect(
                        margin + 10, int(H * 0.68),
                        content_w - 20, int(H * 0.115)
                    )

                    if title_rect.collidepoint(pos):
                        focus = "title"

                    elif category_rect.collidepoint(pos):
                        index = CATEGORIES.index(category)
                        category = CATEGORIES[
                            (index + 1) % len(CATEGORIES)
                        ]

                    elif content_rect.collidepoint(pos):
                        focus = "content"

                    elif page == "add":

                        save_button = pygame.Rect(
                            margin + 12, int(H * 0.82),
                            content_w - 24, int(H * 0.055)
                        )

                        if save_button.collidepoint(pos):
                            save_course()

                    else:

                        delete_button = pygame.Rect(
                            margin + 12, int(H * 0.82),
                            (content_w - 30) // 2, int(H * 0.055)
                        )

                        save_button = pygame.Rect(
                            delete_button.right + 6, int(H * 0.82),
                            (content_w - 30) // 2, int(H * 0.055)
                        )

                        if delete_button.collidepoint(pos):
                            remove_course()

                        elif save_button.collidepoint(pos):
                            save_course()

                elif page == "list":

                    if selected_category is None:
                        for category_name, rect in category_card_rects():
                            if rect.collidepoint(pos):
                                selected_category = category_name
                                scroll = 0
                                refresh()
                                break

                    else:
                        row_y = int(H * 0.42)
                        row_h = int(H * 0.105)
                        row_gap = int(H * 0.012)

                        visible_count = max(
                            1,
                            int((H * 0.42) / (row_h + row_gap))
                        )

                        for index, course in enumerate(
                            courses[scroll:scroll + visible_count]
                        ):
                            y = row_y + index * (row_h + row_gap)

                            rect = pygame.Rect(
                                margin + 10, y,
                                content_w - 20, row_h
                            )

                            if rect.collidepoint(pos):
                                open_course(course)
                                break

        clock.tick(30)

    pygame.key.stop_text_input()
    pygame.display.set_caption(
        "RuffinxFormation - Tableau de bord"
    )

    return "back"
