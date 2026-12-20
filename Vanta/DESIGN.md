# Vanta: design doc

Living document. Everything that still needs a test in game is collected in [TESTING.md](TESTING.md). Ideas are marked **Decided**, **Proposed** (Claude's suggestion, not yet agreed) or **Open**.

## Pillars

1. **Each section is black on its own.** Someone who only did the parkour, or only the maze, or only the puzzle, should feel they did a black map.
2. **Pure sections.** No parkour in the maze, no puzzles in the parkour. (**Decided**) One exception (user, 2026-12-15): an optional, easy mini parkour in the puzzle manor to clear your head, with its own leaderboard. It gives no progress and isn't on the puzzle path.
3. **Hard stays hard.** Guides, videos and AI help should save players as little as possible. Parkour already works this way. The maze and puzzle need scripting for it (see below).
4. **A marathon, not a prison.** Keys save, so players can stop and come back; they replay sections up to where they were. (**Decided**)
5. **Vanta, and then some.** Dark, gritty, horrible. The world tells the story, with very little narration and nothing corny.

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

### Narrator vs player thoughts
- **The narrator is oblique** (user, 2026-12-15): the first drafts were too direct. The narrator never comments on what just happened in so many words. It speaks around it, in images, and could be talking about the place, the player, or itself.
- **Player thoughts** (`&e<name>: &f&o...`, as in Ocean) carry the direct reactions. The user liked the first drafts as player dialogue, so they move here.

### Draft narrator lines, take 2 (Claude; none approved)
- **Hub, first arrival:** "Everyone who comes here leaves something. Few notice what."
- **Coming back after a long break:** "The dark kept your place. It didn't keep it warm."
- **Parkour, first entry:** "Not places. The moments places happened in."
- **Parkour, a fall milestone:** "Down is the only direction that has never lied."
- **Maze, first entry:** "Stone remembers every path. It just doesn't keep them."
- **Maze, after a shift:** "Nothing here moves. Things only stop being where they were."
- **Maze, after a collapse:** "It was always going to close. Someone only happened to be there."
- **Puzzle, first entry:** "The house has rules. It has never been asked to explain them."
- **First key:** "Something given. Something owed."
- **Last key:** "Nothing left to take. Only what remains."

### Ground rules, told sideways (user, 2026-12-15)
Players do need some ground rules, but **never stated outright**. The narrator hints at them in images: the cave breathes and never rests (so it moves), the house answers but never explains (so you have to test things). Each hint has to make sense *after* the player has met the rule, and stay vague *before*.

**When:** each hint plays once per player, **at the moment it's relevant**, not all at once at the entrance. For example, the "mouth" hint plays after the first collapse they see. A hint heard at the right moment gets remembered; a list read at the door gets forgotten. One or two general lines can play on a section's first entry.

**Draft hints (Claude, built on the user's examples; none approved):**

| Rule (never said) | Hint | When |
|---|---|---|
| Maze: the walls move | "The cave breathes. Slowly, but it breathes." | maze, first entry |
| Maze: the walls move | "Even a rock never rests." *(user's)* | the first shift they're near |
| Maze: it collapses on a clock | "Everything down here is falling. Some of it just takes longer." | stretch 1, partway in |
| Maze: it collapses on a clock | "It can only hold its breath for so long." | the first collapse they hear |
| Maze: a trigger near the start reopens it | "The mouth remembers what the throat forgets." | after their first collapse (the mouth = the entrance) |
| Maze: some places exist twice | "Some places down here were made twice." | near teleport 1, first time |
| Maze: turn around (teleport 1) | "Back is only forward, seen from the other side." | after they've been sent back a few times |
| Maze: wait, or find the trigger (teleport 2) | "Not every wall is a wall forever." | near teleport 2, after a while there |
| Maze: instincts lie | "The easy way is easy for a reason." | first wrong branch they finish (if detectable) |
| Glass cavern | "Clear was never the same as open." | entering the cavern |
| Parkour: blocks collapse under you | "Nothing here holds you for long." | parkour, first entry |
| Parkour: rhythms cycle | "Every moment here comes back around." | first cycling course |
| Puzzle: no instructions | "The house answers. It never explains." | puzzle, first entry |
| Puzzle: answers differ per player | "The house speaks to each guest in their own voice." | the first time they're near another player in the manor, or the first wrong answer |
| Puzzle: guessing is punished | "Guess, and the house rearranges itself." | after the first re-roll |
| Puzzle: the mirrored wing | "Every room here has a twin. The twin doesn't agree." | entering the mirrored wing |
| Keys: one section opens another | "What one place gives, another asks for." | the first key |

**Technical (Proposed):** one `vanta_hint_seen` list per player (the same idea as Ocean's `story_seen`). Each hint's trigger checks it, plays the line, and adds itself. Walk triggers at the right spots, and calls from the collapse, teleport and re-roll scripts for event-based hints.

### Player thoughts (from the first drafts; the user liked these as dialogue)
- **Cave shifts:** "That wasn't there before."
- **Debris collapses behind them:** "Something gave way. Not because of me. Probably."
- **Parkour, 10th fall:** "I fell. The moment didn't notice."
- **Parkour, 50th fall:** "Fifty. It's starting to know me."
- **Puzzle, first entry:** "No one's going to tell me the rules."
- **Coming back:** "I came back. Of course I came back."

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

### Hard without gimmicks (user, 2026-12-15)
The gimmicks (collapse, teleports, shifting walls) are seasoning. **The layout itself has to be hard to navigate with all of them turned off**, or the maze will feel cheap. The black maze the user finished had no gimmicks at all: it was built so that players tend to make the wrong decisions. The goal is to do that on purpose: **the design quietly nudges players toward the same wrong choices again and again, spread out enough that they don't notice the pattern for a long time.**

**Fair vs cheap:** a fair maze gives players all the information and lets their instincts mislead them. A cheap maze hides the information (pixel-hunting for a hidden gap, invisible rules with no trace).

#### The instincts to exploit (Claude)
At a junction, most players lean toward the path that is:
- **lighter, wider, taller, more open**
- **straight ahead**, the "good continuation", over a side turn
- **forward and away from where they've been**, over anything that feels like backtracking
- **toward a goal they can see** (a light, a structure, an opening in the distance)
- **built or decorated**, so it looks intended and important
- **new**, over something that looks like a place they've already been
- **level or upward**, over dropping into a pit or squeezing through a crack

And once on a path:
- **Sunk cost:** the longer they've walked down a branch, the more sure they are it's right.
- **Confirmation:** "progress" cues (going deeper, a new block palette, a grander space) feel like proof.
- **Landmarks:** they navigate by memorable features and trust those over their sense of direction.
- **Direction:** a slow, gentle curve doesn't register as a turn, so their mental map rotates without them noticing.

#### Techniques (Proposed)
1. **The true path is usually the unattractive exit:** narrower, darker, a side turn, a step back toward where you came from, down rather than up, away from the visible goal. **Not always**, though: if the "ugly" exit is always right, players learn to pick it. Some junctions are honest, so they can't fall back on a simple rule.
2. **Wrong branches are long, rich and rewarding.** Short dead ends are cheap to check. A wrong branch should be long, branch further, feel like progress (grand caverns, new palettes), and end somewhere confusing: a loop back to a place that looks new, or a dead end far from anywhere.
3. **Train, then betray.** The user's "subconscious loops". Early on, the attractive choice is right several times in a row (e.g. "follow the water" or "take the wider tunnel"), so the habit forms without anyone noticing. Later, the same kind of junction turns up in a different form, and the habit is now wrong. Spread these far apart, and vary how they look, so the pattern isn't spotted quickly.
   - This fits the **3 stretches:** stretch 1 mostly trains (honest junctions, habits form), stretch 2 betrays those habits, and stretch 3 mixes both and adds the collapse race.
   - The two teleports already follow this pattern (teleport 1 teaches "turn around", teleport 2 punishes it), so the whole maze speaks the same language.
4. **Landmarks that lie.** A few memorable features repeat with small differences (a fallen pillar, a pool, a skull), so players think they're somewhere they've been. Also: one big landmark visible from many places that the true path never heads straight toward. It pulls players along the wrong branches.
5. **Turns that don't feel like turns.** Long, gentle curves and near-symmetric junctions make players lose their heading, so a hand-drawn map quietly goes wrong.
6. **Use height.** A cave can stack paths above and below each other, with slopes that don't feel like changing level. A 2D map can't capture it, and players lose track of which level they're on.
7. **Limit sight lines.** Corners, low ceilings and darkness keep players from seeing far enough to plan ahead. Every junction has to be decided with too little information.
8. **Openings that are visible but look wrong**, never truly hidden. The true path can be a crack, a drop, or an alcove that looks like decoration, but it's in plain view. Spotting it is about doubting yourself, not hunting pixels.

#### Designing it on paper (Proposed)
Before building, list every junction in a table:
- what each exit looks like (light, width, direction, decoration)
- which exit a typical player would pick, and why
- which exit is correct
- whether this junction is honest, trains a habit, or betrays one

That table makes the "subconscious loops" deliberate and lets us check the ratio. A guess to tune in playtesting: roughly 2 in 3 key junctions mislead, with honest ones mixed in so players keep trusting their instincts just enough. Claude can turn the table into a checker that reports the ratios and how far apart each trained habit is from its betrayal.


### Stretch 3: the glass cavern (user idea, 2026-12-15)
**A separate maze** (**Decided**, user 2026-12-15): the glass cavern is its own build and its own generation, not part of the cave map. The cave map covers stretches 1 and 2 only. The cavern is still generated with the same tools, but as a separate project with its own entrance and finish. Players reach it from the end of stretch 2 by **a passage** (user, 2026-12-15, "probably").

The last stretch opens out into a **huge cavern, and the maze in it is built from dark glass**: a mix of greys and black (gray, black and light-gray stained glass, plus tinted glass). It's **3D**, with drop-downs and climbs.
- **The trap:** after two tight, dark stretches, seeing far *feels* like help. It actually makes things worse. There are fewer landmarks, paths blend into each other the further you look, and it's hard to tell where you are or which path in the distance is the one you're on.
- **It fits the plan:** after two stretches of "you can't see enough", now you can see everything and it still doesn't help. That's the last betrayal, and it ties in with "stretch 3 mixes both".
- **No collapse here** (**Decided**, user): the collapse stays in stretches 1 and 2. The cavern does its own work.

**Building notes (Claude, Proposed):**
- **Glass rendering helps the confusion.** Minecraft doesn't draw the faces between two touching blocks of the *same* glass, so a run of one colour reads as one solid shape and junctions vanish into it. A colour change draws an edge. Use same-colour runs to hide where paths split, and colour changes to suggest edges and turns that aren't really there.
- **Tinted glass blocks light, stained glass doesn't.** Behind tinted glass it goes dark; behind stained glass light carries. That gives two tools: tinted walls make "windows" of darkness, and light behind stained glass can draw the eye to the wrong path (the visible-goal pull from "Hard without gimmicks").
- **Keep it a maze, not parkour** (pure sections). Paths are **enclosed glass tunnels**, so nobody can fall off an edge. Climbs are stairs, slabs or ladders. Drop-downs are short, need no skill, and are **one-way**: a wrong drop can't be climbed back, only looped round, which makes each drop a real decision.
- **Depth reads as darkness.** Looking through several layers of tinted and stained glass, far paths fade to black. Layers that look close can be far apart, and the other way round.
- **The exit is visible early,** somewhere through the glass, and the true route keeps turning away from it.
- **Landmarks are rare on purpose.** The few that exist (a light, an odd block in the glass) are best repeated, so they lie (technique 4).

### The collapse (user idea, 2026-12-15; Proposed)
"It was always going to close", taken literally. Once you're in the maze, a part of it **collapses after a set time**, and then you can't reach it. Nobody tells you. The **only way to reopen it** is a trigger near the start that you don't know about.

**Difficulty verdict (Claude):** not too hard for black, **as long as each hidden rule leaves a trace** players can notice and connect. Hard-but-fair means the player can learn it from what happens in game. Unfair means nothing in game would ever tell them. Four things keep it fair:
1. **You see it open first.** Build the area so it's visible early (across a chasm, through a crack) and reachable on a natural route. Players need to know there *was* a way before they can miss it.
2. **The collapse is loud.** A rumble, dust particles and falling blocks (not blocks popping into place), heard by everyone in the cave. Players should know something happened, even if they don't know why.
3. **The trigger answers.** When the hidden trigger fires, something they can notice happens: a distant rumble, a different sound, dust near the start. After a few runs, "every time I passed *that*, it was open again" becomes something they can work out.
4. **The time limit fits a learned route, not exploring.** X is enough if you know the way and too little if you're wandering. That makes this part a "learn it, then do it" race, which is a different kind of hard from the rest of the maze.

A narrator line or player thought after the 3rd collapse can nudge without explaining. Thought: "It's on a clock. It has to be." Narrator: "Some doors only stay open for the ones who remember them."

**How it works (Proposed):**
- **One clock for everyone in the cave**, because blocks are shared: global `vanta_collapse_at`. Entering the maze starts the clock *only if the passage is open and no clock is running*. If it has already collapsed, entering does nothing.
- **The hidden trigger** (near the start) reopens the passage (`/fill` back to open) and starts a fresh clock. Anyone can use it, so in co-op a friend can "fix" it once they've worked it out. That's fine: they still have to know.
- **When the clock runs out:** teleport anyone standing in the collapse zone out (Region, as in the Ocean exit), then drop the debris.
- **Stages (optional):** instead of one collapse, several routes close one after another. The faster you are, the more routes are still open, which adds route-planning on top of the race.
- **Where:** stretches 1 and 2 only (**Decided**, user), not the glass cavern. Each collapse sits inside one stretch, so the clock doesn't run across the whole section. With the key loop, each visit replays the maze, so the race replays too.
- **How far along** (**Decided**, user 2026-12-16): the part you have to reach in time sits **about 70 to 80% of the way to the exit**, leaning a little sooner, so it isn't so brutal by the time players realise they must go back to the start. Generator v2 places it there by route time and works out the clock from the learned route (see "The generator, v2").
- **Making the realisation come sooner (Claude, built into v2):** a **viewpoint** earlier on the route where the collapse zone can be seen (across a chasm, through a crack), so players can tell it has closed before walking all the way there; and a **one-way chute** from the region just before the collapse back to the start region near the reset trigger, so a failed race costs a slide back rather than a long walk.

### The two teleports (user design, 2026-12-15)
**Teleport 1: turn around at once.** You can only get past the first teleport by *using* it.
- You walk down a corridor (A) and cross a hidden line that moves you to an identical corridor (B). Nothing looks different.
- The way on is to **turn around straight away** and go "back the way you came". In B, that direction is new ground, but it looks exactly like the corridor you just walked.
- If you take even one step forward first and then turn back, you cross a second hidden line and land back in A, so "going back" really does take you back. The trick only works if you turn around on the spot.
- Going forward in B leads on for a while, then quietly drops you back into A somewhere familiar, so it feels like the corridor just loops.

**Teleport 2: don't turn around.** Later, a second teleport looks like the first, but the lesson from teleport 1 is now wrong.
- Turning around after this one sends you back. The way on is **forward**, but forward is blocked by a wall.
- You have to **wait** for the wall to shift, or **find what shifts it** (a trigger somewhere nearby).
- The place is built to look identical to somewhere else you already know, e.g. a dead end you've seen before, so it doesn't occur to you to wait there or look for a trigger.

**How it works (Claude, Proposed):**
- Variables: corridor A, the line T in A (A x=10, as an example), and the identical corridor B at an offset D.
- **T in A** (one bind per block across the corridor): `/tp <name> ~D ~ ~` with a relative offset, so facing and position within the block stay the same. It also stores `vanta_tp_at` = now.
- **The return line in B is the arrival line itself** (B x=10), bound to send the player back to A. It only fires when the player walks *into* it from x=11. If they arrive on it and walk straight to x=9, it never fires.
  - **Guard:** if a teleport into a walk-bound block fires that block's script, B x=10 ignores triggers within ~1 s of `vanta_tp_at`, so arriving doesn't bounce you straight back. Simpler alternative: put the return line one block further, at B x=11, so arriving never touches it; stepping forward into x=11 then sends you back.
- **Teleport 2:** the same parts with the directions swapped. The line behind you in the copy sends you back, and the way forward is a shifting wall: either a global timer that opens it for a short window, or a hidden trigger nearby. Both go through the shifting-walls `/fill` states.
- **To test on the test server:**
  1. Does `/tp` with relative coordinates keep facing and momentum? A sprinting player might be carried into x=11 before they can turn. If so, use the x=11 variant, or move the return line to x=12.
  2. Does teleporting into a walk-bound block fire it?
  3. Does the destination render without a visible flicker (keep A and B close)?
- **Stat:** each time a player is sent back counts as "teleported without noticing".
- **Co-op tell:** a friend in A sees you vanish. That's a clue, and it fits "co-op, low value": it helps once.

### v1 is too easy: the layered direction (**Decided**, user 2026-12-16)
**The user's answer** (2026-12-16): go with the layers. Veins are **a mix of styles**, to keep it interesting, but **no sound-guided vein**. It needs to be bigger; **we'll feel the size out as we generate**. The time targets are fine for a player who remembers everything perfectly, but real players **should get lost a lot**. **Wrong turns should cost a lot of time**, because the maze is very large and **wrong ways are designed as if they could be right**. Built as generator v2 (next section but one).

**The user's read** (2026-12-16): not enough consequential decisions; with a good mental map, stretch 1 would take under an hour. Players sprint-jump, they don't walk. One of the hardest mazes on the server has an "overworld" and several interconnected "underworlds": you cross the overworld to find underworld entrances, and each underworld is a small maze with several exits that drop you somewhere else in the overworld.

**The numbers agree** (`vanta-5`, at sprint-jump speed, about 7 blocks a second):
- The correct route of each stretch is about 1.7 minutes of running.
- A player with a perfect mental map (the mapper bot) finishes stretch 1 in about **18 minutes** and stretch 2 in about **15**.
- Only a forgetful player (the explorer bot) takes hours: about 4 hours in stretch 1, under 1 in stretch 2.
- So v1 punishes forgetting, not bad decisions. A good mapper isn't slowed down.

**Why:**
1. **Wrong turns are cheap.** Many side branches are 1 to 3 cells. Even the long ones cost a few minutes, and you find out quickly that you're wrong.
2. **It's easy to map.** Everything sits on an 8-block grid with evenly spaced levels, so it can be drawn on graph paper. Mazes that are black resist being mapped.
3. **One scale of decision.** Every choice is a corridor junction; nothing is a big, expensive choice.

**Scaling the same thing up doesn't fix it.** A 10-level, 500-block cube is more of the same: longer, not harder, and the Board dislikes huge uniform volumes.

**Proposed: two layers, like the user's example.**
- **The overworld ("the Hollow"):** a big natural cavern, not a grid, with chasms, cliffs and walls that split it into regions you can't cross directly. You navigate by sight and by landmarks.
- **The underworlds ("veins"):** self-contained pocket mazes inside the rock, each in a **different style**, each with 2 to 4 exits that come out in **different regions** of the Hollow. Some exits are one-way; some veins connect straight to other veins.
- **Decisions get expensive.** Which vein to enter and which exit to take are the big choices, and a wrong exit puts you in the wrong region, where getting back costs another vein. Each big mistake costs 10 to 30 minutes, not 30 seconds.
- **Mapping gets hard where the layers join.** The Hollow is irregular, and vein exits can come out in places that look alike (the twin idea from the teleports). Knowing how the layers connect is the real maze.
- **Vein styles** (variety the Board likes; all pure maze, no parkour): the v1 corridor grid (it becomes one style, not the whole maze); a tight 3D crawlway; a twin vein (the teleports); a collapsing vein (the timer); a shifting-wall vein; ~~a dark vein guided by sound~~ (dropped, user 2026-12-16); a vertical shaft maze.
- **It fits what's designed:** the two teleports, the collapse and the shifting walls become features of particular veins. Gate A sits in a region you can only reach through the right chain of veins.
- **The macro plan already exists:** the user's MinecraftMazeGenerator v3 plans exactly this shape: regions joined by one-way transitions, a guaranteed minimum number of journeys, and every place recoverable. Its region planner can plan the Hollow, with veins as the transitions.

**Measuring it:**
- Time at sprint-jump speed, not cell steps.
- A new number, **the cost of a wrong decision:** the average time lost when the mapper bot takes a wrong vein exit or branch.
- Targets for a player with a perfect mental map (to set; the hardest maze on the server is about 30 hours in total): for example, at least 3 hours for stretch 1 and 5 for stretch 2.

**Scale (rough):** per stretch, a Hollow of about 250 x 250 blocks and 40 to 60 tall, with 10 to 15 veins of roughly 50 x 50 x 25. That's bigger than v1's 163 x 40 x 163, but spread out and varied, not one big cube. (v2 came out larger: see below.)

### The generator, v2: the Hollow and its veins (built 2026-12-16)
The tool is [tools/maze/vanta_maze2.py](tools/maze/vanta_maze2.py) (`py vanta_maze2.py` in that folder; settings in `config_v2.json`, defaults at the top of the script). It reuses v1 to carve the veins. Output goes to `tools/maze/out/v2-<seed>/`. The current pick is **`tight-7`** ([report](tools/maze/out/v2-tight-7/report.md)); the first v2 pick, `hollow-10`, is kept for comparison.

**Veins packed against the caverns (Decided, user 2026-12-16).** In `hollow-10` almost half the correct route was spent walking tunnels (typically 50 to 75 blocks, up to almost 200, from a vein to its cavern): filler with no decisions. The fix (the user picked option 1 of 3) is the **tiles layout**, now the default:
- The plan is a **checkerboard of uneven tiles** (56 to 64 blocks): caverns on one colour, blocks of rock on the other. Each rock block holds **one or two veins** (a low one, and sometimes one stacked above it: the upper layer).
- A vein only opens into the **caverns on its four sides, straight through the wall**, so tunnels are short (about 16 blocks typical, rarely over 40). What's left of a tunnel is mostly height: a **climb or a drop** where a mouth sits above or below the cavern floor. One-way exits always sit at least 4 blocks above the floor, so they're real drops.
- **Ledges** are passages where two caverns meet at a corner, dropping from one into the other.
- Because tunnels no longer eat time, the maze got **more veins instead** (6 x 6 and 6 x 7 tiles, 8 and 9 veins on the route, 26 and 30 veins), so the time comes from decisions.
- **What changed in feel:** each region is now its own cavern chamber rather than part of one open Hollow you can see across. Windows, cracks and chasms between neighbouring caverns (to see places you can't reach yet) are hand work. Seen from above, the caverns sit in a loose grid; hand-shaping should hide that.
- `{"layout": "free"}` in the config brings back the first layout (to rebuild `hollow-10`).

**How it's built:**
- **Regions of the Hollow** are placed on a plan; the correct route runs through neighbouring regions. Each region gets a **rank** (its place along the route). Regions off the route (**decoys**) hang off the rank they're nearest to.
- **Progress only comes from the correct exit of the correct vein.** Every other exit, and every ledge, lands in a region of the same rank or lower. An exit into a lower rank is always a one-way drop (a two-way one would be a back door that skips ahead). So every wrong way **leads somewhere**, often to a region that looks new, and never to a short dead end. That's "wrong ways designed as if they could be right".
- **Every region on the route offers at least two veins,** and decoy regions have veins of their own, so a wrong choice can run through several places before it brings you back.
- **Veins** come in three styles, mixed at random: **corridor grid** (v1's 5-wide corridors, 6x6 cells on 3 levels, about 51 x 31 x 51), **crawlway** (3x3 tunnels, 9x9 on 4 levels, about 47 x 22 x 47) and **shaft maze** (mostly vertical, 5x5 on 6 levels, about 32 x 38 x 32). Each has one entrance and 2 to 4 exits.
- **Short dead ends are gone inside veins:** any branch under 4 cells is either joined into a loop or removed, so a wrong branch is long or loops round.
- **Heights (tiles layout):** cavern floors at y+6 to y+13, low veins from y+0, upper veins stacked 3 blocks above them; about 80 blocks tall in all.
- **Set pieces are placed, not yet built:** the collapse vein (about 70 to 80% along the route), teleport 1 (stretch 1, about 40%) and teleport 2 with its shifting wall (stretch 2, about 50%) are always grid veins on the route; one or two other veins get shifting walls. **Lookalike landings** are marked: wrong exits whose landing should be built to look like the correct exit's.
- **The collapse:** nothing after the collapse vein can be reached any other way. The reset trigger is in the start region, everything before the collapse can get back to it, there's a viewpoint and a chute (see "The collapse"), and the report gives the **clock**: the learned route from the trigger to the collapse vein's far exit, times 1.3.

**Timed at sprint-jump speed** (7.1 blocks a second; climbing 2.5; a second to look around at each junction):
- a **mapper** (perfect memory) and an **explorer** (corridors fade after an hour, but the Hollow's landmarks, the mouths it has tried and any vein whose exits it has all found stay remembered, as a player's notes would);
- **the cost of a wrong choice:** the mapper's time from leaving the correct route until it's further along than where it left;
- candidates are scored on hitting the targets (3 h and 5 h for perfect memory), a high cost for big wrong choices, the explorer finishing, a realistic total of at most 30 hours, and no veins crossing.

**`tight-7`** (current pick, tiles layout):

| | Stretch 1 | Stretch 2 |
|---|---|---|
| Plan | 361 x 362 blocks, about 80 tall | 366 x 421 blocks, about 80 tall |
| Caverns / veins (on the route) | 18 / 26 (8) | 21 / 30 (9) |
| Correct route, knowing the way | 7.4 min | 7.9 min |
| Perfect memory | 6.3 h | 6.3 h |
| Realistic player | 6.0 h | 6.6 h |
| Cost of a big wrong choice (median / mean / worst) | 15 / 43 / 156 min | 13 / 35 / 112 min |
| Collapse vein on the route | 63 to 77% | 68 to 74% |
| Collapse clock (learned route x 1.3) | 7.5 min | 8.0 min |

**`hollow-10`** (first v2 pick, free layout, long tunnels):

| | Stretch 1 | Stretch 2 |
|---|---|---|
| Plan | 371 x 334 blocks, 75 tall | 349 x 362 blocks, 75 tall |
| Regions / veins (on the route) | 12 / 18 (6) | 14 / 21 (7) |
| Correct route, knowing the way | 7.6 min | 8.9 min |
| Perfect memory | 4.7 h | 5.6 h |
| Realistic player | 4.3 h | 4.8 h |
| Cost of a big wrong choice (median / worst) | 36 / 131 min | 21 / 71 min |
| Collapse vein on the route | 73 to 84% | 61 to 70% |
| Collapse clock (learned route x 1.3) | 8.5 min | 8.5 min |

**Output:** `viewer.html` (added 2026-12-16, because the SVG plans were too busy to read): an interactive 3D view of both stretches. Open it in a browser (it loads three.js from a CDN, so it needs internet). Orbit around the Hollow; step through the correct route one vein at a time (←/→); click a vein or region to see what it is and where each of its mouths leads; inside a vein, show one level at a time. `py make_viewer.py <seed>` rebuilds it for an existing pick (the generator is deterministic per seed); `vanta_maze2.py` writes it for every new pick. The page is `viewer_template.html` plus the data. **`vanta_preview.zip`** (added 2026-12-16, so the user can see it as Minecraft without the server): a datapack for a **singleplayer creative world** (Minecraft 26.x; pack format 88 to 200). It builds both stretches at real scale with `/fill` (every command within the vanilla 32,768-block limit, spread over game ticks): solid deepslate, each vein in its style's stone (deepslate bricks = corridor grid, tuff = crawlway, blackstone = shaft maze), caverns roughed in as domes with cobbled deepslate floors, tunnels, chimneys and floor holes, and ledges. Floating labels (`labels_on`/`labels_off`) and a raw-gold trail along the route inside veins (`trail_on_1`/`trail_off_1`) can be switched on. Steps are in its README and at the top of `make_datapack.py`; `py make_datapack.py <seed>` rebuilds it, and the generator writes it for every new pick. It checks its own geometry: every tunnel reaches its cavern, none runs into another vein, none crosses another tunnel, and a flood fill confirms each mouth joins its vein to its cavern. **Tried in game on 2026-12-19 (26.3):** it builds, the trail works, and the user walked stretch 1 to the finish and loved the feel. The first `goto` landed inside rock (fixed: it now looks for a standing spot); the finish now has a gold pillar and the reset trigger a lodestone. **Natural build (2026-12-19, after the user's first look: veins felt like "a 3x3 grid hollowed out", it must be completable in adventure mode, entrances should be harder to notice, and no mono-block surfaces).** The pack now builds the maze the natural way ([tools/maze/natural.py](tools/maze/natural.py); the old look is `--boxy`). Same maze, same junctions and links, worn into a cave: veins get uneven walls, doorways narrowed to w-2 unless the passage is inviting (lure +1) or a squeeze (lure -1), closed sides pulled in here and there, rubble on the floor, gouged ceilings and alcoves where there's rock to spare; climbs are holes in a corner of the floor choked with **twisting vines** (climbable in adventure mode by holding jump); one-way drops land in a **water** pool. Caverns get uneven floors (talus at the walls), noisy domed ceilings, pointed dripstone, small pools and boulders. A mouth above the floor is reached by a **path up the cavern wall** (a ramp along the wall) or, where that won't fit, **vines up the wall**, with a rock shelf across to the mouth if the vines have to sit away from it; a mouth below the floor is a vine-filled pit; drops land in water. **Hidden mouths** (lure -1) end in a 2 x 2 crack; **inviting ones** (lure +1) have glow lichen round them. **One-way exits** have a 3-block step down inside their tunnel, a few blocks before the cavern, so they stay one-way whatever is built in the cavern later. **Block mixes** per surface, in patches about 4 blocks across: grid veins 50% deepslate bricks, 10% cracked, 20% smooth basalt, 20% blackstone; crawlways mostly tuff (with deepslate, cobbled deepslate, smooth basalt, dripstone block); shaft mazes mostly blackstone (with basalt, smooth basalt, deepslate); cavern walls deepslate with cobbled deepslate, tuff, blackstone, basalt, a little coal ore and calcite; cavern floors cobbled deepslate, deepslate, tuff, gravel, blackstone, smooth basalt (all in `PALETTES` at the top of natural.py). **It checks itself like an adventure-mode player** (walk, step up 1, fall up to 3 or into water or vines, climb vines): every passage both ways, every climb both ways, every drop down only, every mouth the way the maze says (one-way exits can't be entered, not even by jumping across), every ledge one way, start to finish, no water that can spill, and no two unrelated spaces touching. `tight-7`: 0 problems in both stretches. About 144,000 and 163,000 commands (about 1 to 2 minutes of building each in game). `play_1` / `play_2` drop you at the start in adventure mode. Still not in it: lighting (night vision stands in), the set pieces (teleports, collapse, shifting walls, lookalikes), and the chute back to the start (only labelled). **Underneath, a vein is still a lattice of cells** (that's how the vein maze is made); the natural build only wears the shapes down. **Stage 1 of the look-and-feel rebuild (2026-12-19): near-black blocks and light.** Palettes are now near-black per place and per floor/wall (`PALETTES` in natural.py; concrete powder only with solid under it and never touching water). Light (`light_up` in natural.py, settings at the top of its section): crypt cells get black candles, mine cells soul lanterns, ash-tube cells magma seams with an ember glow, caverns glow-lichen patches and ember cracks; cells and mouths with an inviting way get a pool 75% of the time, plain ones 25%, hidden ones never, route cells a little less. Then every walkable spot darker than light 5 gets an invisible light block (level 8). Light is worked out block by block like Minecraft's block light. `tight-7`: about 15% of walkable spots in pools of 8 or more; nothing below 5. Candles and lanterns are only placed where they block no way through. Still to come: the vein types as places (stage 2), climbs and landings without vines (3), cavern wall climbs and false leads (4), hidden entrances (5). Also `plan_stretch1.svg` / `plan_stretch2.svg` (and `_solution`): the Hollow from above with regions, veins (style and height range), mouths (grey = two-way, orange dashed arrow = one-way drop), ledges, chute, entrance, finish, reset trigger, viewpoint and collapse vein; the solution numbers the veins in order. `veins/s<stretch>_V<n>.svg` (and `_solution` for veins on the route): all levels of one vein side by side, with mouths labelled by the region they open into and the route's level changes numbered. `worldedit_stretch1.txt` / `_stretch2.txt`: rock and carving **for the veins only** (the caverns, tunnels and ledges are hand work), in Greenie WorldEdit-sized edits. `report.md`: the numbers, the route step by step, the collapse, set pieces and a table of veins.

**Honest limits of v2:**
- **The bots are a lower bound.** They never miss a mouth in a dark cavern, never mistake one region for a lookalike, and the collapse race, teleports and shifting walls aren't simulated. Real players will be slower, so the realistic-player hours above are the floor, not the forecast.
- **It's big:** about 360 x 360 to 370 x 420 blocks per stretch and 80 tall, so roughly **780 x 420 x 80** for both side by side. Fewer or smaller veins shrink it, at the cost of time. Ask admins once we've settled the size.
- **Upper veins mean tall climbs and drops:** a mouth of a stacked vein can sit up to about 60 blocks above its cavern floor. The natural preview handles them with water landings, paths up the wall and long vine climbs; a 40-block vine climb works but may feel like a chore, so watch for it in play.
- **The caverns are generated shapes** (the natural preview gives them floors, ceilings, dripstone, pools, boulders and climbs). The views between them, landmarks and lookalikes are still design work.

### The cave's look and feel (decided by the user 2026-12-19, after the natural preview)
Answers to a round of questions; anything marked *(Claude's call)* is a proposal the user can overrule.

- **Near-black, but navigable.** Black enough that players plausibly miss several real and fake ways on a run and have to pay close attention, yet they can move confidently. Main blocks: black concrete, black concrete powder, coal block, blackstone, polished blackstone, obsidian; dark greys (deepslate, basalt, smooth basalt, tuff) only where an edge or step must read. Use any 26.3 block. **Block updates are off** in the user's world and in the Minr region (blocks only change if they update themselves), so gravity blocks like concrete powder are fine. Concrete powder still hardens next to water, so it never touches water *(Claude's call)*.
- **Light levels:** the dimmest walkable places at **light 5** (user, 2026-12-19, after trying 3 without night vision: a touch brighter, because the server warns against dark maps and the darkness is an aesthetic choice not to overdo), pools at about 8 to 12, and slightly more candles, lanterns and lit patches. **Lure strength** *(Claude's call)*: a cell or mouth by an inviting wrong way gets a pool 75% of the time, a plain one 25%, a hidden one never; the right way is usually a little darker.
- **Light: pools, never pitch black.** Lit pools with dim stretches between; ideally never total darkness (a faint sourceless light where needed). Sources mixed by place: **glow lichen, embers, sourceless light** (invisible light blocks). **Each vein type has its own light source**, natural to its setting. **Light is part of the lure plan:** inviting wrong ways are often better lit, the right way often darker, not always.
- **Each vein type is a different kind of place**, not just a different path:
  - **Corridor grid = sunken crypt:** carved halls of a buried crypt, half eaten by the cave: tiled floors, pillars, arches, wall niches with remains, collapsed parts breaking into raw rock. Light: black candles (a few lit) and sourceless glow in niches. Climbs: broken stone stairways and rubble steps.
  - **Shaft maze = charred mine:** our own dark mineshaft, not the vanilla kind: a mine that burned long ago. Blackened timber frames, sagging walkways, chains, broken rails, cobwebs. Light: a few soul lanterns still hanging, soul-campfire embers. Climbs: ladders on charred timber.
  - **Crawlway = ash tubes:** old lava tubes cooled black: smooth curved walls, ash underfoot (black concrete powder), cracks with dying embers. Light: magma seams in walls and floor recesses (never where you walk: magma hurts). Climbs: stepped basalt ledges.
- **No twisting vines** (too bright). Climbs are built per type, as above.
- **Landings: a mix of soft landings** suited to the type: water for tall drops (reads near-black in low light), cobwebs, rubble or ash piles and shorter steps for short ones.
- **Ways into veins, all mixed in, all adventure-mode:** plain tunnels; **hidden trapdoors** (a wooden trapdoor in the floor over a 1x1 drop or ladder); **crouch gaps** (1.5 high, under a slab or ledge; only sneaking gets you through); **curtains** (openings behind things you can walk through, like hanging roots or vines). **No fall-through floors** (user, 2026-12-19: powder snow and scaffolding are too pale to hide). Players should be forced to pay close attention or miss them.
- **Cavern climbs feel like climbing the cave wall**, not staircases: you see an entrance high up and don't know if you can reach it until you try. Moves: **step-ups and easy jumps** (gaps of 1 to 2 blocks, no sprint). Pure maze, no real parkour.
- **False leads, as natural generation would make them:** climbs that stop short, climbs to a ledge with no entrance, climbs whose real start is somewhere else, and shallow recesses that look like mouths. They should look natural, not placed.

### The generator, v1 (built 2026-12-16)
The tool is [tools/maze/vanta_maze.py](tools/maze/vanta_maze.py): plain Python, no packages needed. Run `py vanta_maze.py` in that folder; settings are in `config.json` (anything not set there uses the defaults at the top of the script). Output goes to `tools/maze/out/<seed>/`. The current pick is **`vanta-5`** ([report](tools/maze/out/vanta-5/report.md)). The report lists each stretch's route level by level, with every climb and drop numbered in order and its block position.

It was written fresh rather than ported, because the v3 code is tied to the old maze's coordinates and 3x3 corridors. It keeps v3's ideas: plan the layout first, a directed graph with one-way drops, validation, seeds and SVG maps.

**What v1 does:**
- **Roomy corridors** (user, 2026-12-16): 5 wide and 5 tall, with 3 blocks of rock between corridors and 4 between levels. That leaves room for shaping the cave by hand.
- **No coordinates yet:** everything is relative to the maze's lowest north-west corner. `--origin X,Y,Z` turns the checklist into world coordinates once the region exists. Current size: **163 x 40 x 163 blocks, 4 levels** (set in `grid`). Ask admins for a region a bit bigger than that.
- **Two stretches, interleaved in 3D**, joined only by the gate at finish A. The entrance is on the top level's edge; A is near the middle of a middle level (so following one wall doesn't work, as the Board asks); B is on the edge of the lowest level, where the passage to the glass cavern starts.
- **A long correct route** ("spine") in each stretch, about 80 and 95 cells (in `vanta-5`, about 744 blocks of walking each), with long side branches. It's lengthened mostly sideways: **at most 10 level changes per route** (2026-12-16). The first version yo-yoed between levels 20 to 30 times, which was hard to follow on the map and would feel arbitrary in game. `vanta-5` has 4 (stretch 1) and 7 (stretch 2); the many other climbs and drops in the maze are side routes. Loops, chambers and drops are only added if they don't cut the correct route below 85% of its length. That's the Board's warning about new paths creating an easy route.
- **Chambers:** 8 to 10 small rooms per stretch (2x2 to 3x3 cells with the inner walls removed), so it isn't all corridors.
- **Climbs and one-way drops** between levels. No player can get permanently stuck: every place can still reach the finish.
- **Lures:** each passage is inviting (wide and lit, a yellow dot on the map), normal, or a squeeze (3x3). On the correct route, early stretch 1 is mostly honest, late stretch 1 is mixed, and stretch 2 mostly misleads. In `vanta-17`, 13 of 35 junctions on the route mislead in stretch 1, and 24 of 36 in stretch 2.
- **Simulated players**, run on every candidate:
  - a **mapper** (perfect memory, tries the most inviting unexplored way first)
  - an **explorer** (the same, but forgets what it walked more than 800 steps ago, about half an hour)
  - right- and left-hand **wall followers**
  - a **random walker**
- **Picking:** 30 candidates; the hardest one whose explorer still finishes both stretches in at least 80% of runs wins. **A realistic player must be able to finish:** candidates where the explorer never finished were hiding a trap, which reads as frustration rather than difficulty. No wall follower may solve stretch 1.
- **`vanta-5`:** the mapper walks about 11x the correct route in stretch 1 and 8x in stretch 2. The explorer walks about 140x in stretch 1 (finishing in 83% of runs) and 20x in stretch 2. Wall followers fail both stretches. Stretch 2 is the easier one for now; tuning comes with the set pieces.

**Output per maze:**
- `level_N.svg` and `level_N_solution.svg`: a floor plan per level with block coordinates. On the solution maps, arrows show the direction, and **numbered tags mark the level changes in order** (user request, 2026-12-16): "3↓" means leave this level here (the 3rd change), "3" on the other level means arrive here, then follow the line to "4↓" or "4↑".
- `worldedit.txt`: the checklist. 18 rock fills, then about 1,400 carving boxes, each one `//pos1`, `//pos2` and `//set air` with coordinates.
- `layout.json`: everything, for later tools.
- `report.md`: the numbers.

**Honest limits of v1:**
- **About 1,400 carving edits** (about 4,200 typed commands) is a lot by hand. Options: an admin runs a one-time `/fill` build script made from the same list (one import), fewer and longer corridors, or carving by hand from the maps for some parts.
- **It still looks like a grid** from above. Chambers help; the cave shape comes from shaping by hand. A later version could vary corridor widths and bend runs.
- **Not in it yet:** the set pieces (the two teleports with their twin areas, the collapse zone and its trigger, the shifting walls), and the habit training is generic ("inviting is right") rather than tied to specific habits such as following water. Those come next, in the set-piece file.
- **The bots are models, not people.** They rank candidates against each other; they don't predict hours of play. Playtesting decides.

### Building it: a generator (Proposed, 2026-12-15)
Start from the user's **MinecraftMazeGenerator** (GitHub `JavanKQ/MinecraftMazeGenerator`, branch `global-maze-architecture`, the v3 code). Copy the parts we need into `Vanta/tools/maze/` and leave that repo as it is.

**What it already does (v3):**
- A grid of 3x3 corridor cells with 1-block walls, on 3 floors with real footprints and coordinates.
- **Plans the topology first, then the blocks:** 10 regions spread over the floors, joined by 25 one-way elevators and drops. It guarantees the shortest route needs exactly 9 floor changes, and that you can always get back from anywhere (the graph is strongly connected).
- Each region is carved as a random spanning tree (Kruskal) plus a percentage of loops.
- Seeded, so the same seed always gives the same maze. Heavy validation, and a stress test over many seeds.
- SVG blueprints for each floor, with a solution overlay.

**What carries over:** planning in layers (topology, then cells, then blocks), the directed graph (one-way drops are already supported, which the glass cavern needs), validation, seeds, and the SVG blueprints.

**What has to change for Vanta:**
1. **Designed, not random.** A random spanning tree is hard in a uniform way. Vanta's difficulty comes from *designed* junctions ("Hard without gimmicks"). So the big structure is **written by hand** in a data file, and the generator only fills in between the set pieces.
2. **Lures on every exit.** Each corridor carries attributes (width, light, height, direction, up or down, decorated, toward the visible landmark). The generator makes the true path usually the less attractive exit, with honest junctions mixed in, per the junction table.
3. **Wrong branches are long and branch further** (sunk cost), instead of short random dead ends. The existing `adjust_finish_approach_v3.py` (a hand-tuned "sweep" spine) is a first step in this direction.
4. **Several states.** Shifting walls and collapses are edges that open and close. The validator checks every state: the maze can be finished, and the collapse zone is only reachable within the time limit when the route is known.
5. **Teleports and twins:** pairs of regions built identically, joined by hidden teleport edges. Teleport 1 needs a turn-around, and teleport 2 needs a wall shift.
6. **Two finishes in one map** (**Decided**, user 2026-12-15). The cave map holds stretches 1 and 2. The current generator has one entrance and one finish, so it needs:
   - **Finish A:** the end of stretch 1. This is the key gate, and stretch 2 starts right behind it.
   - **Finish B:** the end of stretch 2, which leads on to the glass cavern (a separate maze).
   - **Proposed:** the two stretches are generated together, and the only link between them is the gate at finish A. The validator checks that stretch 1 runs from the entrance to A, that stretch 2 runs from A to B, and that no passage, drop or teleport crosses between them anywhere else.
   - **Proposed:** the two stretches can interleave in space (side by side, or stacked on different floors), so players can catch glimpses of stretch 2 (across a chasm, through a crack) long before they can get there. This fits "you see it before you can reach it", and makes the cave feel like one place.
   - Gimmicks per stretch: teleport 1 and a collapse in stretch 1; teleport 2 and a collapse in stretch 2 (draft).
7. **Cave shapes:** natural caves, not a uniform 3x3 grid. Keep a grid underneath for the logic, and draw the blueprint as a guide the user builds organically. The glass cavern is the most grid-like part.

**The new piece: simulated players.** Measure difficulty instead of guessing:
- **Instinct bot:** always takes the most attractive exit. How long does it take, and where does it loop?
- **Habit bot:** learns a habit in stretch 1 ("wider is right") and keeps using it. The betrayals should catch it.
- **Random bot:** a baseline.
- **Mapper bot:** remembers where it has been (like a player with a hand-drawn map). Shifting walls and twins should break its map.

Run thousands of seeds and keep the ones where the bots do worst, while a player who reads the clues can still win. That turns "make players choose wrong" into something we can measure.

**Waiting on bounds** (user, 2026-12-15): no generating until admins have set up regions, so the user can claim space in the map. Then the user gives corner coordinates and height ranges.

**Getting blueprints into the world** (Proposed; the user's rank has limited WorldEdit, so we try things):
1. **By hand from the blueprints** (the default; it always works). One SVG per floor with coordinates printed on it, plus a solution overlay. That's how the user built their earlier maze. The cave look is added while building anyway.
2. **WorldEdit commands the user can type,** if their rank allows `//pos1`, `//pos2` and `//set` (or `//walls`). The generator can print the wall runs as boxes, merged into as few as possible. Faster than placing blocks, and only needs basic WorldEdit.
3. **RULED OUT (2026-12-19, staff):** Minr doesn't import maps or builds, "including via transferring schematics or by running scripts that set blocks" (https://forums.minr.org/threads/importing-maps-isnt-allowed.8439/). ~~A schematic (`.schem`) loaded by an admin.~~ The user's rank can't use `//schem`, and players can't upload files, so an admin would have to put the file on the server and paste it. It's the fastest, but it needs admin help, and it's worth asking once.
4. **RULED OUT (2026-12-19, same rule):** ~~A one-time build script~~ (`@bypass /fill`, as Ocean already uses), imported by an admin, that fills the skeleton walls in chunks with `@delay` between them. Each `/fill` is limited to 32,768 blocks. It's a fallback if 2 and 3 aren't possible.

**What the user's WorldEdit allows** (full rules in [../WorldEdit_Greenie.md](../WorldEdit_Greenie.md)): edits of up to **125,000 blocks with no side longer than 200** (64,000 and 100 until the user found the real limits, 2026-12-20), touching at most 40 regions, only inside regions where the user is a member and the worldedit flag is on, only in the worlds theta or epsilon. `//set`, `//replace`, `//walls`, `//hollow`, `//copy`/`//paste`, `//stack`, `//move`, `//line`, `//curve`, `//sphere` (radius up to 20), `//smooth`, `//naturalize` and small brushes (radius 5) are all allowed. **No schematics** (`//schem` isn't allowed), so option 3 needs an admin. Option 2 works by **splitting the work into chunks** (e.g. 40x40x40, 100x64x10 or 100x100x6):
- **Carve, don't build:** a cave is dug out of rock, so (a) fill the whole volume with solid rock in chunks under 125,000 blocks, then (b) carve each corridor run as an air box (`//set air`). Corridors are small boxes, far under the limit.
- The generator merges cells into as few boxes as it can and prints a numbered checklist: each line gives the two corners and the command, so building is copy, paste and tick off. A few hundred lines for a big maze.
- Then the user shapes it into a cave: `//smooth`, the smooth, morph and splatter brushes (radius 5), `//sphere` for chambers (radius up to 20), `//curve` for winding tunnels, and random patterns such as `//set 60%blackstone,40%deepslate` for natural-looking rock.
- **Twin areas for the teleports:** build area A once, then `//copy` and `//paste` it at the offset. The copy is exact, which is what the invisible teleports need (each paste under 64,000 blocks and 100 per side).
- **Place by hand:** pressure plates and redstone can't be set or copied with GWE.
- **Gravity blocks don't fall in WorldEdit regions.** If the maze region keeps the worldedit flag, gravel and sand placed by the collapse scripts won't fall (see TESTING.md).

**The build plan (built 2026-12-20; the user: "as easy as can be"):** `py build_plan.py <seed>` writes `out/v2-<seed>/build/stretchN.txt`, every WorldEdit command in order, within the real limits (**125,000 blocks, no side over 200**, found by the user 2026-12-20). `py build_helper.py <seed> N` puts the next command on the clipboard each time you press F8 in game (T, Ctrl+V, Enter; F7 back, F6 again; progress is saved). You still send every command yourself, so it is typed WorldEdit, not a script. `tight-7`: **3,979 + 4,713 edits** (11,935 + 14,137 commands; about a third fewer if `//pos x,y,z x,y,z` works, TESTING.md 31). Order per stretch:
1. Solid rock: the whole stretch in the cavern rock mix (84 and 98 edits).
2. Per cavern: **rough-out** boxes in 4-block layers, only where the finished cave is air, so nothing that must stay is cut (about 19 per cavern, clearing about 60%; the rest is shaped by hand with brushes); the **tunnels** from each vein mouth, exact before wearing (and never where the preview had to leave rock); the **ledges**, exact. A note per tunnel says how you reach it (walk, climb, drop, pit), whether it's one way, hidden (ends in a 2x2 crack) or inviting (light it).
3. Per cavern, after shaping by hand: the floor mix on the top of every floor (`//replace "!air <air" ...`), and the pools.
4. Per vein: **exact**. Each level is carved whichever way takes fewer edits: carve the corridors, or open the whole level and put the walls back. Then squeezes (one low box along each line of them), the holes between levels (where the preview has them: a corner of the cell, never two in one corner), the vein's wall and floor mixes, and water 1 deep under every hole you drop down. A note lists the climbs to fit by hand. Where a vein's full-width corridors would come within a block of something else (once in `tight-7`), the plan puts that rock back.
5. By hand: light, dripstone, boulders, climbs, wearing the veins and tunnels down, the markers (start, finish, reset trigger; coordinates in the plan).
Checked by replaying every edit: all 56 veins come out exactly as the maze, all 8,034 same-level passages are walkable, and nothing carved joins two places the preview keeps apart. Considered and dropped: `//stack`ing the cell grids saves nothing (the merged corridors already cover the cells); the rest of the count is the maze itself.

Only 1 and 2 are allowed (2026-12-19): everything is built on Zero by the user, by hand or with typed WorldEdit. Staff also said: if a build takes inspiration from someone else's, credit the authors and make it derivative enough not to be plagiarism (our layout is generated from our own design, so this is about decoration ideas). What the user's rank can actually do is in TESTING.md.

**Order of work:**
1. ~~Port the v3 core, with two finishes (A and B).~~ Done as v1 (fresh code, same ideas).
2. ~~Add lure attributes and the bots, and tune.~~ Done in v1; tuning continues.
3. Write the set pieces in a data file: teleports and twins, the collapse zone and its trigger, shifting walls, the specific habits to train and betray.
4. Add maze states, teleports and the gate.
5. Bounds from the admins, then world coordinates (`--origin`).

## Section 3: Puzzle

**Setting (user idea, can change):** a black manor.

**Spin: puzzles that can't be looked up and are hard to hand to an AI.** It can't be made impossible, only expensive. (**Decided** goal)

**No instructions** (**Decided**, user): nothing more than "test it and find out the rules yourself".

### Rooms in the manor (user picked 4, 2026-12-15)
The user liked the **mirrored wing, the library, the clock room and the music room**; the portraits, dining room, study and candle hall are dropped for now. All four still follow the rules above: no instructions, and feedback through per-player channels.

**Three kinds of puzzle, one per stretch** (**Decided**, user 2026-12-15):
1. **Stretch 1: observation.** A clue puzzle, not a mechanical one. Players look at different parts of a room, take the hint they're given, and work out what it all means without operating anything. The answer is typed (`@prompt`, proven in Ocean).
2. **Stretch 2: mechanical.** Rules found by testing (the "no instructions" puzzles).
3. **Stretch 3: the finale,** which brings the first two together.

**Proposed fit for the rooms:**
- **Stretch 1, observation: the library** (reworked below: the key is read from the room, not worked out with the shelves).
- **Stretch 2, mechanical: the music room and the clock room.**
- **Stretch 3, finale: the mirrored wing.** The twin of the library has small differences from the original, and spotting them is the observation half. Those differences give the *target*, and the machinery from stretch 2 (twisted, as in a mirror) is how you *reach* it. Observation tells you what; testing tells you how.

#### Observation puzzle: keeping it hard to look up (Proposed)
A clue room is the easiest kind of puzzle to screenshot and hand to someone, or to an AI. Blocks are shared, so everyone sees the same room. Ways to keep it expensive:
- **The room is shared; the question isn't.** The room holds many details (stopped clocks, book colours, stains, portraits, candles, odd blocks). Each player gets **their own hint**, re-rolled per player, which points to a different set of those details. A screenshot of the room is useless without your hint, and your hint is useless without the room.
- **Details you only see from one spot.** Blocks scattered around the room that line up into a shape or symbol from exactly one viewpoint (perspective art). A screenshot from anywhere else shows nothing.
- **Details that need being there:** something only visible in darkness or when lit, a sound only you hear while standing in one place, something seen through a window into another room.
- **Wrong answers cost.** A wrong typed answer re-rolls your hint and locks you out for a while, so guessing a list of answers doesn't work.
- **Spread over the room.** No single viewpoint shows everything, so one picture isn't enough.


#### Music room
- An organ of note blocks. The room reacts to the **intervals** between the notes you play, not the notes themselves. The rule to find is that absolute pitch doesn't matter.
- Each interval moves something in the room: a chandelier drops a step, a door opens a crack, a candle goes out. Which interval does what is **re-rolled per player**.
- Feedback for one player only: a short echo (`/playsound ... record <name>`) and particles (`/particle ... force <name>`).
- Goal: get the room into one state (e.g. every door open) using the right series of intervals. Builds on the Ocean note-block scripts, but plays differently from the Ocean song.

#### Library
**Stretch 1, observation (reworked 2026-12-15).** Nothing to operate.
- Every player gets **their own hint** (a written book, or a line from the narrator) that is different for each player.
- The hint points into the room: which shelves, which colours, which details, read in which order. The library is full of details, and most of them don't matter for any one player.
- Players put the pieces together and type the answer at a lectern (`@prompt`).
- Option: the hint is a short text in a per-player cipher, and the **key is in the room**, e.g. the order of book colours on a shelf, or a symbol that only lines up from one spot. Copying the text out is useless without both the room and your own cipher.
- The answer feeds the finale (the mirrored library's differences build on it).
- *Earlier mechanical version (chiseled bookshelves change a line the lectern reads) is parked. It could return in stretch 2 if wanted.*

**Spread over several rooms** (**Decided**, user 2026-12-15). The library stays a modest size, and the observation puzzle uses other parts of the manor too. Rooms can combine, and some clues about the library are only seen from **somewhere else**, e.g. an upper window in another room that looks down into it.

**Finding the vantage points** (user idea): part of the puzzle is a search. Players have to find the right spot to look from themselves. Ideas (Claude, Proposed):
- **The upper window:** from a room above, looking down into the library, the floor (carpet colours, a pattern of shelves, light on the floor) forms a shape or symbol you can't see from inside the library.
- **Through a keyhole or a gap:** a one-block hole in a wall gives a narrow view of one exact spot. Only from there do certain details line up.
- **From outside:** a window seen from the grounds, or from a balcony, shows part of a room that's hidden from within.
- **A mirror:** a mirrored view (built as a reversed copy of the room behind glass) that shows a detail backwards, which ties in with the mirrored wing in stretch 3.
- **Perspective art:** blocks scattered in a room that form a symbol from one spot only.

**Keeping the search fair:** vantage points are never marked, but the room *frames* them, so a careful player can spot "this is a place to look from": a chair facing a window, a worn spot on the floor, a lone candle by a gap in the wall, a telescope. The player's hint can point at them sideways too ("where the house watches itself").

#### Clock room
- Several grandfather clocks, each ticking only for that player (`/playsound`), at **different rates and pitches**. The rates are re-rolled per player.
- An action (a lever, a button) only counts on the right beat, e.g. when two particular clocks tick together. The rule to find is which beat counts.
- Hard to hand off: it's rhythm and sound, heard by one player only, and it changes per player.
- Alternative: every action in the room moves a hidden clock forward, and doors open only at certain hidden times. Players learn the cycle from the chimes.

#### Mirrored wing
- Two identical wings (fits the maze's identical places, so the map has a shared language without mixing sections).
- What you do in one wing shows up in the other **with a twist**: flipped left-right, delayed by a few seconds, on/off inverted, or shifted one room over. Finding the twist is the rule.
- The goal is in the wing you can't act in directly; you have to reach it by acting in the other one.
- **Stretch 3 version:** the wing mirrors the earlier rooms. The melody runs backwards, the cipher reverses, the clocks run counter-clockwise. You use what you learned, turned inside out.
- Blocks are shared, so the mirroring is real block changes. The twist could re-roll each time the wing resets rather than per player.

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
- **A loop** (**Decided**, user 2026-12-15, after trying a mixed map). Each section's keys open the next section in the loop: **Parkour → Maze → Puzzle → Parkour**.

| Key found at | Opens |
|---|---|
| end of Parkour 1 | Maze stretch 2 |
| end of Maze 1 | Puzzle stretch 2 |
| end of Puzzle 1 | Parkour stretch 2 |
| end of Parkour 2 | Maze stretch 3 |
| end of Maze 2 | Puzzle stretch 3 |
| end of Puzzle 2 | Parkour stretch 3 |

- **No deadlock:** all three first stretches are open, and their keys open all three second stretches; the second stretches' keys open all three third stretches. The end of stretch 3 completes the section, which the final door checks.
- **Narration:** lines that join the sections are keyed to how many keys you hold, not which ones.

### Keys are permanent, position isn't (**Decided**, user)
- **Keys are kept for good.** After leaving Vanta (other maps, logging off) and coming back, the player picks up every key they've earned **in the hub**, whenever they like.
- **Position in a section is not kept between visits.** Coming back, they work through each section again up to where they were. Their keys open the gates on the way, so the re-run is "play it again", not "earn it again".
- **Within a visit, normal checkpoints.** Not every missed jump is a total reset. The physical design (the user's job) keeps the parkour challenging but not unfun.

### Technical
- **Gates check a per-player record in the scripts** (**Decided**, user): `vanta_keys` (proposed format: a String list like `"M1,P1"`).
- **Keys are also physical items** (**Decided**), but only as a sign of what you've done and what's left. A player *can* hand one to a friend; it just won't open anything for them. The hub key shelf gives each player the keys their record says they've earned, as often as they like.
- **One Minr checkpoint, in the hub** (**Decided**). There are no Minr checkpoints inside the sections.
- **Checkpoints inside sections are handled by the scripts** (Proposed): each one stores its spot in a per-player variable, and the fall floor teleports there. They only matter during a visit; nothing important in a section lasts past the hub.
- **What clears them** (Proposed): arriving at the hub, either through the map's entrance or via the hub's Minr checkpoint. Simplest version: entering a section from the hub always starts it from the beginning, and the gates you hold keys for open as you reach them.

## Marathon systems

- **Progress saves** (**Decided**). Keys are kept for good; position within a section is kept only during a visit. See "Interlocking progression".
- **Gates:** mostly physical builds (**Decided**). Scripts only check flags where a build can't.
- **Stats and leaderboards** (**Decided**, user 2026-12-15). Track what players **can't** look up with server commands. Finishing itself is easy to look up, so there is **no finishers list**.
  - **Per player:** deaths/falls (per section and total), time for each section (first entry to completion, wall-clock), total time (first entry to finish), maze teleports taken without noticing, puzzle wrong answers and re-rolls.
  - **Picked** (user, 2026-12-15):
    - **Playtime per section and in total.**
    - **Playtime per stretch,** e.g. how long each puzzle stretch took. Stretch time works the same way for all three sections.
    - **Jumps in the parkour:** `getStatistic(statistic::jump)` before and after, the same delta trick as playtime.
    - **Blocks walked in the maze:** `statistic::walkOneCm` deltas.
    - **Fewest falls in the parkour** (user). It replaces "longest run without falling", which a timed version would reward idling for.
    - **Visits:** how many times a player came back to Vanta.
    - **Thinking time:** playtime spent in the manor.
    - **Mini parkour best time** (see below).
  - **Maybe:** a run counted in checkpoints rather than time, e.g. "most rooms cleared in a row without falling". It can't be idled. Also "times the cave changed while you were inside": the cave won't change often, so this stat would be small.
  - **Dropped:** fastest clean run of each parkour stretch.
  - **Mini parkour in the manor** (**Decided** idea, user): a short, easy course somewhere in the manor for when players need to stop thinking. A start plate and an end plate, timed with `system::currentTimeMillis()`, and a head showing the fastest times. It gives nothing towards progress.
  - **Playtime:** the server already measures it, and MSC exposes it as `player.getTimePlayed()` (Long, milliseconds; in the docs' Player method list, not yet tested in game). It's the player's **whole-server** playtime, so it includes time on other maps. **Proposed:** every Vanta script the player triggers adds `getTimePlayed() - vanta_last_played` to their Vanta playtime (and to the current section), then stores the new value. If the jump is bigger than about 5 minutes, they were somewhere else in between, so add nothing (or a capped amount). Triggers are frequent in every section (checkpoints, falls, puzzle inputs), so this is close to the real time spent in Vanta and per section. Only snapshotting at section start and end would be simpler, but it would count days spent on other maps.
  - **Leaderboards:** heads in the finale (and maybe the hub) that show the top 5–10 for each stat, e.g. fastest per section, fastest overall, fewest deaths. A global list of player UUIDs that have finished each section; the head script builds the ranking when clicked.
  - **Sorting:** MSC lists have no sort method (the docs list `length`, `append`, `remove`, `clear`, `pop`, `reverse`, `shuffle`, `contains`, `find`, plus `sum`/`avg` for numbers). A small selection sort with `@for` works fine at these sizes.
- **Narration:** see "Narrative" above.

## Solo vs co-op

- **Decided** (user, 2026-12-15): allow co-op, but make it worth little.
  - Per-player puzzle instances mean teammates' answers don't match.
  - Parkour can't be shared anyway.
  - In the maze, a friend can only point the way, and only until the walls shift.
- **Optional:** solo-only rooms, where entry checks the room's Region for other players and refuses (`Region(...).getPlayersInside()`, proven in Ocean).

## Board check (2026-12-16)
The Board's guide is in [../Board_Guidelines.md](../Board_Guidelines.md). The user's note: a map that is only frustratingly hard gets sent back, and very high quality is what gets a hard map accepted. Vanta against the guide:

**Already in line:**
- **Maze:** not solvable by following a wall (A is in the middle, checked by bots); roomy 5x5 corridors, not 2x1 halls; chambers and three different maze styles (corridors, the cave's set pieces, the glass cavern) for variety; the shortest route is tracked and protected.
- **Puzzles:** per-player instances handle co-op and resets; everything is self-contained (no outside websites or videos).
- **Barriers:** none planned. Cracks between stretches are visibly too narrow to pass, so nothing looks reachable that isn't.

**Risks to handle:**
1. **Replaying sections each visit** (position isn't kept). **Decided: keep the replay** (user, 2026-12-16). Players learn the maze and puzzles and build muscle memory for the parkour, so the replay gets fast; keys don't act as checkpoints.
2. **Hidden rules** (the collapse trigger, the puzzles' rules, the teleports). The guide frowns on *required* information that's very hard to find unless the map makes clear something must be found. The narrator hints and the "every hidden rule leaves a trace" checks cover this, but only playtesting with people who know nothing can prove it (the guide's "hindsight bias").
3. **Darkness:** dark is fine when it's meant to be, but players must not struggle in places that should be readable. Build and check at "Moody" brightness with normal gamma.
4. **Palettes:** a black theme risks monopalettes. Mix blocks everywhere: the rock pattern (deepslate, cobbled deepslate, tuff, blackstone, basalt), the manor, the void rooms, the glass cavern's greys and blacks.
5. **Floating rooms in the parkour:** the guide accepts floating structures that are detailed and make sense, not single floating blocks. The "moments in time" rooms fit if every jump is part of a room or object.
6. **Parkour balance:** no single jump much harder than the rest; failsafes at chokepoints; checkpoints after long sections.
7. **Typed answers:** accept any capitalization and make the expected format clear. Needs a lowercase method in MSC (see TESTING.md).
8. **Writing:** proofread every narrator line and thought.
9. **Playtesting:** the whole map, in adventure mode, by people with no inside knowledge. The Testing phase (pre-submission board) can find testers.

## Open decisions

1. Narrator: react to take 2 (more oblique), and settle the voice.
2. Puzzle rooms: stretch 1 observation (library?), stretch 2 mechanical (music, clock), stretch 3 finale (mirrored wing). The fit is confirmed. The observation puzzle spans the library plus other rooms (windows, vantage points players find themselves). Next: pick the rooms and vantage points, and design the details and hints.
3. Maze: the layered direction is decided and built as generator v2 (current pick `hollow-10`; see "The generator, v2"). Next: the user looks at the v2 plans and vein maps and says how the size and feel compare to what they want (it's about 350 x 350 x 75 per stretch); then the set-piece file (twins, the collapse zone, shifting-wall states, habits to train and betray). Earlier note (v1): look at the v1 maps (`tools/maze/out/vanta-5/`); size and feel; then the set-piece file. Building method (WorldEdit boxes in chunks under 64,000 blocks, then shaping by hand; see "Getting blueprints into the world"), and the set-piece file. Plan in "Building it: a generator". Maze: the layout comes first ("Hard without gimmicks"): pick the habits to train and betray, and start the junction table. Then the collapse timer (stretches 1 and 2 only: one collapse each, or stages?). Stretch 3 is the glass cavern, a separate maze generated on its own. The two-teleport design is set; its open questions are in TESTING.md.
4. Which stats get leaderboards, and where the heads go (finale, hub, the manor's mini parkour).
5. Settings: void rooms, cave and manor are first ideas, and can change.
6. Prototyping: later, once the idea is more polished (user).

Settled 2026-12-15: hub with any order; one setting and theme per section, ambiguous; co-op allowed but low value; stats and leaderboards instead of a finishers list; themes are "three kinds of loss"; narration keyed by count, not by which section; the narrator never claims or denies control; playtime from `getTimePlayed()` deltas; 3 stretches per section with keys from other sections, in a loop (Parkour → Maze → Puzzle → Parkour); keys permanent (collected in the hub), position not kept between visits; one Minr checkpoint (hub); keys are physical items as a sign only, while gates check the script record; no puzzle instructions; an optional mini parkour in the manor with a leaderboard; oblique narrator plus direct player thoughts; four puzzle rooms (music, library, clock, mirrored wing); two maze teleports (turn around at once, then don't).
