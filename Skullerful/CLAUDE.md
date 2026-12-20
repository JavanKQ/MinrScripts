# Skullerful (a map the user plays)

Skullerful is someone else's skull-placing puzzle map on Minr. The user is **playing** it, not building it, so there are no MSC scripts here. The user gives the rules and each level's layout; Claude gives back a solution.

- [Skullerful.md](Skullerful.md): every rule learned so far and every level's solution. This is the record: add each new rule and level there.
- [solver.py](solver.py): brute-force solver. Put the level in `LEVEL` and the skulls in `GIVEN` at the bottom, add any new colour to `COLOUR_RULES`, then run `py Skullerful/solver.py` from the repo root. It lists all solutions twice, once with walls blocking sight and once without; so far the answers have never depended on that.

## Working on a level

1. **Rules carry over from level to level.** A new level only adds rules or colours.
2. **Check the input.** The user has corrected their own input more than once: the colour name, the layout, and the skull count. If the solver finds nothing, or finds many answers, ask before guessing.
   - The user wrote "green"/"g" when they meant **lime**.
   - "Magenta" was renamed **orange** (same rule).
3. Run the solver and check the chosen answer by hand against every rule. Then reply with:
   - the grid in the solver's notation (row 1 at the top, columns counted from the left, starting at 1);
   - a table: square, skull, direction;
   - a short check of each rule.
   If there are several solutions, give one and say how many exist.
4. Save the level and answer in `Skullerful.md` marked "(not yet confirmed in game)". Once the user says it worked, change it to "(solved in game)". Commit and push after each change.

## Status (2026-12-20)

Levels 1–3 solved in game. Colours so far: lime, yellow, orange. Board pieces so far: magnets and numbers.
