"""Brute-force solver for Skullerful puzzles (zero.minr.org map). Rules are in Skullerful.md.

Usage (from the repo root):
    py Skullerful/solver.py Skullerful/levels/Level4.txt            # list the solutions
    py Skullerful/solver.py Skullerful/levels/Level4.txt --save 1   # write solution 1 into the level file
    py Skullerful/solver.py Skullerful/levels/Level4.txt --check    # check the saved solution
Then run  py Skullerful/viewer.py  to rebuild the viewer pages and the solutions in Skullerful.md.

Level file (levels/LevelN.txt):
    name Level 4
    status unconfirmed            # or: solved (once it worked in game)
    given Y3 L2                   # colour letter + count
    board
    ##.1                          # . empty  # wall (raised block)  x flat but unplayable  M magnet  digit = number
    #.M.
    solution                      # written by --save; same grid, skulls as colour + direction
    #  #  .  1
    #  Y> M  .
    note Anything worth remembering about the level.

Skull directions: ^ up(north) > right v down < left. Colours are in COLOURS below.
"""
import itertools
import os
import re
import sys

DIRS = {"^": (-1, 0), ">": (0, 1), "v": (1, 0), "<": (0, -1)}
OPP = {"^": "v", "v": "^", "<": ">", ">": "<"}
DIR_WORDS = {"^": "up", ">": "right", "v": "down", "<": "left"}

# Each colour: name, display colour, rule kind, number. The viewer reads this table too, so a new
# colour whose rule is one of these kinds only needs a line here. A new KIND of rule needs code in
# colour_ok() below AND in colourProblem() in viewer.py.
#   faces N : exactly N skulls anywhere straight ahead of it
#   next  N : exactly N skulls orthogonally next to it
COLOURS = {
    "L": ("lime", "#80c71f", "faces", 1),
    "Y": ("yellow", "#fed83d", "next", 1),
    "O": ("orange", "#f9801d", "next", 2),
    "B": ("blue", "#3c6fe0", "faces", 2),
}
RULE_TEXT = {"faces": "faces exactly {n} skull{s}", "next": "is next to exactly {n} skull{s}"}

# 'x' squares are flat floor where no skull can go: sight always passes over them, like magnets.
# Walls ('#', raised blocks such as a wall block) do NOT block sight: level 15 only has answers that way
# (if walls blocked, its two coral fans would have to behave differently). Levels 1-14 work either way.
# The solver still tries both and warns when they differ, until this is confirmed in game.
WALLS_BLOCK_SIGHT = False


def rule_text(letter):
    name, _, kind, n = COLOURS[letter]
    return RULE_TEXT[kind].format(n=n, s="" if n == 1 else "s")


def ray(grid, r, c, d):
    """Cells straight ahead of (r, c) in direction d, to the board edge (or a wall if they block)."""
    dr, dc = DIRS[d]
    r, c = r + dr, c + dc
    while 0 <= r < len(grid) and 0 <= c < len(grid[0]):
        if grid[r][c] == "#" and WALLS_BLOCK_SIGHT:
            return
        yield r, c
        r, c = r + dr, c + dc


def neighbours(r, c):
    for dr, dc in DIRS.values():
        yield r + dr, c + dc


def colour_ok(grid, skulls, pos, d):
    _, _, kind, n = COLOURS[skulls[pos][0]]
    if kind == "faces":
        return sum(cell in skulls for cell in ray(grid, *pos, d)) == n
    if kind == "next":
        return sum(cell in skulls for cell in neighbours(*pos)) == n
    raise ValueError("unknown rule kind " + kind)


def valid(grid, skulls):
    # Rule 3: two skulls of one colour never face the same way.
    if len(set(skulls.values())) != len(skulls):
        return False
    for pos, (_, d) in skulls.items():
        if not colour_ok(grid, skulls, pos, d):
            return False
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "M":
                # Rule 4: the first skull in each direction faces the magnet.
                for d in DIRS:
                    for cell in ray(grid, r, c, d):
                        if cell in skulls:
                            if skulls[cell][1] != OPP[d]:
                                return False
                            break
            elif ch.isdigit():
                # Rule 5: exactly that many skulls face the number (any distance).
                facing = sum(1 for d in DIRS for cell in ray(grid, r, c, d)
                             if cell in skulls and skulls[cell][1] == OPP[d])
                if facing != int(ch):
                    return False
    return True


def solve(grid, given):
    """Every solution. First picks WHICH squares hold skulls: that alone decides how many skulls each
    one faces or is next to (so which colours and directions it can have) and which skull is first in
    line from each magnet (so that skull's direction). Then it fills in colours and directions."""
    spots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "."]
    total = sum(given.values())
    magnets = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "M"]
    rays = {(pos, d): list(ray(grid, *pos, d)) for pos in spots + magnets for d in DIRS}
    sols = []
    for filled in itertools.combinations(spots, total):
        occ = set(filled)
        forced = {}
        ok = True
        for m in magnets:  # rule 4
            for d in DIRS:
                first = next((cell for cell in rays[(m, d)] if cell in occ), None)
                if first is not None:
                    if forced.setdefault(first, OPP[d]) != OPP[d]:
                        ok = False
        if not ok:
            continue
        options = []
        for pos in filled:
            dirs = [forced[pos]] if pos in forced else list(DIRS)
            near = sum(n in occ for n in neighbours(*pos))
            opts = []
            for col, (_, _, kind, n) in COLOURS.items():
                if col not in given:
                    continue
                for d in dirs:
                    if kind == "faces":
                        if sum(cell in occ for cell in rays[(pos, d)]) == n:
                            opts.append((col, d))
                    elif kind == "next":
                        if near == n:
                            opts.append((col, d))
                    else:
                        raise ValueError("unknown rule kind " + kind)
            if not opts:
                ok = False
                break
            options.append(opts)
        if not ok:
            continue
        order = sorted(range(total), key=lambda i: len(options[i]))  # most constrained first
        left = dict(given)
        used = set()  # (colour, direction) pairs: rule 3
        skulls = {}

        def fill(k):
            if k == total:
                if valid(grid, skulls):
                    sols.append(dict(skulls))
                return
            i = order[k]
            for col, d in options[i]:
                if left[col] and (col, d) not in used:
                    left[col] -= 1
                    used.add((col, d))
                    skulls[filled[i]] = (col, d)
                    fill(k + 1)
                    del skulls[filled[i]]
                    used.discard((col, d))
                    left[col] += 1

        fill(0)
    sols.sort(key=lambda s: sorted(s.items()))
    return sols


# ---------- level files ----------

def load(path):
    lv = {"path": path, "name": os.path.splitext(os.path.basename(path))[0], "status": "unconfirmed",
          "given": {}, "board": [], "solution": None, "notes": []}
    section = None
    sol_rows = []
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip()
        if not line.strip():
            continue
        word = line.split()[0]
        if word in ("name", "status", "given", "note"):
            rest = line[len(word):].strip()
            if word == "name":
                lv["name"] = rest
            elif word == "status":
                lv["status"] = rest
            elif word == "note":
                lv["notes"].append(rest)
            else:
                for tok in rest.split():
                    m = re.fullmatch(r"([A-Z])(\d+)", tok)
                    if not m or m.group(1) not in COLOURS:
                        raise ValueError("%s: bad given %r (colours: %s)" % (path, tok, " ".join(COLOURS)))
                    lv["given"][m.group(1)] = int(m.group(2))
            section = None
        elif line.strip() in ("board", "solution"):
            section = line.strip()
        elif section == "board":
            lv["board"].append(list(line.strip()))
        elif section == "solution":
            sol_rows.append(line.split())
        else:
            raise ValueError("%s: line outside a section: %r" % (path, line))
    widths = {len(r) for r in lv["board"]}
    if len(widths) != 1:
        raise ValueError("%s: board rows have different widths %s" % (path, sorted(widths)))
    if sol_rows:
        skulls = {}
        for r, row in enumerate(sol_rows):
            if len(row) != len(lv["board"][0]):
                raise ValueError("%s: solution row %d has %d cells" % (path, r + 1, len(row)))
            for c, tok in enumerate(row):
                if len(tok) == 2:
                    if lv["board"][r][c] != "." or tok[0] not in COLOURS or tok[1] not in DIRS:
                        raise ValueError("%s: bad skull %r at row %d col %d" % (path, tok, r + 1, c + 1))
                    skulls[(r, c)] = (tok[0], tok[1])
                elif tok != lv["board"][r][c]:
                    raise ValueError("%s: solution row %d col %d is %r, board says %r"
                                     % (path, r + 1, c + 1, tok, lv["board"][r][c]))
        lv["solution"] = skulls
    return lv


def show(grid, skulls):
    return "\n".join(" ".join(skulls[(r, c)][0] + skulls[(r, c)][1] if (r, c) in skulls else ch + " "
                              for c, ch in enumerate(row)).rstrip()
                     for r, row in enumerate(grid))


def save_solution(lv, skulls):
    lines = open(lv["path"], encoding="utf-8").read().splitlines()
    if "solution" in lines:  # drop the old solution block
        i = lines.index("solution")
        j = i + 1
        while j < len(lines) and lines[j].strip() and lines[j].split()[0] not in ("name", "status", "given", "note", "board"):
            j += 1
        del lines[i:j]
    i = lines.index("board") + 1 + len(lv["board"])
    lines[i:i] = ["solution"] + show(lv["board"], skulls).splitlines()
    open(lv["path"], "w", encoding="utf-8").write("\n".join(lines) + "\n")


def main():
    global WALLS_BLOCK_SIGHT
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    lv = load(args[0])
    grid, given = lv["board"], lv["given"]
    if "--check" in args:
        if not lv["solution"]:
            print("no saved solution")
            return
        for block in (True, False):
            WALLS_BLOCK_SIGHT = block
            print("walls block sight=%s: saved solution %s" % (block, "OK" if valid(grid, lv["solution"]) else "FAILS"))
        return
    default = WALLS_BLOCK_SIGHT
    found = {}
    for block in (default, not default):
        WALLS_BLOCK_SIGHT = block
        found[block] = solve(grid, given)
    WALLS_BLOCK_SIGHT = default
    same = found[True] == found[False]
    print("%d solution(s)%s" % (len(found[default]), "" if same else
          " with walls %s sight, %d if they %s: THE ANSWER DEPENDS ON WALLS"
          % ("blocking" if default else "NOT blocking", len(found[not default]), "don't" if default else "do")))
    shown = int(args[args.index("--show") + 1]) if "--show" in args else 10
    for i, s in enumerate(found[default][:shown], 1):
        print("\n%d)\n%s" % (i, show(grid, s)))
    if "--save" in args:
        k = int(args[args.index("--save") + 1])
        save_solution(lv, found[default][k - 1])
        print("\nsaved solution %d into %s" % (k, lv["path"]))


if __name__ == "__main__":
    main()
