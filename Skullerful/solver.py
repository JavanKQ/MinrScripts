"""Brute-force solver for Skullerful puzzles (zero.minr.org map).

Usage:  py Skullerful/solver.py          (solves the LEVEL below)
Edit LEVEL / GIVEN, run, read the solutions. Rules are in Skullerful.md.

Grid characters:
  .  empty square a skull can go on
  #  wall
  M  magnet
  0-9 number (that many skulls must face it)
Skull colours: L lime, Y yellow, P magenta (add new ones in COLOUR_RULES).
Directions: ^ up(north) > right v down < left.
"""
import itertools
import sys

DIRS = {"^": (-1, 0), ">": (0, 1), "v": (1, 0), "<": (0, -1)}
OPP = {"^": "v", "v": "^", "<": ">", ">": "<"}

# Unknowns, kept as switches so we can see whether an answer depends on them.
WALLS_BLOCK_SIGHT = True


def ray(grid, r, c, d):
    """Cells straight ahead of (r, c) in direction d, stopping at the board edge
    (and at walls if WALLS_BLOCK_SIGHT)."""
    dr, dc = DIRS[d]
    r, c = r + dr, c + dc
    while 0 <= r < len(grid) and 0 <= c < len(grid[0]):
        if grid[r][c] == "#" and WALLS_BLOCK_SIGHT:
            return
        yield r, c
        r, c = r + dr, c + dc


def skulls_seen(grid, skulls, r, c, d):
    return sum(1 for cell in ray(grid, r, c, d) if cell in skulls)


def neighbours(r, c):
    for dr, dc in DIRS.values():
        yield r + dr, c + dc


# Per-colour rules: f(grid, skulls, (r, c), direction) -> bool
COLOUR_RULES = {
    "L": lambda g, s, pos, d: skulls_seen(g, s, *pos, d) == 1,      # faces exactly one skull
    "Y": lambda g, s, pos, d: sum(n in s for n in neighbours(*pos)) == 1,  # next to exactly one skull
    "P": lambda g, s, pos, d: sum(n in s for n in neighbours(*pos)) == 2,  # magenta: next to exactly two skulls
}


def valid(grid, skulls):
    # Rule 3: same colour, same direction not allowed.
    seen = set(skulls.values())
    if len(seen) != len(skulls):
        return False
    # Colour rules.
    for pos, (col, d) in skulls.items():
        if not COLOUR_RULES[col](grid, skulls, pos, d):
            return False
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "M":
                # Rule 4: first skull in each direction faces the magnet.
                for d in DIRS:
                    for cell in ray(grid, r, c, d):
                        if cell in skulls:
                            if skulls[cell][1] != OPP[d]:
                                return False
                            break
            elif ch.isdigit():
                # Number: exactly that many skulls face it (any distance).
                facing = 0
                for d in DIRS:
                    for cell in ray(grid, r, c, d):
                        if cell in skulls and skulls[cell][1] == OPP[d]:
                            facing += 1
                if facing != int(ch):
                    return False
    return True


def solve(grid, given):
    spots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "."]
    pieces = [col for col, n in given.items() for _ in range(n)]
    sols = []
    for cells in itertools.permutations(spots, len(pieces)):
        # Skip duplicate orderings of same-colour skulls.
        ok = True
        for i in range(len(pieces) - 1):
            if pieces[i] == pieces[i + 1] and cells[i] > cells[i + 1]:
                ok = False
                break
        if not ok:
            continue
        for dirs in itertools.product(DIRS, repeat=len(pieces)):
            skulls = {cells[i]: (pieces[i], dirs[i]) for i in range(len(pieces))}
            if valid(grid, skulls):
                sols.append(skulls)
    return sols


def show(grid, skulls):
    out = []
    for r, row in enumerate(grid):
        line = []
        for c, ch in enumerate(row):
            line.append(skulls[(r, c)][0] + skulls[(r, c)][1] if (r, c) in skulls else ch + " ")
        out.append(" ".join(line))
    return "\n".join(out)


LEVEL = """
#M..
....
#.M#
#.##
"""
GIVEN = {"Y": 1, "L": 1, "P": 1}

if __name__ == "__main__":
    grid = [list(line) for line in LEVEL.strip().splitlines()]
    for block in (True, False):
        WALLS_BLOCK_SIGHT = block
        sols = solve(grid, GIVEN)
        print(f"walls block sight={block}: {len(sols)} solution(s)")
        for s in sols[:int(sys.argv[1]) if len(sys.argv) > 1 else 10]:
            print(show(grid, s), "\n")
