"""Configuration constants for Immune Defense: The Human Body Tower Defense.

This module centralizes all tweakable values for the game so designers and
educators can easily update balance, visuals, and educational content without
digging into implementation details.
"""

from __future__ import annotations

import os

# Base paths -----------------------------------------------------------------
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR: str = os.path.join(BASE_DIR, "assets")
IMAGE_DIR: str = os.path.join(ASSET_DIR, "images")
SOUND_DIR: str = os.path.join(ASSET_DIR, "sounds")

# Display --------------------------------------------------------------------
SCREEN_WIDTH: int = 960
SCREEN_HEIGHT: int = 600
FPS: int = 60
TITLE: str = "Immune Defense: The Human Body Tower Defense"

BACKGROUND_COLOR: tuple[int, int, int] = (225, 243, 255)
BLOOD_VESSEL_COLOR: tuple[int, int, int] = (240, 90, 120)
PATH_WIDTH: int = 80

# UI palette -----------------------------------------------------------------
UI_PANEL_COLOR: tuple[int, int, int] = (30, 40, 70)
UI_TEXT_COLOR: tuple[int, int, int] = (245, 245, 255)
UI_HIGHLIGHT_COLOR: tuple[int, int, int] = (85, 140, 255)
UI_WARNING_COLOR: tuple[int, int, int] = (220, 70, 70)
UI_SUCCESS_COLOR: tuple[int, int, int] = (80, 190, 120)

# Gameplay -------------------------------------------------------------------
STARTING_HEALTH: int = 20
STARTING_ANTIBODIES: int = 125
TOWER_PLACEMENT_COST_MODIFIER: float = 1.0
PROJECTILE_SPEED: float = 320.0

# Map path encoded as waypoints through the bloodstream.
PATH_POINTS: list[tuple[int, int]] = [
    (0, 320),
    (120, 300),
    (240, 260),
    (360, 300),
    (460, 360),
    (560, 420),
    (680, 380),
    (820, 340),
    (960, 360),
]  # Path travels roughly left-to-right with gentle curves.

# Predefined tower anchor spots (center positions) to guide learning pacing.
TOWER_SPOTS: list[tuple[int, int]] = [
    (180, 210),
    (300, 240),
    (420, 180),
    (540, 260),
    (660, 200),
    (780, 240),
    (300, 420),
    (450, 360),
    (600, 460),
]

# Tower definitions ----------------------------------------------------------
TOWER_DEFS: dict[str, dict[str, object]] = {
    "macrophage": {
        "name": "Macrophage",
        "color": (255, 200, 100),
        "range": 90,
        "damage": 18,
        "fire_rate": 0.9,
        "cost": 50,
        "info": "Macrophage – Engulfs pathogens via phagocytosis. Great vs. bacteria.",
    },
    "t_cell": {
        "name": "T-Cell",
        "color": (120, 200, 255),
        "range": 130,
        "damage": 14,
        "fire_rate": 0.6,
        "cost": 70,
        "info": "T-Cell – Targets infected cells with precision cytotoxic molecules.",
    },
    "b_cell": {
        "name": "B-Cell",
        "color": (180, 130, 255),
        "range": 200,
        "damage": 10,
        "fire_rate": 0.8,
        "cost": 90,
        "info": "B-Cell – Releases antibodies that neutralize pathogens from afar.",
    },
}

# Enemy definitions ----------------------------------------------------------
ENEMY_DEFS: dict[str, dict[str, object]] = {
    "bacteria": {
        "name": "Bacteria",
        "color": (60, 150, 100),
        "speed": 65,
        "health": 65,
        "reward": 12,
        "damage": 1,
        "tooltip": "Bacteria – Slow moving but sturdy. Phagocytes can engulf them.",
        "modifiers": {"melee": 1.2, "cytotoxic": 1.0, "antibody": 0.9},
    },
    "virus": {
        "name": "Virus",
        "color": (200, 60, 180),
        "speed": 110,
        "health": 35,
        "reward": 10,
        "damage": 2,
        "tooltip": "Virus – Rapid invader with minimal armor. Best stopped at range.",
        "modifiers": {"melee": 0.8, "cytotoxic": 1.25, "antibody": 1.1},
    },
    "fungus": {
        "name": "Fungus",
        "color": (120, 80, 40),
        "speed": 50,
        "health": 120,
        "reward": 18,
        "damage": 3,
        "tooltip": "Fungus – Thick cell walls make them resilient to many attacks.",
        "modifiers": {"melee": 0.95, "cytotoxic": 0.85, "antibody": 0.6},
    },
}

# Wave generation parameters -------------------------------------------------
WAVE_BASE_ENEMIES: int = 8
WAVE_GROWTH: float = 0.3  # Percent increase per wave.

# Educational beats shown between waves.
EDUCATIONAL_MOMENTS: list[str] = [
    "Innate immunity acts within minutes, buying time for adaptive responses.",
    "Macrophages display antigens to T-cells, bridging innate and adaptive immunity.",
    "B-cells mature into plasma cells that release targeted antibodies.",
    "Helper T-cells orchestrate immune responses through cytokine signaling.",
    "Memory cells provide faster, stronger responses upon reinfection.",
]


def asset_path(*parts: str) -> str:
    """Return an absolute path to an asset given path fragments."""

    return os.path.join(ASSET_DIR, *parts)


def image_path(filename: str) -> str:
    """Return the absolute path to an image asset."""

    return os.path.join(IMAGE_DIR, filename)


def sound_path(filename: str) -> str:
    """Return the absolute path to a sound asset."""

    return os.path.join(SOUND_DIR, filename)
