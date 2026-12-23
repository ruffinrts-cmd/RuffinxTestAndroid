import pygame
import sys

def main():
    pygame.init()

    screen = pygame.display.set_mode((0, 0))
    pygame.display.set_caption("RuffinxFormation")

    width, height = screen.get_size()
    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 65)
    small = pygame.font.Font(None, 38)

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        screen.fill((15, 22, 35))

        title = font.render(
            "RUFFINXFORMATION", True, (255, 255, 255)
        )

        message = small.render(
            "TEST ANDROID REUSSI", True, (40, 220, 140)
        )

        screen.blit(title, title.get_rect(
            center=(width // 2, height // 2 - 50)
        ))

        screen.blit(message, message.get_rect(
            center=(width // 2, height // 2 + 40)
        ))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
