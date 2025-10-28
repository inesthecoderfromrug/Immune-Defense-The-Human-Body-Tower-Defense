"""Entry point for Immune Defense: The Human Body Tower Defense."""

from __future__ import annotations

import os
import sys
import traceback

import pygame

if __package__ is None or __package__ == "":
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    import config  # type: ignore  # pylint: disable=import-error
    from game import GameManager  # type: ignore  # pylint: disable=import-error
else:
    from . import config
    from .game import GameManager


def init_pygame() -> pygame.Surface:
    """Initialize pygame subsystems and return the display surface."""

    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        # Audio is optional in some classroom environments; continue silently.
        pass
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption(config.TITLE)
    return screen


def main() -> None:
    """Run the main loop until the player quits."""

    screen = init_pygame()
    clock = pygame.time.Clock()
    manager = GameManager(screen)

    running = True
    while running:
        dt = clock.tick(config.FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                manager.handle_event(event)

        manager.update(dt)
        manager.draw()
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # pragma: no cover - debug guard
        traceback.print_exc()
        sys.exit(1)
