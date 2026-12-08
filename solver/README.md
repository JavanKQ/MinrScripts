# Chainweaver solver

Tools for working out Chainweaver puzzles, plus the walkthroughs for the levels solved so far.
The game rules are in [../Instructions.md](../Instructions.md).

## Walkthroughs (all played and confirmed in-game)

| Level | File | Bamboo |
|---|---|---|
| 1 | `levels/level1_walkthrough.txt` | 26 |
| 2 | `levels/level2_walkthrough.txt` | 30 |
| 3 | `levels/level3_walkthrough.txt` | 49 / 49 |
| 4 | `levels/level4_walkthrough.txt` | 60 / 60 |
| 5 | `levels/level5_walkthrough.txt` | 0 (176 clicks) |
| 6 | `levels/level6_walkthrough.txt` | 0 (10 clicks) |
| 7 | `levels/level7_walkthrough.txt` | 0 |
| 8 | `levels/level8_walkthrough.txt`, pictures in `levels/level8_pictures.txt` | 0 (44 clicks) |
| 9 "The Heart" | `levels/level9_walkthrough.txt` (134 steps, 14 parts) | 30 / 32 (finished in-game with 3 left) |

Flat levels (1, 2, 3, 5) have a picture of the board under every step. The 3D levels (4, 6, 7, 9)
are speedrun walkthroughs: each step names its target by a one-of-a-kind landmark on that layer
("2 left from the only yellow concrete block on that layer"), bamboo on neighbouring blocks is one
step, and every layer the step touches is drawn before and after.

`levels/source/` keeps each level's map and its winning plan (the ones the walkthroughs were made
from), so any walkthrough can be regenerated, e.g.

    .venv/Scripts/python walkthrough3d.py levels/source/level9.txt levels/source/level9_solution.txt levels/level9_walkthrough.txt
    .venv/Scripts/python cube_walkthrough.py levels/source/level1.txt levels/source/level1_solution.txt text.txt
    .venv/Scripts/python flat_pictures.py levels/source/level1.txt text.txt levels/level1_walkthrough.txt

## Safety

Every search has hard caps on positions, time and memory (`--max-states`, `--max-seconds`,
`--max-mem` / `--mem` in MB). Run **one search at a time** and keep `--mem` at 8000 or less:
uncapped searches have crashed the PC. After stopping a search, check that no `python`
process is left running.

## Setup

    py -3.12 -m venv .venv
    .venv/Scripts/python -m pip install -r requirements.txt

## Level files

Same notation as in-game: lowercase = glass, Uppercase = concrete, `.` = empty, `#` = wall,
`SEA` = sea lantern, `LAMP` = redstone lamp, `*r` = red powder, `WATER` = water.

```
bamboo 49
grid A flat shared=6        // flat plane; row 6 is the intersection
<rows>
grid B vertical shared=7    // standing plane; write its row 7 as just  *
<rows>
```

- A single wall grid is `grid R` followed by its rows. A 3D level is `grid H cube` with a
  `layer` line before each layer's rows.
- If a row starts left of column 1, put `N|` in front of it to give the column of its first
  cell, for example `-1|SEA.bk...`.
- Text after `//` is a comment. `// view: above` makes the walkthroughs word steps for a player
  looking down.
- `cw.py LEVEL show` warns when rows have different widths, which usually means a misread row.

## Plan files

One action per line: `b CELL` uses bamboo, `c CELL` clicks. `#` starts a comment and a line
starting with `==` is a part title. Cells are named as we name them while playing: `R7C3`,
`A6C5`, `CL3R4C5` (cube layer 3), `HL8R10C9` (Heart layer 8, file row 10 = typed row 9).

## The core engine: `cw.py`

```
py cw.py LEVEL show                              # print the grid and check for mistakes
py cw.py LEVEL verify PLAN [--partial]           # replay a plan: where it fails, bamboo used, win or not
py cw.py LEVEL steps PLAN                        # print a plan as in-game steps
py cw.py LEVEL route [--prefix PLAN]             # cheapest red route and the blocks it needs cleared
py cw.py LEVEL clear --need A2C8 [--prefix PLAN] [--protect ...] [--max-bamboo N]
py cw.py LEVEL solve [--prefix PLAN] [--out FILE]   # route plus automatic clearing
py cw.py LEVEL improve PLAN [--window i:j | --sizes 1,2,3] [--out FILE]
```

`--prefix PLAN` starts from the position after that plan. `improve` re-solves short stretches
of a winning plan with fewer bamboo and only accepts a change if the rest still wins.
`engine.py` is a compiled (numba) copy of the same rules used by the faster searches.

## Which method for which kind of level

**Flat or cube levels with one red route (levels 3-4): pre-clear.**

    .venv/Scripts/python preclear.py LEVEL ROUTE --out PLAN [--order "GROUP,GROUP,..."]
    .venv/Scripts/python shorten.py LEVEL PLAN SHORT
    .venv/Scripts/python cube_walkthrough.py LEVEL SHORT OUT

`preclear.py` clears every blocker on a fixed red route one colour group at a time (scarce
groups first via `--order`), keeping the route's empty cells empty, then walks the red. It uses
`macro.py`, `macro_nb.py` (leg-by-leg compiled search with a cost "compass"), `planner.py` and
`hops.py`. `shorten.py` removes detours while the plan still wins with no more bamboo.

**Click-only levels (level 5): chained sub-goals.** `subgoals.py` chains small goals ("this
cell empty", "a red here"), each found by a capped IW(2) novelty search (`iw2.py`) and then a
capped breadth-first search. `|rows,cols` limits clicks to a box, e.g.
`R4C4=.&R4C5=.|1-7,1-7`.

**Lamp levels (6-8): `lamp_search.py`** (see its docstring). Red concrete must touch every lamp
at once. Key fact: a click moves one red exactly 2 cells, so the number of reds in each parity
class never changes. Check that first; it often pins down which cells must end red.

**Big 3D levels with many lamps and a bamboo budget (level 9): step planning.** This is what
finally worked, and it is the one to reach for on hard levels.
- `heart_nov.py` searches the whole map, fewest bamboo first, keeping a position only if it puts
  a block (or pair of blocks) somewhere new. Takes seconds. Can miss long rearrangements, so a
  failure proves nothing. `--reach` enforces the reach rule; `--out` writes the plan.
- `heart_nb2.py` is the exact search inside a box (`L a-b,R a-b,C a-b`, boxes joined with `+`,
  `--freeze CELLS` to protect lit lamps). Use it to prove a stretch is optimal.
- `heart_orders.py` tries the remaining steps in every allowed order, each step solved by
  `heart_nov.py`, requiring everything already done to still hold; depth-first, cheapest first,
  pruned by the budget. Its `STEPS` table (goal, keep-condition, needs) is written per level.
- `heart_plan.py LEVEL STEPS.json` is the slower step planner: a JSON menu of steps (goal, boxes,
  bamboo cap, colours, `needs`, `hold`/`uses` for pieces saved for later), each run as a small
  exact search. `heart_steps_check.py` checks a known plan's parts fit their steps' boxes.
- `check_reach.py LEVEL PLAN` checks the reach rule on every action; `heart_shorten.py` trims
  a plan; `heart_walkthrough.py LEVEL PLAN OUT` writes the picture walkthrough seen from above.
- `heart_convert.py` turned the typed layout (`levels/level9_raw.txt`) into the level file;
  its paths and lamp positions are level-9 specific, so copy and adjust it for a new 3D map.

**Walkthroughs for any level:**
- 3D levels: `walkthrough3d.py LEVEL PLAN OUT` - landmark directions ("the only X on that layer"),
  neighbouring bamboo merged into one step, chain walks as one step, before/after pictures of
  every layer touched. Works for cube grids and The Heart (powder falls, lamps named).
- Flat levels: `cube_walkthrough.py LEVEL PLAN TEXT` writes the step text, then
  `flat_pictures.py LEVEL TEXT OUT` adds a marked picture of the board under every step.
- `pictures.py` holds the shared picture code ([bl] = bamboo, (BL) = click, {Y } = landmark).
- Older: `grid_walkthrough.py` (single-letter pictures, used for level 8), `heart_walkthrough.py`
  (the first level 9 format), `walkthrough.py` (the original flat version).

## Rules learned along the way

- Clicking a concrete end moves **every** chain ending there one step toward it, as long as
  the cell beyond is empty. Two- and three-chain clicks both work in-game (level 6 used
  three-chain clicks). If two chains would write different blocks into one cell, the click is
  refused.
- Reach rule: you can only click or bamboo a block that has an empty neighbour inside the map.
  The map edge doesn't count.
- Powder (level 9) falls straight down until something is under it, and becomes concrete when
  it lands in water, using the water up. Before falling it is a fixed obstacle. A whole stack
  falls together. Water blocks chains. Nothing else has gravity.

## Strategy lessons from level 9

- Look for a hub: a cell from which lanes run to several lamps. In The Heart, layer 8's centre
  fed all four wall lamps and the floor shaft.
- Re-use pieces. A red pair can visit one area, make a boxed-in glass reachable, help light a
  lamp and then walk away to do another job. The trick that saved the bamboo was double-corner
  pieces that move diagonally across the level.
- When a route is stuck, change the route. Proving each part of a wrong route is cheapest in
  its own area doesn't help. Decide the order of the lamps first, then solve each step.
