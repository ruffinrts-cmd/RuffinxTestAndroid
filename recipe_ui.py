import os
import pygame
from database import connect


def run_recipe_management(user):
    screen = pygame.display.get_surface()
    if screen is None:
        return "back"

    W, H = screen.get_size()
    clock = pygame.time.Clock()

    BG = (15, 22, 35)
    CARD = (30, 42, 60)
    BLUE = (55, 125, 220)
    WHITE = (245, 245, 245)
    GREY = (165, 175, 190)
    GREEN = (40, 180, 120)
    RED = (190, 55, 65)
    DARK = (22, 32, 47)

    font = pygame.font.Font(None, max(22, int(H * 0.027)))
    small = pygame.font.Font(None, max(17, int(H * 0.021)))
    title_font = pygame.font.Font(
        None, max(27, min(43, int(W * 0.07)))
    )

    margin = int(W * 0.045)
    running = True
    page = "list"
    selected = None

    search_text = ""
    search_active = False
    category_selected = "Toutes"

    list_scroll = 0
    detail_scroll = 0
    drag_start = None
    image_cache = {}

    categories = [
        "Toutes",
        "Dessert",
        "Plat principal",
        "Entrée froide",
        "Entrée chaude"
    ]

    def get_recipes():
        db = connect()
        db.row_factory = __import__("sqlite3").Row
        try:
            return db.execute(
                """
                SELECT id, title, category, ingredients,
                       preparation, image, ingredients_mg,
                       preparation_mg, objective, equipment,
                       techniques, prep_time, cook_time,
                       temperature, plating, tips
                FROM recipes
                ORDER BY category, title
                """
            ).fetchall()
        finally:
            db.close()

    try:
        recipes = get_recipes()
    except Exception as error:
        print("Erreur de lecture des recettes :", error)
        return "back"

    def draw_text(text, f, color, x, y):
        image = f.render(str(text), True, color)
        screen.blit(image, (x, y))
        return image.get_height()

    def centered(text, f, color, rect):
        image = f.render(str(text), True, color)
        screen.blit(image, image.get_rect(center=rect.center))

    def draw_button(rect, text, active=False, color=None):
        bg = color if color else (BLUE if active else CARD)
        pygame.draw.rect(screen, bg, rect, border_radius=10)
        centered(text, small, WHITE, rect)

    def wrap_lines(text, f, max_width):
        lines = []

        for paragraph in str(text or "").splitlines():
            if not paragraph.strip():
                lines.append("")
                continue

            words = paragraph.split()
            current = ""

            for word in words:
                test = word if not current else current + " " + word

                if f.size(test)[0] <= max_width:
                    current = test
                else:
                    if current:
                        lines.append(current)
                    current = word

            if current:
                lines.append(current)

        return lines

    def draw_wrapped(text, rect, f, color, start_y):
        y = start_y
        line_height = f.get_linesize() + 3

        for line in wrap_lines(text, f, rect.width):
            if y + line_height > rect.bottom:
                break

            if line:
                image = f.render(line, True, color)
                screen.blit(image, (rect.x, y))

            y += line_height

        return y

    def back_button():
        return pygame.Rect(
            margin, int(H * 0.025),
            int(W * 0.25), int(H * 0.055)
        )

    def draw_header(subtitle):
        draw_text(
            "BIBLIOTHEQUE CULINAIRE",
            title_font, WHITE,
            margin, int(H * 0.095)
        )

        draw_text(
            subtitle, small, GREEN,
            margin, int(H * 0.15)
        )

    def filtered_recipes():
        result = []

        for recipe in recipes:
            if category_selected != "Toutes":
                if recipe["category"] != category_selected:
                    continue

            search = search_text.strip().casefold()

            if search:
                searchable = (
                    str(recipe["title"] or "") + " " +
                    str(recipe["category"] or "") + " " +
                    str(recipe["ingredients"] or "") + " " +
                    str(recipe["ingredients_mg"] or "")
                ).casefold()

                if search not in searchable:
                    continue

            result.append(recipe)

        return result

    def draw_list():
        nonlocal list_scroll
        screen.fill(BG)

        back = back_button()
        draw_button(back, "RETOUR")

        draw_header(
            f"{len(recipes)} recettes enregistrées"
        )

        search_rect = pygame.Rect(
            margin, int(H * 0.195),
            W - 2 * margin, int(H * 0.065)
        )

        pygame.draw.rect(
            screen, CARD, search_rect,
            border_radius=10
        )

        search_label = search_text if search_text else "Rechercher une recette..."
        draw_text(
            search_label, small,
            WHITE if search_text else GREY,
            search_rect.x + 12,
            search_rect.y + search_rect.height // 2 - small.get_height() // 2
        )

        if search_active:
            pygame.draw.rect(
                screen, BLUE, search_rect,
                width=2, border_radius=10
            )

        # Filtres : deux rangées
        cat_y = int(H * 0.28)
        cat_gap = 6
        cat_h = int(H * 0.052)
        cat_w = (W - 2 * margin - 2 * cat_gap) // 3

        positions = [
            (0, 0), (1, 0), (2, 0),
            (0, 1), (1, 1)
        ]

        for category, (col, row) in zip(categories, positions):
            rect = pygame.Rect(
                margin + col * (cat_w + cat_gap),
                cat_y + row * (cat_h + cat_gap),
                cat_w, cat_h
            )
            draw_button(
                rect,
                category,
                category_selected == category
            )

        results = filtered_recipes()

        list_top = cat_y + 2 * (cat_h + cat_gap) + 8
        list_bottom = int(H * 0.91)
        list_area = pygame.Rect(
            margin, list_top,
            W - 2 * margin, list_bottom - list_top
        )

        pygame.draw.rect(
            screen, DARK, list_area,
            border_radius=10
        )

        count_text = f"{len(results)} résultat(s)"
        draw_text(
            count_text, small, GREY,
            list_area.x + 10, list_area.y + 7
        )

        row_h = max(57, int(H * 0.085))
        gap = 7
        content_y = list_area.y + 35
        visible_h = list_area.height - 42

        max_scroll = max(
            0, len(results) * (row_h + gap) - visible_h
        )
        list_scroll = max(0, min(list_scroll, max_scroll))

        screen.set_clip(
            pygame.Rect(
                list_area.x + 3,
                content_y,
                list_area.width - 6,
                visible_h
            )
        )

        for index, recipe in enumerate(results):
            y = content_y + index * (row_h + gap) - list_scroll

            rect = pygame.Rect(
                list_area.x + 7,
                y,
                list_area.width - 14,
                row_h
            )

            pygame.draw.rect(
                screen, CARD, rect,
                border_radius=9
            )

            draw_text(
                recipe["title"], small, WHITE,
                rect.x + 10, rect.y + 8
            )

            draw_text(
                recipe["category"], small, GREEN,
                rect.x + 10, rect.y + row_h // 2 + 5
            )

        screen.set_clip(None)

        if not results:
            centered(
                "Aucune recette trouvée",
                small, GREY, list_area
            )

        return back, search_rect, results, list_area, cat_y, cat_h, cat_w, cat_gap

    def draw_detail():
        nonlocal detail_scroll
        screen.fill(BG)

        back = back_button()
        draw_button(back, "RETOUR")

        if selected is None:
            return back, pygame.Rect(0, 0, 0, 0)

        draw_text(
            selected["title"],
            title_font, WHITE,
            margin, int(H * 0.095)
        )

        draw_text(
            selected["category"],
            small, GREEN,
            margin, int(H * 0.15)
        )

        viewport = pygame.Rect(
            margin,
            int(H * 0.20),
            W - 2 * margin,
            int(H * 0.70)
        )

        pygame.draw.rect(
            screen, DARK, viewport,
            border_radius=10
        )

        content_x = viewport.x + 12
        content_width = viewport.width - 24
        y = viewport.y + 12

        # INITIALISATION DU CONTENU
        layout = []

        # PHOTO DE LA RECETTE
        image_path = selected["image"]

        if image_path:
            if not os.path.isabs(image_path):
                image_path = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    image_path
                )

            if os.path.isfile(image_path):
                try:
                    if image_path not in image_cache:
                        original = pygame.image.load(
                            image_path
                        ).convert_alpha()

                        max_width = content_width
                        max_height = int(H * 0.38)

                        ratio = min(
                            max_width / original.get_width(),
                            max_height / original.get_height()
                        )

                        new_size = (
                            max(1, int(original.get_width() * ratio)),
                            max(1, int(original.get_height() * ratio))
                        )

                        image_cache[image_path] = pygame.transform.smoothscale(
                            original, new_size
                        )

                    recipe_image = image_cache[image_path]
                    layout_image_y = y

                    layout_image_x = (
                        content_x
                        + (content_width - recipe_image.get_width()) // 2
                    )

                    layout.append((
                        "image",
                        recipe_image,
                        y,
                        layout_image_x
                    ))

                    y += recipe_image.get_height() + 18

                except Exception as error:
                    print("Erreur affichage photo :", error)

        blocks = [
            ("INFORMATIONS", [
                ("Durée de préparation", selected["prep_time"]),
                ("Durée de cuisson", selected["cook_time"]),
                ("Température", selected["temperature"])
            ]),
            ("INGRÉDIENTS - FRANÇAIS", selected["ingredients"]),
            ("PRÉPARATION - FRANÇAIS", selected["preparation"]),
            ("AKORA - MALAGASY", selected["ingredients_mg"]),
            ("FOMBA FANAMBOARANA - MALAGASY", selected["preparation_mg"]),
            ("OBJECTIF PÉDAGOGIQUE", selected["objective"]),
            ("MATÉRIEL", selected["equipment"]),
            ("TECHNIQUES", selected["techniques"]),
            ("DRESSAGE", selected["plating"]),
            ("CONSEILS PROFESSIONNELS", selected["tips"])
        ]

        for heading, content in blocks:
            layout.append(("heading", heading, y))
            y += font.get_linesize() + 7

            if isinstance(content, list):
                for label, value in content:
                    layout.append((
                        "body", f"{label} : {value or 'Non renseigné'}", y
                    ))
                    y += small.get_linesize() + 5
            else:
                lines = wrap_lines(content, small, content_width)
                for line in lines:
                    layout.append(("body", line, y))
                    y += small.get_linesize() + 4

            y += 13

        total_height = y - viewport.y
        max_scroll = max(0, total_height - viewport.height + 20)
        detail_scroll = max(0, min(detail_scroll, max_scroll))

        screen.set_clip(viewport)

        for item in layout:
            kind = item[0]
            text = item[1]
            original_y = item[2]
            draw_y = original_y - detail_scroll

            if kind == "image":
                image_x = item[3]
                if viewport.y - 400 < draw_y < viewport.bottom:
                    screen.blit(
                        text,
                        (image_x, draw_y)
                    )

            elif kind == "heading":
                if viewport.y - 40 < draw_y < viewport.bottom:
                    draw_text(
                        text, font, GREEN,
                        content_x, draw_y
                    )
            else:
                if viewport.y - 40 < draw_y < viewport.bottom:
                    draw_text(
                        text, small, WHITE,
                        content_x, draw_y
                    )

        screen.set_clip(None)

        draw_text(
            "Faites défiler pour lire la fiche complète",
            small, GREY,
            margin, int(H * 0.925)
        )

        return back, viewport

    pygame.display.set_caption(
        "RuffinxFormation - Bibliothèque culinaire"
    )

    while running:
        if page == "list":
            controls = draw_list()
            back, search_rect, results, list_area, cat_y, cat_h, cat_w, cat_gap = controls
        else:
            back, viewport = draw_detail()

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.key.stop_text_input()
                return "quit"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if page == "detail":
                        page = "list"
                        detail_scroll = 0
                    else:
                        running = False

                elif page == "list" and search_active:
                    if event.key == pygame.K_BACKSPACE:
                        search_text = search_text[:-1]
                        list_scroll = 0

                elif page == "detail":
                    if event.key == pygame.K_DOWN:
                        detail_scroll += int(H * 0.12)
                    elif event.key == pygame.K_UP:
                        detail_scroll = max(
                            0, detail_scroll - int(H * 0.12)
                        )

            elif event.type == pygame.TEXTINPUT:
                if page == "list" and search_active:
                    search_text += event.text
                    list_scroll = 0

            elif event.type == pygame.MOUSEWHEEL:
                if page == "list":
                    list_scroll -= event.y * int(H * 0.08)
                else:
                    detail_scroll -= event.y * int(H * 0.08)

            elif event.type == pygame.FINGERDOWN:
                drag_start = event.y

            elif event.type == pygame.FINGERMOTION:
                if drag_start is not None:
                    movement = event.y - drag_start
                    if page == "list":
                        list_scroll -= int(movement * H)
                    else:
                        detail_scroll -= int(movement * H)
                    drag_start = event.y

            elif event.type == pygame.FINGERUP:
                drag_start = None

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = event.pos

                    if back.collidepoint(pos):
                        if page == "detail":
                            page = "list"
                            detail_scroll = 0
                        else:
                            running = False
                        continue

                    if page == "list":

                        if search_rect.collidepoint(pos):
                            search_active = True
                            pygame.key.start_text_input()
                            continue

                        search_active = False
                        pygame.key.stop_text_input()

                        chosen_category = False

                        positions = [
                            (0, 0), (1, 0), (2, 0),
                            (0, 1), (1, 1)
                        ]

                        for category, (col, row) in zip(
                            categories, positions
                        ):
                            rect = pygame.Rect(
                                margin + col * (cat_w + cat_gap),
                                cat_y + row * (cat_h + cat_gap),
                                cat_w, cat_h
                            )

                            if rect.collidepoint(pos):
                                category_selected = category
                                list_scroll = 0
                                chosen_category = True
                                break

                        if chosen_category:
                            continue

                        if list_area.collidepoint(pos):
                            row_h = max(57, int(H * 0.085))
                            gap = 7
                            content_y = list_area.y + 35

                            index = int(
                                (pos[1] - content_y + list_scroll)
                                // (row_h + gap)
                            )

                            if 0 <= index < len(results):
                                selected = results[index]
                                page = "detail"
                                detail_scroll = 0

        clock.tick(30)

    pygame.key.stop_text_input()
    pygame.display.set_caption(
        "RuffinxFormation - Tableau de bord"
    )
    return "back"
