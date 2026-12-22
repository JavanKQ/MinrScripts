# Ocean Puzzle: admin setup sheet

**Map:** [FILL IN: map name]

A four-room ocean temple puzzle, played solo or in co-op teams:
- **Room 1:** players tune 10 voices (TUNE and PLAY buttons) to a song made just for them.
- **Room 2:** symbols replay that song.
- **Room 3:** arithmetic grids reveal each symbol's value.
- **Room 4:** players play the song on an instrument in value order, which raises a parkour path to the exit.

All scripts are MSC 2.0 in the namespace `puzzle1`. **Only use the files in this `MainMap/` folder.** Every script also has a header with the same binding details as the table below.

## One-click import

Every script is in one import script, `Import/IMPORT_ALL.msc`. It runs the setup commands below, then binds every script in Theta (including the 5 testers' heads below). Import it on any spare block (`/s i i <link>`) and click the block once; it removes itself from the block when it's done (if it's ever still bound: `/script remove interact`, click the block). The link is given separately; it changes whenever a script changes. After the first import, changes come as small update imports (`Import/IMPORT_UPDATE.msc`).

**Testers' heads (included in the one-click import):** 5 heads that let the map team skip puzzle stages while testing. They only work for the names listed in each script; anyone else gets a note and nothing happens. **Remove them before release** (`/script remove interact` and click each): `11447 167 11001`, `11447 167 11002`, `11444 167 11003`, `11443 167 11003`, `11440 167 11002`.

The tables below list every bind, for reference or for importing by hand.

## Checkpoints

- **Puzzle area checkpoint:** `11442 161 10989`. Deaths in the puzzle send players here.
- **Checkpoint after the puzzle:** `11443 168 10955`. It **must be past the Finish line** (Finish is at z=10964), so it can't be reached without passing Finish.

## Setup commands (run once, before importing)

```
/namespace define puzzle1
/variable define puzzle1 relative String answer = ""
/variable define puzzle1 relative Boolean solved = false
/variable define puzzle1 relative Long submit_ready_at = 0L
/variable define puzzle1 relative Long oracle_ready_at = 0L
/variable define puzzle1 relative Long chime_ready_at = 0L
/variable define puzzle1 relative String chime_spot = ""
/variable define puzzle1 relative String team = ""
/variable define puzzle1 relative String team_members = ""
/variable define puzzle1 relative Boolean solved3 = false
/variable define puzzle1 relative String altar_seq = ""
/variable define puzzle1 relative Long altar_last_at = 0L
/variable define puzzle1 relative Long altar_ready_at = 0L
/variable define puzzle1 relative String inst_seq = ""
/variable define puzzle1 relative Long inst_started_at = 0L
/variable define puzzle1 relative Int inst_wrong = 0
/variable define puzzle1 relative String inst_tune = ""
/variable define puzzle1 relative String r1_tune = ""
/variable define puzzle1 relative Int r1_wrong = 0
/variable define puzzle1 relative Long entrance_ready_at = 0L
/variable define puzzle1 relative Boolean visual_mode = false
/variable define puzzle1 relative Int visual_toggles = 0
/variable define puzzle1 relative Long hearing_ready_at = 0L
/variable define puzzle1 relative Boolean solved4 = false
/variable define puzzle1 relative Boolean finished = false
/variable define puzzle1 relative Long door_ready_at = 0L
/variable define puzzle1 relative Long conduit_ready_at = 0L
/variable define puzzle1 relative String story_seen = ""
/variable define puzzle1 String team_registry = ""
/variable define puzzle1 relative Boolean echo1 = false
/variable define puzzle1 relative Boolean echo2 = false
/variable define puzzle1 relative Long escape_started_at = 0L
/variable define puzzle1 Long door3_close_at = 0L
/variable define puzzle1 Long door4_close_at = 0L
/variable define puzzle1 Long parkour_close_at = 0L
/variable define puzzle1 Long reset_gate_close_at = 0L
/variable define puzzle1 Long stair_close_at = 0L
/variable define puzzle1 Long escape_fence_at = 0L
/variable define puzzle1 String escape_runners = ""
```

### Entry and maze

| Script | Type | Bind to |
|---|---|---|
| `Story/Story_Start_Bottle.msc` | walk | Starting room, where players look at the boat in a glass bottle, 2 binds: `11443 240 11077` and `11444 240 11077` |
| `Story/Story_1_Start.msc` | walk | Edge of the drop in the starting room, 2 binds: `11443 240 11070` and `11444 240 11070` |
| `Story/Descent_SlowFall.msc` | walk | In the drop just below the starting room's edge, 4 binds: `11443 239 11068`, `11444 239 11068`, `11443 239 11069`, `11444 239 11069` |
| `Story/Story_2_Landing.msc` | walk | Bottom of the drop, 4 binds: `11443 137 11068`, `11444 137 11068`, `11443 137 11069`, `11444 137 11069` |
| `Story/Story_3_Tunnel_Hum.msc` | walk | Tunnel, 2 binds: `11443 137 11065` and `11444 137 11065` |
| `Story/Story_4_Tunnel_Chime.msc` | walk | Tunnel, 14 binds (same paste): x `11443` and `11444`, y `137`, at z `11058`, `11051`, `11044`, `11037`, `11030`, `11023`, `11016` |
| `Story/Story_5_Tunnel_End.msc` | walk | End of the tunnel, 2 binds: `11443 137 11008` and `11444 137 11008` |
| `Story/Story_6_Temple.msc` | walk | Temple entrance, 6 binds: `11441 135 11001` to `11446 135 11001` |
| `Story/Story_7_Maze.msc` | walk | Maze entrance, 7 binds: `11455 135 10984` to `11455 135 10990` |
| `Maze/Maze_Teleport.msc` | walk | The block UNDER each pressure plate (2 binds): `11407 162 10964` and `11405 162 11002` |
| `Maze/Maze_Shrub.msc` | interact | The shrub: `11461 137 11044` |
| `Maze/Maze_Attic.msc` | walk | Entrance to the attic, 3 binds: `11480 162 10969` to `11482 162 10969` |
| `Maze/Maze_Chime.msc` | walk | 21 chime spots, most of them short lines of 2-3 blocks; bind every block of each line (53 binds, same paste): see the list in the script header |
| `Ocean_Puzzle_Reset.msc` | walk | On the way up from the maze, 2 binds: `11443 147 10988` and `11443 147 10989` |
| `Maze/Maze_End.msc` | interact | The block at the end of the maze: `11443 150 10988`. **Build:** a 2-high warped fence gate at `11443 148 10989` and `11443 149 10989` (in place by default); the script opens it after the Oracle's lines (fills it with light blocks so the water doesn't flood out) and puts the fence back 60 s later. Moved up from `11443 149 10988` on 2026-12-16 |
| `Ocean_Puzzle_Entrance.msc` | walk | The one-way drop into the puzzle area: 6 binds, `11441 162 10975` to `11446 162 10975` (fires as players drop through y163; bind to air with a temporary block) |

### Room 1

| Script | Type | Bind to |
|---|---|---|
| `Room1_Buttons/Ocean_Puzzle_Room1_Play_01.msc` to `_10` | interact | Room 1 PLAY buttons, one script each, left to right: `11476 162 10968` (1) to `11476 162 10977` (10); see the symbol table below |
| `Room1_Buttons/Ocean_Puzzle_Room1_Tune_01.msc` to `_10` | interact | Room 1 TUNE buttons, one script each, left to right, right above the PLAY buttons: `11476 163 10968` (1) to `11476 163 10977` (10) |
| `Ocean_Puzzle_Noteblocks.msc` (Submit) | interact | Submit block: `11474 163 10978` |
| `Ocean_Puzzle_Stairway.msc` | interact | Stairway head (reopens the stairway for players who already solved Room 1): `11440 161 10975` |
| `Instructions/Ocean_Puzzle_Instructions_Room1.msc` | interact | Room 1 instructions head: `11459 161 10971` |
| `Ocean_Puzzle_Hearing.msc` | interact | Hearing-accessibility block (colour mode for deaf players): `11460 161 10966`. A sign by it, e.g. "Deaf or hard of hearing? Click here." |
| `Ocean_Puzzle_TeamConduit.msc` | interact | Team Conduit: `11460 161 10979` |
| `Ocean_Puzzle_Forget.msc` | interact | Forget block: `11444 161 10999` |

Room 1 stairway (set in the Submit and Stairway scripts; opened by Submit or the Stairway head, closes itself 10 s after the last opening): prismarine bricks at `11445 162 10976` to `11442 160 10976` and `11445 163 10976` to `11442 163 10979`, plus prismarine stairs (facing north) at `11445 163 10980` to `11442 163 10980`; except the middle columns (x `11443`-`11444`), which are waxed oxidized cut copper (stairs facing north at z `10980`).

### Room 2

| Script | Type | Bind to |
|---|---|---|
| `Room2_Symbols/Ocean_Puzzle_Symbol_01.msc` ... `_10.msc` | interact | Symbol N's head in Room 2: see the symbol table below |

### Room 3

| Script | Type | Bind to |
|---|---|---|
| `Room3_Altar/Ocean_Puzzle_Altar_01.msc` ... `_10.msc` | interact | Symbol N's head on the altar: see the symbol table below |
| `Instructions/Ocean_Puzzle_Instructions_Room3.msc` | interact | Room 3 instructions head: `11423 161 10990` |
| `Doors/Ocean_Puzzle_Door_Room3_Outside.msc` | interact | Head outside the Room 3 door: `11432 161 10989` |
| `Doors/Ocean_Puzzle_Door_Room3_Inside.msc` | interact | Button inside the Room 3 door: `11428 161 10992` |

Room 3 door (set in the door scripts): prismarine wall, two regions: `11429 160-161 10990-10991` and `11431 160-161 10990-10991`.

### Room 4

| Script | Type | Bind to |
|---|---|---|
| `Room4_Instrument/Ocean_Puzzle_Instrument_01.msc` ... `_10.msc` | interact | Voice N's PLAY button in Room 4 (marked with Symbol N's skin): see the symbol table below |
| `Room4_Instrument/Ocean_Puzzle_Instrument_Tune_01.msc` ... `_10.msc` | interact | Voice N's TUNE button, next to its PLAY button: see the symbol table below |
| `Room4_Instrument/Ocean_Puzzle_Instrument_Start.msc` | interact | Start button: `11477 163 10985` |
| `Room4_Instrument/Ocean_Puzzle_Instrument_Broken.msc` | interact | The 2 extra (symmetry) buttons, one bind each: `11475 161 10985` and `11474 161 10985` |
| `Instructions/Ocean_Puzzle_Instructions_Room4.msc` | interact | Room 4 instructions head: `11464 166 10990` |
| `Doors/Ocean_Puzzle_Door_Room4_Outside.msc` | interact | Head outside the Room 4 door: `11453 161 10992` |
| `Doors/Ocean_Puzzle_Door_Room4_Inside.msc` | interact | Button inside the Room 4 door: `11458 161 10989` |
| `Story/Story_Elders_Rest.msc` | **area** | The elders' resting place at the top of the Room 4 parkour, `11440 171 10987` to `11447 171 10994`: one area script (the admins converted the 64 walk binds, 2026-12-20) |
| `Ocean_Puzzle_Finish.msc` | walk | `11443 167 10964` and `11444 167 10964` (one bind each) |

### Escape maze (after the puzzle)

Players click both echo heads (any order), then the main head teleports them up to stand on `11443 240 10980`.

| Script | Type | Bind to |
|---|---|---|
| `Escape/Escape_Head.msc` | interact | Main head by the checkpoint: `11444 168 10955`. **Build:** warped fences at `11446 167 10956` and `11441 167 10956` (starting a run opens them; they shut when nobody is on a run, and while a newcomer's riddle plays)
| `Escape/Escape_Echo_1.msc` | interact | Echo head 1 (west): `11410 168 10961` |
| `Escape/Escape_Echo_2.msc` | interact | Echo head 2 (east): `11477 168 10959` |
| `Escape/Escape_Bottle_Enter.msc` | walk | Last block of the entry into the glass bottle (clears the water effects): `11456 236 11104` |
| `Escape/Escape_Bottle_Exit.msc` | walk | Last block of the exit out of the glass bottle (gives the water effects back): `11459 236 11104` |

Room 4 door (set in the door scripts): prismarine wall, two regions: `11457 160-162 10990-10991` and `11454 160-162 10990-10991`.
Parkour course (set in the Instrument scripts; players should find it hidden, i.e. air, before playtesting): 11 single glass panes, from `11443 161 10994` up to `11445 170 10990`. The Instrument scripts place them with `/setblock` and clear them back to air 30 s later.

### Symbol table (one row per symbol)

| Symbol | Room 1 PLAY / TUNE button | Room 2 symbol head | Room 3 altar head | Room 4 PLAY button | Room 4 TUNE button |
|---|---|---|---|---|---|
| 1 (A) | `11476 162 10968` / `11476 163 10968` | `11424 161 10977` | `11421 168 10996` | `11475 162 10990` | `11476 162 10990` |
| 2 (B) | `11476 162 10969` / `11476 163 10969` | `11420 168 10972` | `11420 169 10996` | `11475 162 10994` | `11476 162 10994` |
| 3 (C) | `11476 162 10970` / `11476 163 10970` | `11417 161 10976` | `11420 168 10996` | `11475 162 10986` | `11476 162 10986` |
| 4 (D) | `11476 162 10971` / `11476 163 10971` | `11428 166 10967` | `11419 168 10996` | `11474 161 10991` | `11475 161 10991` |
| 5 (E) | `11476 162 10972` / `11476 163 10972` | `11411 161 10972` | `11417 168 10996` | `11474 161 10989` | `11475 161 10989` |
| 6 (F) | `11476 162 10973` / `11476 163 10973` | `11411 168 10972` | `11419 169 10996` | `11474 161 10995` | `11475 161 10995` |
| 7 (G) | `11476 162 10974` / `11476 163 10974` | `11411 161 10970` | `11417 169 10996` | `11474 161 10987` | `11475 161 10987` |
| 8 (H) | `11476 162 10975` / `11476 163 10975` | `11423 168 10967` | `11418 169 10996` | `11475 162 10992` | `11476 162 10992` |
| 9 (I) | `11476 162 10976` / `11476 163 10976` | `11426 161 10970` | `11418 168 10996` | `11475 162 10988` | `11476 162 10988` |
| 10 (J) | `11476 162 10977` / `11476 163 10977` | `11427 161 10976` | `11421 169 10996` | `11474 161 10993` | `11475 161 10993` |

Room 1 voice N (PLAY/TUNE pair N, counting left to right) is the voice whose note Symbol N plays (Submit checks them in this order). Room 1 has buttons, not note blocks, since 2026-12-14; each player's tuning is stored per player (`r1_tune`).

## 5. Timings (for reference)

| Setting | Value |
|---|---|
| Room 4 melody time limit (after Start) | 15 s |
| Parkour stays up | 30 s |
| Doors stay open / door click cooldown | 5 s / 5 s |
| Wrong Room 1 submit | 1 of 5 attempts (the 5th kills and rewrites the song), 10 s cooldown |
| Entrance (new song) | ignores repeats for 5 s |