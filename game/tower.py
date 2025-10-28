"""Tower entities representing immune cells."""

from __future__ import annotations

from typing import Iterable, Optional

import pygame

from .. import config
from .enemy import DamageEvent, Enemy
from .projectile import Projectile
from . import utils


class Tower:
    """Base class for all immune cell towers."""

    damage_type: str = "generic"

    def __init__(self, tower_type: str, position: tuple[int, int]) -> None:
        params = config.TOWER_DEFS[tower_type]
        self.type: str = tower_type
        self.position: tuple[int, int] = position
        self.name: str = str(params["name"])
        self.range: float = float(params["range"])
        self.damage: float = float(params["damage"])
        self.fire_rate: float = float(params["fire_rate"])
        self.cost: int = int(params["cost"])
        self.info: str = str(params["info"])
        self.cooldown: float = 0.0
        self.selected: bool = False
        self.target: Optional[Enemy] = None
        self.color: tuple[int, int, int] = tuple(params["color"])  # type: ignore[arg-type]

        image_path = config.image_path(f"{tower_type}.png")
        self.sprite: pygame.Surface = utils.load_image(
            image_path, (58, 58), fallback_color=self.color
        )

    # ----------------------------------------------------------------- control
    def set_selected(self, selected: bool) -> None:
        """Flag whether the tower is currently selected by the user."""

        self.selected = selected

    # ------------------------------------------------------------------- update
    def update(
        self,
        dt: float,
        enemies: Iterable[Enemy],
        projectiles: list[Projectile],
        *,
        attack_sound: Optional[pygame.mixer.Sound] = None,
        impact_sound: Optional[pygame.mixer.Sound] = None,
    ) -> None:
        """Update targeting and attack cycles."""

        self.cooldown = max(0.0, self.cooldown - dt)
        if self.cooldown > 0:
            return

        target = self.acquire_target(enemies)
        if not target:
            return

        if self.perform_attack(
            target,
            projectiles,
            attack_sound=attack_sound,
            impact_sound=impact_sound,
        ):
            self.cooldown = self.fire_rate

    def acquire_target(self, enemies: Iterable[Enemy]) -> Optional[Enemy]:
        """Return the highest-priority enemy inside firing range."""

        candidates = [
            enemy
            for enemy in enemies
            if enemy.is_alive and utils.distance(enemy.position, self.position) <= self.range
        ]
        if not candidates:
            return None
        # Choose the enemy furthest along the path (highest segment index).
        return max(
            candidates,
            key=lambda enemy: (enemy.segment_index + enemy.segment_progress, -enemy.health),
        )

    def perform_attack(
        self,
        target: Enemy,
        projectiles: list[Projectile],
        *,
        attack_sound: Optional[pygame.mixer.Sound],
        impact_sound: Optional[pygame.mixer.Sound],
    ) -> bool:
        """Execute the attack. Returns ``True`` when the cooldown should reset."""

        if target.apply_damage(DamageEvent(self.damage, self.damage_type)):
            if impact_sound:
                impact_sound.play()
        return True

    # -------------------------------------------------------------------- draw
    def draw(self, surface: pygame.Surface) -> None:
        """Draw the tower sprite and optional range indicator."""

        rect = self.sprite.get_rect(center=self.position)
        surface.blit(self.sprite, rect)
        if self.selected:
            pygame.draw.circle(surface, self.color, self.position, self.range, 2)


class MacrophageTower(Tower):
    """Macrophages are frontline phagocytes, excelling at melee suppression."""

    damage_type = "melee"

    def perform_attack(
        self,
        target: Enemy,
        projectiles: list[Projectile],
        *,
        attack_sound: Optional[pygame.mixer.Sound],
        impact_sound: Optional[pygame.mixer.Sound],
    ) -> bool:
        target.apply_damage(DamageEvent(self.damage, self.damage_type))
        if impact_sound:
            impact_sound.play()
        return True


class TCellTower(Tower):
    """T-cells deliver precise cytotoxic hits against infected cells."""

    damage_type = "cytotoxic"

    def perform_attack(
        self,
        target: Enemy,
        projectiles: list[Projectile],
        *,
        attack_sound: Optional[pygame.mixer.Sound],
        impact_sound: Optional[pygame.mixer.Sound],
    ) -> bool:
        target.apply_damage(DamageEvent(self.damage, self.damage_type))
        if impact_sound:
            impact_sound.play()
        return True


class BCellTower(Tower):
    """B-cells launch antibody projectiles that track and neutralize pathogens."""

    damage_type = "antibody"

    def perform_attack(
        self,
        target: Enemy,
        projectiles: list[Projectile],
        *,
        attack_sound: Optional[pygame.mixer.Sound],
        impact_sound: Optional[pygame.mixer.Sound],
    ) -> bool:
        if attack_sound:
            attack_sound.play()
        projectile = Projectile(
            position=self.position,
            target=target,
            damage=self.damage,
            color=(230, 230, 255),
            on_hit_sound=impact_sound,
        )
        projectiles.append(projectile)
        return True


TOWER_CLASS_MAP = {
    "macrophage": MacrophageTower,
    "t_cell": TCellTower,
    "b_cell": BCellTower,
}


def create_tower(tower_type: str, position: tuple[int, int]) -> Tower:
    """Factory for tower instances."""

    tower_cls = TOWER_CLASS_MAP[tower_type]
    return tower_cls(tower_type, position)
