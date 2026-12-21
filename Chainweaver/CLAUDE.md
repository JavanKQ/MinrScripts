# Chainweaver (a map the user plays)

Chainweaver is someone else's chain-sliding puzzle map on Minr. The user **played** it (not building it): every level is solved and beaten in game, and the user now speedruns it. Moved here from its own repo (github.com/JavanKQ/Chainweaver) on 2026-12-21 with its full git history (`git subtree add`). The old repo was left as it was.

| File | What |
|---|---|
| [Instructions.md](Instructions.md) | The game's rules, as confirmed in game, and the notation for sending layouts |
| [solver/README.md](solver/README.md) | Every tool, the level and plan file formats, which method works for which kind of level, and the walkthrough list |
| [solver/levels/](solver/levels/) | Walkthroughs (`<Name>.txt`), the maps and winning plans (`source/`), and the 3D step-through viewer (`viewer/index.html`, with a practice mode) |
| [SPEEDRUNS.md](SPEEDRUNS.md) | Speedrun times and splits (PB/WR 17:25, 2026-12-14) |
| `level4_*.py`, `level4_best_progress.json` | Early Level 4 tools, from before `solver/` |

## Notes

- Commands in `solver/README.md` are run from `Chainweaver/solver/`.
- **Python setup:** the solver needs Python 3.12 with numba. On a new machine:
  ```
  cd Chainweaver/solver
  py -3.12 -m venv .venv
  .venv/Scripts/python -m pip install -r requirements.txt
  ```
  `.venv/` is git-ignored.
- **Viewer:** the viewer pages load three.js from the web, so they need internet the first time.
- **Searches can crash the PC:** run one search at a time, and keep `--mem` at 8000 or less (see "Safety" in the README).
