# Perspective

"Perspective": someone else's puzzle map the user is *playing* (started 2026-12-22).

## Layout

The rooms are the six faces of a cube, each a different colour. From the blue room (north face):

| Room | Position on the cube | Status |
|---|---|---|
| Pink / purple (first room) | below | Solved: **8012** |
| Blue / water | north | Solved: **7809** |
| Yellow | top | Solved: **bluepurpurbluewet** |
| Red | west | not yet |
| Green (probably the flower garden) | east | Solved: **O R R P B G Y O R O Y O W** (button presses) |
| Orange | south | not yet |

The blue room's south wall is glass, and the other rooms can be seen through it.

Answers are typed in chat after clicking the room's submit block. Wrong guesses cost nothing.

## Answers

### Room 1: pink / purple room: `8012`

- **Hint:** "Why do we struggle so? The answer is before us. A seemingly random problem just needs to be viewed through the proper lens."
- **Setup:** magenta glazed terracotta arrow blocks float around a shaft. On the floor, the numbered tiles sit around a centre arrow: 2 above, 0 left, 1 right, 8 below.
- **Solution:** climb the stairs to the square of end rods on the ceiling and look straight down from its middle. From there the floating arrows link into one path. Start on the **glowstone** at the bottom and follow the arrows. The order in which the path crosses the numbered tiles is the answer: 8, 0, 1, 2.
- **Wrong guesses:** 0218020, 0218, 2018. These read the arrows' directions as digits, or the tiles in reading order.

### Room 2: blue / water room: `7809`

- **Hint:** "The problem lies right before our eyes. Yet we only look at the problem. We ignore our *surroundings*. We ignore the solution that is right in front of us the whole time." Submit at the **lantern**, 4 digits, in the order **Blue / Pink / Yellow / Red**.
- **Setup:** four corals:
  - pink coral fan on the north wall
  - red coral floating halfway up, near the south-west corner
  - blue tube coral on the floor against the east wall
  - yellow coral on the floor towards the south wall
  - scattered prismarine blocks and slabs around the room
- **Solution:** the prismarine pieces near each coral line up into a digit: Blue 7, Pink 8, Yellow 0, Red 9. The user worked these out; the yellow one was hard to read.
- **Wrong guesses:** 4231 and 1324. These order the corals by position.

### Room 3: flower garden (probably the green room): `O R R P B G Y O R O Y O W`

- **Hint:** "We sometimes can become so absorbed in a new problem that we forget that which we learned before. So once again, we can't find the solution."
- **Signs:**
  - "R→R O→O etc. No diagonals."
  - "R→O→Y→G→B→P→R (also works in reverse)"
  - "W→R W→O W→Y W→G W→B W→P (also works in reverse)"
  - "Using the fastest route, recreate the route by clicking each color of each flower in the path (From start-end)."
  - A row of seven buttons, one per colour (R O Y G B P W), then "Click → to check result".
- **Rules:** move between flowers that share a side. A move is allowed to the same colour, to a neighbouring colour on the loop R-O-Y-G-B-P-R, or to or from white. "Green" means the brown-green bushes. "Purple" means the pink alliums and lilacs.
- **Setup:** a 9 × 9 flower floor inside a water ring. Start is a glowstone below the middle of the bottom row, End a glowstone above the middle of the top row. There are 6 holes in the floor, and a floating block with a flower hangs above each one. Three more floating flowers sit over holes outside the water ring: red on the left, blue and orange on the right. Those three are decoys.
- **Solution:** each floating flower counts as filling the hole below it. That's the "learned before": perspective. Without them there is no route at all. With them there is exactly one shortest route, 13 flowers long. Press the buttons for **Orange, Red, Red, Purple, Blue, Green, Yellow, Orange, Red, Orange, Yellow, Orange, White**, then the check button. Worked out with `tools/flower_route.py`, which holds the grid as read from a screenshot.
- **The grid.** End is at the top, Start at the bottom. Lowercase letters are the floating flowers.

  ```
  B R B O W B P P P
  G b o y B P R Y R
  B Y r P Y O O O R
  G P O Y R O Y O G
  Y R O G G B O Y B
  Y B P B p Y P P R
  G Y W O R B P Y O
  B P B Y R P R y B
  O W B W O W B B P
  ```

### Room 4: yellow room: `bluepurpurbluewet`

- **Hint:** "Even after learning so much, and accomplishing things our previous self could not have done, still we find that we can only see the problem in front of us. We refuse to see outside of the box, and so we fail to solve the problem."
- **Setup:** a yellow room with a yellow-glass box in the middle. The walls are covered in glowstone and arrow blocks, plus many single blocks (wools, ores, chests and so on). There are four numbered redstone lamps: 2, 3 and 4 are on the floor with the key, and 1 is elsewhere, up to the right. You submit by clicking a lamp and typing in chat.
- **Key (on the floor):** "[Lime Wool] + [Jack o'Lantern] = Limejack", "[Yellow block] + [Red Wool] = Yelloured", "1 + 2 + 3 + 4 = ???". "Follow the arrows from each lamp to get that number's answer."
- **Rule:** take the first word of each target block's name, join them in lamp order, all lowercase.
- **Targets:**
  - lamp 1: Blue Wool
  - lamp 2: **Purpur**, a purpur brick in the ceiling of the purple room (the first room), seen "outside the box". No arrow next to lamp 2 leads to it; the user spotted it from the hint.
  - lamp 3: Blue Wool (the same block as lamp 1)
  - lamp 4: Wet Sponge
- **Wrong guesses:** none. The first guess worked.

### Room 5: orange room: NOT SOLVED YET (stuck, 2026-12-23)

- **Hint:** "Stand on the light and face the end. Then the answer shall be revealed." Also: "It's easy to get caught up in what we think the answer *should* be, that we completely ignore the possibility that we are wrong. We refuse to accept what the answer *could be*, so we fail. Until we accept there may be different solutions." Submit by clicking the lamp.
- **Setup:**
  - terracotta pillars with lanterns on top, and item frames holding **end stone** or **orange terracotta**
  - one gold pressure plate (Light Weighted Pressure Plate), facing the glass
  - two pillars with no lantern: one can be stood on, the other can't be reached
  - the redstone lamp for submitting
  - the map's End signs, seen through the orange glass in the middle of the cube, with the blue room behind them
- **End signs:** "But still we learn. We may get it right away, or after the longest time. We improve. We find a better way. This may have been easy or hard for you, either way congratulations." / "Perspective", "The End" (upside down), "by: Sullus", "[Finish psp]", "Well done!" (upside down) / "Scripting: Rmanimal, TheHexer" / "Testing: pickles, Fire".
- **Wrong guesses:**
  - every number from 1 to 12
  - 9087, 7809
  - well done, well done!, the end, finish psp, sullus, congratulations, perspective, end, end stone
  - possibly also could be, wrong, maybe (not confirmed)
- **Floating name tags (found 2026-12-23):** far off behind the orange glass, faint name tags float at different distances. Zoomed in, each is a single capital letter, only **A** or **B**. One screenshot (spot not recorded) showed 13: 6 B's, mostly in the upper part, and 7 A's, mostly lower. Name tags always face the player, so only their positions relative to each other change as you move. Most likely they line up into a row or shape when seen from the plate. Leading idea: a **Baconian cipher** (each letter is a group of 5 A's and B's). 13 isn't a multiple of 5, so some tags may have been out of view.
- **From the plate, facing the End signs (screenshot 2026-12-23):** a lantern pillar right in front blocks the signs, and its item frame, holding **end stone**, sits exactly on the crosshair. Every other frame in view holds orange terracotta (3 on the near-left pillar, 4 on the near-right one). So "face the end" may mean the end-stone frame itself. A small sign by the lamp reads something like "…a hint / …r answer / …k lamp" (cut off). Other faint floating names on the right are just other players' name tags.
- **Ideas not yet checked:**
  - whether the plate runs a script when you face exactly north, east, south or west
  - the frames as a pattern of end stone and terracotta
  - an earlier room's answer ("different solutions")

## Patterns so far

Every room so far uses the same idea: things that look random only make sense from one viewpoint, or once floating pieces are counted where they appear to be. Look for the viewpoint (a marked spot, stairs, end rods) before trying to decode anything. The hints build on each other ("we forget that which we learned before").

For screenshots of a grid on the floor: the holes are exactly one block each, so line the grid up with them. Then check that flowers plus holes add up to a full grid.
