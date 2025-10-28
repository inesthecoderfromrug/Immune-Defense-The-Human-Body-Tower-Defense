# Immune Defense: The Human Body Tower Defense

Immune Defense is a Pygame-powered tower defense experience designed to teach foundational immunology concepts. Players deploy macrophages, T-cells, and B-cells to defend a stylized bloodstream from bacteria, viruses, and fungal invaders while learning how the innate and adaptive immune systems cooperate.

## Features
- **Educational gameplay:** Each unit includes an in-game tooltip that explains its biomedical role. Between waves, the game surfaces bite-sized lessons about immune coordination.
- **Three tower archetypes:** Macrophages excel at close-range phagocytosis, T-cells deliver cytotoxic strikes, and B-cells launch antibody projectiles with long reach.
- **Distinct pathogens:** Bacteria slug along with thick cell walls, viruses sprint with fragile envelopes, and fungi shrug off some attacks thanks to sturdy membranes.
- **Modular architecture:** The project separates configuration, UI, map layout, entities, and orchestration, making it straightforward to tweak balance or extend with new content.
- **Placeholder art & audio:** Included minimalist PNG sprites and WAV cues keep the game playable out of the box while clearly marking where to drop in custom assets.

## Getting Started

### Prerequisites
- Python 3.9 or newer
- `pip` for installing dependencies

### Installation
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Running the Game
```bash
python -m immune_defense.main
```
Alternatively, run directly from the project directory:
```bash
python immune_defense/main.py
```

## Gameplay Primer
- **Objective:** Prevent pathogens from reaching the end of the bloodstream. If body health falls to zero, infection wins.
- **Antibodies (currency):** Earned by neutralizing pathogens. Spend them to place new immune cells onto highlighted anchor sites.
- **Tower placement:** Select a tower from the bottom panel, then click an available site. Right-click or press `Esc` to deselect.
- **Progression:** Survive increasingly complex waves. After each wave, review a short educational insight, then press `Space` (or click) to continue.
- **Defeat:** When the body falls, press `R` to restart or `Q` to quit.

## Towers
- **Macrophage:** Short-range bruiser with high damage against bacteria; embodies phagocytosis.
- **T-Cell:** Medium-range specialist that excels at eliminating virus-infected cells.
- **B-Cell:** Long-range artillery that fires antibody projectiles, ideal for thinning viral swarms before they arrive.

## Enemies
- **Bacteria:** Slow, moderately tanky. Vulnerable to macrophage melee attacks.
- **Virus:** Fast but fragile. T-cells and antibodies dispatch them quickly.
- **Fungus:** Methodical, heavily armored organism that resists some antibody damage.

## Asset Placeholders
All sprites live in `assets/images/` and sounds in `assets/sounds/`.

- `macrophage.png`, `t_cell.png`, `b_cell.png` – Monochrome disks sized 72×72. Replace with 64–96 px PNGs that preserve transparency for best results.
- `bacteria.png`, `virus.png`, `fungus.png` – Colored circles representing each pathogen.
- `background.png` – Simple pastel backdrop. Swap with any 960×600 PNG to reskin the scene.
- `shoot.wav` & `hit.wav` – Generated sine-wave effects (0.25 s). Replace with short WAV samples for firing and impact feedback.
- `bg_music.mp3` – Text placeholder. Drop in a looping MP3 track (ideally <2 MB) and the game will automatically play it.

The code gracefully falls back to placeholder visuals or silent behavior if an asset cannot be loaded. When replacing files, keep the same filenames or update `config.py` accordingly.

## Extending the Game
- Add new towers by defining stats in `config.TOWER_DEFS` and implementing a subclass in `game/tower.py`.
- Introduce novel pathogens by expanding `config.ENEMY_DEFS` and adjusting wave generation in `game/game_manager.py`.
- Adapt educational beats by editing `config.EDUCATIONAL_MOMENTS`.
- For additional levels, create new path coordinate lists in `config.py` and teach `Map` to select among them.

## Troubleshooting
- **No audio:** Some classroom machines disable mixers. The game continues without sound; replace assets and ensure `pygame.mixer.init()` succeeds.
- **Window fails to open:** Verify your Python interpreter points to a desktop environment capable of rendering Pygame windows.
- **Lag or slowdowns:** Reduce screen size or effect counts in `config.py`.

Enjoy exploring how the immune system teams up to defend the human body! Contributions and feedback from biomedical engineers, students, and educators are very welcome.
