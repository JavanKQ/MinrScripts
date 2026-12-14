# Chainweaver solver

Tools for working out Chainweaver puzzles, plus the walkthroughs for the levels solved so far.
The game rules are in [../Instructions.md](../Instructions.md).

## Walkthroughs (all played and confirmed in-game)

Levels go by their in-game names. The file in `levels/` is the name without the space.

| Level | Walkthrough | Bamboo | Kind |
|---|---|---|---|
| Level 2 | `levels/Level2.txt` (your own route) | 0 (54 clicks) | flat |
| Level 3 | `levels/Level3.txt` | 0 (47 clicks; none shorter than 38 exists) | flat |
| Level 4 | `levels/Level4.txt` | 0 (17 clicks) | flat |
| Level 5 | `levels/Level5.txt` | 2 / 2 (42 clicks) | flat |
| Level 6 | `levels/Level6.txt` | 0 (94 clicks, shortest possible) | flat |
| Level 7 | `levels/Level7.txt` | 26 | flat |
| Blue 1 | `levels/Blue1.txt` | 30 | flat |
| Blue 2 | `levels/Blue2.txt` | 49 / 49 | two flat planes |
| Blue 3 | `levels/Blue3.txt` | 60 / 60 (144 clicks) | 3D cube |
| Yellow 2 | `levels/Yellow2.txt` | 0 (27 clicks) | 3D cube, reach rule |
| Yellow 1 | viewer only (`levels/source/Yellow1_solution.txt`, the user's route) | 0 (52 clicks, 2 quick) | 3D cube, powder |
| Yellow 3 | `levels/Yellow3.txt` | 0 (141 clicks) | flat |
| Red 1 | `levels/Red1.txt` | 0 (10 clicks) | 3D cube, lamps |
| Red 2 | `levels/Red2.txt` | 0 (19 clicks) | 3D cube, lamps |
| Red 3 | `levels/Red3.txt` | 0 (42 clicks) | flat, lamps |
| The Heart | `levels/TheHeart.txt` (128 steps, 17 parts) | 29 / 32 (200 clicks; the earlier 30-bamboo route was finished in-game) | 3D, lamps, powder |

Flat levels (Level 2, Level 3, Level 4, Level 5, Level 6, Level 7, Blue 1, Blue 2, Red 3, Yellow 3) have a picture of the board under every step.
The 3D levels (Blue 3, Red 1, Red 2, Yellow 2, The Heart)
are speedrun walkthroughs: each step names its target by a one-of-a-kind landmark on that layer
("2 left from the only yellow concrete block on that layer"), bamboo on neighbouring blocks is one
step, and every layer the step touches is drawn before and after.

**Step-through viewer:** open `levels/viewer/index.html` in a browser (needs internet the first time,
for three.js). Every level has a 3D page: the next block to click glows (yellow = click, green =
bamboo), the chains that will move are outlined in orange with a cyan arrow, and each move
animates. Right/Left arrow = click by click, Shift+arrows = whole steps, Space = play, F = focus
(fades blocks far from the action), W = walls, sliders hide layers/rows/columns, hover a block to
see what it is, and `Yellow2.html#12` opens after 12 clicks. Regenerate after changing a plan or
walkthrough with `.venv/Scripts/python viewer.py --all`.

In practice mode (P), **Copy my moves (M)** shows your clicks so far as plan text (`c YL3R3C1   #
layer 3, row 3, column 1`) and copies it, ready to paste in as a plan. A level whose
`_solution.txt` has no actions gets a practice-only page that opens straight in
practice mode.

**Quick click** (plan action `q CELL`; Alt+click in practice): in-game a powder stack falls one
block at a time, so a fast follow-up click can put something back under the rest. A quick click
lets only the lowest powder of a falling stack fall; the powder above it waits until the next click.
Yellow 1 uses it: slide the brown pair away and straight back, catching the second white powder.

`levels/source/` keeps each level's map and its winning plan (the ones the walkthroughs were made
from), so any walkthrough can be regenerated, e.g.

    .venv/Scripts/python walkthrough3d.py levels/source/TheHeart.txt levels/source/TheHeart_solution.txt levels/TheHeart.txt
    .venv/Scripts/python cube_walkthrough.py levels/source/Blue1.txt levels/source/Blue1_solution.txt text.txt
    .venv/Scripts/python flat_pictures.py levels/source/Blue1.txt text.txt levels/Blue1.txt

New levels: name the map `levels/source/<Name>.txt` (e.g. `Red4.txt`) and the plan
`<Name>_solution.txt`; the walkthrough title is taken from the file name.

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
`SEA` = sea lantern, `LAMP` = redstone lamp, `l` = lime, `m` = magenta,
`GR`/`gr` = gray (only in levels with a `colors +gr` line, since older maps use `gr` for green + red), `*r` = red powder, `WATER` = water.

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

**Flat or cube levels with one red route (Blue 2, Blue 3): pre-clear.**

    .venv/Scripts/python preclear.py LEVEL ROUTE --out PLAN [--order "GROUP,GROUP,..."]
    .venv/Scripts/python shorten.py LEVEL PLAN SHORT
    .venv/Scripts/python cube_walkthrough.py LEVEL SHORT OUT

`preclear.py` clears every blocker on a fixed red route one colour group at a time (scarce
groups first via `--order`), keeping the route's empty cells empty, then walks the red. It uses
`macro.py`, `macro_nb.py` (leg-by-leg compiled search with a cost "compass"), `planner.py` and
`hops.py`. `shorten.py` removes detours while the plan still wins with no more bamboo.

**Click-only levels (Yellow 3): chained sub-goals.** `subgoals.py` chains small goals ("this
cell empty", "a red here"), each found by a capped IW(2) novelty search (`iw2.py`) and then a
capped breadth-first search. `|rows,cols` limits clicks to a box, e.g.
`R4C4=.&R4C5=.|1-7,1-7`.

**Lamp levels (Red 1-3): `lamp_search.py`** (see its docstring). Red concrete must touch every lamp
at once. Key fact: a click moves one red exactly 2 cells, so the number of reds in each parity
class never changes. Check that first; it often pins down which cells must end red.

**Big 3D levels with many lamps and a bamboo budget (The Heart): step planning.** This is what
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
- `shortcut.py LEVEL PLAN OUT DEPTH MAXSTATES MAXMEM` cuts detours from a winning plan: from each
  point it searches DEPTH clicks ahead for a later board of the plan (Yellow 3: 172 -> 140 at depth
  4, after `shorten.py` took 176 -> 172). `mitm.py` does the same meeting halfway (forward and back).
- `reach_stage.py` (Yellow 2): capped A* that only clicks blocks you can actually get at - on an
  open face of the cube, or touching air connected to one. `RADIUS=2` keeps it to blocks near the
  goal, which makes 3D stages fast; `RED=k` walks a red pair toward the lantern row by row.
  `reach_check.py LEVEL PLAN` checks a plan against that rule. `// landmark: red` in a map makes
  `walkthrough3d.py` place every block from the front red block (for all-white levels).
- `check_reach.py LEVEL PLAN` checks the reach rule on every action; `heart_shorten.py` trims
  a plan; `heart_walkthrough.py LEVEL PLAN OUT` writes the picture walkthrough seen from above.
- `heart_convert.py` turned the typed layout (the typed map, no longer kept) into the level file;
  its paths and lamp positions are level-9 specific, so copy and adjust it for a new 3D map.

**Speed pass for any finished plan: `reorder.py LEVEL PLAN OUT [--minutes 10]`.** In a speedrun the
time goes into switching between blocks, not into clicking, so this keeps the same moves but
regroups them: a click that continues the last one (the same block again, or the block where the
clicked end just moved to) is pulled forward, and whole switch-free stretches are moved earlier or
later to join their chain. It also cuts loops (back to an earlier board) and detours (a push and a
later push back). Every change must still win with no more bamboo, and on 3D levels every click
must stay as reachable as it was. Cost = (actions, switches, cursor travel), and only
improvements are kept.

**Where to hover on 3D levels: `stations.py LEVEL PLAN`.** Writes `<Name>_stations.json` next to
the level: for every click, a spot to fly to from which the block can be clicked. The eye must see
the centre of one of the block's open faces within 4.5, at most ~70 degrees off square-on, with an
exact straight line that misses every other block. The player is a 1x2 column that has to fit
through the gaps. The spots are chosen so the
whole route needs the least flying, with moves inside the cube counting triple. Rerun it whenever
the plan changes, then regenerate the walkthrough and viewers. `walkthrough3d.py` then starts every
step with a "Hover ..." line. The viewer draws a green player-sized column at the spot, with a dashed
sight line to the block, and the Eye view button (E) puts the camera there. So far only Yellow 2
has one. With true sight lines, its 27-click route needs 19 spots, several of them 3-5 blocks into
the cube: no outside spot sees those blocks, even under the loosest rules.

**Walkthroughs for any level:**
- 3D levels: `walkthrough3d.py LEVEL PLAN OUT` - landmark directions ("the only X on that layer"),
  neighbouring bamboo merged into one step, chain walks as one step, before/after pictures of
  every layer touched. Works for cube grids and The Heart (powder falls, lamps named).
- Flat levels: `cube_walkthrough.py LEVEL PLAN TEXT` writes the step text, then
  `flat_pictures.py LEVEL TEXT OUT` adds a marked picture of the board under every step.
- `pictures.py` holds the shared picture code ([bl] = bamboo, (BL) = click, {Y } = landmark).
- Older: `grid_walkthrough.py` (single-letter pictures, used for Red 3), `heart_walkthrough.py`
  (the first The Heart format), `walkthrough.py` (the original flat version).

## Rules learned along the way

- Clicking a concrete end moves **every** chain ending there one step toward it, as long as
  the cell beyond is empty. Two- and three-chain clicks both work in-game (Red 1 used
  three-chain clicks).
- When two of those chains move into the same cell, they still all move at once and one of them
  takes the cell (Level 2: a red pair sliding left onto the top of the red column R r r R - the pair
  moves on, leaving a red behind, the column moves up, and the cell gets the column's glass).
  `cw.COLLIDE` sets this; which chain wins in other layouts is a guess.  The compiled engines
  (`engine.py`, `heart_nb2.py`) still treat such a click as refused.
- Reach rule: you can only click or bamboo a block that has an empty neighbour inside the map.
  The map edge doesn't count.
- Powder (The Heart) falls straight down until something is under it, and becomes concrete when
  it lands in water, using the water up. Before falling it is a fixed obstacle. A whole stack
  falls together. Water blocks chains. Nothing else has gravity.

## Strategy lessons from The Heart

- Look for a hub: a cell from which lanes run to several lamps. In The Heart, layer 8's centre
  fed all four wall lamps and the floor shaft.
- Re-use pieces. A red pair can visit one area, make a boxed-in glass reachable, help light a
  lamp and then walk away to do another job. The trick that saved the bamboo was double-corner
  pieces that move diagonally across the level.
- When a route is stuck, change the route. Proving each part of a wrong route is cheapest in
  its own area doesn't help. Decide the order of the lamps first, then solve each step.
