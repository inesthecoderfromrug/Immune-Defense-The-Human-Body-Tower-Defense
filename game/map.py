"""Bloodstream map layout and rendering."""

from __future__ import annotations

from typing import Iterable, Optional

import pygame

from .. import config
from . import utils


class Map:
    """Represents the bloodstream path and tower placement anchors."""

    def __init__(self) -> None:
        self.path: list[tuple[int, int]] = list(config.PATH_POINTS)
        self.tower_spots: list[tuple[int, int]] = list(config.TOWER_SPOTS)
        self.spot_radius: int = 28

        self.background = utils.load_image(
            config.image_path("background.png"),
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT),
            fallback_color=config.BACKGROUND_COLOR,
        )

    def draw(self, surface: pygame.Surface, occupied_spots: Iterable[int]) -> None:
        """Render the background, vessel path, and tower anchors."""

        surface.blit(self.background, (0, 0))
        pygame.draw.lines(
            surface,
            config.BLOOD_VESSEL_COLOR,
            False,
            self.path,
            config.PATH_WIDTH,
        )

        for index, spot in enumerate(self.tower_spots):
            color = (80, 200, 140) if index not in occupied_spots else (140, 80, 80)
            pygame.draw.circle(surface, color, spot, self.spot_radius, 0)
            pygame.draw.circle(surface, (40, 50, 60), spot, self.spot_radius, 2)

    def spot_at_position(self, position: tuple[int, int]) -> Optional[int]:
        """Return the tower-spot index nearest to *position* if clickable."""

        for index, spot in enumerate(self.tower_spots):
            if utils.distance(position, spot) <= self.spot_radius:
                return index
        return None

    def get_spot_center(self, index: int) -> tuple[int, int]:
        """Return the (x, y) center of the spot at *index*."""

        return self.tower_spots[index]
