"""Enemy entity classes for Immune Defense."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import pygame

from .. import config
from . import utils

EnemyType = str


@dataclass
class DamageEvent:
    """Container describing an instance of damage dealt to an enemy."""

    amount: float
    source: str  # e.g. "melee", "cytotoxic", "antibody"


class Enemy:
    """A pathogen traversing the bloodstream path toward the body core."""

    def __init__(self, enemy_type: EnemyType, path: Sequence[Sequence[int]]) -> None:
        params = config.ENEMY_DEFS[enemy_type]
        self.type: EnemyType = enemy_type
        self.name: str = str(params["name"])
        self.speed: float = float(params["speed"])
        self.max_health: float = float(params["health"])
        self.health: float = self.max_health
        self.reward: int = int(params["reward"])
        self.damage: int = int(params["damage"])
        self.color: tuple[int, int, int] = tuple(params["color"])  # type: ignore[arg-type]
        self.tooltip: str = str(params["tooltip"])
        self.modifiers: dict[str, float] = dict(params.get("modifiers", {}))
        self.rewarded: bool = False

        self.path: list[tuple[float, float]] = [
            (float(point[0]), float(point[1])) for point in path
        ]
        self.segment_index: int = 0
        self.segment_progress: float = 0.0
        self.position: list[float] = [self.path[0][0], self.path[0][1]]

        image_path = config.image_path(f"{enemy_type}.png")
        self.sprite: pygame.Surface = utils.load_image(
            image_path, (46, 46), fallback_color=self.color
        )

    # ------------------------------------------------------------------ states
    @property
    def is_alive(self) -> bool:
        """Return whether the enemy still has hit points remaining."""

        return self.health > 0

    def reached_end(self) -> bool:
        """Return ``True`` when the enemy completed the path."""

        return self.segment_index >= len(self.path) - 1 and self.segment_progress >= 1.0

    # ---------------------------------------------------------------- movement
    def update(self, dt: float) -> None:
        """Advance the enemy along the path based on its speed."""

        if not self.is_alive or self.reached_end():
            return

        distance_remaining = self.speed * dt
        while distance_remaining > 0 and not self.reached_end():
            if self.segment_index >= len(self.path) - 1:
                self.segment_progress = 1.0
                self.position[:] = self.path[-1]
                break

            start = self.path[self.segment_index]
            end = self.path[self.segment_index + 1]
            segment_length = utils.distance(start, end)
            if segment_length == 0:
                self.segment_index += 1
                self.segment_progress = 0.0
                continue
            travel = distance_remaining / segment_length
            self.segment_progress += travel
            if self.segment_progress >= 1.0:
                distance_remaining = (self.segment_progress - 1.0) * segment_length
                self.segment_index += 1
                self.segment_progress = 0.0
                self.position[:] = end
            else:
                distance_remaining = 0.0
                self.position[0] = start[0] + (end[0] - start[0]) * self.segment_progress
                self.position[1] = start[1] + (end[1] - start[1]) * self.segment_progress

    # ------------------------------------------------------------------ combat
    def apply_damage(self, event: DamageEvent) -> bool:
        """Apply *event* damage after resistances. Returns ``True`` if fatal."""

        modifier = self.modifiers.get(event.source, 1.0)
        self.health -= event.amount * modifier
        if self.health <= 0:
            self.health = 0
            return True
        return False

    # ------------------------------------------------------------------- draw
    def draw(self, surface: pygame.Surface) -> None:
        """Render the enemy sprite and its health bar."""

        if not self.is_alive:
            return

        rect = self.sprite.get_rect(center=self.position)
        surface.blit(self.sprite, rect)

        # Health bar just below the sprite.
        health_fraction = utils.clamp(self.health / self.max_health, 0.0, 1.0)
        bar_rect = pygame.Rect(rect.x, rect.bottom + 2, rect.width, 6)
        utils.draw_health_bar(surface, bar_rect, health_fraction)


def spawn_enemy_wave(
    composition: Iterable[EnemyType],
    path: Sequence[Sequence[int]],
) -> list[Enemy]:
    """Instantiate a list of :class:`Enemy` objects for the wave composition."""

    return [Enemy(enemy_type, path) for enemy_type in composition]
