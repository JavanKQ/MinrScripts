# Vanta cave maze v2 (the Hollow and its veins): seed `hollow-10`

Times assume **sprint-jumping at 7.1 blocks a second**, climbing at 2.5, 1.0 s to look around at each corridor junction, and walking across the Hollow 1.35x the straight line. Targets for a player with a perfect memory: 3 h (stretch 1), 5 h (stretch 2).

| | Stretch 1 | Stretch 2 |
|---|---|---|
| Plan (blocks, x by z) | 371 x 334 | 349 x 362 |
| Regions of the Hollow | 12 | 14 |
| Veins (on the route) | 18 (6) | 21 (7) |
| Vein styles | 7 crawl, 10 grid, 1 shafts | 10 crawl, 8 grid, 3 shafts |
| Vein corridor cells | 2,743 | 3,575 |
| One-way ledges | 3 | 4 |
| Veins overlapping in the plan | 0 | 0 |
| **Correct route** (knowing the way) | 7.6 min | 8.9 min |
| Decisions on the route (of which mislead) | 74 (29) | 93 (65) |
| **Perfect memory** (mapper bot) | 4.7 h | 5.6 h |
| **Realistic player** (explorer bot, forgets after 60 min) | 4.3 h | 4.8 h |
| Explorer finished within 60 h | 100% | 100% |
| Big wrong choices per mapper run (vein, exit, ledge) | 4 | 5 |
| **Cost of a big wrong choice** (median / mean / worst) | 36 / 49 / 131 min | 21 / 32 / 71 min |
| Wrong turns in corridors per mapper run | 20 | 33 |
| Cost of a corridor wrong turn (median / mean) | 0.5 / 4.0 min | 0.2 / 5.1 min |

The cost of a wrong choice is the mapper's time from leaving the correct route until it is further along the route than where it left. It includes everything explored on the way, so it's what a careful player loses, not a player who already knows.

## The collapse

- **Stretch 1:** V5 collapses. On the correct route you enter it at 73% of the route's time and leave it at 84%. From the reset trigger to its far exit takes 6.4 min for a player who knows the way; a clock of **8.5 min** (1.3x) fits a learned route and not exploring. Nothing after it can be reached another way. Viewpoint: R6, where the collapse zone should be visible early. Chute: one-way from R7 back to R8, near the trigger.
- **Stretch 2:** V5 collapses. On the correct route you enter it at 61% of the route's time and leave it at 70%. From the reset trigger to its far exit takes 6.3 min for a player who knows the way; a clock of **8.5 min** (1.3x) fits a learned route and not exploring. Nothing after it can be reached another way. Viewpoint: R8, where the collapse zone should be visible early. Chute: one-way from R6 back to R12, near the trigger.

## Set pieces

- Stretch 1, V2 (crawl): shifting wall (on the route, vein 2).
- Stretch 1, V3 (grid): teleport 1 (on the route, vein 3).
- Stretch 1, V5 (crawl): collapse (on the route, vein 5).
- Stretch 1, lookalike landings (a wrong exit built to look like the correct one's landing): V2 x2, V3 x3, V3 x4, V4 x2, V5 x2.
- Stretch 2, V4 (grid): teleport 2, shifting wall (on the route, vein 4).
- Stretch 2, V5 (shafts): collapse (on the route, vein 5).
- Stretch 2, V10 (crawl): shifting wall (off the route).
- Stretch 2, lookalike landings (a wrong exit built to look like the correct one's landing): V2 x2, V3 x2, V4 x2, V4 x3, V5 x2, V5 x3, V7 x2, V7 x4.

## Stretch 1 route

- Start in R8 (the entrance). The reset trigger for the collapse is also in R8.
- **1.** (0.1 min) In R8, enter **V1** (grid) by its lit, inviting mouth. Inside: 30 cells, 4 level changes.
  - Leave V1 by exit x1 into R6 (a one-way drop).
- **2.** (1.6 min) In R6, enter **V2** (crawl, shifting wall) by its lit, inviting mouth. Inside: 33 cells, 2 level changes.
  - Leave V2 by exit x1 into R12 (a one-way drop).
- **3.** (3.2 min) In R12, enter **V3** (grid, teleport 1) by its hidden, low mouth. Inside: 14 cells, 2 level changes.
  - Leave V3 by exit x1 into R10 (two-way).
- **4.** (4.5 min) In R10, enter **V4** (grid) by its hidden, low mouth. Inside: 13 cells, 0 level changes.
  - Leave V4 by exit x1 into R7 (two-way).
- **5.** (5.4 min) In R7, enter **V5** (crawl, collapse) by its hidden, low mouth. Inside: 31 cells, 4 level changes.
  - Leave V5 by exit x1 into R11 (a one-way drop).
- **6.** (6.6 min) In R11, enter **V6** (grid) by its hidden, low mouth. Inside: 21 cells, 2 level changes.
  - Leave V6 by exit x1 into R9 (a one-way drop).
- Finish in R9 after 7.6 min.

## Stretch 2 route

- Start in R12 (the entrance). The reset trigger for the collapse is also in R12.
- **1.** (0.1 min) In R12, enter **V1** (crawl) by its hidden, low mouth. Inside: 33 cells, 6 level changes.
  - Leave V1 by exit x1 into R11 (two-way).
- **2.** (1.3 min) In R11, enter **V2** (grid) by its hidden, low mouth. Inside: 18 cells, 3 level changes.
  - Leave V2 by exit x1 into R14 (two-way).
- **3.** (2.6 min) In R14, enter **V3** (grid) by its lit, inviting mouth. Inside: 27 cells, 2 level changes.
  - Leave V3 by exit x1 into R8 (a one-way drop).
- **4.** (4.0 min) In R8, enter **V4** (grid, teleport 2, shifting wall) by its hidden, low mouth. Inside: 31 cells, 2 level changes.
  - Leave V4 by exit x1 into R6 (a one-way drop).
- **5.** (5.2 min) In R6, enter **V5** (shafts, collapse) by its hidden, low mouth. Inside: 29 cells, 5 level changes.
  - Leave V5 by exit x1 into R4 (two-way).
- **6.** (6.4 min) In R4, enter **V6** (crawl) by its hidden, low mouth. Inside: 25 cells, 3 level changes.
  - Leave V6 by exit x1 into R3 (two-way).
- **7.** (7.5 min) In R3, enter **V20** (crawl) by its lit, inviting mouth. Inside: 16 cells, 3 level changes.
  - Leave V20 by exit x3 into R9 (a one-way drop).
- **8.** (8.1 min) In R9, enter **V7** (crawl) by its lit, inviting mouth. Inside: 21 cells, 3 level changes.
  - Leave V7 by exit x1 into R1 (a one-way drop).
- Finish in R1 after 8.9 min.

## Stretch 1 veins

| Vein | Style | Size (x, y, z) | Plan x, z, y | Cells | Mouths | Tags |
|---|---|---|---|---|---|---|
| V1 | grid | 51 x 31 x 51 | 6, 173, 1 | 77 | in ⇄R8; x1 ↓R6 |  |
| V2 | crawl | 47 x 22 x 47 | 294, 95, 1 | 247 | in ⇄R6; x1 ↓R12; x2 ⇄R3 | shifting wall |
| V3 | grid | 51 x 31 x 51 | 111, 137, 43 | 76 | in ⇄R12; x1 ⇄R10; x2 ↓R8; x3 ↓R6; x4 ↓R2 | teleport 1 |
| V4 | grid | 51 x 31 x 51 | 234, 263, 3 | 91 | in ⇄R10; x1 ⇄R7; x2 ↓R12; x3 ↓R6 |  |
| V5 | crawl | 47 x 22 x 47 | 242, 96, 1 | 246 | in ⇄R7; x1 ↓R11; x2 ⇄R4; x3 ↓R2; x4 ↓R3 | collapse |
| V6 | grid | 51 x 31 x 51 | 161, 173, 1 | 85 | in ⇄R11; x1 ↓R9; x2 ↓R5 |  |
| V7 | crawl | 47 x 22 x 47 | 158, 6, 1 | 268 | in ⇄R4; x1 ↓R6; x2 ↓R1; x3 ↓R3 |  |
| V8 | grid | 51 x 31 x 51 | 172, 277, 2 | 91 | in ⇄R5; x1 ⇄R11 |  |
| V9 | crawl | 47 x 22 x 47 | 166, 58, 0 | 255 | in ⇄R2; x1 ↓R8; x2 ⇄R6; x3 ⇄R3 |  |
| V10 | shafts | 32 x 38 x 32 | 21, 118, 2 | 119 | in ⇄R1; x1 ↓R8; x2 ↓R2 |  |
| V11 | crawl | 47 x 22 x 47 | 106, 32, 4 | 261 | in ⇄R3; x1 ↓R8; x2 ⇄R2; x3 ↓R1 |  |
| V12 | crawl | 47 x 22 x 47 | 24, 229, 3 | 241 | in ⇄R8; x1 ↓R8 |  |
| V13 | crawl | 47 x 22 x 47 | 58, 121, 3 | 258 | in ⇄R6; x1 ↓R8; x2 ↓R1; x3 ↓R3 |  |
| V14 | grid | 51 x 31 x 51 | 110, 84, 0 | 89 | in ⇄R12; x1 ↓R8; x2 ↓R6; x3 ↓R3; x4 ↓R2 |  |
| V15 | grid | 51 x 31 x 51 | 76, 261, 1 | 86 | in ⇄R10; x1 ↓R12; x2 ↓R6; x3 ↓R8; x4 ↓R2 |  |
| V16 | grid | 51 x 31 x 51 | 186, 110, 4 | 83 | in ⇄R7; x1 ↓R12; x2 ↓R3; x3 ↓R6 |  |
| V17 | grid | 51 x 31 x 51 | 314, 179, 4 | 84 | in ⇄R11; x1 ⇄R5 |  |
| V18 | grid | 51 x 31 x 51 | 258, 148, 2 | 86 | in ⇄R11; x1 ↓R5 |  |

## Stretch 2 veins

| Vein | Style | Size (x, y, z) | Plan x, z, y | Cells | Mouths | Tags |
|---|---|---|---|---|---|---|
| V1 | crawl | 47 x 22 x 47 | 203, 128, 1 | 256 | in ⇄R12; x1 ⇄R11 |  |
| V2 | grid | 51 x 31 x 51 | 137, 130, 43 | 78 | in ⇄R11; x1 ⇄R14; x2 ↓R12; x3 ↓R10 |  |
| V3 | grid | 51 x 31 x 51 | 270, 192, 35 | 84 | in ⇄R14; x1 ↓R8; x2 ↓R10 |  |
| V4 | grid | 51 x 31 x 51 | 276, 73, 0 | 88 | in ⇄R8; x1 ↓R6; x2 ⇄R5; x3 ↓R12; x4 ↓R11 | teleport 2, shifting wall |
| V5 | shafts | 32 x 38 x 32 | 164, 28, 0 | 114 | in ⇄R6; x1 ⇄R4; x2 ↓R5; x3 ↓R8 | collapse |
| V6 | crawl | 47 x 22 x 47 | 32, 87, 4 | 259 | in ⇄R4; x1 ⇄R3; x2 ⇄R7 |  |
| V7 | crawl | 47 x 22 x 47 | 58, 96, 51 | 240 | in ⇄R3; x1 ↓R1; x2 ↓R7; x3 ⇄R9; x4 ↓R4 |  |
| V8 | grid | 51 x 31 x 51 | 147, 140, 0 | 81 | in ⇄R5; x1 ↓R11; x2 ↓R13; x3 ⇄R8 |  |
| V9 | grid | 51 x 31 x 51 | 74, 30, 3 | 87 | in ⇄R2; x1 ↓R4; x2 ⇄R3; x3 ↓R7 |  |
| V10 | crawl | 47 x 22 x 47 | 132, 197, 1 | 252 | in ⇄R13; x1 ↓R12; x2 ⇄R10; x3 ⇄R11 | shifting wall |
| V11 | crawl | 47 x 22 x 47 | 6, 86, 53 | 251 | in ⇄R9; x1 ↓R7; x2 ⇄R2; x3 ↓R3 |  |
| V12 | grid | 51 x 31 x 51 | 162, 305, 4 | 83 | in ⇄R10; x1 ↓R12; x2 ⇄R11; x3 ↓R13 |  |
| V13 | shafts | 32 x 38 x 32 | 109, 160, 1 | 119 | in ⇄R7; x1 ⇄R4 |  |
| V14 | crawl | 47 x 22 x 47 | 296, 129, 1 | 251 | in ⇄R12; x1 ↓R12 |  |
| V15 | shafts | 32 x 38 x 32 | 143, 103, 3 | 118 | in ⇄R11; x1 ↓R12; x2 ↓R10 |  |
| V16 | grid | 51 x 31 x 51 | 156, 249, 3 | 86 | in ⇄R14; x1 ↓R10; x2 ↓R11; x3 ↓R12 |  |
| V17 | grid | 51 x 31 x 51 | 180, 65, 4 | 95 | in ⇄R8; x1 ↓R12; x2 ↓R10; x3 ⇄R5 |  |
| V18 | crawl | 47 x 22 x 47 | 242, 21, 4 | 260 | in ⇄R6; x1 ↓R5; x2 ↓R8 |  |
| V19 | crawl | 47 x 22 x 47 | 57, 139, 0 | 260 | in ⇄R4; x1 ⇄R7 |  |
| V20 | crawl | 47 x 22 x 47 | 84, 87, 0 | 259 | in ⇄R3; x1 ↓R4; x2 ↓R7; x3 ↓R9 |  |
| V21 | crawl | 47 x 22 x 47 | 184, 196, 0 | 254 | in ⇄R11; x1 ↓R12; x2 ⇄R10; x3 ↓R13 |  |

WorldEdit checklists: stretch 1 2,699 edits, stretch 2 3,449 edits (veins only; the Hollow is shaped by hand).

## Candidates tried

| Seed | Score | Mapper h (1 / 2) | Explorer h (1 / 2) | Big wrong choice, median min (1 / 2) |
|---|---|---|---|---|
| `hollow-10` | 3.03 | 4.7 / 5.6 | 4.3 / 4.8 | 36 / 21 |
| `hollow-14` | 2.79 | 4.0 / 4.8 | 3.7 / 4.8 | 11 / 29 |
| `hollow-7` | 2.65 | 2.9 / 5.4 | 2.9 / 4.2 | 17 / 16 |
| `hollow-11` | 2.57 | 4.0 / 3.8 | 4.0 / 4.4 | 11 / 14 |
| `hollow-13` | 1.56 | 4.3 / 6.1 | 4.1 / 5.6 | 58 / 15 |
| `hollow-16` | 1.47 | 3.6 / 5.7 | 4.1 / 4.8 | 29 / 33 |
| `hollow-12` | 1.46 | 3.8 / 5.4 | 4.7 / 4.5 | 57 / 13 |
| `hollow-9` | 1.44 | 3.9 / 4.9 | 2.9 / 4.7 | 25 / 35 |
| `hollow-4` | 1.39 | 3.9 / 4.6 | 3.5 / 3.9 | 13 / 17 |
| `hollow-8` | 1.38 | 3.1 / 5.6 | 3.3 / 4.0 | 57 / 19 |
| `hollow-1` | 1.37 | 3.5 / 4.8 | 3.5 / 4.5 | 42 / 22 |
| `hollow-5` | 1.37 | 4.6 / 4.2 | 4.4 / 3.9 | 21 / 27 |
| `hollow-15` | 1.33 | 3.9 / 4.3 | 3.8 / 4.4 | 11 / 15 |
| `hollow-3` | 1.29 | 3.1 / 4.8 | 2.7 / 4.1 | 40 / 18 |
| `hollow-6` | 1.22 | 4.8 / 3.2 | 4.6 / 4.0 | 42 / 10 |
| `hollow-2` | 1.16 | 3.6 / 3.7 | 3.5 / 4.2 | 7 / 13 |
