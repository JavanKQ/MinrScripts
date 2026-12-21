# Chainweaver (a map the user played)

Chainweaver is someone else's chain-sliding puzzle map on Minr. Every level is solved and beaten in game, and the user speedruns it. It moved here from its own repo (github.com/JavanKQ/Chainweaver) on 2026-12-21, with its full git history. The old local folder was deleted then.

| Path | What |
|---|---|
| [viewer/index.html](viewer/index.html) | **The main thing.** One page per level: the winning route, step by step in 3D, plus a practice sandbox where the game's rules run in the page. Needs internet the first time (three.js from unpkg). |
| [Rules.md](Rules.md) | The game's rules as confirmed in game, rules added by later levels, and strategy lessons |
| [SPEEDRUNS.md](SPEEDRUNS.md) | Speedrun times and splits (PB/WR 17:25, 2026-12-14) |
| [tools/cw.py](tools/cw.py) | Rules engine and solver: replays a plan, finds routes, clears blockers (standard library only) |
| [tools/viewer.py](tools/viewer.py) | Builds the viewer pages from `tools/levels/` |
| [tools/levels/](tools/levels/) | The viewer's inputs: each level's map and winning plan (`source/<Name>.txt`, `source/<Name>_solution.txt`) and the walkthrough text (`<Name>.txt`) |

## Viewer keys

Right/Left = click by click, Shift+arrows = whole steps, Space = play, F = focus, W = walls, C = reset camera, drag = rotate, wheel = zoom.

P = practice: click any block (Shift+click = bamboo), with undo and redo. K checks whether you're on the route, H gives a hint back to it, and M copies your clicks as plan text. `Level4.html#12` opens after 12 clicks.

## Why the tools were kept: making our own puzzles

Kept so we can design our own chain puzzles for future maps: same general idea, our own layouts and twists, nothing copied from Chainweaver's levels.
- `cw.py` checks that a layout can be solved, and how many clicks and bamboo it takes.
- `viewer.py` turns a layout and its plan into a playable practice page for testing.

Run from the repo root (plain Python, no packages needed):
```
py Chainweaver/tools/cw.py LEVEL show                 # print the grid, warn about uneven rows
py Chainweaver/tools/cw.py LEVEL verify PLAN          # replay a plan: bamboo used, won or not
py Chainweaver/tools/cw.py LEVEL solve --out PLAN     # find a winning plan (route + clearing)
py Chainweaver/tools/cw.py LEVEL improve PLAN         # re-solve stretches with fewer bamboo
py Chainweaver/tools/viewer.py LEVEL PLAN WALKTHROUGH OUT.html   # one page (walkthrough file may be missing)
py Chainweaver/tools/viewer.py --all                  # rebuild every page in viewer/
```
Every search is capped (`--max-states`, `--max-seconds`, `--mem` MB). Run **one search at a time** and keep `--mem` at 8000 or less: uncapped searches have crashed the PC.

**Level file:** in-game notation. Lowercase = glass, Uppercase = concrete, `.` = empty, `#` = wall, `SEA` = sea lantern, `LAMP` = redstone lamp, `*r` = red powder, `WATER`. Colours are listed in `Rules.md`.
- A single wall grid is `grid R` followed by its rows, with `bamboo N` above it.
- Two planes: `grid A flat shared=6` and `grid B vertical shared=7`.
- A 3D level: `grid H cube`, with a `layer` line before each layer.
- `N|` in front of a row sets the column of its first cell.

**Plan file:** one action per line: `c CELL` (click) or `b CELL` (bamboo). For example `R7C3`, `A6C5`, `CL3R4C5`. `#` starts a comment, and `==` starts a part title.

## What was removed (2026-12-21) and how to get it back

The commit `fcfac61` has everything as it was. To restore a file: `git show fcfac61:Chainweaver/solver/<file>`.
- **The heavier numba solvers:**
  - `heart_nov.py` and `heart_nb2.py`: whole-map and exact-in-a-box search, the method that finally cracked The Heart;
  - `preclear.py`, `macro*.py`, `planner.py`: pre-clear routing;
  - `lamp_search.py`, `subgoals.py`, `iw2.py`, `shortcut.py`, `mitm.py`: plan shortening and other search methods;
  - `reorder.py`, `stations.py`: the speedrun click order and hover spots.
- **Walkthrough writers:** `walkthrough3d.py`, `cube_walkthrough.py` and others.
- **Early Level 4 scripts.**
- **The old `solver/README.md`:** it explained which method to use for which kind of level.

Restore them only if a puzzle we design needs a stronger solver than `cw.py solve`. They need Python 3.12 with numba, installed with `py -3.12 -m venv .venv` and the old `requirements.txt`.
