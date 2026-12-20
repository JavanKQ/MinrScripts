# Skullerful: rules and solutions

Skullerful is a puzzle map the user is **playing** (not building). This file keeps every rule and every level's solution.
The solver is [solver.py](solver.py): put a level in `LEVEL` / `GIVEN`, then run `py Skullerful/solver.py`.

## Notation

- Grids are written row by row, with north/"top" at the top. Rows and columns are counted from 1, starting at the top left.
- Board: `.` empty square, `#` wall, `M` magnet, a digit is a number square. Magnets and numbers take up a square.
- Skulls: a colour letter followed by a direction: `^` up/north, `>` right/east, `v` down/south, `<` left/west.
- Colours: `L` lime, `Y` yellow, `P` magenta (`P` because `M` is the magnet). The user may write lime as "g" (green).

## Rules

Rules carry over from level to level: every rule and colour learned so far applies to all later levels.

**Main rules**
1. Place every skull you're given.
2. Each placed skull must meet its colour's rule.
3. Two skulls of the same colour can't face the same direction, so each colour has at most 4 skulls.
4. Magnets: in each of the 4 directions from a magnet, the first skull must face the magnet.
5. Numbers: each number must be faced by exactly that many skulls. A skull faces a number when the number is anywhere straight ahead of it.

Skulls face only north, east, south or west, never diagonally. Right-click places or picks up a skull.

**"Facing" (confirmed by the user):** a skull faces *every* skull straight ahead of it, not only the first one. Magnets don't block the line. Not yet known whether walls block it; the solver tries both and reports both.

**Colours**
| Colour | Rule |
|---|---|
| Lime | Faces exactly one skull. |
| Yellow | Next to (orthogonally adjacent to) exactly one skull. |
| Magenta | Next to exactly two skulls. |

## Solutions

### Level 1 (solved in game)
```
..#
M..
...
..#
Given: 4 lime
```
Solution (the only one):
```
Lv .  #
M  .  .
.  L> L<
L^ .  #
```

### Level 2 (solved in game)
```
##.1
#.M.
....
.M##
Given: 3 yellow, 2 lime
```
There are 4 solutions; this is the one given to the user:
```
#  #  .  1
#  .  M  Y<
Lv Yv .  L^
Y> M  #  #
```

### Level 3 (not yet confirmed in game)
```
#M..
....
#.M#
#.##
Given: 1 yellow, 1 lime, 4 magenta
```
Only one way to place them (the yellow can face any direction):
```
#  M  P< L<
.  P^ Pv .
#  P> M  #
#  Y^ #  #
```
