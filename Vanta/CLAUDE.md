# Vanta

A map meant to be the hardest on zero.minr.org: three pure sections (parkour, maze, puzzle), each black-level on its own, in one map. **The name is "Vanta"** (user, 2026-12-16; it was called "Black" until then): as in Vantablack: blacker than black, so harder than other black maps. "Black" remains the theme: dark, gritty, horrible.

Paths here are relative to this folder. The repo-wide rules (headers for admins, import commands, color codes, confirmed MSC syntax) are in the root [../CLAUDE.md](../CLAUDE.md). For working script patterns, look in [../Ocean_Monument/](../Ocean_Monument/), but don't change anything there.

- **Namespace:** `vanta` (`/variable define vanta ...`). Never reuse `puzzle1`. (It was `black` before the rename; nothing was scripted under it.)
- **Builder:** the user (`wocz`), solo for now. Other builders may join later.
- **Design:** [DESIGN.md](DESIGN.md) is the living design doc. Update it as decisions are made.
- **To test:** [TESTING.md](TESTING.md) lists every idea that still needs testing in game. Add each new untested idea there, and record results there. Testing happens later.

## Status (2026-12-16)

Design stage. Nothing built or scripted yet. Decided so far:
- Name: **"Vanta"** (renamed from "Black" on 2026-12-16 to stand out from other black maps). Theme: black.
- Three pure sections, no mixing: parkour, maze, puzzle.
- **Hub with three doors, any order.** Each section has its own setting and theme, ambiguous and unexplained, linked so that no order spoils another; it all comes together after the third.
- **Narrator** that chimes in now and then, like *Getting Over It*, but more poetic and concise. Lines that join the sections are keyed to how many sections are done, not which.
- **Interlocking progression:** 3 stretches per section; the gate after stretch 1 and stretch 2 needs a key earned in another section. Keys are permanent and collected in the hub after coming back; position in a section isn't kept between visits (replay up to where you were, with your keys opening the gates). Normal checkpoints within a visit, run by the scripts. **One Minr checkpoint, in the hub.** Keys are kept in the scripts (`vanta_keys`, which gates check) and also exist as physical items that only show progress; a key handed to a friend won't work for them.
- Gates between sections are mostly physical builds, so less scripting is needed.
- **Co-op allowed, but low value.**
- **No finishers list** (easy to look up with commands). Instead, **stats and leaderboards** for things that can't be looked up: deaths, time per section, playtime, total time, and so on.

- **Themes: "three kinds of loss"**: parkour = footing (control), maze = your way (direction, memory), puzzle = certainty; the finale is what's left.
- **Settings (first ideas, can change):** parkour = the void, floating rooms like moments in time; maze = a cave with shifting walls and collapsing debris, almost supernatural; puzzle = a black manor.
- **Narrator:** oblique and ambiguous, never commenting directly; never claims control and never denies it. Direct reactions go in **player thoughts** instead. Draft lines are in DESIGN.md, none approved yet.
- **Key loop:** Parkour → Maze → Puzzle → Parkour (the end of stretch *n* of one section opens stretch *n*+1 of the next). The user rejected a mixed map.
- **Puzzle:** no instructions; players find the rules by testing. **Stretch 1 = observation** (a clue room: look, read the hint, type the answer; nothing to operate), **stretch 2 = mechanical** (find the rules by testing), **stretch 3 = finale** combining both. Rooms: library (1; kept modest in size, combined with other rooms; some clues only seen from elsewhere, e.g. an upper window, from vantage points players have to find), music and clock (2), mirrored wing (3). **Optional easy mini parkour** in the manor, with a fastest-time leaderboard, to clear your head.
- **Maze teleports:** to pass the first one you must turn around at once (one step forward and back sends you back); at the second, turning around is wrong, and you must wait for the wall ahead to shift or find its trigger. Details in DESIGN.md.
- **Maze layout first** (user): it has to be hard with every gimmick turned off, or it feels cheap. Exploit players' instincts (light, wide, straight, forward, toward the visible goal) so they keep making the same wrong choices. Train a habit early and betray it later, spread out so the pattern goes unnoticed. Plan every junction in a table. See DESIGN.md "Hard without gimmicks".
- **Maze generator v1 (built 2026-12-16):** [tools/maze/vanta_maze.py](tools/maze/vanta_maze.py) (`py vanta_maze.py`, settings in `config.json`, output in `tools/maze/out/<seed>/`). Written fresh from the ideas of the user's MinecraftMazeGenerator v3. Roomy 5x5 corridors, relative coordinates until the region exists (`--origin`), two interleaved stretches, long correct routes, chambers, lures, bots (mapper, explorer, wall followers, random). Current pick: `vanta-5`. The routes change level at most 10 times; the solution maps number every climb and drop in order. Set pieces (teleports, collapse, shifting walls) are not in it yet. See DESIGN.md "The generator, v1".
- **Maze v1 is too easy** (user, confirmed by the numbers, 2026-12-16): a player with a perfect mental map finishes stretch 1 in about 18 minutes at sprint-jump speed. **Decided fix** (user, 2026-12-16): two layers, an overworld cavern ("the Hollow") split into regions plus pocket mazes ("veins") whose exits come out in different regions. Veins in a **mix of styles, no sound-guided one**. Bigger, sized by feel as we generate. Players should get lost a lot; wrong turns cost a lot; wrong ways look as if they could be right. Time it at sprint-jump speed.
- **Maze generator v2 (built 2026-12-16):** [tools/maze/vanta_maze2.py](tools/maze/vanta_maze2.py) (`py vanta_maze2.py`, settings in `config_v2.json`, output in `tools/maze/out/v2-<seed>/`). Current pick **`hollow-10`**: per stretch about 350 x 350 x 75 blocks, 12 to 14 regions, 18 to 21 veins (grid, crawlway, shaft maze); correct route 8 to 9 min; perfect memory 4.7 h and 5.6 h; cost of a big wrong choice 20 to 35 min (median). Progress only through the correct exit of the correct vein; other exits land at the same rank or lower (one-way if lower). The bots are a lower bound. See DESIGN.md "The generator, v2". **Don't round-trip its files through PowerShell `Get-Content`/`WriteAllText`:** that re-encoded the UTF-8 symbols (fixed 2026-12-16).
- **Maze collapse position** (user, 2026-12-16): the part you must reach in time sits about 70 to 80% of the way to the exit, a little sooner rather than later. v2 adds a viewpoint (see the collapse early) and a one-way chute back to the start; the clock is the learned route x 1.3 (about 8.5 min in `hollow-10`).
- **Board check:** DESIGN.md "Board check" lists where Vanta risks the Board's guide. Replaying sections each visit stays (user, 2026-12-16): players learn the routes and build muscle memory, so keys don't act as checkpoints.
- **The cave map = maze stretches 1 and 2, with two finishes:** finish A (end of stretch 1, the key gate, with stretch 2 behind it) and finish B (end of stretch 2, leading to the glass cavern).
- **Maze coordinates wait** until admins set up a region; the user will ask for one that fits whatever we design (2026-12-16), so the generator works in relative coordinates. Build method is open: typed WorldEdit boxes from the checklist, a one-time `/fill` script run by an admin, carving by hand from the maps, or a mix.
- **Maze stretch 3 = the glass cavern** (user; **a separate maze, built and generated on its own**, reached from finish B by a passage): a huge cavern with a 3D maze of dark glass (greys, black, tinted). Seeing far feels like help but disorients, since landmarks are few and paths blend. Drop-downs and climbs, no parkour (enclosed glass tunnels).
- **Ground rules, told sideways** (user): the narrator hints at each rule in images ("the cave breathes", "even a rock never rests"), once per player, at the moment it's relevant. Draft table in DESIGN.md.
- **Maze collapse (proposed, user idea; stretches 1 and 2 only, not the glass cavern):** part of the maze collapses a set time after you enter, without telling you; only a hidden trigger near the start reopens it. Fair if each hidden rule leaves a trace (seen open first, loud collapse, a trigger that answers, a time that fits a learned route).
- **Stats:** playtime per section and per stretch, jumps (parkour), blocks walked (maze), fewest falls, visits, thinking time, mini parkour times.
- **Playtime:** `player.getTimePlayed()` (Long ms, whole server; in the docs, untested). Add up its deltas between Vanta triggers, skipping big jumps. MSC lists have no sort, so write one.

Open: the narrator lines, expanding the puzzle rooms, which leaderboards and where. Prototyping comes after the design is more polished. See "Open decisions" in [DESIGN.md](DESIGN.md).

## Reference: how hard "black" is on Minr (from the user)

- **Parkour:** among the hardest on the server. The top maps take skilled players days. It doesn't have to be the single hardest, but it should be one of them.
- **Maze:** only about 5 pure black mazes exist. They are high-concept, with layers of deception ("mazes within mazes"): big structures that look natural, each with its own choices and routes, not 1x1 corridors. The hardest takes about 30 hours of total playtime and marks real progress with checkpoints.
- **Puzzle:** only 2 pure black puzzles exist. One is Chainweaver (the user's local repo `../../Chainweaver`, which Claude helped solve with a full simulator and solver).
