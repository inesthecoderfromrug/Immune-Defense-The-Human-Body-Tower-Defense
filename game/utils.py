"""Utility helpers for Immune Defense game systems."""

from __future__ import annotations

import math
from typing import Iterable, Sequence, Tuple

import pygame


def distance(a: Sequence[float], b: Sequence[float]) -> float:
    """Return Euclidean distance between two (x, y) coordinates."""

    return math.hypot(a[0] - b[0], a[1] - b[1])


def clamp(value: float, low: float, high: float) -> float:
    """Clamp *value* within the inclusive range [low, high]."""

    return max(low, min(high, value))


def load_image(
    path: str,
    size: Tuple[int, int] | None,
    *,
    fallback_color: tuple[int, int, int],
    border_color: tuple[int, int, int] = (30, 30, 30),
) -> pygame.Surface:
    """Load an image from *path*, falling back to a stylized placeholder.

    Args:
        path: Absolute filesystem path to the image.
        size: Desired (width, height). When ``None`` the original size is used.
        fallback_color: RGB tuple for placeholder fill color.
        border_color: RGB tuple for the placeholder outline.
    """

    try:
        image = pygame.image.load(path).convert_alpha()
        if size is not None:
            image = pygame.transform.smoothscale(image, size)
        return image
    except Exception:
        # Construct a simple but clearly identifiable placeholder disk.
        target_size = size or (64, 64)
        surface = pygame.Surface(target_size, pygame.SRCALPHA)
        radius = min(target_size) // 2 - 4
        center = (target_size[0] // 2, target_size[1] // 2)
        pygame.draw.circle(surface, border_color, center, radius + 4)
        pygame.draw.circle(surface, fallback_color, center, radius)
        font = pygame.font.SysFont("arial", 16, bold=True)
        glyph = font.render("?", True, border_color)
        rect = glyph.get_rect(center=center)
        surface.blit(glyph, rect)
        return surface


def load_sound(path: str) -> pygame.mixer.Sound | None:
    """Return a sound object if the file can be loaded, otherwise ``None``."""

    try:
        return pygame.mixer.Sound(path)
    except Exception:
        return None


def draw_text(
    surface: pygame.Surface,
    text: str,
    position: tuple[int, int],
    *,
    font: pygame.font.Font,
    color: tuple[int, int, int],
) -> pygame.Rect:
    """Render *text* onto *surface* at *position* using *font* and *color*."""

    glyph = font.render(text, True, color)
    rect = glyph.get_rect(topleft=position)
    surface.blit(glyph, rect)
    return rect


def wrap_text(
    text: str,
    font: pygame.font.Font,
    max_width: int,
) -> list[str]:
    """Wrap *text* into multiple lines that fit within *max_width* pixels."""

    words = text.split()
    if not words:
        return [""]

    lines: list[str] = []
    current_line = words[0]

    for word in words[1:]:
        candidate = f"{current_line} {word}"
        if font.size(candidate)[0] <= max_width:
            current_line = candidate
        else:
            lines.append(current_line)
            current_line = word

    lines.append(current_line)
    return lines


def draw_health_bar(
    surface: pygame.Surface,
    rect: pygame.Rect,
    fraction: float,
    *,
    fill_color: tuple[int, int, int] = (80, 200, 120),
    back_color: tuple[int, int, int] = (50, 50, 70),
) -> None:
    """Draw a horizontal health bar with *fraction* (0-1) fill."""

    pygame.draw.rect(surface, back_color, rect, border_radius=4)
    width = int(rect.width * clamp(fraction, 0.0, 1.0))
    fill_rect = pygame.Rect(rect.x, rect.y, width, rect.height)
    pygame.draw.rect(surface, fill_color, fill_rect, border_radius=4)


def iter_enemies_in_range(
    enemies: Iterable["Enemy"],
    origin: tuple[float, float],
    radius: float,
) -> Iterable["Enemy"]:
    """Yield enemies within *radius* of *origin*."""

    for enemy in enemies:
        if enemy.is_alive and distance(enemy.position, origin) <= radius:
            yield enemy
