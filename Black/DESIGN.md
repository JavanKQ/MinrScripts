# Black: design doc

Living document. Ideas are marked **Decided**, **Proposed** (Claude's suggestion, not yet agreed) or **Open**.

## Pillars

1. **Each section is black on its own.** Someone who only did the parkour, or only the maze, or only the puzzle, should feel they did a black map.
2. **Pure sections.** No parkour in the maze, no puzzles in the parkour. (**Decided**)
3. **Hard stays hard.** Guides, videos and AI help should save players as little as possible. Parkour already works this way. The maze and puzzle need scripting for it (see below).
4. **A marathon, not a prison.** Progress saves, so players can stop and come back. (**Decided**)
5. **Black.** Dark, gritty, horrible. The world tells the story, with very little narration and nothing corny.

## Structure

**Proposed: a hub with three doors, played in any order.**
- When a player is stuck in one section, they can work on another. That fits "not commit to this and nothing else".
- The final door checks all three completion flags.
- The other options were a fixed order, or a random order per player. A random order adds little once players are mid-run, and it makes the map harder to explain.

The finale is not a fourth gameplay section. It's an ending room: run stats, the finishers list, and the last lines.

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
- **Stats** (**Decided**, details proposed). Total time from first entry to finish is wall-clock time; time spent playing can't be measured across logouts.
  - Parkour: falls.
  - Maze: times teleported without noticing.
  - Puzzle: wrong answers and re-rolls.
  - Shown on a head at the end, and checkable on the way.
- **Finishers list** (**Open**). A script would keep it automatically: finishing appends the name, and a head shows the count and the most recent names. No manual upkeep needed.
- **Narration** (**Proposed**). Little of it, cold and second person, with no named guide. The places do the talking.

## Solo vs co-op (Open)

- **Proposed:** allow co-op, but make it worth little.
  - Per-player puzzle instances mean teammates' answers don't match.
  - Parkour can't be shared anyway.
  - In the maze, a friend can only point the way, and only until the walls shift.
- **Optional:** solo-only rooms, where entry checks the room's Region for other players and refuses (`Region(...).getPlayersInside()`, proven in Ocean).

## Open decisions

1. Order: the hub-and-any-order proposal, or something else?
2. The setting of each section under the "Black" theme.
3. The user's existing puzzle ideas.
4. Solo or co-op.
5. Finishers list: yes or no.
6. Where to prototype on the test server, and which mechanic to test first. Suggested first: the relative-offset invisible teleport, then a collapsing jump.
