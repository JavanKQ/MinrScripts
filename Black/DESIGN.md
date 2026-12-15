# Black: design doc

Living document. Ideas are marked **Decided**, **Proposed** (Claude's suggestion, not yet agreed) or **Open**.

## Pillars

1. **Each section is black on its own.** Someone who only did the parkour, or only the maze, or only the puzzle, should feel they did a black map.
2. **Pure sections.** No parkour in the maze, no puzzles in the parkour. (**Decided**) One exception (user, 2026-12-15): an optional, easy mini parkour in the puzzle manor to clear your head, with its own leaderboard. It gives no progress and isn't on the puzzle path.
3. **Hard stays hard.** Guides, videos and AI help should save players as little as possible. Parkour already works this way. The maze and puzzle need scripting for it (see below).
4. **A marathon, not a prison.** Keys save, so players can stop and come back; they replay sections up to where they were. (**Decided**)
5. **Black.** Dark, gritty, horrible. The world tells the story, with very little narration and nothing corny.

## Structure

**Decided: a hub with three doors, played in any order** (user, 2026-12-15). The final door checks all three completion flags. Each section has **its own setting and its own theme**, left ambiguous and never explained. The themes are linked so that **any order works**: no section gives away another, and the meaning only comes together once all three are done.

The finale is not a fourth gameplay section. It's an ending room: run stats, leaderboards, and the last lines.

## Narrative

**Decided direction:** a narrator who chimes in now and then and slowly talks the player through what's happening, in the spirit of the narration in *Getting Over It*, but more poetic and more concise. There is no lore dump and no named guide. The places do most of the talking.

### Themes (**Decided**, user 2026-12-15)
One idea: each section is a different way of **losing something**, and the finale is what's left once all three are gone.

| Section | Loss | Setting (rough) | What the player feels |
|---|---|---|---|
| Parkour | your footing: control | **the void:** floating rooms, like moments in time, that you pass through one after another | effort, falling, starting again |
| Maze | your way: direction and memory | **a cave system** with shifting walls and collapsing debris, changing in a way that feels almost supernatural | doubt in your own map |
| Puzzle | your certainty: knowing | **a black manor** whose rules you have to work out | being wrong, often |
| Finale | everything: what's left is the black | the dark | quiet |

Each one stands alone; the link only shows once you've seen all three. The settings are the user's first ideas (2026-12-15) and **can still change**.

### How the narrator works (**Decided**, user 2026-12-15)
- **Short lines, rare.** One or two sentences, cold, second person ("you"), with poetic turns. `@delay 4s` between lines, as in Ocean.
- **When it speaks:**
  - entering a section for the first time, and at checkpoints (once per player, using the `story_seen` pattern from Ocean)
  - after falls and failures, at counts like the 10th, 50th and 200th fall (a reply to struggle, like *Getting Over It*)
  - coming back after a long break (the gap since the player's last-seen timestamp)
- **Any order without spoilers:** lines that tie the sections together are keyed to **how many** sections are done, not **which** ones. Finishing your first section always plays "first" lines, your second plays "second" lines, and your third plays the lines that join it all together. Each section's own lines only talk about that section.
- **Agency (Decided, user):** the narrator never says it controls anything, and never denies it either. When the cave shifts or a room falls away, the player can't tell whether the voice is behind it.
- **Writing:** the user writes or approves every line. Claude can draft.

### Draft lines (Claude, for discussion; none approved)
Style: second person, cold, short, with a little poetry. Nothing explained.

- **Hub, first arrival:** "Three doors. Behind each one, something you'll leave there."
- **Coming back after a long break:** "You came back. They usually do."
- **Parkour, first entry:** "Every room here was somewhere, once. You're only passing through."
- **Parkour, 10th fall:** "You fell. The moment didn't notice."
- **Parkour, 50th fall:** "Fifty. It's starting to know you."
- **Parkour, 200th fall:** "Falling is the one thing here you've mastered."
- **Maze, first entry:** "Remember the way in. It won't help, but remember it."
- **Maze, first time the walls shift near you:** "That wasn't there before. I didn't move it." *(pause)* "I didn't stop it either."
- **Maze, debris collapses behind them:** "Something gave way. Not because of you. Probably."
- **Puzzle, first entry:** "No one will tell you the rules. No one told the last one either."
- **Puzzle, 25th wrong answer:** "You're not guessing anymore. You're asking. It's answering."
- **First key (any section):** "You took something. It'll want something back."
- **Second key:** "Two. Lighter, somehow."
- **Last key:** "There's nothing left to take. Go and see what remains."


## Section 1: Parkour

**Setting (user idea, can change):** the void. Floating rooms, like moments in time, that you move through one after another. All black.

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

**Setting (user idea, can change):** a cave system. Walls shift and debris collapses, so the maze itself changes, almost supernaturally. The narrator never says whether it's doing it.

**Spin: the maze lies to you.** It's big and looks natural, like the top black mazes, with two extra layers of deception. (**Decided** direction)

- **Collapsing debris** (fits the cave): falls of gravel, cobble or blackstone (`/fill`) that close one route and open another, triggered from deep in the maze or on a timer. Each collapse is one wall-state change, so it works with the "shifting walls" system below.

- **Shifting walls.** The structure has several states, switched by `/fill`. A map someone draws is only right for one state.
  - **Open:** what switches the state — a global timer, triggers deep in the maze, or both.
- **Invisible teleports.** Two areas built identically. Crossing a line moves you between them with no visible change, so the only sign is your coordinates jumping.
  - Teleport by a relative offset (`/tp <name> ~D ~ ~`), which should keep facing and position within the block. **Untested:** it needs a test on the test server first.
  - Each block of the trigger line needs its own bind (same paste).
  - The destination needs to be loaded, so keep the copies within render distance or test how far they can be.
  - Coordinates can't be hidden per map (`reducedDebugInfo` is a world gamerule), so players who watch F3 will spot the teleport. That's fine: finding it is the point.
- **Checkpoints mark real progress**, like the 30-hour maze.

## Section 3: Puzzle

**Setting (user idea, can change):** a black manor.

**Spin: puzzles that can't be looked up and are hard to hand to an AI.** It can't be made impossible, only expensive. (**Decided** goal)

**No instructions** (**Decided**, user): nothing more than "test it and find out the rules yourself".

### Brainstorm: rooms in the manor (Claude, 2026-12-15; nothing picked yet)
Each room hides a rule set that players work out by trying things. Feedback goes through per-player channels (chat, sound, particles), and answers re-roll per player where it makes sense.

1. **The music room.** Note blocks or an organ. Each player's instrument maps notes to effects differently (a hidden, re-rolled mapping), with sound only for them. Builds on Ocean's note-block scripts.
2. **The portrait gallery.** Portraits (item frames) that turn when clicked, and turning one turns others, by a rule players have to find. A Lights Out-style puzzle with hidden links that change per attempt.
3. **The dining room.** Unseen guests have preferences. Players place items on plates, and the room answers with a sound or a candle going out. They work out who wants what, and the guests change per player.
4. **The clock room.** Grandfather clocks ticking only for that player (`/playsound`). An action only counts if it lands on the right beat, and the beat pattern is the rule to find. Hard to write down and pass on.
5. **The study.** Levers wired to a hidden state machine: the same lever does different things depending on the order of earlier pulls. Players infer the machine from the results. Re-rolled per player.
6. **The library.** Books with text in a per-player cipher. The key is learned by experimenting (pulling a book changes something), never given. Copying the text out is useless, because the cipher differs per player.
7. **The candle hall.** Lighting and putting out candles; some stay lit, some don't, depending on neighbours by a hidden rule (a cellular-automaton idea).
8. **The mirrored wing.** Two identical wings, and actions in one show up in the other with a twist (flipped, delayed or inverted). Players work out the twist.

**Finale of the section:** each room's result feeds into one last room, so no room can be skipped (see "A connected finale" under Levers).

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

## Interlocking progression (**Decided**, user 2026-12-15)

Sections aren't finished one at a time. **Each section has 3 stretches**, and the gate at the end of a stretch needs a **key earned in another section**. Example: to get past the first stretch of the maze you need the Maze Key, found at the end of the first parkour stretch. The sections stay pure (no parkour in the maze); only the progress is linked.

Why it fits: you give up something in one place to move on in another ("three kinds of loss"); the sections are tied together the whole way, not only at the final door; and nobody finishes while avoiding their weakest skill.

### Shape
- **3 stretches per section** (**Decided**). The **first stretch of every section is open**, so nobody is stuck at the start and any order works.
- **Not a standard loop** (**Decided**, user): mix it up. For example, the first maze stretch unlocks a puzzle gate and the second maze stretch unlocks a parkour gate, so a player might not touch the parkour for three stretches in a row.
- 6 keys: one at the end of stretches 1 and 2 of each section. 6 gates: before stretches 2 and 3 of each section. The end of stretch 3 completes the section, which the final door checks.
- **Draft key map** (Claude; P = parkour, M = maze, Z = puzzle; "M1" = the end of maze stretch 1):

| Key found at | Opens |
|---|---|
| M1 | Puzzle stretch 2 |
| Z1 | Maze stretch 2 |
| P1 | Maze stretch 3 |
| M2 | Parkour stretch 2 |
| Z2 | Parkour stretch 3 |
| P2 | Puzzle stretch 3 |

  - **No deadlock:** do all three first stretches → Maze 2 and Puzzle 2 open → Maze 2 opens Parkour 2 → Puzzle 2 opens Parkour 3 → Parkour 2 opens Puzzle 3. Maze 3 opens as soon as P1 is in hand.
  - **The user's example happens:** after Parkour 1, the parkour stays shut until Maze 2 is done, which can be three or more stretches later.
  - Every key opens a gate in a *different* section, so each section depends on both of the others.
  - Any new key map has to pass the same check: there must be an order in which every gate's key is earned before the gate is reached.
- **Narration:** lines that join the sections are keyed to how many keys you hold, not which ones.

### Keys are permanent, position isn't (**Decided**, user)
- **Keys are kept for good.** After leaving Black (other maps, logging off) and coming back, the player picks up every key they've earned **in the hub**, whenever they like.
- **Position in a section is not kept between visits.** Coming back, they work through each section again up to where they were. Their keys open the gates on the way, so the re-run is "play it again", not "earn it again".
- **Within a visit, normal checkpoints.** Not every missed jump is a total reset. The physical design (the user's job) keeps the parkour challenging but not unfun.

### Technical
- **Gates check a per-player record in the scripts** (**Decided**, user): `black_keys` (proposed format: a String list like `"M1,P1"`).
- **Keys are also physical items** (**Decided**), but only as a sign of what you've done and what's left. A player *can* hand one to a friend; it just won't open anything for them. The hub key shelf gives each player the keys their record says they've earned, as often as they like.
- **One Minr checkpoint, in the hub** (**Decided**). There are no Minr checkpoints inside the sections.
- **Checkpoints inside sections are handled by the scripts** (Proposed): each one stores its spot in a per-player variable, and the fall floor teleports there. They only matter during a visit; nothing important in a section lasts past the hub.
- **What clears them** (Proposed): arriving at the hub, either through the map's entrance or via the hub's Minr checkpoint. Simplest version: entering a section from the hub always starts it from the beginning, and the gates you hold keys for open as you reach them.

## Marathon systems

- **Progress saves** (**Decided**). Keys are kept for good; position within a section is kept only during a visit. See "Interlocking progression".
- **Gates:** mostly physical builds (**Decided**). Scripts only check flags where a build can't.
- **Stats and leaderboards** (**Decided**, user 2026-12-15). Track what players **can't** look up with server commands. Finishing itself is easy to look up, so there is **no finishers list**.
  - **Per player:** deaths/falls (per section and total), time for each section (first entry to completion, wall-clock), total time (first entry to finish), maze teleports taken without noticing, puzzle wrong answers and re-rolls.
  - **More stat ideas** (Claude, 2026-12-15; to pick from):
    - **Playtime per section and in total** (the user wants these for sure).
    - **Jumps in the parkour:** `getStatistic(statistic::jump)` before and after, the same delta trick as playtime.
    - **Distance walked in the maze:** `statistic::walkOneCm` deltas. "Blocks walked while lost" is a good stat for this map.
    - **Fastest clean run of each parkour stretch,** start to end with no fall. Players replay stretches on each visit anyway, so this rewards it.
    - **Longest run without falling.**
    - **Times the cave changed while you were inside.**
    - **Visits:** how many times a player came back to Black.
    - **Thinking time:** playtime spent in the manor, shown as its own stat.
    - **Mini parkour best time** (see below).
  - **Mini parkour in the manor** (**Decided** idea, user): a short, easy course somewhere in the manor for when players need to stop thinking. A start plate and an end plate, timed with `system::currentTimeMillis()`, and a head showing the fastest times. It gives nothing towards progress.
  - **Playtime:** the server already measures it, and MSC exposes it as `player.getTimePlayed()` (Long, milliseconds; in the docs' Player method list, not yet tested in game). It's the player's **whole-server** playtime, so it includes time on other maps. **Proposed:** every Black script the player triggers adds `getTimePlayed() - black_last_played` to their Black playtime (and to the current section), then stores the new value. If the jump is bigger than about 5 minutes, they were somewhere else in between, so add nothing (or a capped amount). Triggers are frequent in every section (checkpoints, falls, puzzle inputs), so this is close to the real time spent in Black and per section. Only snapshotting at section start and end would be simpler, but it would count days spent on other maps.
  - **Leaderboards:** heads in the finale (and maybe the hub) that show the top 5–10 for each stat, e.g. fastest per section, fastest overall, fewest deaths. A global list of player UUIDs that have finished each section; the head script builds the ranking when clicked.
  - **Sorting:** MSC lists have no sort method (the docs list `length`, `append`, `remove`, `clear`, `pop`, `reverse`, `shuffle`, `contains`, `find`, plus `sum`/`avg` for numbers). A small selection sort with `@for` works fine at these sizes.
- **Narration:** see "Narrative" above.

## Solo vs co-op

- **Decided** (user, 2026-12-15): allow co-op, but make it worth little.
  - Per-player puzzle instances mean teammates' answers don't match.
  - Parkour can't be shared anyway.
  - In the maze, a friend can only point the way, and only until the walls shift.
- **Optional:** solo-only rooms, where entry checks the room's Region for other players and refuses (`Region(...).getPlayersInside()`, proven in Ocean).

## Open decisions

1. The key map: the draft above, or another mix.
2. The narrator: react to the draft lines, and settle the voice.
3. Puzzle rooms: brainstorm further, using the user's ideas and the list above. Rule: no instructions.
4. Which stats get leaderboards, and where the heads go (finale, hub, the manor's mini parkour).
5. Settings: void rooms, cave and manor are first ideas, and can change.
6. Prototyping: later, once the idea is more polished (user).

Settled 2026-12-15: hub with any order; one setting and theme per section, ambiguous; co-op allowed but low value; stats and leaderboards instead of a finishers list; themes are "three kinds of loss"; narration keyed by count, not by which section; the narrator never claims or denies control; playtime from `getTimePlayed()` deltas; 3 stretches per section with keys from other sections, in a mixed map rather than a loop; keys permanent (collected in the hub), position not kept between visits; one Minr checkpoint (hub); keys are physical items as a sign only, while gates check the script record; no puzzle instructions; an optional mini parkour in the manor with a leaderboard.
