# Skullerful: rules and solutions

Skullerful is a puzzle map the user is **playing** (not building). This file keeps every rule and every level's solution.
Each level lives in [levels/](levels/) (`LevelN.txt`); the Solutions section below is generated from those files by [viewer.py](viewer.py), which also builds the viewer ([viewer/index.html](viewer/index.html)). See [CLAUDE.md](CLAUDE.md) for the workflow.

## Notation

- Grids are written row by row, with north/"top" at the top. Rows and columns are counted from 1, starting at the top left.
- Board: `.` empty square, `#` wall (a raised block), `x` flat floor where no skull can go (sight passes over it), `M` magnet, a digit is a number square. Magnets and numbers take up a square.
- Walls in levels 1–6 were written `#` before `x` existed (2026-12-21); none of those answers depend on whether they block sight.
- Skulls: a colour letter followed by a direction: `^` up/north, `>` right/east, `v` down/south, `<` left/west.
- Colours: `L` lime, `Y` yellow, `O` orange, `B` blue. The user may write lime as "g" (green).

## Rules

Rules carry over from level to level: every rule and colour learned so far applies to all later levels.

**Main rules**
1. Place every skull you're given.
2. Each placed skull must meet its colour's rule.
3. Two skulls of the same colour can't face the same direction, so each colour has at most 4 skulls.
4. Magnets: in each of the 4 directions from a magnet, the first skull must face the magnet.
5. Numbers: each number must be faced by exactly that many skulls. A skull faces a number when the number is anywhere straight ahead of it.

Skulls face only north, east, south or west, never diagonally. Right-click places or picks up a skull.

**"Facing" (confirmed by the user):** a skull faces *every* skull straight ahead of it, not only the first one. Magnets don't block the line. Not yet known whether walls (`#`) block it; the solver tries both and warns when they differ. Decorations such as coral fans and candles are written `x` (flat); level 15's answer was picked to work whether walls block or not, as long as coral fans don't.

**Colours**
| Colour | Rule |
|---|---|
| Lime | Faces exactly one skull. |
| Yellow | Next to (orthogonally adjacent to) exactly one skull. |
| Orange | Next to exactly two skulls. |
| Blue | Faces exactly two skulls. |

## Solutions

Generated from `levels/*.txt` by `viewer.py`: edit the level files, not this section.

### Level 1 (not yet confirmed in game)
```
..M#
#...
Given: 2 yellow, 2 lime
```
The only solution. First level: yellow and lime.
```
L> Y> M  #
#  .  Y^ L<
```

### Level 2 (not yet confirmed in game)
```
##..
1...
#.M.
###.
Given: 4 yellow
```
5 solutions (two placements; the top-right yellows can swap directions). First level with a number.
```
#  #  Yv Y^
1  Y< .  .
#  Y> M  .
#  #  #  .
```

### Level 3 (solved in game)
```
..#
M..
...
..#
Given: 4 lime
```
The only solution.
```
Lv .  #
M  .  .
.  L> L<
L^ .  #
```

### Level 4 (solved in game)
```
##.1
#.M.
....
.M##
Given: 3 yellow, 2 lime
```
4 solutions; this is the one used in game.
```
#  #  .  1
#  .  M  Y<
Lv Yv .  L^
Y> M  #  #
```

### Level 5 (solved in game)
```
#M..
....
#.M#
#.##
Given: 1 yellow, 1 lime, 4 orange
```
Only one placement; the yellow can face any direction. First level with orange (first called magenta).
```
#  M  O< L<
.  O^ Ov .
#  O> M  #
#  Y^ #  #
```

### Level 6 (solved in game)
```
M...
#.M.
#...
###M
Given: 3 lime, 4 orange
```
2 solutions; they differ in whether 2,2 and 3,3 hold the lime or the orange.
```
M  O< Lv .
#  L> M  L<
#  O> O^ Ov
#  #  #  M
```

### Level 7 (solved in game)
```
#..#
.M..
.x..
..3.
#.M#
Given: 1 yellow, 2 lime, 2 orange
```
One placement; the orange at 3,4 may face up, right or left. First level with a flat unplayable square (x).
```
#  .  .  #
.  M  Y< .
.  x  Ov O^
L> .  3  L<
#  .  M  #
```

### Level 8 (solved in game)
```
xM.xx
#....
M...M
xxM..
Given: 1 yellow, 3 lime, 4 orange
```
The only solution.
```
x  M  .  x  x
#  O^ Ov L> Lv
M  Y< .  O> M
x  x  M  O< L^
```

### Level 9 (solved in game)
```
x.Mxx
....x
.x...
xx...
Given: 4 lime, 4 blue
```
4 solutions; the skulls always sit on the same 8 squares. First level with blue. The magnet has no skull in line, so it only keeps column 3 and row 1 clear.
```
x  .  M  x  x
B> L> .  Bv x
L^ x  .  Lv B<
x  x  .  B^ L<
```

### Level 10 (solved in game)
```
..xx###
...xx##
#3...x#
#x.M.x#
#x...3x
###x...
###xx..
Given: 4 lime, 4 orange, 4 blue
```
The only solution. First 7x7 board, and first with two numbers.
```
.  Lv x  x  #  #  #
.  L> Bv x  x  #  #
#  3  O< Ov B< x  #
#  x  .  M  .  x  #
#  x  B> O^ O> 3  x
#  #  #  x  B^ L< .
#  #  #  x  x  L^ .
```

### Level 11 (solved in game)
```
xM..x
.....
..M..
....M
xM..x
Given: 4 orange, 3 blue
```
The only solution.
```
x  M  .  .  x
B> .  Bv B< .
.  .  M  .  .
.  .  O^ O> M
x  M  O< Ov x
```

### Level 12 (solved in game)
```
x..3..
1....M
..xx..
..Mx2.
x....x
x#..#x
Given: 2 lime, 3 orange, 3 blue
```
2 solutions: the lime facing up can sit at 5,4 or 6,4. First level with three numbers.
```
x  B> L> 3  Bv .
1  .  Ov O< O> M
.  .  x  x  .  .
.  .  M  x  2  .
x  .  .  L^ B^ x
x  #  .  .  #  x
```

### Level 13 (solved in game)
```
2.xx#
...#x
.M..x
x..M.
##..M
##x..
Given: 3 yellow, 2 lime, 3 orange, 1 blue
```
10 solutions. The user first sent rows 4-5 with an extra x at the end (6 wide); fixed 2026-12-21.
```
2  Y< x  x  #
O^ Lv O< #  x
B> M  L< Yv x
x  Y^ O> M  .
#  #  .  .  M
#  #  x  .  .
```

### Level 14 (solved in game)
```
x.M..x
....M.
M.xx..
..xx.M
..xxxx
.Mxxxx
Given: 4 yellow, 1 lime, 2 blue
```
The only solution. 3,4 is a candle and 4,3 a coral fan (written x); whether they block sight is unknown, but this answer holds either way and is the only one that does. The user wrote the magnet at 2,5 as a lowercase m.
```
x  B> M  L< Bv x
.  .  .  .  M  .
M  Y< x  x  Y^ .
.  Yv x  x  Y> M
.  .  x  x  x  x
.  M  x  x  x  x
```

### Level 15 (not yet confirmed in game)
```
x#x..x##
xM.....x
x..xx.Mx
M.xxxx..
..x#xx..
x.2xxM.x
x..M...x
xxx..xxx
Given: 4 yellow, 4 orange, 4 blue
```
18 solutions with walls see-through. 3,4 and 6,5 are coral fans (written x), 5,4 is a wall block (#). This answer works if walls are see-through, or if walls block but the coral fans do not; it fails only if both block (then 8 other answers exist). The user first sent it without row 7 (x..M...x).
Sight test sent to the user (2026-12-21): a test answer that works only if walls AND coral fans are both see-through (blues at 5,8 and 1,5 look through the wall 5,4 and the coral 6,5); then this saved answer (works if coral fans are see-through, walls either way); then a backup for blocking coral fans: Y^ 3,2  Yv 3,3  Bv 5,2  Y< 8,5 in place of this answer's Yv 1,4  Bv 1,5  Y< 2,5  Y^ 5,2. Record which one worked.
```
x  #  x  Yv Bv x  #  #
x  M  .  .  Y< .  .  x
x  .  .  x  x  .  M  x
M  .  x  x  x  x  .  .
.  Y^ x  #  x  x  O^ Y>
x  O> 2  x  x  M  O< x
x  Ov B> M  B< .  B^ x
x  x  x  .  .  x  x  x
```
