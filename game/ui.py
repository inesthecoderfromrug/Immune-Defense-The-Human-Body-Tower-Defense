"""User interface components for Immune Defense."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

import pygame

from .. import config
from . import utils


@dataclass
class TowerButtonState:
    """Lightweight structure describing a tower selection button."""

    tower_type: str
    rect: pygame.Rect
    label: str
    cost: int
    info: str


class TowerButton:
    """Interactive button representing a tower choice."""

    def __init__(self, state: TowerButtonState) -> None:
        self.state = state

    def draw(
        self,
        surface: pygame.Surface,
        *,
        font: pygame.font.Font,
        selected: bool,
        affordable: bool,
    ) -> None:
        color = config.UI_HIGHLIGHT_COLOR if selected else (80, 90, 130)
        if not affordable:
            color = (60, 60, 80)
        pygame.draw.rect(surface, color, self.state.rect, border_radius=8)
        pygame.draw.rect(surface, (20, 25, 40), self.state.rect, width=2, border_radius=8)
        utils.draw_text(
            surface,
            f"{self.state.label} ({self.state.cost})",
            (self.state.rect.x + 12, self.state.rect.y + 12),
            font=font,
            color=config.UI_TEXT_COLOR,
        )


class UIManager:
    """Handles drawing HUD elements, buttons, and educational overlays."""

    def __init__(self) -> None:
        self.panel_rect = pygame.Rect(0, 0, config.SCREEN_WIDTH, 150)
        self.font_small = pygame.font.SysFont("arial", 18)
        self.font_medium = pygame.font.SysFont("arial", 22, bold=True)
        self.font_large = pygame.font.SysFont("arial", 32, bold=True)
        self._buttons: list[TowerButton] = self._build_buttons()
        self.message: Optional[str] = None
        self.message_timer: float = 0.0

    def _build_buttons(self) -> list[TowerButton]:
        """Create tower buttons laid out along the bottom panel."""

        buttons: list[TowerButton] = []
        padding = 20
        button_width = 200
        button_height = 56
        y = self.panel_rect.y + 12

        tower_items = list(config.TOWER_DEFS.items())
        count = len(tower_items)
        total_width = count * button_width + max(0, count - 1) * padding
        start_x = self.panel_rect.centerx - total_width // 2

        for tower_key, params in tower_items:
            rect = pygame.Rect(start_x, y, button_width, button_height)
            buttons.append(
                TowerButton(
                    TowerButtonState(
                        tower_type=tower_key,
                        rect=rect,
                        label=str(params["name"]),
                        cost=int(params["cost"]),
                        info=str(params["info"]),
                    )
                )
            )
            start_x += button_width + padding
        return buttons

    # ------------------------------------------------------------------- draw
    def draw(
        self,
        surface: pygame.Surface,
        *,
        health: int,
        max_health: int,
        antibodies: int,
        wave: int,
        selected_tower: Optional[str],
        hover_info: Optional[str],
        educational_text: Optional[str],
    ) -> None:
        """Render the complete UI overlay."""

        pygame.draw.rect(surface, config.UI_PANEL_COLOR, self.panel_rect)

        # Health bar
        stats_y = self.panel_rect.y + 88
        health_text = f"Body Health: {health}/{max_health}"
        utils.draw_text(
            surface,
            health_text,
            (20, stats_y),
            font=self.font_medium,
            color=config.UI_TEXT_COLOR,
        )
        bar_rect = pygame.Rect(20, stats_y + 26, 220, 18)
        utils.draw_health_bar(surface, bar_rect, health / max_health)

        # Wave and resources
        utils.draw_text(
            surface,
            f"Waves Survived: {wave}",
            (260, stats_y),
            font=self.font_medium,
            color=config.UI_TEXT_COLOR,
        )
        utils.draw_text(
            surface,
            f"Antibodies: {antibodies}",
            (260, stats_y + 26),
            font=self.font_medium,
            color=config.UI_SUCCESS_COLOR,
        )

        # Buttons
        for button in self._buttons:
            affordable = antibodies >= button.state.cost
            button.draw(
                surface,
                font=self.font_small,
                selected=button.state.tower_type == selected_tower,
                affordable=affordable,
            )

        # Hover tooltip
        if hover_info:
            self._draw_tooltip(surface, hover_info)

        # Educational message overlay
        if educational_text:
            self._draw_message(surface, educational_text)

    # ----------------------------------------------------------------- helpers
    def _draw_tooltip(self, surface: pygame.Surface, text: str) -> None:
        """Render a tooltip near the mouse cursor."""

        mouse_x, mouse_y = pygame.mouse.get_pos()
        lines = utils.wrap_text(text, self.font_small, 280)
        width = max(self.font_small.size(line)[0] for line in lines) + 16
        height = len(lines) * (self.font_small.get_height() + 2) + 12
        tooltip_rect = pygame.Rect(mouse_x + 16, mouse_y + 16, width, height)
        pygame.draw.rect(surface, (30, 35, 60), tooltip_rect, border_radius=8)
        pygame.draw.rect(surface, config.UI_HIGHLIGHT_COLOR, tooltip_rect, 2, border_radius=8)
        y = tooltip_rect.y + 8
        for line in lines:
            utils.draw_text(
                surface,
                line,
                (tooltip_rect.x + 8, y),
                font=self.font_small,
                color=config.UI_TEXT_COLOR,
            )
            y += self.font_small.get_height() + 2

    def _draw_message(self, surface: pygame.Surface, text: str) -> None:
        """Render educational text centered on the playfield."""

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((10, 20, 40, 140))
        lines = utils.wrap_text(text, self.font_medium, 560)
        total_height = len(lines) * (self.font_medium.get_height() + 6)
        start_y = (config.SCREEN_HEIGHT - total_height) // 2
        surface.blit(overlay, (0, 0))
        y = start_y
        for line in lines:
            glyph = self.font_medium.render(line, True, config.UI_TEXT_COLOR)
            rect = glyph.get_rect(center=(config.SCREEN_WIDTH // 2, y))
            surface.blit(glyph, rect)
            y += self.font_medium.get_height() + 6
        caption = self.font_small.render("Press Space to continue", True, config.UI_TEXT_COLOR)
        caption_rect = caption.get_rect(center=(config.SCREEN_WIDTH // 2, y + 16))
        surface.blit(caption, caption_rect)

    # ----------------------------------------------------------------- queries
    def button_at_position(self, position: tuple[int, int]) -> Optional[str]:
        """Return the tower type whose button contains *position*."""

        for button in self._buttons:
            if button.state.rect.collidepoint(position):
                return button.state.tower_type
        return None

    def button_info(self, tower_type: str) -> str:
        """Return the informational tooltip for *tower_type*."""

        for button in self._buttons:
            if button.state.tower_type == tower_type:
                return button.state.info
        return ""

    def buttons(self) -> Iterable[TowerButton]:
        """Yield buttons for external inspection (e.g., to display info)."""

        return tuple(self._buttons)
