import pygame
from auth import login, admin_exists, create_first_admin


def run_login():
    screen = pygame.display.get_surface()
    W, H = screen.get_size()

    pygame.display.set_caption("Ruffinx Académie Culinaire")

    BG = (15, 22, 35)
    CARD = (30, 42, 60)
    BLUE = (55, 125, 220)
    WHITE = (245, 245, 245)
    GREY = (165, 175, 190)
    GREEN = (40, 180, 120)
    RED = (230, 75, 75)

    font = pygame.font.Font(None, max(25, int(H * 0.035)))
    small = pygame.font.Font(None, max(19, int(H * 0.026)))
    title_size = max(42, int(H * 0.065))
    title = pygame.font.Font(None, title_size)

    # Adapter le grand titre a la largeur de l'ecran
    while title.size("RUFFINX ACADEMIE CULINAIRE")[0] > W - 40:
        title_size -= 1
        if title_size < 24:
            break
        title = pygame.font.Font(None, title_size)

    # Logo Ruffinx Académie Culinaire
    logo = None
    try:
        logo_path = "assets/icon.png"
        original_logo = pygame.image.load(logo_path).convert_alpha()
        logo_size = min(int(W * 0.34), int(H * 0.15))
        logo = pygame.transform.smoothscale(
            original_logo, (logo_size, logo_size)
        )
    except Exception as error:
        print("Logo indisponible :", error)


    setup_mode = not admin_exists()

    roles = ["admin", "formateur", "apprenti"]
    role = "admin"

    full_name = ""
    username = ""
    password = ""
    focus = "full_name" if setup_mode else "username"

    message = (
        "Creez le premier administrateur."
        if setup_mode else "Connectez-vous pour continuer."
    )
    message_color = GREY

    clock = pygame.time.Clock()
    authenticated_user = None
    running = True

    margin = int(W * 0.08)
    field_w = W - 2 * margin

    def draw_text(msg, f, color, center):
        image = f.render(msg, True, color)
        screen.blit(image, image.get_rect(center=center))

    def field(label, value, placeholder, y, field_focus, hidden=False):
        draw_text(
            label, small, GREY,
            (margin + 5, y - 15)
        )

        rect = pygame.Rect(
            margin, y, field_w, int(H * 0.075)
        )

        pygame.draw.rect(screen, CARD, rect, border_radius=10)
        pygame.draw.rect(
            screen,
            BLUE if focus == field_focus else GREY,
            rect, 2, border_radius=10
        )

        shown = "*" * len(value) if hidden and value else value
        if not shown:
            shown = placeholder

        draw_text(
            shown, small,
            WHITE if value else GREY,
            rect.center
        )
        return rect

    def draw():
        screen.fill(BG)

        if logo:
            logo_rect = logo.get_rect(
                center=(W // 2, int(H * 0.105))
            )
            screen.blit(logo, logo_rect)

        draw_text(
            "RUFFINX ACADEMIE CULINAIRE",
            title, WHITE, (W // 2, int(H * 0.21))
        )

        draw_text(
            "FORMATION PROFESSIONNELLE",
            small, GREY, (W // 2, int(H * 0.255))
        )

        if setup_mode:
            draw_text(
                "PREMIERE INSTALLATION",
                font, WHITE, (W // 2, int(H * 0.30))
            )

            name_y = int(H * 0.38)
            user_y = int(H * 0.51)
            pass_y = int(H * 0.64)
            button_y = int(H * 0.76)

            field(
                "NOM COMPLET", full_name,
                "Votre nom complet", name_y, "full_name"
            )
            field(
                "IDENTIFIANT", username,
                "Choisissez un identifiant", user_y, "username"
            )
            field(
                "MOT DE PASSE", password,
                "8 caracteres minimum", pass_y,
                "password", True
            )

            button = pygame.Rect(
                margin, button_y, field_w, int(H * 0.08)
            )
            pygame.draw.rect(screen, GREEN, button, border_radius=12)
            draw_text(
                "CREER ADMINISTRATEUR",
                font, WHITE, button.center
            )

        else:
            draw_text(
                "CONNEXION",
                font, WHITE, (W // 2, int(H * 0.31))
            )

            role_y = int(H * 0.36)
            user_y = int(H * 0.48)
            pass_y = int(H * 0.61)
            button_y = int(H * 0.76)

            gap = 5
            role_w = (field_w - 2 * gap) // 3

            for i, r in enumerate(roles):
                rect = pygame.Rect(
                    margin + i * (role_w + gap),
                    role_y, role_w, int(H * 0.065)
                )

                pygame.draw.rect(
                    screen,
                    BLUE if role == r else CARD,
                    rect, border_radius=10
                )

                label = {
                    "admin": "ADMIN",
                    "formateur": "FORMATEUR",
                    "apprenti": "APPRENTI"
                }[r]

                draw_text(label, small, WHITE, rect.center)

            field(
                "IDENTIFIANT", username,
                "Votre identifiant", user_y, "username"
            )
            field(
                "MOT DE PASSE / PIN", password,
                "Votre mot de passe", pass_y,
                "password", True
            )

            button = pygame.Rect(
                margin, button_y, field_w, int(H * 0.08)
            )
            pygame.draw.rect(screen, BLUE, button, border_radius=12)
            draw_text("SE CONNECTER", font, WHITE, button.center)

        draw_text(
            message, small, message_color,
            (W // 2, int(H * 0.86))
        )

        draw_text(
            "Anio mianatra, rahampitso matihanina",
            small, GREY, (W // 2, int(H * 0.94))
        )

        pygame.display.flip()

    def authenticate():
        nonlocal authenticated_user, message, message_color, running

        if not username.strip() or not password:
            message = "Remplissez les deux champs."
            message_color = RED
            return

        try:
            result = login(username.strip(), password, role)

            if result:
                authenticated_user = result
                running = False
            else:
                message = "Identifiants incorrects."
                message_color = RED

        except Exception as error:
            print("Erreur connexion :", error)
            message = "Erreur de connexion."
            message_color = RED

    def create_admin():
        nonlocal authenticated_user, message, message_color, running

        if not full_name.strip() or not username.strip() or not password:
            message = "Remplissez tous les champs."
            message_color = RED
            return

        if len(password) < 8:
            message = "8 caracteres minimum."
            message_color = RED
            return

        try:
            created = create_first_admin(
                full_name, username, password
            )

            if created:
                authenticated_user = login(
                    username.strip(), password, "admin"
                )
                if authenticated_user:
                    running = False
                    return

            message = "Creation impossible."
            message_color = RED

        except Exception as error:
            print("Erreur creation admin :", error)
            message = str(error)
            message_color = RED

    def handle_touch(pos):
        nonlocal role, focus

        if setup_mode:
            name_y = int(H * 0.38)
            user_y = int(H * 0.51)
            pass_y = int(H * 0.64)
            button_y = int(H * 0.76)

            if pygame.Rect(
                margin, name_y, field_w, int(H * 0.075)
            ).collidepoint(pos):
                focus = "full_name"

            elif pygame.Rect(
                margin, user_y, field_w, int(H * 0.075)
            ).collidepoint(pos):
                focus = "username"

            elif pygame.Rect(
                margin, pass_y, field_w, int(H * 0.075)
            ).collidepoint(pos):
                focus = "password"

            elif pygame.Rect(
                margin, button_y, field_w, int(H * 0.08)
            ).collidepoint(pos):
                create_admin()

        else:
            role_y = int(H * 0.36)
            user_y = int(H * 0.48)
            pass_y = int(H * 0.61)
            button_y = int(H * 0.76)

            gap = 5
            role_w = (field_w - 2 * gap) // 3

            for i, r in enumerate(roles):
                rect = pygame.Rect(
                    margin + i * (role_w + gap),
                    role_y, role_w, int(H * 0.065)
                )
                if rect.collidepoint(pos):
                    role = r
                    return

            if pygame.Rect(
                margin, user_y, field_w, int(H * 0.075)
            ).collidepoint(pos):
                focus = "username"

            elif pygame.Rect(
                margin, pass_y, field_w, int(H * 0.075)
            ).collidepoint(pos):
                focus = "password"

            elif pygame.Rect(
                margin, button_y, field_w, int(H * 0.08)
            ).collidepoint(pos):
                authenticate()

        pygame.key.start_text_input()

    pygame.key.start_text_input()

    while running:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_BACKSPACE:
                    if focus == "full_name":
                        full_name = full_name[:-1]
                    elif focus == "username":
                        username = username[:-1]
                    elif focus == "password":
                        password = password[:-1]

                elif event.key == pygame.K_TAB:
                    fields = (
                        ["full_name", "username", "password"]
                        if setup_mode else ["username", "password"]
                    )
                    focus = fields[
                        (fields.index(focus) + 1) % len(fields)
                    ]

                elif event.key == pygame.K_RETURN:
                    if setup_mode:
                        create_admin()
                    else:
                        authenticate()

            elif event.type == pygame.TEXTINPUT:
                if focus == "full_name":
                    full_name += event.text
                elif focus == "username":
                    username += event.text
                elif focus == "password":
                    password += event.text

            elif event.type == pygame.MOUSEBUTTONDOWN:
                handle_touch(event.pos)

            elif event.type == pygame.FINGERDOWN:
                handle_touch((
                    int(event.x * W),
                    int(event.y * H)
                ))

        draw()
        clock.tick(30)

    pygame.key.stop_text_input()
    return authenticated_user
