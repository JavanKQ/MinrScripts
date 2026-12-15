# Black: design doc

Living document. Ideas are marked **Decided**, **Proposed** (Claude's suggestion, not yet agreed) or **Open**.

## Pillars

1. **Each section is black on its own.** Someone who only did the parkour, or only the maze, or only the puzzle, should feel they did a black map.
2. **Pure sections.** No parkour in the maze, no puzzles in the parkour. (**Decided**)
3. **Hard stays hard.** Guides, videos and AI help should save players as little as possible. Parkour already works this way. The maze and puzzle need scripting for it (see below).
4. **A marathon, not a prison.** Progress saves, so players can stop and come back. (**Decided**)
5. **Black.** Dark, gritty, horrible. The world tells the story, with very little narration and nothing corny.

## Structure

**Decided: a hub with three doors, played in any order** (user, 2026-12-15). The final door checks all three completion flags. Each section has **its own setting and its own theme**, left ambiguous and never explained. The themes are linked so that **any order works**: no section gives away another, and the meaning only comes together once all three are done.

The finale is not a fourth gameplay section. It's an ending room: run stats, leaderboards, and the last lines.

## Narrative

**Decided direction:** a narrator who chimes in now and then and slowly talks the player through what's happening, in the spirit of the narration in *Getting Over It*, but more poetic and more concise. There is no lore dump and no named guide. The places do most of the talking.

### Themes (Proposed)
One idea: each section is a different way of **losing something**, and the finale is what's left once all three are gone.

| Section | Loss | Setting (rough) | What the player feels |
|---|---|---|---|
| Parkour | your footing: control | a shaft or tower that falls apart under you | effort, falling, starting again |
| Maze | your way: direction and memory | a place that's the same twice, and changes when you look away | doubt in your own map |
| Puzzle | your certainty: knowing | a room whose rules you have to work out | being wrong, often |
| Finale | everything: what's left is the black | the dark | quiet |

Each one stands alone; the link only shows once you've seen all three. The names, settings and loss list are a starting point, not decided.

### How the narrator works (Proposed)
- **Short lines, rare.** One or two sentences, cold, second person ("you"), with poetic turns. `@delay 4s` between lines, as in Ocean.
- **When it speaks:**
  - entering a section for the first time, and at checkpoints (once per player, using the `story_seen` pattern from Ocean)
  - after falls and failures, at counts like the 10th, 50th and 200th fall (a reply to struggle, like *Getting Over It*)
  - coming back after a long break (the gap since the player's last-seen timestamp)
- **Any order without spoilers:** lines that tie the sections together are keyed to **how many** sections are done, not **which** ones. Finishing your first section always plays "first" lines, your second plays "second" lines, and your third plays the lines that join it all together. Each section's own lines only talk about that section.
- **Writing:** the user writes or approves every line. Claude can draft.

## Section 1: Parkour

**Spin: timed jumps.** Even with the setup down, you have to execute fast or you fall. (**Decided** direction)

Mechanics:
- **Collapsing jumps.** A walk script on the landing block removes it N ticks after you land, then puts it back a few seconds later. You can't stand still to line up the next jump.
- **Cycling courses.** Blocks appear and vanish on a fixed rhythm, like the Ocean Room 4 parkour (`/setblock` loop). The rhythm is learnable, which is fine: learning it is part of the skill.
- **Sprint gates.** Start at a pressure plate; a section of jumps exists only for X seconds after that, like the Ocean escape timer.
- **Sparse checkpoints**, and a final stretch without one.

Technical notes:
- **Who drives a cycling course:** a script only runs when triggered. Use a global "running until" timestamp. Each player entering extends it, and one loop runs while that timestamp is in the future, so loops never stack.
- **Shared world:** blocks removed for one player are removed for everyone nearby. Collapsing jumps restore themselves, so this is fine.
- **Fall floor:** a walk script on the fall floor or water can count falls for the stats, then send the player to their checkpoint.

## Section 2: Maze

**Spin: the maze lies to you.** It's big and looks natural, like the top black mazes, with two extra layers of deception. (**Decided** direction)

- **Shifting walls.** The structure has several states, switched by `/fill`. A map someone draws is only right for one state.
  - **Open:** what switches the state — a global timer, triggers deep in the maze, or both.
- **Invisible teleports.** Two areas built identically. Crossing a line moves you between them with no visible change, so the only sign is your coordinates jumping.
  - Teleport by a relative offset (`/tp <name> ~D ~ ~`), which should keep facing and position within the block. **Untested:** it needs a test on the test server first.
  - Each block of the trigger line needs its own bind (same paste).
  - The destination needs to be loaded, so keep the copies within render distance or test how far they can be.
  - Coordinates can't be hidden per map (`reducedDebugInfo` is a world gamerule), so players who watch F3 will spot the teleport. That's fine: finding it is the point.
- **Checkpoints mark real progress**, like the 30-hour maze.

## Section 3: Puzzle

**Spin: puzzles that can't be looked up and are hard to hand to an AI.** It can't be made impossible, only expensive. (**Decided** goal)

### Why Chainweaver was solvable with AI help
1. **The rules were complete and written down** (Instructions.md).
2. **The whole state could be typed as text grids.**
3. **Every player got the same levels**, so one solution works for all.
4. **There was no time limit or penalty**, so solving could happen offline over days.

Each of those is something we can take away.

### Levers (Proposed)
- **Undisclosed rules.** The rules are never written down; players learn them by experimenting in-game. This is the strongest lever: nobody can hand a rule set to a solver if they haven't discovered it yet.
- **Per-player instances.** Answers differ per player and re-roll on death or a wrong answer, like the Ocean song. Walkthroughs become useless, and helping a friend doesn't transfer.
- **Information that's hard to transcribe:**
  - sound played only to that player (`/playsound ... record <name>`)
  - particles shown only to them (`/particle ... force <name>`)
  - things only visible from one spot, or across a huge dark space
  - timing and rhythm
- **Hidden state.** The same input can do different things depending on script variables the player can't see, but can infer.
- **Clocks.** An instance re-rolls after N minutes, so anything copied out goes stale before an answer comes back.
- **Penalties.** Wrong answers cost something (time lockout, re-roll, a step back), so brute force doesn't work.
- **A connected finale.** Each room's result feeds a last puzzle inside this section, so no room can be skipped.

**Limit to keep in mind:** blocks are shared by everyone in the room. Per-player puzzle state lives in variables, and players see it only through per-player channels: chat, sound, particles and teleports.

## Marathon systems

- **Progress per section** (**Decided**). Variables keep what's unlocked; Minr checkpoints keep position.
- **Gates:** mostly physical builds (**Decided**). Scripts only check flags where a build can't.
- **Stats and leaderboards** (**Decided**, user 2026-12-15). Track what players **can't** look up with server commands. Finishing itself is easy to look up, so there is **no finishers list**.
  - **Per player:** deaths/falls (per section and total), time for each section (first entry to completion, wall-clock), total time (first entry to finish), maze teleports taken without noticing, puzzle wrong answers and re-rolls.
  - **Playtime (Proposed approach):** true time played can't be measured across logouts. An approximation: add the time between two script triggers when the gap is short (e.g. under 5 minutes), and ignore longer gaps. Triggers are frequent in all three sections (checkpoints, falls, puzzle inputs), so this should be fairly close.
  - **Leaderboards:** heads in the finale (and maybe the hub) that show the top 5–10 for each stat, e.g. fastest per section, fastest overall, fewest deaths. A global list of player UUIDs that have finished each section; the head script builds the ranking when clicked.
  - **Technical (to check):** whether MSC lists have a sort method. If not, a small selection-sort with `@for` is fine at these sizes.
- **Narration:** see "Narrative" above.

## Solo vs co-op

- **Decided** (user, 2026-12-15): allow co-op, but make it worth little.
  - Per-player puzzle instances mean teammates' answers don't match.
  - Parkour can't be shared anyway.
  - In the maze, a friend can only point the way, and only until the walls shift.
- **Optional:** solo-only rooms, where entry checks the room's Region for other players and refuses (`Region(...).getPlayersInside()`, proven in Ocean).

## Open decisions

1. The three themes and settings: is "three kinds of loss" right, or does the user have another link in mind?
2. The narrator's voice: Claude to draft sample lines for one section, for the user to react to.
3. The user's existing puzzle ideas.
4. Which stats get leaderboards, and where the heads go.
5. Where to prototype on the test server, and which mechanic to test first. Suggested first: the relative-offset invisible teleport, then a collapsing jump.

Settled 2026-12-15: hub with any order; one setting and theme per section, ambiguous; co-op allowed but low value; stats and leaderboards instead of a finishers list.
