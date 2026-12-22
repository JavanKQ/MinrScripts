# Skullerful (a map the user plays)

Skullerful is someone else's skull-placing puzzle map on Minr. The user is **playing** it, not building it, so there are no MSC scripts here. The user gives the rules and each level's layout, and Claude gives back a solution.

The map has three sections, one folder each. Rules and colours carry over between sections.

| Section | Folder | Levels | Status |
|---|---|---|---|
| Bee Canyon | [Bee_Canyon/](Bee_Canyon/) | 16, pure puzzle | **All 16 solved in game** (2026-12-21) |
| Ant Hill | [Ant_Hill/](Ant_Hill/) | 16, pure puzzle | **All 16 solved in game** (2026-12-21) |
| Caterpillar | [Caterpillar/](Caterpillar/) | 39: mainly puzzles, plus searching the map, which Claude can't help with | Islands 1–3 all solved in game (2026-12-21): island 1 = levels 1–6, island 2 = 7–12, island 3 = 13–18. 18 of 39 done before island 4. Island 4 (levels 19–24) solved too (2026-12-21). Island 5 (levels 25–30) solved (2026-12-22). Island 6 (levels 31–36) solved too (2026-12-22). **36 of 39 done; the last 3 are three temples** (each with its own checkpoint sign, all next to each other): temples 1–3 (levels 37–39) solved. **All 39 Caterpillar puzzles solved in game (2026-12-22)**; only the artifact search is left. Island 5 adds **red** (next to exactly 3). Open world: puzzles can be played in any order and have names (given from level 5 on); levels 1–4 came in order |

| File | What |
|---|---|
| [index.html](index.html) | **Open this.** Every level by section, each with an answer page and a practice board. Generated; no internet needed |
| [SPEEDRUNS.md](SPEEDRUNS.md) | The user speedruns each section (each is its own map and leaderboard): top-3 times and the user's own times |
| [Skullerful.md](Skullerful.md) | Every rule learned so far (written by hand) and every level's solution by section (the Solutions section is **generated**, don't edit it) |
| `<Section>/levels/LevelN.txt` | One file per level: board, given skulls, status, saved solution, notes. **The source of truth.** Format: see the top of `solver.py` |
| `<Section>/LevelN.html` | The generated level pages (committed) |
| [solver.py](solver.py) | Solver + the rules in Python, and the colour table `COLOURS` |
| [viewer.py](viewer.py) | Builds the level pages, `index.html` and the Solutions section of `Skullerful.md`. The section list (`SECTIONS`: folder, name, level count, note) is at its top |

## Working on a level

1. **Rules carry over from level to level** and from section to section. A new level only adds rules or colours.
2. **Check the input.** The user has corrected their own input more than once: the colour name, the layout, the skull count, the level number, a missing row, and row widths (`load()` refuses uneven rows, so ask). If the solver finds nothing, or many more answers than usual, ask before guessing.
   - The user wrote "green"/"g" when they meant **lime**, and once a lowercase `m` for a magnet. Digits in parentheses, like `(1)(1)`, are just ordinary number squares written apart so they don't read as `11`.
   - "Magenta" was renamed **orange** (same rule).
   - A number the user reads as `5` may be a `0` (Caterpillar 4). If a number can't be reached by that many squares, say so and ask.
   - Squares a skull can't go on: `#` (raised block) or `x` (flat floor or decoration). Both are treated the same now that sight passes through everything.
3. **New colour:** add it to `COLOURS` in `solver.py` (name, display colour, rule kind, number), and to the colour table in `Skullerful.md`. Rule kinds so far: `faces N` (lime 1, blue 2) and `next N` (yellow 1, orange 2, red 3). A new *kind* of rule needs code in `colour_ok()` and in `ok()` inside `solve()` in `solver.py`, AND in `colourCells()` in `viewer.py`'s page script. **New board piece** (like magnets or numbers): add it to `valid()` and `ok()` in `solver.py`, to `analyse()` and `hoverInfo()` in the page script, and to the cell drawing.
4. Write `<Section>/levels/LevelN.txt` (`name Level N`, `status unconfirmed`, `given`, `board`). A new section needs its folder and its `levels/` folder; it's already in `SECTIONS`. Then, from the repo root:
   ```
   py Skullerful/solver.py Skullerful/Ant_Hill/levels/Level1.txt            # lists every solution
   py Skullerful/solver.py Skullerful/Ant_Hill/levels/Level1.txt --save 1   # saves solution 1 into the file
   py Skullerful/viewer.py                                                   # rebuilds pages, index + Skullerful.md
   ```
   Add a `note` line (how many solutions, what's new in the level). `viewer.py` refuses to build if a saved solution breaks a rule.
5. Check the chosen answer by hand against every rule. Then reply with:
   - the grid in the solver's notation (row 1 at the top, columns counted from the left, starting at 1);
   - a table: square, skull, direction;
   - a short check of each rule.
   If there are several solutions, give one and say how many exist.
6. Once the user says it worked, set `status solved` and rerun `viewer.py`. Commit and push after each change.

**One try per level:** once the game accepts an answer it moves on to the next level, so a level can't be used to test a rule twice. When a rule is uncertain, prefer an answer that works under every reading. Bee Canyon 15 was used as a deliberate test, at the user's request.

## Rules facts learned the hard way

- **Sight passes through everything:** walls, decorations (coral fans, candles), magnets, numbers. Only the board edge ends a line. Confirmed on Bee Canyon 15 (2026-12-21), so `WALLS_BLOCK_SIGHT = False`. The solver still reports how many answers there would be if walls blocked; that's just a sanity check now.
- The first three Bee Canyon levels the user sent were really levels 3, 4 and 5 (renumbered 2026-12-21).
- **Adhesive heads** (`A`, Caterpillar island 2): every square around a group of touching adhesive heads counts as next to every other square around it. In code: `adjacency()` / `adhesive_groups()` in `solver.py` (used by `colour_ok()` and `solve()`), passed to the pages as `LV.adj` / `LV.glue`. **Adjacent means sharing a side, never diagonal:** the map defines adjacent as one block horizontally or vertically. This is settled; don't check or mention diagonal readings (the user had to repeat it, 2026-12-21).
- **Magnets don't count as neighbours** for yellow/orange: 17 accepted levels had a yellow or orange beside a magnet. **But on island 4 some magnets are adhesive** (`AM`: a magnet and an adhesive head at once; they look different in game). Cloudy Prospects (level 20) was first sent with its adhesive magnet as a plain `M`, so the game's counts looked like a bug (the user filed a report before this was found, 2026-12-21). Handsaw (19) probably has one too; its accepted answer worked either way. **If the game's counts don't match, ask whether any magnet or head looks different.**
- **Numbered adhesive heads** (`A0`, island 3): a square can now be more than one character, so a board row with one is written with spaces between squares (`A0 . . .`); `load()` splits it. Use `is_adhesive()` / `number_of()` in `solver.py` and `ADH()` / `NUM()` in the page script, never `== "A"` or `isdigit()` on a square.

## Caterpillar: the search parts

Between islands the user has to find and walk over artifacts: roughly 20, 64, 40, 55 and 35 on islands 1–5, about 200 in all (user's count, 2026-12-22; an earlier note said 30 on island 1). **They aren't required to move on**, only the puzzles are, so speedruns skip them. Claude can only help from screenshots (the user can paste them; Claude reads images).
- **Island 1, the artifact in a 2-high side pocket 4 blocks down a shaft (no floor in front of it):** stepping off misses it, because at about 0.7 blocks per tick the 0.2-block window a standing player (1.8 tall) needs gets skipped. What worked (2026-12-21): stand on the rim above the pocket facing away from the pit, press S + jump together to hop backward off, then immediately hold W + shift all the way down. The jump shifts the fall's tick heights so one lands in the window, crouching (1.5 tall) widens the window to 0.5 blocks, and W keeps you against the wall. The user's toggle sprint was on; turn it off for drops like this.
- Caterpillar levels have names; from island 2 on the user gives them as "Island N - Level M". Files stay numbered in the order sent (`LevelN.txt`) with the name in the `name` line.

## The solver

`solve()` decides squares one at a time in reading order: empty, or a colour + direction. It backs out as soon as a skull, number or magnet can no longer be satisfied, meaning too many skulls are already there or too few undecided squares are left. It also backs out when the numbers together need more facings than the skulls still to place can give (`enough()`); without that, Ant Hill 16 (12 skulls on 30 squares, three 4s) ran for over 10 minutes, with it 0.5 s. Every level takes under a second except Ant Hill 12 (about 12 s, 110 answers). `solve(..., limit=N)` stops after N answers. Tried and dropped (no faster): deciding the most constrained square first, and deciding squares in line with numbers first. Earlier versions (brute force, then "pick the filled squares first") gave the same answers on every level.

## The viewer

The index's little preview boards show each level's saved answer (a coloured square per skull with an arrow for its direction), added 2026-12-22 so the user can learn the answers for speedrunning. `mini_board()` in `viewer.py`.

Each level page has an **Answer** mode (step through the saved solution) and a **Practice** mode (place skulls yourself, with every rule checked live and broken ones outlined in red, plus Hint, Undo and Copy board). Hovering a skull, magnet or number shows what it looks at. The page checks rules in JavaScript, a copy of `solver.py`'s rules. When the rules change, re-test that the two agree; on 2026-12-21 they agreed on about 9,000 random boards. The test drove headless Chrome (`chrome.exe --headless=new --user-data-dir=<temp> --dump-dom`; Edge printed nothing while the user's Edge was open). The page also shows a red banner if its rules reject the saved answer. Practice boards are saved in the browser, keyed by section, level and board.
