# Skullerful: rules and solutions

Skullerful is a puzzle map the user is **playing** (not building). This file keeps every rule and every level's solution.
The map has three sections: **Bee Canyon** (16 levels, all solved), **Ant Hill** (16) and **Caterpillar** (39). Each level lives in `<Section>/levels/LevelN.txt` (e.g. [Bee_Canyon/levels/](Bee_Canyon/levels/)); the Solutions section below is generated from those files by [viewer.py](viewer.py), which also builds the viewer ([index.html](index.html)). See [CLAUDE.md](CLAUDE.md) for the workflow.

## Notation

- Grids are written row by row, with north/"top" at the top. Rows and columns are counted from 1, starting at the top left.
- Board: `.` empty square, `#` wall (a raised block), `x` flat floor where no skull can go (sight passes over it), `M` magnet, a digit is a number square, `A` adhesive head, `A0` an adhesive head with a number on it, `AM` an adhesive magnet (rows with one are written with spaces between squares). Magnets, numbers and adhesive heads take up a square.
- Skulls: a colour letter followed by a direction: `^` up/north, `>` right/east, `v` down/south, `<` left/west.
- Colours: `L` lime, `Y` yellow, `O` orange, `B` blue, `R` red. The user may write lime as "g" (green).

## Rules

Rules carry over from level to level: every rule and colour learned so far applies to all later levels.

**Main rules**
1. Place every skull you're given.
2. Each placed skull must meet its colour's rule.
3. Two skulls of the same colour can't face the same direction, so each colour has at most 4 skulls.
4. Magnets: in each of the 4 directions from a magnet, the first skull must face the magnet.
5. Numbers: each number must be faced by exactly that many skulls. A skull faces a number when the number is anywhere straight ahead of it.

Skulls face only north, east, south or west, never diagonally. Right-click places or picks up a skull.

**"Facing" (confirmed by the user):** a skull faces *every* skull straight ahead of it, not only the first one. Magnets don't block the line. **Nothing blocks it:** not walls (`#`), not decorations such as coral fans or candles (`x`). Confirmed on level 15 (2026-12-21) with an answer that only works if a skull sees through a wall block and a coral fan. Only the board edge ends a line.

**Adhesive heads (Caterpillar island 2, 2026-12-21):** some heads on the board have purple adhesive. Every square around an adhesive head (up, down, left, right) counts as *next to* every other square around it, so it links skulls on opposite sides for the yellow and orange rules. Adhesive heads that touch each other stick together into one group, linking every square around the whole group. Skulls can't go on them. Only squares sharing a side with a head count: the map defines adjacent as one block horizontally or vertically, never diagonally. Assumed: adhesive doesn't affect sight, like magnets.

**Numbered adhesive heads (Caterpillar island 3, 2026-12-21):** an adhesive head can carry a number (`A0`). It is both at once: it links the squares around it like any adhesive head, and exactly that many skulls must face it, like a number square.

**Adhesive magnets (Caterpillar island 4, 2026-12-21):** some magnets are also adhesive (`AM`) and look different from plain magnets. They follow the magnet rule and link the squares around them like any adhesive head.

**Colours**
| Colour | Rule |
|---|---|
| Lime | Faces exactly one skull. |
| Yellow | Next to (orthogonally adjacent to) exactly one skull. |
| Orange | Next to exactly two skulls. |
| Blue | Faces exactly two skulls. |
| Red | Next to exactly three skulls (Caterpillar island 5). |

## Solutions

Generated from `<Section>/levels/*.txt` by `viewer.py`: edit the level files, not this section.

### Bee Canyon

Pure puzzle. All 16 levels solved in game (2026-12-21).

#### Level 1 (solved in game)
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

#### Level 2 (solved in game)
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

#### Level 3 (solved in game)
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

#### Level 4 (solved in game)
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

#### Level 5 (solved in game)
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

#### Level 6 (solved in game)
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

#### Level 7 (solved in game)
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

#### Level 8 (solved in game)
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

#### Level 9 (solved in game)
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

#### Level 10 (solved in game)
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

#### Level 11 (solved in game)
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

#### Level 12 (solved in game)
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

#### Level 13 (solved in game)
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

#### Level 14 (solved in game)
```
x.M..x
....M.
M.xx..
..xx.M
..xxxx
.Mxxxx
Given: 4 yellow, 1 lime, 2 blue
```
The only solution. 3,4 is a candle and 4,3 a coral fan (written x). This answer holds whether or not they block sight (level 15 later showed nothing blocks sight). The user wrote the magnet at 2,5 as a lowercase m.
```
x  B> M  L< Bv x
.  .  .  .  M  .
M  Y< x  x  Y^ .
.  Yv x  x  Y> M
.  .  x  x  x  x
.  M  x  x  x  x
```

#### Level 15 (solved in game)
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
18 solutions. This one was sent as a sight test and worked in game (2026-12-21): the blue at 5,8 sees through the wall at 5,4 and the blue at 1,5 sees through the coral fan at 6,5, so walls and decorations do NOT block sight. 3,4 and 6,5 are coral fans (x), 5,4 is a wall block (#). The user first sent the level without row 7 (x..M...x).
```
x  #  x  Yv Bv x  #  #
x  M  .  .  .  .  .  x
x  .  .  x  x  .  M  x
M  .  x  x  x  x  .  .
.  Y^ x  #  x  x  O^ B<
x  O> 2  x  x  M  O< x
x  Ov B> M  Y< .  B^ x
x  x  x  .  Y> x  x  x
```

#### Level 16 (solved in game)
```
xxxx.
...M.
M....
..M..
....M
Given: 3 yellow, 4 lime, 4 orange, 4 blue
```
2 solutions: the yellow at 1,5 can face right or up; everything else is fixed.
```
x  x  x  x  Y>
Bv .  L> M  Y<
M  O< Lv O^ .
L^ B> M  B< Yv
Ov L< B^ O> M
```

### Ant Hill

Pure puzzle. All 16 levels solved in game (2026-12-21).

#### Level 1 (solved in game)
```
11.
1..
..1
Given: 2 yellow, 2 lime
```
4 solutions. Four number squares; the user wrote the two 1s side by side as (1)(1) so they would not read as 11.
```
1  1  Y<
1  L> L<
.  Y> 1
```

#### Level 2 (solved in game)
```
#..2
....
2...
x1.x
Given: 4 yellow, 1 lime
```
3 solutions.
```
#  Y> .  2
.  Yv .  Y^
2  .  Y< L<
x  1  .  x
```

#### Level 3 (solved in game)
```
#...x
...3.
2.x..
...xx
x..xx
Given: 4 yellow, 1 lime
```
3 solutions.
```
#  .  .  Lv x
Yv Y> .  3  .
2  .  x  Y^ Y<
.  .  .  x  x
x  .  .  x  x
```

#### Level 4 (solved in game)
```
#1xx
....
x.4.
....
1.xx
Given: 2 yellow, 4 lime
```
2 solutions: the yellow that faces the bottom 1 sits at 4,1 (facing down) or 5,2 (facing left).
```
#  1  x  x
.  .  Lv .
x  L> 4  L<
Yv L^ Y^ .
1  .  x  x
```

#### Level 5 (solved in game)
```
...x
...2
#...
##..
Given: 2 yellow, 2 blue
```
The only solution.
```
.  .  Bv x
.  .  Y> 2
#  .  .  .
#  #  B^ Y^
```

#### Level 6 (solved in game)
```
..x#
.2..
x.2.
xx..
Given: 4 lime, 2 blue
```
The only solution.
```
L> L< x  #
B> 2  Lv B<
x  .  2  .
x  x  L^ .
```

#### Level 7 (solved in game)
```
.x.
...
...
.x.
Given: 2 yellow, 4 lime, 4 blue
```
96 solutions: every square is filled, the yellows (bottom corners) can face almost any way, and the limes/blues have 8 layouts.
```
L> x  L<
B> Lv Bv
B^ L^ B<
Y< x  Y>
```

#### Level 8 (solved in game)
```
....
xx..
x..2
xx..
....
Given: 4 lime, 4 blue
```
322 solutions (only one number and no magnets, so the board is loose).
```
B> Bv B< .
x  x  .  Lv
x  L> L^ 2
x  x  .  .
.  B^ .  L<
```

#### Level 9 (solved in game)
```
...#
....
4x..
Given: 1 yellow, 1 lime, 4 orange
```
4 solutions: the lime and yellow can swap (1,1 and 3,4), and the oranges at 2,2 and 2,3 can swap directions. The user first sent row 1 one square short.
```
Lv .  .  #
Ov O> O^ .
4  x  O< Y<
```

#### Level 10 (solved in game)
```
#1.xx
x...1
..4.#
1x..#
xx.1#
Given: 4 blue, 4 orange
```
The only solution.
```
#  1  .  x  x
x  O> Bv .  1
B> O^ 4  B< #
1  x  O< Ov #
x  x  B^ 1  #
```

#### Level 11 (solved in game)
```
x..2#
1....
.....
x3..x
Given: 4 yellow, 2 orange
```
4 solutions.
```
x  Ov Y> 2  #
1  O< .  .  .
.  Yv .  Y^ .
x  3  .  Y< x
```

#### Level 12 (solved in game)
```
x...#
.2...
..2..
.2.2.
x...x
Given: 1 yellow, 3 lime, 4 orange
```
110 solutions.
```
x  Lv O> O^ #
.  2  .  Ov L<
.  L> 2  .  O<
.  2  .  2  Y<
x  .  .  .  x
```

#### Level 13 (solved in game)
```
...##
1...#
..5..
x...1
xx...
Given: 1 yellow, 1 lime, 2 blue, 3 orange
```
22 solutions. First 5.
```
Lv .  .  #  #
1  .  .  .  #
B> .  5  O< B<
x  .  O^ O> 1
x  x  Y^ .  .
```

#### Level 14 (solved in game)
```
xx..xx
x...2x
3.##..
1.##..
x1...x
xx..xx
Given: 1 yellow, 2 lime, 2 blue, 3 orange
```
The only solution. The # squares are full blocks (the user called this out); there is no answer unless sight passes through them, and the blue at 3,6 and lime at 3,5 look through them. Row 5 was sent one square short (x1...); the user confirmed x1...x.
```
x  x  Lv .  x  x
x  Ov O> .  2  x
3  Y< #  #  L< B<
1  .  #  #  O< .
x  1  .  .  B^ x
x  x  .  .  x  x
```

#### Level 15 (solved in game)
```
.3xxxx
..xxxx
..2.xx
5...xx
xx.2..
xx....
xxxx..
xxxx1.
Given: 3 yellow, 3 lime, 3 blue, 4 orange
```
3 solutions; the top-left block of 9 skulls is the same in all of them, only the yellows and one blue on the right move.
```
Bv 3  x  x  x  x
Lv O^ x  x  x  x
Ov L^ 2  B< x  x
5  B^ L< O< x  x
x  x  O> 2  Y< .
x  x  Y^ .  Yv .
x  x  x  x  .  .
x  x  x  x  1  .
```

#### Level 16 (solved in game)
```
x..xxxxx
.4.xxxxx
......xx
...4...x
xx....4.
xxx.....
xxxxxx..
Given: 3 yellow, 3 lime, 3 blue, 3 orange
```
2 solutions. Every skull must face one of the three 4s (12 facings needed, 12 skulls, and no line holds two numbers).
```
x  Bv .  x  x  x  x  x
L> 4  L< x  x  x  x  x
.  Y^ .  .  .  .  x  x
.  Y> .  4  O< B< Yv x
x  x  B> O^ O> .  4  .
x  x  x  .  .  .  L^ .
x  x  x  x  x  x  .  .
```

### Caterpillar

Mainly puzzles, plus searching the map (Claude can only help with the puzzles).

#### Level 1 (solved in game)
```
...
2x.
..x
Given: 1 yellow, 1 lime, 1 orange, 1 blue
```
4 solutions: one placement, and the orange can face any way.
```
Yv O< B<
2  x  .
L^ .  x
```

#### Level 2 (solved in game)
```
..1x
M...
x..M
Given: 4 yellow, 1 orange
```
The only solution.
```
Yv Y> 1  x
M  .  Y< .
x  Y^ O> M
```

#### Level 3 (solved in game)
```
x.x.
...1
x...
..xx
Given: 2 lime, 3 blue
```
2 solutions: the lime at 3,2 can face up or down.
```
x  .  x  .
B> L< B< 1
x  L^ .  .
.  B^ x  x
```

#### Level 4 (solved in game)
```
xMx.x
..x.0
x....
x..Mx
Given: 2 lime, 4 orange
```
2 solutions: the lime at 3,3 can face left or right. The user first read the number at 2,5 as a 5 (impossible: only 4 squares can face it); it is a 0.
```
x  M  x  .  x
.  .  x  Lv 0
x  O^ L< Ov .
x  O< O> M  x
```

#### Level 5: Fungal Five (solved in game)
```
x..x
.x5.
....
x..x
Given: 4 yellow, 2 orange, 3 blue
```
6 solutions, one placement: the orange at 3,4 can face left, right or down, and the yellows at 1,2 and 4,2 can swap up/down. The user first sent row 3 as all blocked; it is all open.
```
x  Y^ Bv x
Y> x  5  Y<
B> .  O^ O<
x  Yv B^ x
```

#### Level 6: Woodpecker Outdoors (solved in game)
```
.x2x
....
2.x.
...2
Given: 2 blue, 2 lime, 2 orange, 1 yellow
```
10 solutions.
```
Bv x  2  x
Lv O< Y^ .
2  .  x  .
B> O> L^ 2
```

#### Level 7: Island 2, Level 1 (solved in game)
```
...
AAA
...
.x.
Given: 2 yellow, 2 orange
```
144 solutions. First level with adhesive heads (A): the oranges at 3,1 and 3,3 both touch the adhesive row, so they count as next to each other. The user first sent the board with x where the adhesive heads are.
```
.  .  .
A  A  A
O< .  O>
Y< x  Y>
```

#### Level 8: Controlling the Center (solved in game)
```
x...
.AA.
.AA.
....
Given: 1 lime, 3 orange, 1 blue
```
48 solutions. A 2x2 adhesive block in the middle links the 8 squares around it.
```
x  .  O< O>
.  A  A  O^
.  A  A  .
L> .  .  B^
```

#### Level 9: Opposition (solved in game)
```
x...xxxx
.2..xAxx
AAAAAAAA
xxAx..3.
xxxx...x
Given: 2 yellow, 3 orange, 2 lime
```
2 solutions: the orange at 5,6 can face up or down. All the adhesive heads form one group, linking the oranges at 2,1 and 4,8 across the board.
```
x  Yv L< .  x  x  x  x
O> 2  .  .  x  A  x  x
A  A  A  A  A  A  A  A
x  x  A  x  .  L> 3  O<
x  x  x  x  .  O^ Y^ x
```

#### Level 10: Queens High Royalty (solved in game)
```
..AA
....
.A..
.x.x
Given: 4 yellow, 4 lime
```
600 solutions: no numbers or magnets, so the board is loose. Two adhesive groups.
```
L> Y< A  A
L^ .  .  .
Lv A  L< Y>
Y^ x  Yv x
```

#### Level 11: King of the Castle (solved in game)
```
A..A
..2.
.3..
A..x
Given: 2 lime, 4 orange
```
5 solutions. Three single adhesive heads in corners, each linking the two squares beside it.
```
A  O^ .  A
O> Ov 2  .
.  3  O< L<
A  .  L^ x
```

#### Level 12: Crown Jewels (solved in game)
```
xxA.A
A.A.A
.A.A.
xA.A.
Given: 2 yellow, 3 orange
```
288 solutions. Five adhesive groups, several squares linked by two of them.
```
x  x  A  O< A
A  O> A  .  A
Y< A  .  A  O^
x  A  .  A  Y>
```

#### Level 13: Seeing Seashells (solved in game)
```
A0 . . .
. . 0 .
Given: 4 orange, 1 blue, 1 yellow
```
Island 3, level 1. New: an adhesive head can carry a number (A0 = adhesive head with a 0 on it). It links the squares around it like any adhesive head, and exactly that many skulls must face it.
```
A0 B> O> O^
O< Ov 0  Y>
```

#### Level 14: Head Empty (solved in game)
```
x A1 A . x
. . x . .
. . x . .
x . . x .
x x . . A2
Given: 4 lime, 1 orange
```
3 solutions. Saved the one where the orange does not need the adhesive link (in the other two, the orange at 5,4 is next to the lime at 4,5 only through A2).
```
x  A1 A  .  x
.  L> x  .  Lv
.  L^ x  L< Ov
x  .  .  x  .
x  x  .  .  A2
```

#### Level 15: Tectonic Climax (solved in game)
```
. x . A .
. A3 . . .
A . . . A
. . A2 . .
Given: 4 orange, 4 blue
```
10 solutions.
```
Bv x  .  A  .
B> A3 Ov B< .
A  .  .  O< A
O> O^ A2 B^ .
```

#### Level 16: One Flow (solved in game)
```
. . .
. A1 1
. A1 .
A1 1 .
. . .
Given: 4 orange, 2 blue
```
1 solution. Two separate adhesive groups: the A1 heads at 2,2 and 3,2 stick together, the A1 at 4,1 only touches them on a corner, so it stands alone.
```
.  .  .
.  A1 1
Ov A1 Bv
A1 1  O>
O< O^ B^
```

#### Level 17: Sentinel Spires (solved in game)
```
M . . A A
. . . . A
A1 . 2 . A1
A . . . .
A A . . M
Given: 2 yellow, 4 orange, 2 lime, 2 blue
```
253 solutions. Two adhesive groups: the four heads top right (1,4 1,5 2,5 A1 at 3,5) and the four bottom left (A1 at 3,1, 4,1, 5,1, 5,2).
```
M  Y< Bv A  A
O^ .  Lv .  A
A1 O< 2  O> A1
A  B> Ov L^ .
A  A  .  Y> M
```

#### Level 18: Painting Prowess (solved in game)
```
x x A . x
x . A1 . .
. . A0 . .
. . A1 . x
x . A x x
Given: 4 lime, 1 orange, 1 blue
```
48 solutions. The five heads down column 3 form one group linking every square on both sides of it.
```
x  x  A  Bv x
x  .  A1 L> L<
Lv .  A0 .  .
L^ .  A1 O< x
x  .  A  x  x
```

#### Level 19: Handsaw (solved in game)
```
xxAA
AAAx
....
....
.M..
....
x..M
Given: 4 lime, 4 blue, 4 orange
```
Island 4, level 1. 3790 solutions. The adhesive group links 3,1 3,2 and 3,3.
The first answer given had every orange beside a magnet, and the game said each orange had 3 skulls next to it, as if magnets counted (they never did before: about 40 accepted yellows/oranges sat beside magnets). Possibly a bug in this level. Saved instead one of the 252 answers with no orange beside a magnet, which works either way.
```
x  x  A  A
A  A  A  x
B> O< .  B<
L^ Lv Bv Ov
L> M  L< .
O> B^ O^ .
x  .  .  M
```

#### Level 20: Cloudy Prospects (solved in game)
```
x x x . . x
x x . AM . .
. . . . . .
. AM . . . x
x . . x M x
Given: 4 blue, 2 yellow, 2 orange
```
Island 4. The magnets at 2,4 and 4,2 are adhesive magnets (AM); 5,5 is plain. First sent with all three as plain magnets, which made the game's counts look like a bug (a report was filed before this was found). The game's messages for the two refused answers match AM at 2,4. 9 solutions.
```
x  x  x  Bv Yv x
x  x  .  AM .  .
B> .  .  O^ .  B<
.  AM O< B^ .  x
x  .  Y> x  M  x
```

#### Level 21: Forgotten Faraday (solved in game)
```
. . . . .
. AM . M .
. M . AM .
. . . . .
Given: 4 orange, 4 lime, 4 blue
```
Island 4. First level with adhesive magnets (AM): a magnet that is also an adhesive head.
40 solutions.
```
Bv Lv B> Ov O>
L> AM .  M  L<
.  M  .  AM O<
B^ L^ B< O^ .
```

#### Level 22: Metallic Madness (solved in game)
```
x . . x
. M A .
. x AM .
x . . x
Given: 3 yellow, 1 orange, 3 lime
```
Island 4. 2 solutions. The adhesive head at 2,3 and the adhesive magnet at 3,3 stick together into one group.
```
x  Yv Lv x
L> M  A  O<
Y> x  AM .
x  Y^ L^ x
```

#### Level 23: Gemerald Geode (solved in game)
```
. . . AM
A0 . . .
. . . .
x . AM .
Given: 4 yellow, 4 orange
```
Island 4. 14 solutions. Three separate adhesive pieces: AM at 1,4, A0 at 2,1, AM at 4,3.
```
O< O^ O> AM
A0 .  Yv .
Ov Y> .  Y^
x  .  AM Y<
```

#### Level 24: Generator Greenery (solved in game)
```
. . . x
. . . .
. AM . .
. . . x
Given: 4 orange, 3 blue, 1 lime
```
Island 4. 212 solutions.
```
B> Bv O< x
O> Lv Ov .
.  AM .  .
B^ O^ .  x
```

#### Level 25: Exotic Architecture (solved in game)
```
. . A A A
. 1 . . A
. . . . A3
Given: 3 blue, 2 orange, 1 lime, 1 red
```
Island 5, level 1. New colour: red, next to exactly 3 skulls.
13 solutions.
```
Bv .  A  A  A
L> 1  O^ .  A
B^ B> R> O> A3
```

#### Level 26: Reclaiming the Future (solved in game)
```
x . . .
. . . .
A A3 M 1
. . . .
Given: 3 orange, 2 lime, 1 blue, 1 red
```
Island 5. Row 3 was sent as "A A3 M1", read as A, A3, M, 1 (4 wide like the other rows). 10 solutions.
```
x  Bv Ov Lv
O< Rv .  L^
A  A3 M  1
.  O^ .  .
```

#### Level 27: Obelisks Over the Ocean (solved in game)
```
. . . AM
AM . . .
. . . .
. M M .
Given: 4 red, 4 orange, 2 yellow
```
Island 5. Only 1 solution.
```
.  O< O> AM
AM R< .  O^
R^ Rv Ov R>
Y> M  M  Y<
```

#### Level 28: Breezy Building (solved in game)
```
. x . x .
. A AM A2 .
. . . . .
. A2 AM A .
. x . x .
Given: 4 red, 2 lime, 2 blue
```
Island 5. 4 solutions. Two adhesive groups (rows 2 and 4), both touching row 3, so 3,2 3,3 3,4 belong to both.
```
Bv x  .  x  L<
R> A  AM A2 .
.  Rv .  R^ .
.  A2 AM A  R<
L> x  .  x  B^
```

#### Level 29: Dipole Donjon (solved in game)
```
AAxxAA
.AAAA.
......
......
.xxxx.
xxxxxx
Given: 2 blue, 4 red
```
Island 5. Sent with uppercase X in rows 5-6, read as x (no skull). 96 solutions. All 8 adhesive heads form one group.
```
A  A  x  x  A  A
R< A  A  A  A  R>
B> .  .  .  R^ Rv
.  .  .  .  .  B^
.  x  x  x  x  .
x  x  x  x  x  x
```

#### Level 30: Peaceful Petals (solved in game)
```
...
...
...
Given: 4 blue, 2 red, 1 orange, 1 yellow
```
Island 5. A plain 3x3 with nothing on it: 3072 solutions.
```
B> Bv B<
R< R> .
O< B^ Y<
```

#### Level 31: Preheating (solved in game)
```
. A . A2 .
A1 . A . A
. A . A3 .
A . A . A
. A3 . A .
Given: 4 red, 4 orange
```
Island 6, level 1. Only 1 solution. The 12 adhesive heads sit in a checkerboard and none touch, so each links only its own sides.
```
O> A  .  A2 .
A1 Rv A  Ov A
R> A  .  A3 .
A  .  A  R^ A
O^ A3 R< A  O<
```

#### Level 32: Breaching the Basement (solved in game)
```
x . . 3 . . .
x . . x . . .
x A3 A 0 x 3 x
. . . A . . x
. . . A3 . . x
Given: 3 red, 3 orange, 3 yellow, 3 blue, 3 lime
```
Island 6. Row 3 has a plain adhesive head at 3,3 next to a plain 0 at 3,4; 3,5 is x (first sent as empty).
```
x  .  .  3  O< L< Y<
x  Rv R^ x  O> Bv .
x  A3 A  0  x  3  x
.  L^ L> A  .  Y^ x
Y> B^ B> A3 R< O^ x
```

#### Level 33: Observation Deck (solved in game)
```
. . . . .
. . AM . A
. . . . .
A AM . . A
A4 A . . .
Given: 4 red, 4 orange, 4 yellow
```
Island 6. 8 solutions.
```
Yv .  Ov O^ Y^
O> .  AM .  A
R> Rv R^ Y> .
A  AM .  .  A
A4 A  R< O< Y<
```

#### Level 34: Sweet Cavity (solved in game)
```
x . . . M
. . . . .
. . . AM .
. M . . .
1 . . . x
Given: 4 orange, 1 red, 2 lime, 2 blue
```
Island 6. 218 solutions.
```
x  B> O^ O> M
.  .  .  Ov .
.  Lv R> AM .
.  M  O< .  .
1  B^ L< .  x
```

#### Level 35: Sweet Cavity (second) (solved in game)
```
. . . . .
. 2 A1 A .
. A4 A3 3 .
. 3 A 2 .
. . . . .
Given: 4 orange, 3 yellow, 3 red, 2 lime
```
Island 6. Sent with the same name as level 34 ("Sweet Cavity"); one of the two names may be a copy slip. 224 solutions. All five adhesive heads form one group.
```
O> Lv Rv R< Y>
O^ 2  A1 A  .
R> A4 A3 3  Y<
.  3  A  2  O<
.  L^ .  Y^ Ov
```

#### Level 36: Safe in Storage (solved in game)
```
. . x x x x
M x . . x x
x M . . . .
. . . . A A2
x x . . A2 A
x x x x . .
Given: 4 orange, 3 red, 2 lime, 1 blue
```
Island 6. Given was sent as "40" (4 orange). 43 solutions.
```
Lv .  x  x  x  x
M  x  .  .  x  x
x  M  O< B> Rv Ov
L^ O^ R> .  A  A2
x  x  O> R< A2 A
x  x  x  x  .  .
```

#### Level 37: Sunset Horizon (solved in game)
```
. AM A . .
. . . AM .
AM A . A .
. . . . .
. . AM A .
Given: 4 red, 4 orange
```
Temple 1 of 3 (after island 6). Only 1 solution. Four adhesive groups, each an adhesive magnet stuck to a plain head.
```
.  AM A  .  .
.  O^ O> AM .
AM A  .  A  O<
.  R^ Rv .  Ov
.  R> AM A  R<
```

#### Level 38: Ray of Light (solved in game)
```
. . M x x x x x x
3 . . x x x x x x
. . . AM x x x x x
x x x . . 0 x x x
x x x . . . x x x
x x x A . A x x x
x x x x x M . . .
x x x x x x . M .
x x x x x x . . .
Given: 4 yellow, 4 lime, 4 blue, 4 orange, 4 red
```
Temple 2 of 3. 20 skulls on 21 open squares. 4 solutions.
```
Yv O> M  x  x  x  x  x  x
3  R< O^ x  x  x  x  x  x
Y^ B^ R> AM x  x  x  x  x
x  x  x  R^ L< 0  x  x  x
x  x  x  B> L> Ov x  x  x
x  x  x  A  Rv A  x  x  x
x  x  x  x  x  M  Y< Lv Bv
x  x  x  x  x  x  .  M  O<
x  x  x  x  x  x  Y> L^ B<
```

#### Level 39: Skydive (not yet confirmed in game)
```
A . . . . . A
. M 4 . A x .
. A x . A4 AM .
. . . A . . .
. A4 M . A x .
. AM x . AM 4 .
x . . . . . x
Given: 4 red, 4 orange, 4 lime, 2 yellow, 2 blue
```
Temple 3 of 3, the last Caterpillar level. 4 solutions. Seven adhesive groups.
```
A  .  Lv .  Rv Ov A
L> M  4  .  A  x  L<
.  A  x  R> A4 AM R<
.  .  .  A  .  .  .
B> A4 M  O< A  x  B<
O> AM x  .  AM 4  Y<
x  R^ L^ .  O^ Y^ x
```
