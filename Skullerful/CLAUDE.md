# Skullerful (a map the user plays)

Skullerful is someone else's skull-placing puzzle map on Minr. The user is **playing** it, not building it, so there are no MSC scripts here. The user gives the rules and each level's layout, and Claude gives back a solution.

| File | What |
|---|---|
| [Skullerful.md](Skullerful.md) | Every rule learned so far (written by hand) and every level's solution (the Solutions section is **generated**, don't edit it) |
| [levels/](levels/) | One file per level (`LevelN.txt`): board, given skulls, status, saved solution, notes. **This is the source of truth.** Format: see the top of `solver.py` |
| [solver.py](solver.py) | Brute-force solver + the rules in Python, and the colour table `COLOURS` |
| [viewer.py](viewer.py) | Builds `viewer/LevelN.html` + `viewer/index.html` and the Solutions section of `Skullerful.md` |
| [viewer/](viewer/) | The generated pages (committed). Open `viewer/index.html`; no internet needed |

## Working on a level

1. **Rules carry over from level to level.** A new level only adds rules or colours.
2. **Check the input.** The user has corrected their own input more than once: the colour name, the layout, the skull count, the level number, and row widths (level 13 came with two rows one square too wide; `load()` refuses uneven rows, so ask). If the solver finds nothing, or finds many answers, ask before guessing.
   - The user wrote "green"/"g" when they meant **lime**.
   - "Magenta" was renamed **orange** (same rule).
3. **New colour:** add it to `COLOURS` in `solver.py` (name, display colour, rule kind, number), and to the colour table in `Skullerful.md`. Rule kinds so far: `faces N` (lime, blue) and `next N` (yellow, orange). A new *kind* of rule needs code in `colour_ok()` in `solver.py` AND in `colourCells()` in `viewer.py`'s page script. **New board piece** (like magnets or numbers): add it to `valid()` in `solver.py`, to `analyse()` and `hoverInfo()` in the page script, and to the cell drawing.
4. Write `levels/LevelN.txt` (`name`, `status unconfirmed`, `given`, `board`), then from the repo root:
   ```
   py Skullerful/solver.py Skullerful/levels/LevelN.txt            # lists every solution
   py Skullerful/solver.py Skullerful/levels/LevelN.txt --save 1   # saves solution 1 into the file
   py Skullerful/viewer.py                                          # rebuilds pages + Skullerful.md
   ```
   Add a `note` line (how many solutions, what's new in the level). `viewer.py` refuses to build if a saved solution breaks a rule.
5. Check the chosen answer by hand against every rule. Then reply with:
   - the grid in the solver's notation (row 1 at the top, columns counted from the left, starting at 1);
   - a table: square, skull, direction;
   - a short check of each rule.
   If there are several solutions, give one and say how many exist.
6. Once the user says it worked, set `status solved` and rerun `viewer.py`. Commit and push after each change.

## The viewer

Each level page has an **Answer** mode (step through the saved solution) and a **Practice** mode (place skulls yourself, with every rule checked live and broken ones outlined in red, plus Hint, Undo and Copy board). Hovering a skull, magnet or number shows what it looks at. The page checks rules in JavaScript (a copy of `solver.py`'s rules). When the rules change, re-test that the two agree. On 2026-12-21 they agreed on about 9,000 random boards across what are now levels 3–5. The test drove headless Chrome (`chrome.exe --headless=new --user-data-dir=<temp> --dump-dom`; Edge printed nothing while the user's Edge was open). The page also shows a red banner if its rules reject the saved answer.

## Status (2026-12-21)

Levels 3–14 solved in game; levels 1, 2 and 15 solved, waiting for the user to confirm. Whether walls block sight is still unknown (`WALLS_BLOCK_SIGHT = True` is only the default; both are tried). Level 15's saved answer works with see-through walls, or blocking walls and see-through coral fans; if it fails in game, walls AND coral fans block, and the solver has 8 answers for that reading (corals as `#`). The solver was rewritten for level 10 (12 skulls on 18 squares): it first picks which squares are filled, which alone fixes how many skulls each one faces in each direction and is next to, and which skull is first in line from each magnet. Only colour/direction pairs that pass those checks are tried. Level 10 takes about 2 s; it gives the same answers as the plain brute force on levels 1–9. Rewritten again for level 15 (27 squares): `solve()` now decides squares one at a time (empty, or colour + direction) and backs out as soon as a skull, number or magnet can no longer be satisfied; level 15 takes about 2 s and every earlier level gives the same answers. A new rule kind must be added to `ok()` inside `solve()` too. The first three levels the user sent turned out to be levels 3, 4 and 5 (renumbered 2026-12-21); the real levels 1 and 2 came later. Practice saves in the browser are keyed by file name AND board, so a renumbered level never loads another level's practice board. Colours so far: lime, yellow, orange, blue (faces exactly 2; level 9). Board pieces so far: magnets, numbers, and `x` flat floor where no skull can go (level 7: the user said it isn't a raised block, so sight passes over it). `#` is a raised block (the user confirmed this split, level 13).
