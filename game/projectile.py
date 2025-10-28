"""Projectile entities fired by antibody-producing towers."""

from __future__ import annotations

from typing import Optional

import pygame

from .enemy import DamageEvent, Enemy
from . import utils
from .. import config


class Projectile:
    """Represents a single antibody projectile tracking a target enemy."""

    def __init__(
        self,
        position: tuple[float, float],
        target: Enemy,
        damage: float,
        *,
        speed: float | None = None,
        color: tuple[int, int, int] = (240, 240, 255),
        radius: int = 6,
        on_hit_sound: Optional[pygame.mixer.Sound] = None,
    ) -> None:
        self.position: list[float] = [float(position[0]), float(position[1])]
        self.target: Enemy = target
        self.damage: float = float(damage)
        self.speed: float = float(speed or config.PROJECTILE_SPEED)
        self.color: tuple[int, int, int] = color
        self.radius: int = radius
        self.finished: bool = False
        self.on_hit_sound = on_hit_sound

    def update(self, dt: float) -> None:
        """Advance the projectile toward its target and apply damage on impact."""

        if self.finished:
            return
        if not self.target.is_alive:
            self.finished = True
            return

        direction_x = self.target.position[0] - self.position[0]
        direction_y = self.target.position[1] - self.position[1]
        distance = utils.distance(self.position, self.target.position)
        if distance <= 1e-3:
            self._hit_target()
            return

        travel = self.speed * dt
        if travel >= distance:
            self.position[:] = list(self.target.position)
            self._hit_target()
        else:
            factor = travel / distance
            self.position[0] += direction_x * factor
            self.position[1] += direction_y * factor

    def draw(self, surface: pygame.Surface) -> None:
        """Render the projectile as a glowing antibody orb."""

        if self.finished:
            return

        pygame.draw.circle(surface, self.color, self.position, self.radius)
        pygame.draw.circle(surface, (255, 255, 255), self.position, self.radius - 2, 1)

    def _hit_target(self) -> None:
        """Internal helper to resolve a collision with the target."""

        if self.finished:
            return
        self.finished = True
        if self.target.apply_damage(DamageEvent(self.damage, "antibody")):
            if self.on_hit_sound:
                self.on_hit_sound.play()
