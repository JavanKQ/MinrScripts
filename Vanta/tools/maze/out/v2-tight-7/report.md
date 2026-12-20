# Vanta cave maze v2 (the Hollow and its veins): seed `tight-7`

Times assume **sprint-jumping at 7.1 blocks a second**, climbing at 2.5, 1.0 s to look around at each corridor junction, and walking across the Hollow 1.35x the straight line. Targets for a player with a perfect memory: 3 h (stretch 1), 5 h (stretch 2).

| | Stretch 1 | Stretch 2 |
|---|---|---|
| Plan (blocks, x by z) | 361 x 362 | 366 x 421 |
| Regions of the Hollow | 18 | 21 |
| Veins (on the route) | 26 (8) | 30 (9) |
| Vein styles | 8 crawl, 15 grid, 3 shafts | 8 crawl, 15 grid, 7 shafts |
| Vein corridor cells | 3,676 | 4,142 |
| One-way ledges | 3 | 4 |
| Veins overlapping in the plan | 0 | 0 |
| **Correct route** (knowing the way) | 7.4 min | 7.9 min |
| Decisions on the route (of which mislead) | 85 (43) | 92 (66) |
| **Perfect memory** (mapper bot) | 6.3 h | 6.3 h |
| **Realistic player** (explorer bot, forgets after 60 min) | 6.0 h | 6.6 h |
| Explorer finished within 60 h | 100% | 100% |
| Big wrong choices per mapper run (vein, exit, ledge) | 4 | 7 |
| **Cost of a big wrong choice** (median / mean / worst) | 15 / 43 / 156 min | 13 / 35 / 112 min |
| Wrong turns in corridors per mapper run | 32 | 43 |
| Cost of a corridor wrong turn (median / mean) | 0.4 / 6.3 min | 0.3 / 2.9 min |

The cost of a wrong choice is the mapper's time from leaving the correct route until it is further along the route than where it left. It includes everything explored on the way, so it's what a careful player loses, not a player who already knows.

## The collapse

- **Stretch 1:** V6 collapses. On the correct route you enter it at 63% of the route's time and leave it at 77%. From the reset trigger to its far exit takes 5.6 min for a player who knows the way; a clock of **7.5 min** (1.3x) fits a learned route and not exploring. Nothing after it can be reached another way. Viewpoint: R3, where the collapse zone should be visible early. Chute: one-way from R2 back to R16, near the trigger.
- **Stretch 2:** V7 collapses. On the correct route you enter it at 68% of the route's time and leave it at 74%. From the reset trigger to its far exit takes 5.8 min for a player who knows the way; a clock of **8.0 min** (1.3x) fits a learned route and not exploring. Nothing after it can be reached another way. Viewpoint: R14, where the collapse zone should be visible early. Chute: one-way from R8 back to R19, near the trigger.

## Set pieces

- Stretch 1, V4 (grid): teleport 1 (on the route, vein 4).
- Stretch 1, V6 (grid): collapse (on the route, vein 6).
- Stretch 1, V25 (grid): shifting wall (off the route).
- Stretch 1, lookalike landings (a wrong exit built to look like the correct one's landing): V1 x2, V5 x2, V6 x2.
- Stretch 2, V5 (grid): teleport 2, shifting wall (on the route, vein 5).
- Stretch 2, V7 (shafts): collapse (on the route, vein 7).
- Stretch 2, V8 (crawl): shifting wall (on the route, vein 8).
- Stretch 2, lookalike landings (a wrong exit built to look like the correct one's landing): V5 x2, V6 x2, V8 x2, V9 x2.

## Stretch 1 route

- Start in R16 (the entrance). The reset trigger for the collapse is also in R16.
- **1.** (0.1 min) In R16, enter **V1** (grid) by its lit, inviting mouth. Inside: 31 cells, 5 level changes.
  - Leave V1 by exit x1 into R10 (two-way).
- **2.** (1.3 min) In R10, enter **V2** (crawl) by its lit, inviting mouth. Inside: 23 cells, 2 level changes.
  - Leave V2 by exit x1 into R11 (a one-way drop).
- **3.** (2.0 min) In R11, enter **V3** (grid) by its lit, inviting mouth. Inside: 30 cells, 5 level changes.
  - Leave V3 by exit x1 into R3 (a one-way drop).
- **4.** (3.2 min) In R3, enter **V4** (grid, teleport 1) by its lit, inviting mouth. Inside: 18 cells, 4 level changes.
  - Leave V4 by exit x1 into R6 (two-way).
- **5.** (4.0 min) In R6, enter **V5** (crawl) by its hidden, low mouth. Inside: 22 cells, 0 level changes.
  - Leave V5 by exit x1 into R2 (a one-way drop).
- **6.** (4.6 min) In R2, enter **V6** (grid, collapse) by its hidden, low mouth. Inside: 31 cells, 4 level changes.
  - Leave V6 by exit x1 into R4 (two-way).
- **7.** (5.8 min) In R4, enter **V7** (grid) by its hidden, low mouth. Inside: 17 cells, 2 level changes.
  - Leave V7 by exit x1 into R8 (a one-way drop).
- **8.** (6.6 min) In R8, enter **V8** (shafts) by its hidden, low mouth. Inside: 16 cells, 6 level changes.
  - Leave V8 by exit x1 into R7 (a one-way drop).
- Finish in R7 after 7.4 min.

## Stretch 2 route

- Start in R19 (the entrance). The reset trigger for the collapse is also in R19.
- **1.** (0.2 min) In R19, enter **V1** (shafts) by its hidden, low mouth. Inside: 25 cells, 10 level changes.
  - Leave V1 by exit x1 into R20 (a one-way drop).
- **2.** (1.2 min) In R20, enter **V2** (grid) by its lit, inviting mouth. Inside: 12 cells, 1 level changes.
  - Leave V2 by exit x1 into R21 (two-way).
- **3.** (1.8 min) In R21, enter **V3** (crawl) by its hidden, low mouth. Inside: 32 cells, 2 level changes.
  - Leave V3 by exit x1 into R17 (two-way).
- **4.** (2.6 min) In R17, enter **V4** (grid) by its lit, inviting mouth. Inside: 29 cells, 3 level changes.
  - Leave V4 by exit x1 into R15 (a one-way drop).
- **5.** (3.7 min) In R15, enter **V5** (grid, teleport 2, shifting wall) by its hidden, low mouth. Inside: 19 cells, 4 level changes.
  - Leave V5 by exit x1 into R14 (two-way).
- **6.** (4.7 min) In R14, enter **V6** (grid) by its hidden, low mouth. Inside: 12 cells, 1 level changes.
  - Leave V6 by exit x1 into R8 (a one-way drop).
- **7.** (5.3 min) In R8, enter **V7** (shafts, collapse) by its hidden, low mouth. Inside: 12 cells, 4 level changes.
  - Leave V7 by exit x1 into R11 (a one-way drop).
- **8.** (5.9 min) In R11, enter **V8** (crawl, shifting wall) by its hidden, low mouth. Inside: 35 cells, 3 level changes.
  - Leave V8 by exit x1 into R5 (a one-way drop).
- **9.** (7.2 min) In R5, enter **V9** (grid) by its hidden, low mouth. Inside: 18 cells, 3 level changes.
  - Leave V9 by exit x1 into R3 (two-way).
- Finish in R3 after 7.9 min.

## Stretch 1 veins

| Vein | Style | Size (x, y, z) | Plan x, z, y | Cells | Mouths | Tags |
|---|---|---|---|---|---|---|
| V1 | grid | 51 x 31 x 51 | 60, 248, 0 | 91 | in ⇄R16; x1 ⇄R10; x2 ↓R14; x3 ⇄R13 |  |
| V2 | crawl | 47 x 22 x 47 | 131, 183, 0 | 246 | in ⇄R10; x1 ↓R11; x2 ↓R14 |  |
| V3 | grid | 51 x 31 x 51 | 186, 121, 0 | 82 | in ⇄R11; x1 ↓R3 |  |
| V4 | grid | 51 x 31 x 51 | 124, 65, 0 | 78 | in ⇄R3; x1 ⇄R6 | teleport 1 |
| V5 | crawl | 47 x 22 x 47 | 66, 10, 0 | 258 | in ⇄R6; x1 ↓R2; x2 ⇄R1 |  |
| V6 | grid | 51 x 31 x 51 | 185, 5, 0 | 80 | in ⇄R2; x1 ⇄R4; x2 ↓R3 | collapse |
| V7 | grid | 51 x 31 x 51 | 244, 66, 0 | 88 | in ⇄R4; x1 ↓R8 |  |
| V8 | shafts | 32 x 38 x 32 | 189, 133, 34 | 113 | in ⇄R8; x1 ↓R7 |  |
| V9 | crawl | 47 x 22 x 47 | 6, 68, 0 | 267 | in ⇄R1; x1 ↓R5; x2 ↓R6 |  |
| V10 | crawl | 47 x 22 x 47 | 307, 122, 0 | 270 | in ⇄R9; x1 ↓R12; x2 ⇄R8 |  |
| V11 | crawl | 47 x 22 x 47 | 9, 190, 0 | 248 | in ⇄R5; x1 ↓R13; x2 ⇄R10 |  |
| V12 | shafts | 32 x 38 x 32 | 324, 132, 25 | 110 | in ⇄R12; x1 ⇄R9; x2 ⇄R8 |  |
| V13 | grid | 51 x 31 x 51 | 61, 250, 34 | 87 | in ⇄R13; x1 ↓R14; x2 ↓R16 |  |
| V14 | shafts | 32 x 38 x 32 | 123, 321, 0 | 120 | in ⇄R14; x1 ↓R17; x2 ↓R16 |  |
| V15 | grid | 51 x 31 x 51 | 245, 308, 0 | 87 | in ⇄R15; x1 ↓R17; x2 ↓R18 |  |
| V16 | grid | 51 x 31 x 51 | 126, 306, 41 | 95 | in ⇄R17; x1 ⇄R14; x2 ↓R16 |  |
| V17 | grid | 51 x 31 x 51 | 248, 309, 34 | 89 | in ⇄R18; x1 ↓R17; x2 ↓R15 |  |
| V18 | grid | 51 x 31 x 51 | 4, 306, 0 | 83 | in ⇄R16; x1 ↓R13 |  |
| V19 | crawl | 47 x 22 x 47 | 6, 187, 25 | 255 | in ⇄R10; x1 ↓R13; x2 ⇄R5 |  |
| V20 | grid | 51 x 31 x 51 | 185, 246, 0 | 91 | in ⇄R11; x1 ↓R17; x2 ↓R15; x3 ↓R14 |  |
| V21 | crawl | 47 x 22 x 47 | 186, 8, 34 | 250 | in ⇄R3; x1 ↓R3 |  |
| V22 | crawl | 47 x 22 x 47 | 60, 122, 0 | 250 | in ⇄R6; x1 ↓R10; x2 ↓R5 |  |
| V23 | grid | 51 x 31 x 51 | 61, 3, 25 | 79 | in ⇄R2; x1 ↓R6; x2 ↓R1 |  |
| V24 | grid | 51 x 31 x 51 | 245, 62, 34 | 84 | in ⇄R4; x1 ⇄R4 |  |
| V25 | grid | 51 x 31 x 51 | 243, 186, 0 | 85 | in ⇄R8; x1 ↓R12 | shifting wall |
| V26 | grid | 51 x 31 x 51 | 185, 243, 34 | 90 | in ⇄R17; x1 ↓R14 |  |

## Stretch 2 veins

| Vein | Style | Size (x, y, z) | Plan x, z, y | Cells | Mouths | Tags |
|---|---|---|---|---|---|---|
| V1 | shafts | 32 x 38 x 32 | 72, 372, 0 | 121 | in ⇄R19; x1 ↓R20 |  |
| V2 | grid | 51 x 31 x 51 | 188, 367, 0 | 86 | in ⇄R20; x1 ⇄R21 |  |
| V3 | crawl | 47 x 22 x 47 | 251, 310, 0 | 253 | in ⇄R21; x1 ⇄R17 |  |
| V4 | grid | 51 x 31 x 51 | 188, 251, 0 | 87 | in ⇄R17; x1 ↓R15 |  |
| V5 | grid | 51 x 31 x 51 | 186, 251, 34 | 91 | in ⇄R15; x1 ⇄R14; x2 ↓R17 | teleport 2, shifting wall |
| V6 | grid | 51 x 31 x 51 | 129, 193, 0 | 83 | in ⇄R14; x1 ↓R8; x2 ↓R10 |  |
| V7 | shafts | 32 x 38 x 32 | 194, 150, 0 | 109 | in ⇄R8; x1 ↓R11 | collapse |
| V8 | crawl | 47 x 22 x 47 | 191, 131, 41 | 264 | in ⇄R11; x1 ↓R5; x2 ↓R9 | shifting wall |
| V9 | grid | 51 x 31 x 51 | 248, 68, 0 | 74 | in ⇄R5; x1 ⇄R3; x2 ⇄R6 |  |
| V10 | shafts | 32 x 38 x 32 | 23, 85, 0 | 102 | in ⇄R2; x1 ↓R4; x2 ⇄R7 |  |
| V11 | grid | 51 x 31 x 51 | 126, 68, 0 | 83 | in ⇄R1; x1 ⇄R5 |  |
| V12 | grid | 51 x 31 x 51 | 7, 67, 41 | 90 | in ⇄R4; x1 ↓R2; x2 ⇄R7 |  |
| V13 | grid | 51 x 31 x 51 | 249, 68, 34 | 84 | in ⇄R6; x1 ↓R9; x2 ↓R5 |  |
| V14 | grid | 51 x 31 x 51 | 10, 189, 0 | 91 | in ⇄R7; x1 ↓R13; x2 ↓R10 |  |
| V15 | grid | 51 x 31 x 51 | 249, 195, 0 | 85 | in ⇄R9; x1 ⇄R11 |  |
| V16 | crawl | 47 x 22 x 47 | 71, 253, 0 | 249 | in ⇄R10; x1 ↓R13; x2 ↓R16; x3 ⇄R14 |  |
| V17 | crawl | 47 x 22 x 47 | 308, 253, 0 | 267 | in ⇄R12; x1 ⇄R18; x2 ⇄R15 |  |
| V18 | crawl | 47 x 22 x 47 | 11, 313, 0 | 252 | in ⇄R13; x1 ↓R19 |  |
| V19 | grid | 51 x 31 x 51 | 127, 310, 0 | 84 | in ⇄R16; x1 ↓R20; x2 ⇄R14 |  |
| V20 | shafts | 32 x 38 x 32 | 321, 263, 25 | 111 | in ⇄R18; x1 ↓R12; x2 ↓R15 |  |
| V21 | shafts | 32 x 38 x 32 | 3, 325, 25 | 118 | in ⇄R19; x1 ↓R13 |  |
| V22 | crawl | 47 x 22 x 47 | 68, 372, 41 | 258 | in ⇄R20; x1 ↓R19 |  |
| V23 | shafts | 32 x 38 x 32 | 189, 384, 34 | 118 | in ⇄R21; x1 ↓R20 |  |
| V24 | grid | 51 x 31 x 51 | 123, 308, 34 | 93 | in ⇄R17; x1 ↓R20 |  |
| V25 | crawl | 47 x 22 x 47 | 249, 314, 25 | 254 | in ⇄R15; x1 ↓R17; x2 ↓R18; x3 ↓R21 |  |
| V26 | grid | 51 x 31 x 51 | 66, 251, 25 | 83 | in ⇄R14; x1 ↓R13; x2 ↓R16; x3 ⇄R10 |  |
| V27 | grid | 51 x 31 x 51 | 67, 128, 0 | 89 | in ⇄R8; x1 ↓R10; x2 ↓R4; x3 ⇄R7 |  |
| V28 | shafts | 32 x 38 x 32 | 257, 201, 34 | 109 | in ⇄R11; x1 ↓R9 |  |
| V29 | grid | 51 x 31 x 51 | 189, 6, 0 | 87 | in ⇄R5; x1 ↓R1 |  |
| V30 | crawl | 47 x 22 x 47 | 70, 132, 34 | 267 | in ⇄R8; x1 ↓R10; x2 ⇄R7 |  |

WorldEdit build plan (build/stretchN.txt): stretch 1 3,979 edits, stretch 2 4,713 edits (veins and tunnels exact, caverns roughed out).

## Candidates tried

| Seed | Score | Mapper h (1 / 2) | Explorer h (1 / 2) | Big wrong choice, median min (1 / 2) |
|---|---|---|---|---|
| `tight-7` | 3.11 | 6.3 / 6.3 | 6.0 / 6.6 | 15 / 13 |
| `tight-16` | 3.11 | 4.8 / 7.1 | 4.6 / 6.8 | 37 / 10 |
| `tight-8` | 3.10 | 5.5 / 6.6 | 5.0 / 5.9 | 49 / 10 |
| `tight-1` | 3.06 | 5.0 / 7.6 | 5.7 / 6.5 | 8 / 25 |
| `tight-13` | 3.04 | 4.8 / 6.5 | 4.3 / 6.3 | 7 / 26 |
| `tight-3` | 3.04 | 4.2 / 6.3 | 4.4 / 6.2 | 9 / 21 |
| `tight-9` | 3.03 | 4.9 / 6.0 | 4.9 / 5.8 | 11 / 16 |
| `tight-11` | 2.97 | 3.9 / 6.2 | 4.0 / 5.6 | 17 / 8 |
| `tight-12` | 2.90 | 4.8 / 6.9 | 4.2 / 5.1 | 0 / 23 |
| `tight-15` | 2.90 | 4.1 / 5.6 | 3.9 / 5.8 | 19 / 9 |
| `tight-14` | 2.83 | 3.8 / 5.1 | 4.3 / 4.9 | 34 / 12 |
| `tight-6` | 2.76 | 3.8 / 6.1 | 3.4 / 5.7 | 5 / 9 |
| `tight-10` | 2.70 | 4.5 / 5.5 | 3.9 / 6.2 | 6 / 9 |
| `tight-5` | 2.64 | 4.2 / 5.4 | 3.5 / 5.5 | 6 / 7 |
| `tight-2` | 2.39 | 2.2 / 6.9 | 4.5 / 7.1 | 3 / 22 |
| `tight-4` | 2.36 | 2.9 / 5.6 | 3.5 / 4.8 | 5 / 8 |
