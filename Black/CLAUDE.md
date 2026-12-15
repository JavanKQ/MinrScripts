# Black

A map meant to be the hardest on zero.minr.org: three pure sections (parkour, maze, puzzle), each black-level on its own, in one map. "Black" is both the name and the theme: dark, gritty, horrible.

Paths here are relative to this folder. The repo-wide rules (headers for admins, import commands, color codes, confirmed MSC syntax) are in the root [../CLAUDE.md](../CLAUDE.md). For working script patterns, look in [../Ocean_Monument/](../Ocean_Monument/), but don't change anything there.

- **Namespace:** `black` (`/variable define black ...`). Never reuse `puzzle1`.
- **Builder:** the user (`wocz`), solo for now. Other builders may join later.
- **Design:** [DESIGN.md](DESIGN.md) is the living design doc. Update it as decisions are made.

## Status (2026-12-15)

Design stage. Nothing built or scripted yet. Decided so far:
- Name and theme: "Black".
- Three pure sections, no mixing: parkour, maze, puzzle.
- **Hub with three doors, any order.** Each section has its own setting and theme, ambiguous and unexplained, linked so that no order spoils another; it all comes together after the third.
- **Narrator** that chimes in now and then, like *Getting Over It*, but more poetic and concise. Lines that join the sections are keyed to how many sections are done, not which.
- **Interlocking progression:** 3 stretches per section; the gate after stretch 1 and stretch 2 needs a key earned in another section. Keys are permanent and collected in the hub after coming back; position in a section isn't kept between visits (replay up to where you were, with your keys opening the gates). Normal checkpoints within a visit, run by the scripts. **One Minr checkpoint, in the hub.** Keys are kept in the scripts (`black_keys`, which gates check) and also exist as physical items that only show progress; a key handed to a friend won't work for them.
- Gates between sections are mostly physical builds, so less scripting is needed.
- **Co-op allowed, but low value.**
- **No finishers list** (easy to look up with commands). Instead, **stats and leaderboards** for things that can't be looked up: deaths, time per section, playtime, total time, and so on.

- **Themes: "three kinds of loss"**: parkour = footing (control), maze = your way (direction, memory), puzzle = certainty; the finale is what's left.
- **Settings (first ideas, can change):** parkour = the void, floating rooms like moments in time; maze = a cave with shifting walls and collapsing debris, almost supernatural; puzzle = a black manor.
- **Narrator:** never claims control and never denies it. Claude's draft lines are in DESIGN.md, none approved yet.
- **Key map:** mixed, not a loop (e.g. one maze stretch opens a puzzle gate, another opens a parkour gate). Claude's draft table is in DESIGN.md.
- **Puzzle:** no instructions; players find the rules by testing. **Optional easy mini parkour** in the manor, with a fastest-time leaderboard, to clear your head.
- **Playtime:** `player.getTimePlayed()` (Long ms, whole server; in the docs, untested). Add up its deltas between Black triggers, skipping big jumps. MSC lists have no sort, so write one.

Open: the key map, the narrator lines, the puzzle rooms (brainstorm), which leaderboards and where. Prototyping comes after the design is more polished. See "Open decisions" in [DESIGN.md](DESIGN.md).

## Reference: how hard "black" is on Minr (from the user)

- **Parkour:** among the hardest on the server. The top maps take skilled players days. It doesn't have to be the single hardest, but it should be one of them.
- **Maze:** only about 5 pure black mazes exist. They are high-concept, with layers of deception ("mazes within mazes"): big structures that look natural, each with its own choices and routes, not 1x1 corridors. The hardest takes about 30 hours of total playtime and marks real progress with checkpoints.
- **Puzzle:** only 2 pure black puzzles exist. One is Chainweaver (the user's local repo `../../Chainweaver`, which Claude helped solve with a full simulator and solver).
