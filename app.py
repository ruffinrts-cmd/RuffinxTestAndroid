import pygame
import sys
from auth import login

pygame.init()

# ECRAN
info = pygame.display.Info()
W = info.current_w or 400
H = info.current_h or 700

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("RuffinxFormation")

clock = pygame.time.Clock()

# COULEURS
BG = (15, 22, 35)
CARD = (30, 42, 60)
BLUE = (55, 125, 220)
WHITE = (245, 245, 245)
GREY = (165, 175, 190)
GREEN = (40, 180, 120)
RED = (190, 55, 65)

# POLICES
title = pygame.font.Font(None, max(40, int(H * 0.055)))
font = pygame.font.Font(None, max(25, int(H * 0.035)))
small = pygame.font.Font(None, max(19, int(H * 0.025)))

# UTILISATEUR
roles = ["admin", "formateur", "apprenti"]
role = "admin"

username = ""
password = ""
focus = "username"
user = None

message = "Connectez-vous pour continuer."
message_color = GREY

running = True


def text(msg, f, color, center):
    image = f.render(msg, True, color)
    screen.blit(image, image.get_rect(center=center))


def login_screen():
    global username, password, role
    global focus, user, message, message_color
    global running

    margin = int(W * 0.08)
    field_w = W - 2 * margin

    role_y = int(H * 0.32)
    user_y = int(H * 0.45)
    pass_y = int(H * 0.58)
    button_y = int(H * 0.73)

    user_rect = pygame.Rect(
        margin, user_y, field_w, int(H * 0.075)
    )

    pass_rect = pygame.Rect(
        margin, pass_y, field_w, int(H * 0.075)
    )

    button = pygame.Rect(
        margin, button_y, field_w, int(H * 0.08)
    )

    pygame.key.start_text_input()

    while running and user is None:

        screen.fill(BG)

        text(
            "RUFFINXFORMATION",
            title, WHITE,
            (W // 2, int(H * 0.12))
        )

        text(
            "FORMATION PROFESSIONNELLE EN ART CULINAIRE",
            small, GREY,
            (W // 2, int(H * 0.19))
        )

        text(
            "CONNEXION",
            font, WHITE,
            (W // 2, int(H * 0.27))
        )

        # PROFILS
        gap = 5
        role_w = (field_w - 2 * gap) // 3

        for i, r in enumerate(roles):

            rect = pygame.Rect(
                margin + i * (role_w + gap),
                role_y,
                role_w,
                int(H * 0.065)
            )

            color = BLUE if role == r else CARD

            pygame.draw.rect(
                screen, color, rect,
                border_radius=10
            )

            text(r.upper(), small, WHITE, rect.center)

        # IDENTIFIANT
        screen.blit(
            small.render("IDENTIFIANT", True, GREY),
            (margin, user_y - 30)
        )

        pygame.draw.rect(
            screen, CARD, user_rect,
            border_radius=10
        )

        pygame.draw.rect(
            screen,
            BLUE if focus == "username" else GREY,
            user_rect, 2, border_radius=10
        )

        text(
            username if username else "Votre identifiant",
            small,
            WHITE if username else GREY,
            user_rect.center
        )

        # MOT DE PASSE
        screen.blit(
            small.render("MOT DE PASSE / PIN", True, GREY),
            (margin, pass_y - 30)
        )

        pygame.draw.rect(
            screen, CARD, pass_rect,
            border_radius=10
        )

        pygame.draw.rect(
            screen,
            BLUE if focus == "password" else GREY,
            pass_rect, 2, border_radius=10
        )

        hidden = "*" * len(password) if password else "Votre mot de passe"

        text(
            hidden,
            small,
            WHITE if password else GREY,
            pass_rect.center
        )

        # BOUTON
        pygame.draw.rect(
            screen, BLUE, button,
            border_radius=12
        )

        text(
            "SE CONNECTER",
            font, WHITE,
            button.center
        )

        text(
            message,
            small,
            message_color,
            (W // 2, int(H * 0.86))
        )

        text(
            "Anio mianatra, rahampitso matihanina",
            small, GREY,
            (W // 2, int(H * 0.94))
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_BACKSPACE:
                    if focus == "username":
                        username = username[:-1]
                    else:
                        password = password[:-1]

                elif event.key == pygame.K_TAB:
                    focus = (
                        "password"
                        if focus == "username"
                        else "username"
                    )

                elif event.key == pygame.K_RETURN:
                    authenticate()

            elif event.type == pygame.TEXTINPUT:

                if focus == "username":
                    username += event.text

                elif focus == "password":
                    password += event.text

            elif event.type in (
                pygame.MOUSEBUTTONDOWN,
                pygame.FINGERDOWN
            ):

                if event.type == pygame.FINGERDOWN:
                    pos = (
                        int(event.x * W),
                        int(event.y * H)
                    )
                else:
                    pos = event.pos

                # CHOIX DU PROFIL
                for i, r in enumerate(roles):

                    rect = pygame.Rect(
                        margin + i * (role_w + gap),
                        role_y,
                        role_w,
                        int(H * 0.065)
                    )

                    if rect.collidepoint(pos):
                        role = r

                if user_rect.collidepoint(pos):
                    focus = "username"

                elif pass_rect.collidepoint(pos):
                    focus = "password"

                elif button.collidepoint(pos):
                    authenticate()

        clock.tick(30)

    pygame.key.stop_text_input()


def authenticate():
    global user, message, message_color

    if not username or not password:
        message = "Remplissez les deux champs."
        message_color = RED
        return

    result = login(username, password, role)

    if result:
        user = result
        message = "Connexion reussie !"
        message_color = GREEN
        print("Connexion reussie :", user["name"])
        print("Profil :", user["role"])
    else:
        message = "Identifiants incorrects."
        message_color = RED


def dashboard():
    global running

    menus = {
        "admin": [
            "APPRENTIS",
            "FORMATEURS",
            "COURS",
            "RECETTES",
            "EXAMENS",
            "STATISTIQUES"
        ],
        "formateur": [
            "APPRENTIS",
            "MES COURS",
            "RECETTES",
            "EXAMENS",
            "RESULTATS"
        ],
        "apprenti": [
            "MES COURS",
            "RECETTES",
            "EXERCICES",
            "MA PROGRESSION",
            "MON PROFIL"
        ]
    }

    items = menus[user["role"]]
    selected = None

    margin = int(W * 0.055)
    gap = int(W * 0.035)

    card_w = (W - 2 * margin - gap) // 2
    card_h = int(H * 0.105)
    start_y = int(H * 0.35)

    logout = pygame.Rect(
        margin,
        int(H * 0.88),
        W - 2 * margin,
        int(H * 0.075)
    )

    while running:

        screen.fill(BG)

        text(
            "RUFFINXFORMATION",
            title, WHITE,
            (W // 2, int(H * 0.09))
        )

        text(
            "TABLEAU DE BORD",
            font, BLUE,
            (W // 2, int(H * 0.17))
        )

        text(
            "Bienvenue " + user["name"],
            font, WHITE,
            (W // 2, int(H * 0.24))
        )

        text(
            "ESPACE " + user["role"].upper(),
            small, GREEN,
            (W // 2, int(H * 0.29))
        )

        for i, item in enumerate(items):

            col = i % 2
            row = i // 2

            x = margin + col * (card_w + gap)
            y = start_y + row * (card_h + gap)

            rect = pygame.Rect(
                x, y, card_w, card_h
            )

            color = BLUE if selected == i else CARD

            pygame.draw.rect(
                screen, color, rect,
                border_radius=15
            )

            text(item, font, WHITE, rect.center)

        pygame.draw.rect(
            screen, RED, logout,
            border_radius=12
        )

        text(
            "DECONNEXION",
            font, WHITE,
            logout.center
        )

        if selected is not None:
            text(
                items[selected],
                small, GREEN,
                (W // 2, int(H * 0.82))
            )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

            elif event.type in (
                pygame.MOUSEBUTTONDOWN,
                pygame.FINGERDOWN
            ):

                if event.type == pygame.FINGERDOWN:
                    pos = (
                        int(event.x * W),
                        int(event.y * H)
                    )
                else:
                    pos = event.pos

                if logout.collidepoint(pos):
                    return

                for i in range(len(items)):

                    col = i % 2
                    row = i // 2

                    x = margin + col * (card_w + gap)
                    y = start_y + row * (card_h + gap)

                    rect = pygame.Rect(
                        x, y, card_w, card_h
                    )

                    if rect.collidepoint(pos):
                        selected = i
                        print("Rubrique :", items[i])

        clock.tick(30)


# PROGRAMME PRINCIPAL
while running:

    user = None
    login_screen()

    if running and user:
        dashboard()

pygame.quit()
sys.exit()
