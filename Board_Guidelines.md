# The Board's guide to good map making (summary)

The Board reviews every map a Green submits. This is a faithful summary of their guide "good map making", pasted by the user on 2026-12-16. It applies to every map in this repo.

**The user's note on how the Board judges** (2026-12-16): the server holds high standards. A map that is just plain hard, frustratingly so, will likely be denied or sent back for changes. A map whose quality is through the roof (aesthetics, attention to detail, and scripting that elevates it) will probably be accepted as it is. **Quality is what lets a very hard map through.**

The guide says it can't cover everything, that "good" is partly subjective, and that there are exceptions to every point. It judges five things: aesthetics, parkour, mazes, puzzles, and playtesting.

## Aesthetics
The server's aesthetic bar is higher than almost any other server with user-made maps, and it keeps rising. A map can still pass with a minor issue if it isn't egregious.

- **Monopalettes:** an area built from one block, even if floor, walls and ceiling each use a different single block. One of the most common and most objective problems. Large areas of one block need more.
- **Overly contrasting palettes:** too many blocks, or blocks that clash (e.g. purpur and sponge). Contrast can work (black and white rooms). Less is sometimes more.
- **Floating block parkour:** discouraged as most of a map. Floating platforms or structures can work when they're detailed and make sense in the setting (Outpost, Sakura).
- **Cube-shaped rooms:** discouraged unless reshaped or filled with something interesting (Torsion). Rounded, uniquely shaped areas look better, more so at scale. One huge room limits variety and leaves too much empty space overhead. Detailing edges and corners helps.
- **Lighting:** dark or unlit areas are fine when they're meant to be atmospheric or disorienting. A sign of bad lighting: players struggle in an area that should be lit, or it's much darker than similar areas. **Build and check with "Moody" brightness** and normal gamma.
- **Lack of depth:** long flat stretches with no change in height or depth (like the inside of a cardboard box). Add ceiling fixtures, hills and valleys, wall patterns and recesses. Matters most in big rooms and "natural" terrain.
- **Language and storytelling:** proofread all writing (signs, dialogue, scripts) for spelling, grammar and punctuation. Ask the Board or another Green if unsure. A story has to make sense in the map. Dialogue shouldn't be unneeded, awkwardly placed, random or insulting to the player, unless that's the point. Signs: don't check line lengths with texture packs or OptiFine.
- **Barrier blocks:** discouraged. It's frustrating when something looks reachable but isn't. Use natural barriers (walls, hills) instead.

## Parkour
- **Balancing:** no single jump or section much harder than the rest. Difficulty can rise gradually.
- **Failsafes:** where failing loses progress, especially chokepoints and the end of long stretches. Needed less in hard maps; judged by testing.
- **Integration:** parkour woven into the environment, or at least anchored to it physically or thematically.
- **Directional cues:** when the route isn't clear, mark it (signs, carpets, torches, heads, blocks), especially where a wrong turn costs a lot. Not always needed if the route is intuitive.
- **Skips:** limit unintended skips. Think about no fall damage, saturation and damage boosting. Retest after Minecraft updates.
- **Checkpoints:** after long sections, before unavoidable-death sections, after very hard jumps. Or make it nearly impossible to lose progress (E3).

## Mazes
- **2D mazes:** shouldn't be solvable by following one wall ("right/left walling"), most of all at yellow and above. If both start and end touch the outer edge, it's wallable. Put the exit somewhere in the middle and make sure paths fully surround it. Add loops by breaking walls.
- **3D mazes:** most sit between two styles, both valid and about equally hard:
  - **Branch mazes:** a long correct path with groups of wrong branches that don't interconnect (Aquarium).
  - **Elitist mazes:** a short fastest path inside a huge volume of wrong paths (Wolly Mammoth).
  - Also **layered** (similar 2D layers joined in 3D, Aquarium) vs **erratic** (hard to picture in 2D, Wolly Mammoth). Both kinds can be mixed in one map.
- **Corridors:** avoid only 2x1 halls (claustrophobic, monotonous). Mixing maze types gives a sense of progress and openness (Duat).
- **Shortest route:** track the start-to-end distance and the fastest path. New paths can accidentally create a much easier route.

## Puzzles
- **Hindsight bias:** the maker always underestimates difficulty. Have several people with no inside knowledge test it.
- **Hints:** a *required* hint shouldn't be very hard to find unless the puzzle makes clear that something must be found. Hints work best as optional rewards for exploring.
- **Presentation:** nothing in the room should get in the way of understanding the puzzle (stray buttons, misleading signs) unless that's the point. Keep decoration clearly separate from puzzle information (Recursion).
- **Resets and setups:** puzzles must reset after completion and/or when a new player enters, so nobody walks through a solved room.
- **Co-op:** think about how the puzzle works with several players at once. A limit on players is possible in extreme cases (Frienemy).
- **Sustainability:** don't depend on outside things that can disappear (videos, websites, software). Riddle and trivia answers shouldn't change over time.
- **Inputs:** make the expected format clear (words vs letters, spaces). **Accept answers in any capitalization** unless exact case is stated. Players who know the answer but type it "wrong" get very frustrated.

## Playtesting
Play the whole map yourself and have others play it, **in adventure mode**, before submitting. It finds balance problems, skips, missing checkpoints, cues and failsafes. The Testing phase (pre-submission board) is an underused way to find testers. Only submit finished maps.
