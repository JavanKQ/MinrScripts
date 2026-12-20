# Vanta: things to test on the test server

Everything the design relies on that hasn't been confirmed in game yet. Testing happens later (user, 2026-12-15); this list keeps it all in one place. When something is tested, write the result here, and move confirmed syntax to "MSC syntax confirmed working" in [../CLAUDE.md](../CLAUDE.md).

Format: **what** — why it matters — where it's used (section of [DESIGN.md](DESIGN.md)) — result.

## Teleports (maze)
1. **`/tp <name> ~D ~ ~` with a relative offset keeps facing** (yaw/pitch) and position within the block, so the jump can't be seen. — The invisible teleports depend on it. — Maze: invisible teleports. — *untested*
2. **Does a relative `/tp` keep momentum?** A sprinting player might be carried a block past the arrival line before they can turn. — Teleport 1 ("turn around at once"). If momentum carries them, move the return line one or two blocks further. — Maze: the two teleports. — *untested*
3. **Does teleporting a player onto a walk-bound block fire that block's walk script?** — If it does, the return line needs a ~1 s guard after `vanta_tp_at`, or has to sit one block further. — Maze: the two teleports. — *untested*
4. **Do the two copies render without a visible flicker, and how far apart can they be?** — The destination has to be loaded. — Maze: invisible teleports. — *untested*

## Collapses and shifting walls (maze)
5. **`/fill` of debris (gravel, blackstone) over a passage while a player stands in it:** does it suffocate or trap them? Plan: teleport anyone inside out first with `Region(...).getPlayersInside()` (proven in Ocean `MainMap/Ocean_Puzzle_Exit.msc`). — Maze: collapse timer. — *untested for this use*
6. **Falling-block effect:** `/setblock` gravel in the air so it actually falls, for a visible collapse instead of blocks popping in. Does it land where expected, or do some drop as items? — Maze: collapse timer. — *untested* **GWE rule: gravity blocks are disabled in WorldEdit regions.** Ask an admin whether that also stops falling blocks placed by scripts (`/setblock`), and whether the worldedit flag can be turned off on the maze region once it's built. If gravity stays off, the collapse uses blocks popping in plus sound and particles instead.
7. **Rumble sound heard by everyone in the cave:** a loop of `/playsound ... record <name>` over `Region(...).getPlayersInside()`. — Maze: collapse timer. — *untested for this use (per-player playsound is proven)*
8. **A long `@delay` (minutes) inside one script run:** does it survive, and what happens if the server restarts during it? — Collapse timers and cycling courses. — *untested (56 s is proven in Ocean Escape)*

## Glass cavern (maze stretch 3)
9. **Face culling between touching glass blocks:** do same-colour stained glass, and tinted glass next to tinted glass, merge visually as expected, and what does a colour boundary look like? — The cavern relies on paths blending together. — Maze: glass cavern. — *untested*
10. **Performance:** a huge cavern full of translucent glass can lag weaker clients (translucent blocks are expensive to render). Build a test chunk and check FPS on a low-end setup. — Maze: glass cavern. — *untested*
11. **How far the paths stay readable:** at normal render distances, do distant glass paths fade the way we want, or stay too readable? — Maze: glass cavern. — *untested*

## Stats
12. **`player.getTimePlayed()`** returns whole-server playtime in milliseconds (Long). — Playtime stats. — Marathon systems: stats. — *untested*
13. **`player.getStatistic(statistic::jump)`** and **`statistic::walkOneCm`**: do these names work, and do the values update live? — Jumps (parkour) and blocks walked (maze). — *untested*
14. **Sorting for leaderboards:** MSC lists have no sort; a selection sort with `@for` over a list of a few hundred entries — is it fast enough when a head is clicked? — Leaderboards. — *untested*

## Puzzle
15. **Chiseled bookshelf slots:** can a script read them, e.g. `block.getBlockDataValue("slot_0_occupied")`? — Library. — *untested*
16. **Giving a player their own written book** via `@bypass /give {{player.getName()}} written_book[...]` with per-player text. What's the item component syntax on this server's version? — Library. — *untested*
17. **Several clocks ticking for one player at different rates:** can one script run play overlapping `@delay` sequences, or does it need one script run per clock? — Clock room. — *untested*

## Building the maze
18. **WorldEdit**: *answered* (2026-12-15). The rules are in [../WorldEdit_Greenie.md](../WorldEdit_Greenie.md): 125,000 blocks per edit, max side 200 (found 2026-12-20; the thread said 64,000 and 100), only in theta/epsilon, no `//schem`, no pressure plates or redstone, gravity blocks off in WE regions. Still worth a quick try: does a random pattern like `//set 60%blackstone,40%deepslate` work?
19. *Answered 2026-12-19: NO.* Minr doesn't import builds (schematics or block-setting scripts); everything is built on Zero. **Can an admin load a `.schem` file** we generate? — The fastest build route. — Maze: "Getting blueprints into the world". — *ask an admin (the user's rank can't use `//schem`)*
31. **The build plan's commands on Zero** (2026-12-20; `tools/maze/build_plan.py`, `out/v2-<seed>/build/stretchN.txt`). Try each once in a test spot inside your region, then `//undo`:
    - (a) `//pos 0,0,0 4,4,4` (both corners in one command) then `//size`: is it a 5 x 5 x 5 box? If yes, run the helper with `--two-corner` (2 pastes per edit instead of 3).
    - (b) `//replace "!air <air" 40%black_concrete_powder,60%blackstone` on a box with some air in it: does it change only the top of each floor? (The plan uses this for every floor mix.)
    - (c) A full-size edit with a long mix: `//set` with the 9-block cavern mix on a 125,000-block box: any refusal or long lag?
    - (d) `/gmask` with nothing after it turns the mask off (it's the plan's first command).
    — The whole maze build. — *untested*
32. **`build_helper.py` in game:** F8 copies the next command, F7 goes back, F6 copies again, while Minecraft has focus. Does F6, F7 or F8 do anything in Minecraft itself? (They should be unbound; if not, the keys can be changed in `KEYS`.) — The whole maze build. — *untested*

## Maze build (v1 generator)
20. **Fall damage from one-way drops:** a drop falls about 9 blocks (4 of rock and 5 of corridor). Is fall damage on in Vanta? If so, put water, hay or slime at the landing, or make drops shorter. — Maze v1. — *untested*
21. **Squeezes (3x3) and climbs:** does a 3x3 squeeze feel right next to 5x5 corridors, and what's the best climb (ladder, vines, scaffolding, stairs) through a 3x3 hole 4 blocks deep? — Maze v1. — *untested*

## Maze preview, natural build (2026-12-19)
24. **Walk stretch 1 in adventure mode** (`/function vanta_preview:play_1`): can you reach every mouth you should, and does nothing let you into a one-way exit? The generator checks this, but only with a model of movement (step up 1, fall 3 or into water or vines, climb vines, jump gaps of up to 4). — Maze. — *untested*
25. **Twisting vine climbs** up to about 40 blocks, and the 1-wide vine holes in crawlways and shaft mazes: easy enough to use, or a chore? — Maze. — *untested*
26. **Do the veins feel natural now**, or still like a grid? (Underneath they are still a lattice of cells.) Are hidden mouths (2 x 2 cracks) too hidden or not hidden enough? — Maze. — *untested*
27a. **Darkness and light** (stage 1, 2026-12-19): light 3 as the dimmest was too dark (tried without night vision); now 5, with more candles, lanterns and patches. Does 5 feel right, are the pools enough, and do edges and steps read in near-black? Judge at Brightness 50%. — Maze. — *partly tested*
27. **Build time** of the preview (about 144,000 and 163,000 commands per stretch) on the user's machine. — Preview. — *untested*

## Puzzle input
28. **Case-insensitive answers** (Board rule): is there a lowercase method on MSC Strings (e.g. `toLowerCase()`), or does it have to be done by hand? — Every typed answer. — *untested*

## General
29. *Answered 2026-12-20: works* (Int; confirmed with Ocean's colour mode). **`block.getX/Y/Z()`** — Anything that works out positions from the clicked block.
30. *Dropped 2026-12-20: staff don't allow building with scripts, on Zero or by importing from Test.* **How big a build script can MSC run on Test?** (2026-12-19) — Plan for building the maze on Test with scripts. Paste limit found: about 400 KB (about 6,000 `/fill` lines). Still to test on Test (stand still, click once each): 1,000 lines `https://paste.minr.org/eboxubamip`, 5,000 `https://paste.minr.org/uloguxobem`, 5,937 (the most one paste holds) `https://paste.minr.org/urecoxiyik`. Note for each: does it import, does it reach "done", how many seconds, any lag. Made by `tools/maze/msc_limit_test.py`.
