# Vanta cave maze: seed `vanta-5`

Whole maze: **163 x 40 x 163** blocks (x, y, z), 4 levels. Corridors 5 wide and 5 tall, 3 blocks of rock between corridors, 4 between levels. One cell step is 8 blocks.

Shortest routes: stretch 1 about 744 blocks, stretch 2 about 744 blocks (walking distance, roughly).

| | Stretch 1 | Stretch 2 |
|---|---|---|
| Cells | 702 | 702 |
| Shortest route (cells) | 93 | 93 |
| Dead ends | 153 | 137 |
| Junctions (3+ ways) | 240 | 271 |
| Passages | 748 | 779 |
| of which loops | 54 | 65 |
| Chambers | 8 | 10 |
| Level changes on the route | 4 | 7 |
| Climbs (two-way) | 14 | 8 |
| One-way drops | 10 | 14 |
| Mapper bot: steps (avg) | 980 | 775 |
| Mapper / shortest | 11 | 8.33 |
| Explorer bot: steps (avg) | 12,795 | 1,867 |
| Explorer / shortest | 138 | 20 |
| Explorer bot: finished within cap | 0.83 | 1.00 |
| Random walker: steps (avg) | 28,080 | 20,237 |
| Random walker: finished | 0.00 | 0.67 |
| Right-hand wall follower finishes | no | no |
| Left-hand wall follower finishes | no | no |
| Bot step cap | 28,080 | 28,080 |

Stretch 1: 44 junctions on the solution path, 13 of them mislead (the right way is not the most inviting one).

Stretch 2: 31 junctions on the solution path, 23 of them mislead (the right way is not the most inviting one).

## Stretch 1 route, level by level

- Start on level 1 at block x 3, z 51 (entrance).
- **1.** drop (one-way) down from level 1 to level 2 at block x 19, z 59.
- **2.** drop (one-way) down from level 2 to level 3 at block x 99, z 35.
- **3.** climb up from level 3 to level 2 at block x 3, z 91.
- **4.** climb down from level 2 to level 3 at block x 3, z 99.
- Finish on level 3 at block x 67, z 123 (gate A).

## Stretch 2 route, level by level

- Start on level 3 at block x 59, z 123 (behind gate A).
- **1.** drop (one-way) down from level 3 to level 4 at block x 67, z 131.
- **2.** climb up from level 4 to level 3 at block x 107, z 123.
- **3.** climb up from level 3 to level 2 at block x 115, z 139.
- **4.** drop (one-way) down from level 2 to level 3 at block x 115, z 155.
- **5.** climb down from level 3 to level 4 at block x 91, z 147.
- **6.** climb up from level 4 to level 3 at block x 99, z 147.
- **7.** drop (one-way) down from level 3 to level 4 at block x 91, z 131.
- Finish on level 4 at block x 155, z 155 (finish B, the passage to the glass cavern).

WorldEdit checklist: 18 rock edits, then 1342 carving edits.

## Candidates tried

| Seed | Score | Wall followers solve stretch 1? |
|---|---|---|
| `vanta-5` | 9,086 | no |
| `vanta-27` | 8,582 | no |
| `vanta-10` | 5,307 | no |
| `vanta-20` | 4,817 | no |
| `vanta-29` | 3,245 | no |
| `vanta-28` | 3,066 | no |
| `vanta-21` | 2,712 | no |
| `vanta-12` | 2,338 | no |
| `vanta-15` | 2,008 | no |
| `vanta-8` | 1,773 | no |
| `vanta-9` | 1,710 | no |
| `vanta-1` | 1,675 | no |
| `vanta-16` | 1,666 | no |
| `vanta-13` | 1,418 | no |
| `vanta-3` | 1,402 | no |
| `vanta-18` | 1,325 | no |
| `vanta-26` | 1,214 | no |
| `vanta-22` | 938 | no |
| `vanta-30` | 829 | no |
| `vanta-7` | 446 | no |
| `vanta-24` | 420 | no |
| `vanta-25` | 387 | no |
| `vanta-23` | 358 | no |
| `vanta-11` | 316 | no |
| `vanta-19` | 296 | no |
| `vanta-2` | 280 | no |
| `vanta-4` | 255 | no |
| `vanta-14` | 180 | no |
| `vanta-6` | 164 | no |
| `vanta-17` | 113 | no |
