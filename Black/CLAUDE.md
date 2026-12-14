# Black

A map meant to be the hardest on zero.minr.org: three pure sections (parkour, maze, puzzle), each black-level on its own, in one map. "Black" is both the name and the theme: dark, gritty, horrible.

Paths here are relative to this folder. The repo-wide rules (headers for admins, import commands, color codes, confirmed MSC syntax) are in the root [../CLAUDE.md](../CLAUDE.md). For working script patterns, look in [../Ocean_Monument/](../Ocean_Monument/), but don't change anything there.

- **Namespace:** `black` (`/variable define black ...`). Never reuse `puzzle1`.
- **Builder:** the user (`wocz`), solo for now. Other builders may join later.
- **Design:** [DESIGN.md](DESIGN.md) is the living design doc. Update it as decisions are made.

## Status (2026-12-14)

Design stage. Decided so far:
- Name and theme: "Black".
- Three pure sections, no mixing: parkour, maze, puzzle.
- Progress saves per section, so it can be played over many sessions.
- Gates between sections are mostly physical builds, so less scripting is needed.
- Run stats are wanted.

Open: section order, solo vs co-op, the setting of each section, the user's puzzle ideas, a finishers list. See "Open decisions" in [DESIGN.md](DESIGN.md).

## Reference: how hard "black" is on Minr (from the user)

- **Parkour:** among the hardest on the server. The top maps take skilled players days. It doesn't have to be the single hardest, but it should be one of them.
- **Maze:** only about 5 pure black mazes exist. They are high-concept, with layers of deception ("mazes within mazes"): big structures that look natural, each with its own choices and routes, not 1x1 corridors. The hardest takes about 30 hours of total playtime and marks real progress with checkpoints.
- **Puzzle:** only 2 pure black puzzles exist. One is Chainweaver (the user's local repo `../../Chainweaver`, which Claude helped solve with a full simulator and solver).
