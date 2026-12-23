import sys
import traceback
import time

stage = "Demarrage de Python"

def diagnostic():
    global stage
    try:
        stage = "Importation de Pygame"
        import pygame

        stage = "Initialisation de Pygame"
        pygame.init()

        stage = "Creation de la fenetre"
        screen = pygame.display.set_mode((0, 0))
        pygame.display.set_caption("Ruffinx Diagnostic")

        stage = "Chargement des polices"
        font = pygame.font.Font(None, 42)
        small = pygame.font.Font(None, 28)

        clock = pygame.time.Clock()
        error = None

    except Exception:
        error = traceback.format_exc()

    try:
        import pygame
        if not pygame.get_init():
            pygame.init()
        if pygame.display.get_surface() is None:
            screen = pygame.display.set_mode((0, 0))
        else:
            screen = pygame.display.get_surface()

        font = pygame.font.Font(None, 36)
        small = pygame.font.Font(None, 24)
        clock = pygame.time.Clock()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return

            screen.fill((15, 22, 35))
            title = font.render("RUFFINX DIAGNOSTIC", True, (255, 255, 255))
            screen.blit(title, (20, 35))

            lines = [
                "ETAPE : " + stage,
                " ",
            ]

            if error:
                lines += error.splitlines()[-12:]
            else:
                lines += [
                    "Pygame initialise correctement.",
                    "Fenetre Android creee.",
                    " ",
                    "Le test fonctionne."
                ]

            y = 110
            for line in lines:
                rendered = small.render(line[:65], True, (255, 100, 100) if error else (80, 230, 150))
                screen.blit(rendered, (20, y))
                y += 32

            pygame.display.flip()
            clock.tick(10)

    except Exception:
        with open("ruffinx_crash.txt", "w") as f:
            f.write("ETAPE : " + stage + "\n")
            f.write(traceback.format_exc())
        time.sleep(30)

if __name__ == "__main__":
    diagnostic()
