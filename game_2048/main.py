"""Точка входа: инициализация Pygame и основной игровой цикл."""

import sys
import pygame

from game_2048 import settings
from game_2048.game import Game
from game_2048.renderer import Renderer


def main():
    """Запускает игру и управляет главным циклом."""
    pygame.init()

    screen = pygame.display.set_mode(
        (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
    )
    pygame.display.set_caption(settings.WINDOW_TITLE)
    clock = pygame.time.Clock()

    game = Game()
    renderer = Renderer(screen)

    running = True

    while running:
        dt = min(clock.tick(settings.FPS) / 1000, 0.05)

        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    game.restart()
                else:
                    key_name = pygame.key.name(event.key)
                    game.handle_direction_key(key_name)

            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):
                if renderer.restart_rect.collidepoint(event.pos):
                    game.restart()

        # Обновление анимаций отдельно от отрисовки.
        game.update(dt)
        renderer.update(dt, game)

        renderer.draw(game, mouse_pos)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
