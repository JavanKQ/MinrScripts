"""Solver for Skullerful puzzles (zero.minr.org map). Rules are in Skullerful.md.

Usage (from the repo root):
    py Skullerful/solver.py Skullerful/Bee_Canyon/levels/Level4.txt            # list the solutions
    py Skullerful/solver.py Skullerful/Bee_Canyon/levels/Level4.txt --save 1   # write solution 1 into the file
    py Skullerful/solver.py Skullerful/Bee_Canyon/levels/Level4.txt --check    # check the saved solution
Then run  py Skullerful/viewer.py  to rebuild the viewer pages and the solutions in Skullerful.md.

Level file (<Section>/levels/LevelN.txt):
    name Level 4
    status unconfirmed            # or: solved (once it worked in game)
    given Y3 L2                   # colour letter + count
    board
    ##.1                          # . empty  # wall (raised block)  x flat but unplayable  M magnet  digit = number
                                  # A adhesive head (see adjacency()); A0 = adhesive head with number 0
                                  # A row may be written as squares split by spaces (needed once any square
                                  # is longer than one character, like A0): `A0 . . .`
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
# Walls ('#', raised blocks such as a wall block) do NOT block sight: confirmed in game on level 15
# (2026-12-21) with an answer that only works if a skull sees through a wall and a coral fan.
# The solver still reports how many answers there would be if they did, as a sanity check.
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


# Adhesive heads ('A', Caterpillar island 2): a group of touching adhesive heads makes every square
# around the group "next to" every other square around it. "Around" means sharing a side (the rule
# says adjacent); ADHESIVE_REACH = "all8" (diagonals too) is only a fallback if that turns out wrong.
ADHESIVE_REACH = "sides"
_ADJ_CACHE = {}


def is_adhesive(ch):
    """An adhesive head, with or without a number on it (`A`, `A0`)."""
    return ch[:1] == "A"


def number_of(ch):
    """The number a square carries (`3`, or `A0` for an adhesive head with a 0), else None."""
    t = ch[1:] if ch[:1] == "A" else ch
    return int(t) if t.isdigit() else None


def board_text(grid):
    """The board's rows as text: squares run together, or split by spaces if any square is longer than one character."""
    sep = " " if any(len(ch) > 1 for row in grid for ch in row) else ""
    return [sep.join(row) for row in grid]


def adhesive_groups(grid):
    """[(heads, squares around them)] for each group of touching adhesive heads."""
    H, W = len(grid), len(grid[0])
    inside = lambda q: 0 <= q[0] < H and 0 <= q[1] < W
    out = []
    around = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc)] if ADHESIVE_REACH == "all8" \
        else list(DIRS.values())
    seen = set()
    for r in range(H):
        for c in range(W):
            if not is_adhesive(grid[r][c]) or (r, c) in seen:
                continue
            group, todo = set(), [(r, c)]
            while todo:  # heads stick to heads they touch on a side
                q = todo.pop()
                if q in group:
                    continue
                group.add(q)
                todo += [n for n in neighbours(*q) if inside(n) and is_adhesive(grid[n[0]][n[1]])]
            seen |= group
            touch = {(q[0] + dr, q[1] + dc) for q in group for dr, dc in around}
            out.append((sorted(group), sorted(q for q in touch if inside(q) and not is_adhesive(grid[q[0]][q[1]]))))
    return out


def adjacency(grid):
    """For every square, the set of squares that count as next to it (sides, plus adhesive links)."""
    key = (ADHESIVE_REACH, tuple(map(tuple, grid)))
    if key in _ADJ_CACHE:
        return _ADJ_CACHE[key]
    H, W = len(grid), len(grid[0])
    adj = {(r, c): {q for q in neighbours(r, c) if 0 <= q[0] < H and 0 <= q[1] < W}
           for r in range(H) for c in range(W)}
    for _, touch in adhesive_groups(grid):
        for q in touch:
            adj[q] |= set(touch) - {q}
    _ADJ_CACHE[key] = adj
    return adj


def colour_ok(grid, skulls, pos, d):
    _, _, kind, n = COLOURS[skulls[pos][0]]
    if kind == "faces":
        return sum(cell in skulls for cell in ray(grid, *pos, d)) == n
    if kind == "next":
        return sum(cell in skulls for cell in adjacency(grid)[pos]) == n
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
            elif number_of(ch) is not None:
                # Rule 5: exactly that many skulls face the number (any distance).
                facing = sum(1 for d in DIRS for cell in ray(grid, r, c, d)
                             if cell in skulls and skulls[cell][1] == OPP[d])
                if facing != number_of(ch):
                    return False
    return True


def solve(grid, given, limit=None):
    """Every solution (or the first `limit`). Goes through the empty squares in reading order, giving
    each one "no skull" or a colour + direction, and backs out as soon as any rule can no longer be met:
    a skull, number or magnet is checked against the squares decided so far (too many already, or too
    few left), and the numbers together must still be reachable by the skulls left to place (`enough`)."""
    H, W = len(grid), len(grid[0])
    spots = [(r, c) for r in range(H) for c in range(W) if grid[r][c] == "."]
    pieces = [(r, c) for r in range(H) for c in range(W) if grid[r][c] == "M" or number_of(grid[r][c]) is not None]
    total = sum(given.values())
    rays = {(p, d): list(ray(grid, *p, d)) for p in spots + pieces for d in DIRS}
    adj = adjacency(grid)
    near = {p: sorted(adj[p]) for p in spots}
    UNDECIDED, EMPTY = None, ""
    state = {p: UNDECIDED for p in spots}  # squares that aren't spots never hold a skull
    # What to re-check after deciding a square: skulls and pieces in its row or column, and skulls
    # next to it (through adhesive heads that can be anywhere).
    related = {p: [q for q in spots + pieces if q[0] == p[0] or q[1] == p[1] or q in adj[p]] for p in spots}

    def count(cells):  # (skulls for sure, squares still undecided)
        sure = und = 0
        for q in cells:
            s = state.get(q, EMPTY)
            if s is UNDECIDED:
                und += 1
            elif s:
                sure += 1
        return sure, und

    def ok(q):
        ch = grid[q[0]][q[1]]
        if ch == ".":
            s = state[q]
            if not s:
                return True
            col, d = s
            _, _, kind, n = COLOURS[col]
            if kind == "faces":
                sure, und = count(rays[(q, d)])
            elif kind == "next":
                sure, und = count(near[q])
            else:
                raise ValueError("unknown rule kind " + kind)
            return sure <= n <= sure + und
        if ch == "M":  # rule 4: the first skull in each direction faces the magnet
            for d in DIRS:
                for cell in rays[(q, d)]:
                    s = state.get(cell, EMPTY)
                    if s is UNDECIDED:
                        break
                    if s:
                        if s[1] != OPP[d]:
                            return False
                        break
            return True
        # rule 5: a number is faced by exactly that many skulls
        sure = und = 0
        for d in DIRS:
            for cell in rays[(q, d)]:
                s = state.get(cell, EMPTY)
                if s is UNDECIDED:
                    und += 1
                elif s and s[1] == OPP[d]:
                    sure += 1
        return sure <= number_of(ch) <= sure + und

    numbers = [q for q in pieces if number_of(grid[q[0]][q[1]]) is not None]
    # The most numbers one skull can face at once (numbers that share a line with it, ahead of it).
    per_skull = max([sum(1 for cell in rays[(p, d)] if cell in numbers) for p in spots for d in DIRS] or [0])

    def enough(placed):
        """Can the skulls still to place give every number the facings it still needs?"""
        need = 0
        for q in numbers:
            sure = sum(1 for d in DIRS for cell in rays[(q, d)]
                       if state.get(cell, EMPTY) and state.get(cell, EMPTY) is not UNDECIDED
                       and state[cell][1] == OPP[d])
            need += max(0, number_of(grid[q[0]][q[1]]) - sure)
        return need <= (total - placed) * per_skull

    left = dict(given)
    used = set()  # (colour, direction) pairs already placed: rule 3
    sols = []

    def go(i, placed):
        if total - placed > len(spots) - i:
            return
        if limit and len(sols) >= limit:
            return
        if i == len(spots):
            skulls = {p: s for p, s in state.items() if s}
            if valid(grid, skulls):
                sols.append(skulls)
            return
        p = spots[i]
        choices = [EMPTY] + [(col, d) for col in given if left[col] for d in DIRS if (col, d) not in used]
        for s in choices:
            state[p] = s
            if s:
                left[s[0]] -= 1
                used.add(s)
            if all(ok(q) for q in related[p]) and enough(placed + (1 if s else 0)):
                go(i + 1, placed + (1 if s else 0))
            if s:
                left[s[0]] += 1
                used.discard(s)
        state[p] = UNDECIDED

    go(0, 0)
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
            lv["board"].append(line.split() if len(line.split()) > 1 else list(line.strip()))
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
                if tok == lv["board"][r][c]:
                    continue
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
    return "\n".join(" ".join(skulls[(r, c)][0] + skulls[(r, c)][1] if (r, c) in skulls else ch.ljust(2)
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
