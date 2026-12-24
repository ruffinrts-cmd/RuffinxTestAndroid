import pygame
from login_ui import run_login
from dashboard_ui import run_dashboard


def main():

    pygame.init()

    # Initialiser le système vidéo
    if not pygame.display.get_init():
        pygame.display.init()

    info = pygame.display.Info()

    W = info.current_w or 400
    H = info.current_h or 700

    screen = pygame.display.set_mode((W, H))

    pygame.display.set_caption("Ruffinx Académie Culinaire")

    print("Affichage initialise :", W, "x", H)

    running = True

    while running:

        user = run_login()

        if user is None:
            running = False
            break

        print("UTILISATEUR CONNECTE")
        print("Nom :", user["name"])
        print("Profil :", user["role"])

        logout = run_dashboard(user)

        if logout:
            print("Deconnexion reussie.")
            print("Retour a la connexion...")
        else:
            running = False

    pygame.quit()


if __name__ == "__main__":
    main()
