"""Main game orchestration for Immune Defense."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Iterable, Optional

import pygame

from .. import config
from .enemy import Enemy
from .map import Map
from .projectile import Projectile
from .tower import Tower, create_tower
from .ui import UIManager
from . import utils


@dataclass
class WaveScheduleEntry:
    """Encapsulates a single planned enemy spawn event."""

    spawn_time: float
    enemy_type: str


class GameManager:
    """High-level controller that updates and renders all game systems."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.map = Map()
        self.ui = UIManager()
        self.clock = pygame.time.Clock()

        self.health: int = config.STARTING_HEALTH
        self.antibodies: int = config.STARTING_ANTIBODIES
        self.wave: int = 0

        self.towers: list[Tower] = []
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []
        self.occupied_spots: dict[int, Tower] = {}

        self.spawn_schedule: list[WaveScheduleEntry] = []
        self.spawn_index: int = 0
        self.wave_timer: float = 0.0
        self.wave_active: bool = False

        self.selected_tower_type: Optional[str] = None
        self.hover_info: Optional[str] = None

        self.educational_index: int = 0
        self.awaiting_message: bool = True
        self.active_message: Optional[str] = config.EDUCATIONAL_MOMENTS[0]
        self.game_over: bool = False

        self.shoot_sound = utils.load_sound(config.sound_path("shoot.mp3"))
        self.hit_sound = utils.load_sound(config.sound_path("hit.wav"))
        self._setup_music()

    # ----------------------------------------------------------------- lifecycle
    def handle_event(self, event: pygame.event.Event) -> None:
        """React to input events from the main loop."""

        if self.game_over:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.reset()
                elif event.key == pygame.K_q:
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
            return

        if event.type == pygame.MOUSEMOTION:
            self.hover_info = self._determine_hover(event.pos)
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.awaiting_message:
                self._advance_message()
                return
            tower_type = self.ui.button_at_position(event.pos)
            if tower_type:
                self.selected_tower_type = tower_type
                self.hover_info = self.ui.button_info(tower_type)
                return
            spot_index = self.map.spot_at_position(event.pos)
            if spot_index is not None:
                self._attempt_place_tower(spot_index)
                return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self.selected_tower_type = None
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if self.awaiting_message:
                    self._advance_message()
            elif event.key == pygame.K_ESCAPE:
                self.selected_tower_type = None

    def update(self, dt: float) -> None:
        """Advance game logic by *dt* seconds."""

        if self.game_over:
            return

        if self.awaiting_message:
            return

        if not self.wave_active:
            self._start_next_wave()

        self._spawn_enemies(dt)
        self._update_enemies(dt)
        self._update_towers(dt)
        self._update_projectiles(dt)
        self._cleanup_entities()
        self._check_wave_completed()

        if self.health <= 0:
            self.health = 0
            self.game_over = True
            self.active_message = "Infection overwhelmed the body. Press R to restart."

    def draw(self) -> None:
        """Render the world, entities, and UI layers."""

        self.map.draw(self.screen, occupied_spots=self.occupied_spots.keys())

        # Draw towers below enemies so enemies appear to march on top.
        for tower in self.towers:
            tower.draw(self.screen)

        for projectile in self.projectiles:
            projectile.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        educational_text = self.active_message if self.awaiting_message else None
        if self.game_over:
            educational_text = self.active_message

        self.ui.draw(
            self.screen,
            health=self.health,
            max_health=config.STARTING_HEALTH,
            antibodies=self.antibodies,
            wave=self.wave,
            selected_tower=self.selected_tower_type,
            hover_info=self.hover_info,
            educational_text=educational_text,
        )

        if self.game_over:
            caption = "Press R to restart or Q to quit."
            glyph = self.ui.font_small.render(caption, True, config.UI_TEXT_COLOR)
            rect = glyph.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 120))
            self.screen.blit(glyph, rect)

    # ----------------------------------------------------------------- private
    def _setup_music(self) -> None:
        """Attempt to play looping background music."""

        try:
            pygame.mixer.music.load(config.sound_path("bg_music.mp3"))
            pygame.mixer.music.set_volume(0.2)
            pygame.mixer.music.play(-1)
        except Exception:
            # Safe failure; documentation in README instructs how to replace.
            pass

    def _spawn_enemies(self, dt: float) -> None:
        """Spawn queued enemies as their scheduled times arrive."""

        if not self.wave_active:
            return
        self.wave_timer += dt
        while self.spawn_index < len(self.spawn_schedule):
            entry = self.spawn_schedule[self.spawn_index]
            if self.wave_timer >= entry.spawn_time:
                self.enemies.append(Enemy(entry.enemy_type, config.PATH_POINTS))
                self.spawn_index += 1
            else:
                break

    def _update_enemies(self, dt: float) -> None:
        """Move enemies along the vessel and apply end-of-path damage."""

        for enemy in list(self.enemies):
            enemy.update(dt)
            if enemy.reached_end():
                self.health -= enemy.damage
                enemy.health = 0
                self.enemies.remove(enemy)

    def _update_towers(self, dt: float) -> None:
        """Update towers, allowing them to attack nearby threats."""

        for tower in self.towers:
            attack_sound = None
            impact_sound = self.hit_sound
            if tower.type == "b_cell":
                attack_sound = self.shoot_sound
                impact_sound = self.hit_sound
            tower.update(
                dt,
                self.enemies,
                self.projectiles,
                attack_sound=attack_sound,
                impact_sound=impact_sound,
            )

    def _update_projectiles(self, dt: float) -> None:
        """Advance projectiles, applying damage when they meet targets."""

        for projectile in self.projectiles:
            projectile.update(dt)

    def _cleanup_entities(self) -> None:
        """Reward player for defeated enemies and clear finished projectiles."""

        for projectile in list(self.projectiles):
            if projectile.finished:
                self.projectiles.remove(projectile)

        for enemy in list(self.enemies):
            if not enemy.is_alive and not enemy.rewarded:
                self.antibodies += enemy.reward
                enemy.rewarded = True
            if not enemy.is_alive:
                self.enemies.remove(enemy)

    def _start_next_wave(self) -> None:
        """Prepare the next wave's spawn schedule."""

        self.wave += 1
        composition = self._generate_wave_composition()
        spawn_interval = max(0.45, 1.4 - self.wave * 0.12)
        time_cursor = 0.0
        self.spawn_schedule = []
        for enemy_type in composition:
            self.spawn_schedule.append(WaveScheduleEntry(time_cursor, enemy_type))
            time_cursor += spawn_interval
        self.spawn_index = 0
        self.wave_timer = 0.0
        self.wave_active = True

    def _generate_wave_composition(self) -> list[str]:
        """Return a randomized list of enemy types for the current wave."""

        base_count = int(
            config.WAVE_BASE_ENEMIES * (1 + (self.wave - 1) * config.WAVE_GROWTH)
        )
        weights = {
            "bacteria": 6 + self.wave,
            "virus": max(0, self.wave - 1) * 2,
            "fungus": max(0, self.wave - 2),
        }
        enemy_types: list[str] = []
        for _ in range(base_count):
            pool = [etype for etype, weight in weights.items() if weight > 0]
            dist = [weights[etype] for etype in pool]
            enemy_types.append(random.choices(pool, weights=dist, k=1)[0])
        return enemy_types

    def _check_wave_completed(self) -> None:
        """When all enemies are handled, prompt the next educational beat."""

        if self.wave_active and self.spawn_index >= len(self.spawn_schedule) and not self.enemies:
            self.wave_active = False
            if self.educational_index + 1 < len(config.EDUCATIONAL_MOMENTS):
                self.educational_index += 1
                self.active_message = config.EDUCATIONAL_MOMENTS[self.educational_index]
                self.awaiting_message = True
            else:
                self.active_message = "All waves defended! The immune system prevails."
                self.awaiting_message = True

    def _attempt_place_tower(self, spot_index: int) -> None:
        """Place a tower at *spot_index* if resources allow."""

        if self.selected_tower_type is None:
            return
        if spot_index in self.occupied_spots:
            self.hover_info = "Spot already defended. Choose another position."
            return

        cost = int(config.TOWER_DEFS[self.selected_tower_type]["cost"])
        if self.antibodies < cost:
            self.hover_info = "Insufficient antibodies. Defeat more pathogens first."
            return

        center = self.map.get_spot_center(spot_index)
        tower = create_tower(self.selected_tower_type, center)
        self.towers.append(tower)
        self.occupied_spots[spot_index] = tower
        self.antibodies -= int(cost * config.TOWER_PLACEMENT_COST_MODIFIER)

    def _determine_hover(self, position: tuple[int, int]) -> Optional[str]:
        """Return tooltip text based on the entity under *position*."""

        # Reset tower highlights
        for tower in self.towers:
            tower.set_selected(False)

        button_type = self.ui.button_at_position(position)
        if button_type:
            return self.ui.button_info(button_type)

        for tower in self.towers:
            if utils.distance(position, tower.position) <= tower.sprite.get_width() // 2:
                tower.set_selected(True)
                return f"{tower.name} – {tower.info}"

        for enemy in self.enemies:
            if enemy.is_alive and utils.distance(position, enemy.position) <= 30:
                return enemy.tooltip

        return None

    def _advance_message(self) -> None:
        """Dismiss the current educational message or restart instructions."""

        if self.game_over:
            return
        self.awaiting_message = False
        self.active_message = None

    def reset(self) -> None:
        """Reset the game state, used when restarting after defeat."""

        self.__init__(self.screen)
