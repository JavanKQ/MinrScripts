"""Vanta cave maze: the WorldEdit build plan for a v2 pick (stretches 1 and 2).

Staff don't allow imports or scripts that build (2026-12-20), so the cave is built on Zero with
WorldEdit commands the user types (pastes) one by one. This writes those commands in as few edits
as possible, within the user's limits (WORLDEDIT below), plus notes for what is done by hand.

Run:   py build_plan.py tight-7                        (coordinates relative to each stretch's corner)
       py build_plan.py tight-7 --origin1 x,y,z --origin2 x,y,z   (real coordinates, once the region exists)
Then:  py build_helper.py tight-7 1                    (hotkeys that copy the next command for you)

Output in out/v2-<seed>/build/:
  stretch<k>.txt   the checklist to read: phases, sections, every command, and the hand-work notes
  stretch<k>.json  the same edits for build_helper.py

What is exact and what is rough:
- The veins are carved EXACTLY (the maze's skeleton: cells, passages, squeezes, holes, mouths),
  as boxes on their lattice. Each level is carved whichever way takes fewer edits: carve every
  corridor, or open the whole level and put the walls back.
- Tunnels (vein mouth to cavern) are exact too, before any wearing.
- Caverns are ROUGHED OUT: boxes in 4-block layers, only where the finished cave is air, so nothing
  that should stay is cut. They clear about 60% of the space; the rest is shaped by hand with
  brushes, following the preview (vanta_preview.zip).
- Lights, candles, lichen, dripstone, climbs and other details are placed by hand from the preview.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import natural  # noqa: E402
import vanta_maze2 as m2  # noqa: E402

# The user's WorldEdit limits on Zero (found by the user 2026-12-20; see ../../../WorldEdit_Greenie.md)
WORLDEDIT = {"max_volume": 125_000, "max_side": 200}
CHAT_MAX = 256  # Minecraft's chat line limit

ROUGH_LAYER = 4    # cavern rough-out: layer height
ROUGH_MIN = 36     # cavern rough-out: smallest box area (in columns) worth an edit
MARGIN = 3         # solid rock kept around everything

BASE = "deepslate"  # what the walls put back inside a vein are made of before its palette goes on


# --------------------------------------------------------------------------- boxes

def vol(b):
    return (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1)


def fits(b):
    return vol(b) <= WORLDEDIT["max_volume"] and max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) + 1 <= WORLDEDIT["max_side"]


def split(b):
    """Split a box into as few near-equal parts as fit the limits."""
    if fits(b):
        return [tuple(b)]
    sx, sy, sz = b[3] - b[0] + 1, b[4] - b[1] + 1, b[5] - b[2] + 1
    best = None
    for px in range(1, 64):
        for pz in range(1, 64):
            ax, az = math.ceil(sx / px), math.ceil(sz / pz)
            if ax > WORLDEDIT["max_side"] or az > WORLDEDIT["max_side"]:
                continue
            ay = min(sy, WORLDEDIT["max_side"], WORLDEDIT["max_volume"] // (ax * az))
            if ay < 1:
                continue
            n = px * pz * math.ceil(sy / ay)
            if best is None or n < best[0]:
                best = (n, px, pz, math.ceil(sy / ay))
    _, px, pz, py = best

    def cuts(lo, n, parts):
        base, extra = divmod(n, parts)
        out, s = [], lo
        for i in range(parts):
            k = base + (1 if i < extra else 0)
            out.append((s, s + k - 1))
            s += k
        return out

    return [(x[0], y[0], z[0], x[1], y[1], z[1])
            for y in cuts(b[1], sy, py) for x in cuts(b[0], sx, px) for z in cuts(b[2], sz, pz)]


def cover_cells(T, rows, cols):
    """Rectangles (i0, j0, i1, j1) inside the node set T that cover all of it; overlaps allowed.
    Greedy: always the rectangle that covers the most still-uncovered nodes."""
    if not T:
        return []
    idx = {p: n for n, p in enumerate(sorted(T))}
    rects = []
    for i0, j0 in sorted(T):
        jmax = None
        for i1 in range(i0, rows[1] + 1):
            if (i1, j0) not in T:
                break
            j1 = j0
            while (jmax is None or j1 + 1 <= jmax) and (i1, j1 + 1) in T:
                j1 += 1
            jmax = j1
            m = 0
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    m |= 1 << idx[(i, j)]
            rects.append((m, (i0, j0, i1, j1)))
    left = (1 << len(idx)) - 1
    out = []
    while left:
        m, r = max(rects, key=lambda t: (bin(t[0] & left).count("1"), bin(t[0]).count("1")))
        out.append(r)
        left &= ~m
    return out


def largest_rect(mask, x0, x1, z0, z1):
    """Largest rectangle of (x, z) columns in mask, by the histogram method."""
    best = (0, None)
    h = [0] * (x1 - x0 + 1)
    for z in range(z0, z1 + 1):
        for i, x in enumerate(range(x0, x1 + 1)):
            h[i] = h[i] + 1 if (x, z) in mask else 0
        st = []
        for i in range(len(h) + 1):
            cur = h[i] if i < len(h) else 0
            start = i
            while st and st[-1][1] >= cur:
                s, hh = st.pop()
                if hh * (i - s) > best[0]:
                    best = (hh * (i - s), (x0 + s, z - hh + 1, x0 + i - 1, z))
                start = s
            st.append((start, cur))
    return best


def rough_out(A, layer=ROUGH_LAYER, amin=ROUGH_MIN):
    """Boxes that clear most of the air set A (packed voxels) and nothing outside it."""
    pts = [natural.U(p) for p in A]
    if not pts:
        return []
    cols = defaultdict(set)
    for x, y, z in pts:
        cols[(x, z)].add(y)
    X0, X1 = min(p[0] for p in pts), max(p[0] for p in pts)
    Z0, Z1 = min(p[2] for p in pts), max(p[2] for p in pts)
    Y0, Y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    boxes = []
    for y0 in range(Y0, Y1 + 1, layer):
        y1 = min(y0 + layer - 1, Y1)
        mask = {c for c, s in cols.items() if all(y in s for y in range(y0, y1 + 1))}
        while True:
            a, r = largest_rect(mask, X0, X1, Z0, Z1)
            if a < amin:
                break
            boxes.append([r[0], y0, r[1], r[2], y1, r[3]])
            for x in range(r[0], r[2] + 1):
                for z in range(r[1], r[3] + 1):
                    mask.discard((x, z))
    boxes.sort(key=lambda b: (b[0], b[2], b[3], b[5], b[1]))
    out = []
    for b in boxes:  # the same rectangle in the next layer up: one taller box
        o = out[-1] if out else None
        if o and o[0] == b[0] and o[2] == b[2] and o[3] == b[3] and o[5] == b[5] and o[4] + 1 == b[1] and fits(o[:4] + [b[4], o[5]]):
            o[4] = b[4]
        else:
            out.append(list(b))
    out.sort(key=vol, reverse=True)
    return [tuple(b) for b in out]


def cover_voxels(V):
    """Exact cover of a voxel set (packed): rectangles layer by layer (overlaps allowed), and the
    same rectangle in consecutive layers merged into one taller box."""
    layers = defaultdict(set)
    for p in V:
        x, y, z = natural.U(p)
        layers[y].add((x, z))
    boxes = []
    for y in sorted(layers):
        T = layers[y]
        hi_x = max(x for x, _ in T)
        for r in cover_cells(T, (None, hi_x), None):
            boxes.append([r[0], y, r[1], r[2], y, r[3]])
    boxes.sort(key=lambda b: (b[0], b[2], b[3], b[5], b[1]))
    out = []
    for b in boxes:
        o = out[-1] if out else None
        if o and o[0] == b[0] and o[2] == b[2] and o[3] == b[3] and o[5] == b[5] and o[4] + 1 == b[1] and fits(o[:4] + [b[4], o[5]]):
            o[4] = b[4]
        else:
            out.append(list(b))
    return [part for b in out for part in split(b)]


def voxels(boxes):
    s = set()
    for b in boxes:
        for x in range(b[0], b[3] + 1):
            for y in range(b[1], b[4] + 1):
                for z in range(b[2], b[5] + 1):
                    s.add(natural.P(x, y, z))
    return s


def pattern(name):
    pal = natural.PALETTES[name]
    return ",".join(f"{w}%{b}" for b, w in sorted(pal.items(), key=lambda t: -t[1]))


# --------------------------------------------------------------------------- veins

class Plan:
    """The edits of one stretch, in order. An edit is {"sec", "box", "op"} (a selection, then a
    command) or {"sec", "cmd"} (a command on its own); a note is {"sec", "note"}."""

    def __init__(self):
        self.items = []
        self.sec = ""

    def section(self, title):
        self.sec = title
        self.items.append({"sec": title, "header": True})

    def edit(self, box, op):
        for b in split(box):
            self.items.append({"sec": self.sec, "box": list(b), "op": op})

    def cmd(self, c):
        self.items.append({"sec": self.sec, "cmd": c})

    def note(self, text, pts=()):
        """pts: plan coordinates for the {} in text (shifted to world coordinates when written)."""
        self.items.append({"sec": self.sec, "note": text, "pts": [list(p) for p in pts]})


def vein_edits(plan, v, holes, guard=None):
    """Carve vein v exactly: per level the cheaper of (carve the corridors) and (open the level and
    put the walls back), then squeezes, mouths and the holes between levels (holes: natural.py's,
    so they sit where the preview has them); then its block mix; then water under the holes you drop
    down. Coordinates are plan coordinates."""
    geo, st = v.geo, v.st
    first = len(plan.items)
    g = v.cfg["grid"]
    nx, nz, L = g["nx"], g["nz"], g["levels"]
    ox, oy, oz = round(v.x), round(v.y), round(v.z)
    sw, sh = geo.sq["width"], geo.sq["height"]
    real_squeeze = sw < geo.w or sh < geo.h
    wall_pat, floor_pat = pattern(f"{v.style}_wall"), pattern(f"{v.style}_floor")

    def span(i):  # node index along x or z (even = cell, odd = wall; -1 and 2n-1 are the outer walls)
        if i % 2 == 0:
            a = geo.wall + (i // 2) * geo.pitch
            return a, a + geo.w - 1
        a = geo.wall + ((i - 1) // 2) * geo.pitch + geo.w
        return a, a + geo.wall - 1

    def level_y(l):
        y0 = geo.rock + (L - 1 - l) * geo.vpitch
        return y0, y0 + geo.h - 1

    def nbox(i0, j0, i1, j1, l, y_hi=None, inset=0, width=None):
        y0, y1 = level_y(l)
        x0, x1 = span(i0)[0], span(i1)[1]
        z0, z1 = span(j0)[0], span(j1)[1]
        return (ox + x0, oy + y0, oz + z0, ox + x1, oy + (y1 if y_hi is None else y_hi), oz + z1)

    edges_by_level = defaultdict(list)
    for (a, b), e in st.edges.items():
        if a[2] == b[2]:
            edges_by_level[a[2]].append((a, b, e))
    mouths_by_level = defaultdict(list)
    for m in v.mouths:
        mouths_by_level[m["cell"][2]].append(m)
    for l in range(L):
        air, sq = set(), set()
        for (x, z, ll) in st.cells:
            if ll == l:
                air.add((2 * x, 2 * z))
        for a, b, e in edges_by_level[l]:
            node = (a[0] + b[0], a[1] + b[1])
            (sq if e["lure"] < 0 and real_squeeze else air).add(node)
        for (ll, x0, z0, x1, z1) in st.chambers:
            if ll == l:
                air |= {(i, j) for i in range(2 * x0, 2 * x1 + 1) for j in range(2 * z0, 2 * z1 + 1)}
        if not air:
            continue
        ring = set()
        for m in mouths_by_level[l]:
            c, d = m["cell"], m["dir"]
            ring.add((2 * c[0] + d[0], 2 * c[1] + d[1]))
        inner = {(i, j) for i in range(2 * nx - 1) for j in range(2 * nz - 1)}
        a_rects = cover_cells(air | ring, (-1, 2 * nx - 1), (-1, 2 * nz - 1))
        rock = inner - air
        b_rects = cover_cells(rock, (0, 2 * nx - 2), (0, 2 * nz - 2))
        top = " (top)" if l == 0 else (" (bottom)" if l == L - 1 else "")
        if len(a_rects) <= 1 + len(b_rects) + len(ring):
            plan.note(f"Level {l + 1} of {L}{top}: carve the corridors ({len(a_rects)} edits).")
            for r in a_rects:
                plan.edit(nbox(*r, l), "//set air")
        else:
            plan.note(f"Level {l + 1} of {L}{top}: open the whole level, then put {len(b_rects)} walls back "
                      f"(fewer edits than carving {len(a_rects)} corridors).")
            plan.edit(nbox(0, 0, 2 * nx - 2, 2 * nz - 2, l), "//set air")
            for r in b_rects:
                plan.edit(nbox(*r, l), f"//set {BASE}")
            for i, j in sorted(ring):
                plan.edit(nbox(i, j, i, j, l), "//set air")
        if sq:
            # squeezes: one low, narrow box along each line of them (the cells between are open already)
            y0 = level_y(l)[0]
            off = (geo.w - sw) // 2
            ok = air | sq
            for axis in (0, 1):
                lines = defaultdict(list)
                for n in sq:
                    if n[axis] % 2 == 1:  # a squeeze through a wall crossing this axis
                        lines[n[1 - axis]].append(n[axis])
                for other, ks in sorted(lines.items()):
                    ks.sort()
                    run = [ks[0]]
                    for k in ks[1:]:
                        if all(((t, other) if axis == 0 else (other, t)) in ok for t in range(run[-1], k + 1)):
                            run.append(k)
                        else:
                            plan.edit(_sq_box(span, run, other, axis, off, sw, sh, y0, ox, oy, oz), "//set air")
                            run = [k]
                    plan.edit(_sq_box(span, run, other, axis, off, sw, sh, y0, ox, oy, oz), "//set air")
    # holes between levels: where the preview has them (natural.py), in a corner of the cell, never
    # two in the same corner of one cell (so you never land in, or fall on through, another hole)
    climbs, drops = [], []
    for k, H in sorted(holes.items()):
        xs = [x for x, _ in H["cols"]]
        zs = [z for _, z in H["cols"]]
        ub, lb = geo.cell_box(H["upper"]), geo.cell_box(H["lower"])
        hb = (min(xs), oy + lb[4] + 1, min(zs), max(xs), oy + ub[1] - 1, max(zs))
        spot = (min(xs), oy + lb[1], min(zs))
        (drops if H["kind"] == "drop" else climbs).append((hb, lb, spot, ub))
    if holes:
        plan.note(f"Holes between levels ({len(holes)}: {len(drops)} you drop down, {len(climbs)} you climb).")
    for hb, *_ in drops + climbs:
        plan.edit(hb, "//set air")
    if guard:
        carved = set()
        for it in plan.items[first:]:
            if "box" in it:
                pts = voxels([it["box"]])
                if it["op"] == "//set air":
                    carved |= pts
                else:
                    carved -= pts
        back = guard(carved)
        if back:
            plan.note(f"Keep {len(back)} blocks of rock where this vein comes within a block of something it must "
                      "stay walled off from (the preview's narrower corridors stay clear of it).")
            for b in cover_voxels(back):
                plan.edit(b, f"//set {BASE}")
    vb = (ox, oy, oz, ox + geo.size_x - 1, oy + geo.size_y - 1, oz + geo.size_z - 1)
    plan.note(f"Block mix ({v.style}): walls, then floors (the top of every block with air above).")
    plan.edit(vb, f"//replace !air {wall_pat}")
    plan.edit(vb, f'//replace "!air <air" {floor_pat}')
    if drops:
        plan.note(f"Water where you drop down a level ({len(drops)}): 1 deep, in the floor under each hole.")
        for hb, lb, _, _ in drops:
            plan.edit((hb[0], oy + lb[1] - 1, hb[2], hb[3], oy + lb[1] - 1, hb[5]), "//set water")
    if climbs:
        plan.note(f"By hand: {len(climbs)} climbs (holes you can go up AND down; they need a way up, see the preview). "
                  "Bottom of each, and how high: " + "; ".join(f"{{}} up {ub[1] - lb[1]}" for hb, lb, s, ub in climbs),
                  [s for hb, lb, s, ub in climbs])
    return vb


def _sq_box(span, run, other, axis, off, sw, sh, y0, ox, oy, oz):
    a0, a1 = span(run[0])[0], span(run[-1])[1]
    c0 = span(other)[0] + off
    if axis == 0:
        return (ox + a0, oy + y0, oz + c0, ox + a1, oy + y0 + sh - 1, oz + c0 + sw - 1)
    return (ox + c0, oy + y0, oz + a0, ox + c0 + sw - 1, oy + y0 + sh - 1, oz + a1)


# --------------------------------------------------------------------------- one stretch

def tour(items, start):
    """Nearest-neighbour order of (key, (x, z)) items from a start point: less flying around."""
    left = list(items)
    out, at = [], start
    while left:
        i = min(range(len(left)), key=lambda n: (left[n][1][0] - at[0]) ** 2 + (left[n][1][1] - at[1]) ** 2)
        out.append(left.pop(i))
        at = out[-1][1]
    return out


def stretch_plan(S, seed):
    num = S["num"]
    W = natural.build(S, seed)
    veins = {v.id: v for v in S["veins"]}
    plan = Plan()
    vboxes = {v.id: (round(v.x), round(v.y), round(v.z), round(v.x) + v.size[0] - 1, round(v.y) + v.size[1] - 1,
                     round(v.z) + v.size[2] - 1) for v in S["veins"]}
    pts = [natural.U(p) for p in W.air] + [natural.U(p) for p in W.water]
    lo = [min(min(p[i] for p in pts), min(b[i] for b in vboxes.values())) - MARGIN for i in range(3)]
    hi = [max(max(p[i] for p in pts), max(b[i + 3] for b in vboxes.values())) + MARGIN for i in range(3)]
    corner = tuple(lo)
    whole = (lo[0], lo[1], lo[2], hi[0], hi[1], hi[2])

    def in_vein(p):
        x, y, z = natural.U(p)
        return any(b[0] <= x <= b[3] and b[1] <= y <= b[4] and b[2] <= z <= b[5] for b in vboxes.values())

    # where to start: the start cavern
    caverns = {C.j: C for C in W.caverns}
    start_j = S["G"].region_of[("start",)]
    start_xz = (0, 0)
    for C in W.caverns:
        if C.j == start_j:
            start_xz = (C.x, C.z)

    plan.section("Before you start")
    plan.note("Turn the global mask off (a mask left on makes edits silently do nothing).")
    plan.cmd("/gmask")

    plan.section("Phase 1: solid rock")
    plan.note(f"Fill the whole stretch ({hi[0] - lo[0] + 1} x {hi[2] - lo[2] + 1} blocks, {hi[1] - lo[1] + 1} tall) "
              "with the cavern rock mix. The veins get their own mix later.")
    plan.edit(whole, f"//set {pattern('cavern_wall')}")

    # phase 2: caverns, tunnels and ledges, cavern by cavern
    owned = defaultdict(set)
    for p in W.air:
        o = W.owner.get(p)
        if o and o[0] in ("R", "L"):
            owned[o].add(p)
    ledge_of = defaultdict(list)
    for o in owned:
        if o[0] == "L":
            a, _b = S["macro"]["ledges"][o[1]]  # a ledge runs one way, from cavern a to cavern b
            ledge_of[a].append(o)
    order = tour([(C.j, (C.x, C.z)) for C in W.caverns], start_xz)
    cav_regions = {}
    for j, _ in order:
        C = caverns[j]
        plan.section(f"Phase 2: cavern R{j}")
        A = owned.get(("R", j), set())
        rb = rough_out(A)
        cleared = len(voxels(rb) & A) / max(1, len(A))
        plan.note(f"Rough out R{j}: {len(rb)} boxes clear {cleared:.0%} of it. Shape the rest by hand with brushes, "
                  "following the preview.")
        for b in rb:
            plan.edit(b, "//set air")
        region = set(A)
        tun = []
        for Ar in C.arrivals:
            keep = [b for b in Ar.get("skel", [])
                    if any(not C.inside(x, z) for x in (b[0], b[3]) for z in (b[2], b[5]))]
            if keep:
                tun.append((Ar, keep))
        if tun:
            plan.note(f"Tunnels from the veins into R{j} ({len(tun)}), exact; wear them down by hand.")
        for Ar, keep in tun:
            # the tunnel before wearing (and the cavern air it runs into), but never where the preview
            # had to leave rock: next to some other vein, cavern or tunnel, inside a vein's box, or in
            # the cavern's own rock
            who = Ar["who"]
            V = {p for p in voxels(keep)
                 if p in W.air or (p not in W.water and W.ok(p, who)
                                   and not C.inside(*natural.U(p)[::2]) and not in_vein(p))}
            region |= V
            kind = Ar.get("kind", "?")
            how = {"walk": "walk in", "pit": "a pit below the mouth", "drop": "drop down (pool below)",
                   "ramp": "climb up to it", "vines": "climb up to it"}.get(kind, kind)
            lure = Ar.get("lure", 0)
            look = " HIDDEN: ends in a 2x2 crack" if Ar.get("crack") else (" inviting (light it)" if lure > 0 else "")
            plan.note(f"V{Ar['vein']} mouth {Ar['k'] + 1} ({Ar['role']}{', one way out' if Ar['one_way'] else ''}): "
                      f"{how}.{look}")
            for b in cover_voxels(V):
                plan.edit(b, "//set air")
        for o in ledge_of.get(j, []):
            V = owned[o]
            region |= V
            plan.note(f"Ledge {o[1]} out of R{j} (one way), exact.")
            for b in cover_voxels(V):
                plan.edit(b, "//set air")
        cav_regions[j] = region

    # phase 3: after shaping, the cavern floors and pools
    for j, _ in order:
        region = cav_regions[j]
        if not region:
            continue
        plan.section(f"Phase 3: cavern R{j} floors and pools (after you have shaped it by hand)")
        P = [natural.U(p) for p in region]
        bb = (min(p[0] for p in P) - 1, min(p[1] for p in P) - 1, min(p[2] for p in P) - 1,
              max(p[0] for p in P) + 1, max(p[1] for p in P), max(p[2] for p in P) + 1)
        plan.note("Floors: the top of every block with air above gets the cavern floor mix. Shape the cavern by "
                  "hand first. Reshaping later? Paint floors with a brush that only touches floors: "
                  "hold a spare item, /br sphere <the floor mix> 3, then /mask \"!air <air\".")
        for b in split(bb):
            plan.edit(b, f'//replace "!air <air" {pattern("cavern_floor")}')
        mine = {("R", j)} | {A["who"] for A in caverns[j].arrivals} | {o for o in ledge_of.get(j, [])}
        water = {p for p, o in W.water.items() if o in mine}
        if water:
            plan.note(f"Pools ({len(water)} water blocks): the landings under high mouths need them. "
                      "Check each pool has rock all round once the floor is shaped.")
            for b in cover_voxels(water):
                plan.edit(b, "//set water")

    # phase 4: the veins, in a tour from the start
    vorder = tour([(v.id, (v.x + v.size[0] / 2, v.z + v.size[2] / 2)) for v in S["veins"]], start_xz)
    for vid, _ in vorder:
        v = veins[vid]
        tags = f", {', '.join(v.tags)}" if v.tags else ""
        on = f", step {v.route_index + 1} of the route" if v.route_index is not None else ""
        plan.section(f"Phase 4: vein V{vid} ({v.style}{tags}{on})")
        def guard(carved, vid=vid):
            """Blocks this vein's boxes open that the preview leaves as rock, next to air of something else."""
            mine = lambda o: o is not None and o[0] in ("c", "e", "m") and o[1] == vid
            return {q for q in carved if q not in W.air and
                    any((q + d) in W.air and not mine(W.owner.get(q + d)) for d in natural.N26)}
        vein_edits(plan, v, W.holes[vid], guard)

    plan.section("Finally, by hand")
    sp = natural.special_spots(W)
    plan.note("Markers: the start {}, the finish {} (gold pillar in the preview), the collapse's reset trigger {} "
              "(lodestone in the preview). Each is the block to stand on.", [sp["start"], sp["finish"], sp["trigger"]])
    plan.note("Light (candles, soul lanterns, ember seams, lichen; invisible light blocks so nowhere is darker than "
              f"{natural.MIN_LIGHT}), dripstone, boulders, the climbs, and wearing the veins and tunnels down: follow "
              "the preview (play_" + str(num) + " in adventure mode, no night vision, Brightness 50%).")
    return plan, corner, whole, W


# --------------------------------------------------------------------------- output

def fmt(p):
    return f"{p[0]},{p[1]},{p[2]}"


def note_text(item, shift):
    return item["note"].format(*(fmt((p[0] + shift[0], p[1] + shift[1], p[2] + shift[2])) for p in item.get("pts", [])))


def commands(item, shift, two_corner=False):
    """The chat commands for one item (box coordinates shifted by `shift`)."""
    if "cmd" in item:
        return [item["cmd"]]
    if "box" not in item:
        return []
    b = item["box"]
    a = (b[0] + shift[0], b[1] + shift[1], b[2] + shift[2])
    c = (b[3] + shift[0], b[4] + shift[1], b[5] + shift[2])
    sel = [f"//pos {fmt(a)} {fmt(c)}"] if two_corner else [f"//pos1 {fmt(a)}", f"//pos2 {fmt(c)}"]
    return sel + [item["op"]]


def write(plan, corner, whole, origin, num, seed, path_txt, path_json):
    shift = tuple(origin[i] - corner[i] for i in range(3))
    edits = [it for it in plan.items if "box" in it or "cmd" in it]
    n_cmds = sum(len(commands(it, shift)) for it in edits)
    longest = max(len(c) for it in edits for c in commands(it, shift))
    assert longest <= CHAT_MAX, f"a command is {longest} characters, over Minecraft's {CHAT_MAX}"
    for it in edits:
        if "box" in it:
            assert fits(it["box"]), it
    size = (whole[3] - whole[0] + 1, whole[4] - whole[1] + 1, whole[5] - whole[2] + 1)
    lines = [
        f"# Vanta cave maze ({seed}), stretch {num}: the WorldEdit build plan",
        f"# {len(edits):,} edits, {n_cmds:,} commands to paste. Every edit fits the limits "
        f"({WORLDEDIT['max_volume']:,} blocks, no side over {WORLDEDIT['max_side']}).",
        f"# The stretch is {size[0]} x {size[2]} blocks and {size[1]} tall. Its lowest north-west corner is at {fmt(origin)}"
        + (" (relative: 0,0,0 until the region exists; rerun with --origin" + str(num) + ")." if origin == (0, 0, 0) else "."),
        "# Easiest: `py build_helper.py " + seed + " " + str(num) + "` copies the next command each time you press F8.",
        "# In game: T, Ctrl+V, Enter. Lines starting with > are notes, not commands.",
        "",
    ]
    k = 0
    for it in plan.items:
        if it.get("header"):
            lines += ["", f"## {it['sec']}"]
        elif "note" in it:
            lines.append("> " + note_text(it, shift))
        else:
            k += 1
            cs = commands(it, shift)
            lines.append(f"[{k}] " + cs[0])
            lines += ["      " + c for c in cs[1:]]
    path_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")
    data = {"seed": seed, "stretch": num, "origin": list(origin), "shift": list(shift), "items": plan.items}
    path_json.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    phases = defaultdict(int)
    for it in edits:
        phases[it["sec"].split(":")[0]] += 1
    return {"edits": len(edits), "commands": n_cmds, "phases": dict(phases), "size": size}


def write_plans(res, outdir, origins=None):
    origins = origins or {}
    out = outdir / "build"
    out.mkdir(parents=True, exist_ok=True)
    stats = {}
    for k in ("1", "2"):
        plan, corner, whole, _ = stretch_plan(res[k], res["seed"])
        stats[k] = write(plan, corner, whole, tuple(origins.get(k, (0, 0, 0))), int(k), res["seed"],
                         out / f"stretch{k}.txt", out / f"stretch{k}.json")
    return stats


def main():
    ap = argparse.ArgumentParser(description="Write the WorldEdit build plan for a v2 maze pick.")
    ap.add_argument("seed", help="The pick's seed, e.g. tight-7.")
    ap.add_argument("--config", type=Path, default=HERE / "config_v2.json")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--origin1", default="0,0,0", help="World x,y,z for stretch 1's lowest north-west corner.")
    ap.add_argument("--origin2", default="0,0,0", help="World x,y,z for stretch 2's lowest north-west corner.")
    args = ap.parse_args()
    cfg = m2.DEFAULTS
    if args.config.exists():
        cfg = m2.merge(m2.DEFAULTS, json.loads(args.config.read_text(encoding="utf-8")))
    res = {"seed": args.seed, "cfg": cfg, "1": m2.generate_stretch(1, cfg, args.seed),
           "2": m2.generate_stretch(2, cfg, args.seed)}
    origins = {"1": tuple(int(v) for v in args.origin1.split(",")), "2": tuple(int(v) for v in args.origin2.split(","))}
    outdir = args.out / f"v2-{args.seed}"
    stats = write_plans(res, outdir, origins)
    for k, s in stats.items():
        print(f"stretch {k}: {s['edits']:,} edits ({s['commands']:,} commands), {s['size'][0]} x {s['size'][2]} x "
              f"{s['size'][1]} tall; by phase: " + ", ".join(f"{p} {n:,}" for p, n in s["phases"].items()))
    print(f"Wrote {outdir / 'build'}")


if __name__ == "__main__":
    main()
