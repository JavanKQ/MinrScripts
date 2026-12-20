"""Natural build of a v2 cave maze stretch, for the Minecraft preview (make_datapack.py).

The generator's veins are boxes on a lattice. Here every vein keeps exactly the same maze
(the same cells, junctions, connections and one-way drops), but is rendered as a cave:
- cells and passages are worn down (rounded tops, uneven walls) and dug out into alcoves
  where there's rock to spare; a dig never comes within a block of an unrelated passage, so
  no new connection appears;
- climbs (two-way vertical links) are holes in a corner of the floor, choked with twisting
  vines you can climb in adventure mode; one-way drops land in a water pool, and can't be
  climbed back up;
- caverns get uneven floors, domed ceilings, dripstone, boulders and pools; a vein mouth above
  the cavern floor gets a ledge path along the wall (or vines where a path won't fit), a one-way
  exit stays out of reach with a pool to land in, a mouth below the floor is a vine-filled pit,
  and a hidden mouth gets a boulder in front of it;
- every surface gets a mix of blocks (see PALETTES).
Then it checks itself like an adventure-mode player would move: every passage, climb, drop,
mouth and ledge works the way the maze says, one-way stays one-way, no water leaks, and no two
unrelated spaces touch.
"""

from __future__ import annotations

import math
import random
import zlib
from collections import defaultdict, deque

# --------------------------------------------------------------------------- packed coordinates
# A block position is one int: fast sets and dicts. y in [-64, 191], x and z in [-1024, 3071].

def P(x, y, z):
    return ((x + 1024) << 20) | ((z + 1024) << 8) | (y + 64)


def U(p):
    return (p >> 20) - 1024, (p & 0xFF) - 64, ((p >> 8) & 0xFFF) - 1024


SX, SZ = 1 << 20, 1 << 8
H4 = (SX, -SX, SZ, -SZ)
N6 = H4 + (1, -1)
N26 = tuple(dx * SX + dz * SZ + dy for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (-1, 0, 1)
            if (dx, dz, dy) != (0, 0, 0))

# --------------------------------------------------------------------------- blocks
# Weighted mixes; "deepslate" is the base rock, so it costs nothing to place.
PALETTES = {
    # Near-black (user, 2026-12-19): black blocks first, dark greys only as the lighter end so
    # edges and steps still read. Floors and walls/ceilings of each place mix separately.
    "cavern_wall": {"blackstone": 30, "black_concrete": 16, "basalt": 10, "smooth_basalt": 10, "coal_block": 8,
                    "obsidian": 6, "deepslate": 10, "cobbled_deepslate": 4, "black_concrete_powder": 6},
    "cavern_floor": {"black_concrete_powder": 30, "blackstone": 22, "coal_block": 8, "smooth_basalt": 10,
                     "cobbled_deepslate": 10, "deepslate": 10, "black_concrete": 10},
    # sunken crypt: dark tiles and bricks
    "grid_wall": {"polished_blackstone_bricks": 40, "cracked_polished_blackstone_bricks": 15, "black_concrete": 15,
                  "deepslate_tiles": 15, "cracked_deepslate_tiles": 5, "polished_blackstone": 10},
    "grid_floor": {"deepslate_tiles": 35, "polished_blackstone": 25, "cracked_deepslate_tiles": 10,
                   "polished_blackstone_bricks": 20, "black_concrete": 10},
    # charred mine: coal-black rock
    "shafts_wall": {"black_concrete": 25, "blackstone": 25, "coal_block": 15, "deepslate_coal_ore": 10,
                    "black_concrete_powder": 15, "basalt": 10},
    "shafts_floor": {"black_concrete_powder": 40, "blackstone": 25, "coal_block": 15, "black_concrete": 20},
    # ash tubes: cooled lava, ash underfoot
    "crawl_wall": {"basalt": 25, "smooth_basalt": 25, "black_concrete": 25, "blackstone": 15, "obsidian": 10},
    "crawl_floor": {"black_concrete_powder": 60, "smooth_basalt": 20, "basalt": 10, "black_concrete": 10},
}
BASE = "deepslate"
PATCH = 4  # blocks per patch of one material (bigger patches, fewer commands)
VINE_BODY = "minecraft:twisting_vines_plant"
VINE_TIP = "minecraft:twisting_vines"


# --------------------------------------------------------------------------- noise

def num(s):
    """A stable number for a string (Python's own hash() changes from run to run)."""
    return zlib.crc32(str(s).encode()) & 0xFFFF


def _hash(ix, iy, iz, seed):
    n = ((ix * 0x27D4EB2D) ^ (iy * 0x165667B1) ^ (iz * 0x9E3779B1) ^ (seed * 0x85EBCA6B)) & 0xFFFFFFFF
    n ^= n >> 15
    n = (n * 0x2C1B3C6D) & 0xFFFFFFFF
    n ^= n >> 12
    n = (n * 0x297A2D39) & 0xFFFFFFFF
    n ^= n >> 15
    return n / 4294967295.0


def noise3(x, y, z, sc, seed):
    x, y, z = x / sc, y / sc, z / sc
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    h = _hash
    a = h(ix, iy, iz, seed) + (h(ix + 1, iy, iz, seed) - h(ix, iy, iz, seed)) * fx
    b = h(ix, iy + 1, iz, seed) + (h(ix + 1, iy + 1, iz, seed) - h(ix, iy + 1, iz, seed)) * fx
    c = h(ix, iy, iz + 1, seed) + (h(ix + 1, iy, iz + 1, seed) - h(ix, iy, iz + 1, seed)) * fx
    d = h(ix, iy + 1, iz + 1, seed) + (h(ix + 1, iy + 1, iz + 1, seed) - h(ix, iy + 1, iz + 1, seed)) * fx
    e = a + (b - a) * fy
    f = c + (d - c) * fy
    return e + (f - e) * fz


def noise2(x, z, sc, seed):
    x, z = x / sc, z / sc
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = x - ix, z - iz
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    h = _hash
    a = h(ix, 0, iz, seed) + (h(ix + 1, 0, iz, seed) - h(ix, 0, iz, seed)) * fx
    b = h(ix, 0, iz + 1, seed) + (h(ix + 1, 0, iz + 1, seed) - h(ix, 0, iz + 1, seed)) * fx
    return a + (b - a) * fz


# --------------------------------------------------------------------------- the world

class World:
    def __init__(self, seed):
        self.seed = seed
        self.nseed = num(seed)
        self.air = set()
        self.owner = {}       # air (and water) position -> who carved it
        self.water = {}       # position -> owner (pools sit in what was floor rock)
        self.vine = set()     # positions holding twisting vines (also in air)
        self.drip = {}        # position -> pointed dripstone state (in air; solid to walk into)
        self.lichen = {}      # position -> glow lichen state (in air; passable)
        self.deco = {}        # position -> block state of a small block in the air (candle, lantern): in the way
        self.lights = {}      # position -> level of an invisible light block (in air; passable)
        self.magma = set()    # rock positions turned to magma (embers; a light source in the wall)
        self.rel = defaultdict(set)
        self.style = {}       # owner -> palette key for the rock around it
        self.bounds = None
        self.notes = []

    def link(self, a, b):
        self.rel[a].add(b)
        self.rel[b].add(a)

    def ok(self, p, who):
        """Can `who` carve p without touching air of something it isn't linked to?"""
        rel = self.rel[who]
        o = self.owner.get(p)
        if o is not None and o != who and o not in rel:
            return False
        own = self.owner
        for d in N26:
            o = own.get(p + d)
            if o is not None and o != who and o not in rel:
                return False
        return True

    def carve(self, p, who, check=True):
        if p in self.air:
            return True
        if check and not self.ok(p, who):
            return False
        self.air.add(p)
        self.owner[p] = who
        return True

    # movement model -------------------------------------------------------
    def passable(self, p):
        return (p in self.air and p not in self.drip and p not in self.deco) or p in self.water

    def solid(self, p):
        return not self.passable(p)

    def standable(self, p):
        return self.passable(p) and self.passable(p + 1) and (self.solid(p - 1) or p in self.vine or p in self.water)

    def moves(self, p):
        """(next position, safe) for an adventure-mode player standing at p."""
        out = []
        pas, sol, stand = self.passable, self.solid, self.standable
        head = pas(p + 2)
        if p in self.vine:
            if stand(p + 1):
                out.append((p + 1, True))
            if stand(p - 1):
                out.append((p - 1, True))  # sliding down
        for d in H4:
            n = p + d
            if stand(n):
                out.append((n, True))
            elif sol(n):
                if head and pas(n + 1) and pas(n + 2) and stand(n + 1):
                    out.append((n + 1, True))
            elif pas(n + 1):
                q, safe = n, n in self.vine
                for _ in range(90):
                    if stand(q):
                        break
                    q -= 1
                    if q in self.vine:
                        safe = True
                    if not pas(q):
                        q = None
                        break
                else:
                    q = None
                if q is not None:
                    fall = (p & 0xFF) - (q & 0xFF)
                    out.append((q, safe or fall <= 3 or q in self.water))
        return out

    def open_line(self, x0, y0, z0, x1, y1, z1):
        """Is there room to jump from (x0, y0, z0) to (x1, y1, z1): open air at head height all the way?"""
        n = max(abs(x1 - x0), abs(z1 - z0)) * 2 + 1
        top = max(y0, y1)
        for i in range(n + 1):
            x = math.floor(x0 + 0.5 + (x1 - x0) * i / n)
            z = math.floor(z0 + 0.5 + (z1 - z0) * i / n)
            if not (self.passable(P(x, top, z)) and self.passable(P(x, top + 1, z))):
                return False
        return True

    def reach_set(self, start, allowed):
        own, wat = self.owner, self.water
        seen = {start}
        dq = deque([start])
        while dq:
            p = dq.popleft()
            for q, safe in self.moves(p):
                if q in seen or not safe or (allowed is not None and (own.get(q) or wat.get(q)) not in allowed):
                    continue
                seen.add(q)
                dq.append(q)
        return seen

    def reach(self, start, goal, allowed, safe_only=True, limit=400000):
        """Can a player get from start to any position in goal, staying on positions owned by `allowed`?"""
        if start is None:
            return False
        own, wat = self.owner, self.water
        seen = {start}
        dq = deque([start])
        n = 0
        while dq and n < limit:
            p = dq.popleft()
            n += 1
            if p in goal:
                return True
            for q, safe in self.moves(p):
                if q in seen or (safe_only and not safe):
                    continue
                if (own.get(q) or wat.get(q)) not in allowed:
                    continue
                seen.add(q)
                dq.append(q)
        return False


# --------------------------------------------------------------------------- caverns

class Cavern:
    """A region of the Hollow: a wavy outline kept inside its tile, with floor and ceiling heights."""

    def __init__(self, j, reg, rect, seed):
        self.j = j
        self.x, self.z, self.r, self.F = reg["x"], reg["z"], reg["r"], reg["floor"]
        rng = random.Random(f"{seed}:cav:{j}")
        self.ph = [rng.uniform(0, 2 * math.pi) for _ in range(3)]
        self.height = round(14 + self.r * 0.45)
        self.rect = rect
        self.fl, self.cl = {}, {}
        self.reserved = {}    # column -> reason (keep clear of decoration)
        self.keep = set()     # columns no ramp may cross
        self.arrivals = []

    def radius(self, ang):
        p = self.ph
        return self.r * (1 + 0.09 * math.sin(3 * ang + p[0]) + 0.06 * math.sin(5 * ang + p[1]) + 0.04 * math.sin(7 * ang + p[2]))

    def inside(self, x, z, margin=0.0):
        x0, z0, x1, z1 = self.rect
        if not (x0 + 1 <= x <= x1 - 2 and z0 + 1 <= z <= z1 - 2):
            return False
        dx, dz = x + 0.5 - self.x, z + 0.5 - self.z
        return math.hypot(dx, dz) < self.radius(math.atan2(dz, dx)) - margin

    def to_wall(self, x, z):
        dx, dz = x + 0.5 - self.x, z + 0.5 - self.z
        return self.radius(math.atan2(dz, dx)) - math.hypot(dx, dz)

    def columns(self):
        for x in range(math.floor(self.x - self.r * 1.25), math.ceil(self.x + self.r * 1.25) + 1):
            for z in range(math.floor(self.z - self.r * 1.25), math.ceil(self.z + self.r * 1.25) + 1):
                if self.inside(x, z):
                    yield x, z

    def reserve(self, x, z, rad, why):
        for a in range(-rad, rad + 1):
            for b in range(-rad, rad + 1):
                self.reserved.setdefault((x + a, z + b), why)
                if why in ("centre", "start", "trigger", "finish", "ledge"):
                    self.keep.add((x + a, z + b))  # no ramps, boulders or dripstone here


# --------------------------------------------------------------------------- veins

def build_vein(W, v, seed):
    geo, st = v.geo, v.st
    w, h, wall, rock = geo.w, geo.h, geo.wall, geo.rock
    ox, oy, oz = round(v.x), round(v.y), round(v.z)
    sd = int(_hash(v.id, 7, 3, num(seed)) * 1e6)
    rng = random.Random(f"{seed}:vein:{v.id}")
    cells = st.cells

    def cid(c):
        return ("c", v.id, c)

    def eid(k):
        return ("e", v.id, k)

    def box(c):
        b = geo.cell_box(c)
        return (b[0] + ox, b[1] + oy, b[2] + oz, b[3] + ox, b[4] + oy, b[5] + oz)

    def wbox(b):
        return (b[0] + ox, b[1] + oy, b[2] + oz, b[3] + ox, b[4] + oy, b[5] + oz)

    for c in cells:
        W.style[cid(c)] = v.style
    for k, e in st.edges.items():
        a, b = k
        W.link(eid(k), cid(a))
        W.link(eid(k), cid(b))
        W.link(cid(a), cid(b))
        W.style[eid(k)] = v.style
    for k, m in enumerate(v.mouths):
        W.link(("m", v.id, k), cid(m["cell"]))
        W.style[("m", v.id, k)] = "tunnel"

    # -- holes for vertical links: one corner of the cell's footprint each
    hs = {"grid": 2, "crawl": 1, "shafts": 1}[v.style]
    used = defaultdict(set)
    holes = {}
    for k, e in sorted(st.edges.items()):
        a, b = k
        if a[2] == b[2]:
            continue
        upper = a if a[2] < b[2] else b
        lower = b if upper == a else a
        ub = box(upper)
        avail = [cn for cn in ((0, 0), (1, 0), (0, 1), (1, 1)) if cn not in used[upper] and cn not in used[lower]]
        rng.shuffle(avail)
        cn = avail[0] if avail else (0, 0)
        used[upper].add(cn)
        used[lower].add(cn)
        x0 = ub[0] if cn[0] == 0 else ub[3] - hs + 1
        z0 = ub[2] if cn[1] == 0 else ub[5] - hs + 1
        cols = [(x, z) for x in range(x0, x0 + hs) for z in range(z0, z0 + hs)]
        holes[k] = {"cols": cols, "kind": e["kind"], "upper": upper, "lower": lower}

    # -- protected walking lines (feet and head height) through every cell
    prot = set()
    hole_cols = defaultdict(set)  # cell -> columns kept clear at every height (vines, landings)
    for c in cells:
        b = box(c)
        cx, cz = (b[0] + b[3]) // 2, (b[2] + b[5]) // 2

        def line(x1, z1, b=b, cx=cx, cz=cz):
            pts = []
            x, z = cx, cz
            while x != x1:
                pts.append((x, z))
                x += 1 if x1 > x else -1
            while z != z1:
                pts.append((x, z))
                z += 1 if z1 > z else -1
            pts.append((x, z))
            for x, z in pts:
                prot.add(P(x, b[1], z))
                prot.add(P(x, b[1] + 1, z))

        line(cx, cz)
        for n in ((c[0] + 1, c[1], c[2]), (c[0] - 1, c[1], c[2]), (c[0], c[1] + 1, c[2]), (c[0], c[1] - 1, c[2])):
            k = (c, n) if c < n else (n, c)
            if k in st.edges:
                tx = b[3] if n[0] > c[0] else b[0] if n[0] < c[0] else cx
                tz = b[5] if n[1] > c[1] else b[2] if n[1] < c[1] else cz
                line(tx, tz)
        for m in v.mouths:
            if m["cell"] == c:
                dx, dz = m["dir"]
                line(b[3] if dx > 0 else b[0] if dx < 0 else cx, b[5] if dz > 0 else b[2] if dz < 0 else cz)
    for k, H in holes.items():
        U_, L_ = H["upper"], H["lower"]
        ub, lb = box(U_), box(L_)
        cols = H["cols"]
        # lower cell: the hole's columns stay open at every height (vines or the landing)
        for x, z in cols:
            hole_cols[L_].add((x, z))
            for y in range(lb[1], lb[4] + 1):
                prot.add(P(x, y, z))
        lcx, lcz = (lb[0] + lb[3]) // 2, (lb[2] + lb[5]) // 2
        tx, tz = min(cols, key=lambda q: abs(q[0] - lcx) + abs(q[1] - lcz))
        x, z = lcx, lcz
        while (x, z) != (tx, tz):
            prot.add(P(x, lb[1], z))
            prot.add(P(x, lb[1] + 1, z))
            if x != tx:
                x += 1 if tx > x else -1
            else:
                z += 1 if tz > z else -1
        # upper cell: a walking line to the rim next to the hole
        ucx, ucz = (ub[0] + ub[3]) // 2, (ub[2] + ub[5]) // 2
        rim = [(x + a, z + b) for x, z in cols for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if (x + a, z + b) not in cols and ub[0] <= x + a <= ub[3] and ub[2] <= z + b <= ub[5]]
        rx, rz = min(rim, key=lambda q: abs(q[0] - ucx) + abs(q[1] - ucz))
        x, z = ucx, ucz
        while (x, z) != (rx, rz):
            prot.add(P(x, ub[1], z))
            prot.add(P(x, ub[1] + 1, z))
            if x != rx:
                x += 1 if rx > x else -1
            else:
                z += 1 if rz > z else -1
        prot.add(P(rx, ub[1], rz))
        prot.add(P(rx, ub[1] + 1, rz))
        for x, z in cols:  # room to climb out of (or walk into) the hole
            prot.add(P(x, ub[1], z))
            prot.add(P(x, ub[1] + 1, z))
        H["rim"] = (rx, rz)

    # -- cells, worn down: sides with no way through pulled in here and there, rubble on the floor
    opens = defaultdict(set)
    for a, b in st.edges:
        if a[2] == b[2]:
            opens[a].add((b[0] - a[0], b[1] - a[1]))
            opens[b].add((a[0] - b[0], a[1] - b[1]))
    for m in v.mouths:
        opens[m["cell"]].add(tuple(m["dir"]))
    for c in sorted(cells):
        x0, y0, z0, x1, y1, z1 = box(c)
        who = cid(c)
        pulled = set()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if d not in opens[c] and w >= 3 and _hash(v.id * 31 + d[0], c[0] * 7 + c[2], c[1] * 7 + d[1], sd) < 0.5:
                pulled.add(d)
        for x in range(x0, x1 + 1):
            ex = x in (x0, x1)
            for z in range(z0, z1 + 1):
                ez = z in (z0, z1)
                gone = ((1, 0) in pulled and x == x1) or ((-1, 0) in pulled and x == x0) or \
                       ((0, 1) in pulled and z == z1) or ((0, -1) in pulled and z == z0)
                for y in range(y0, y1 + 1):
                    p = P(x, y, z)
                    if p not in prot:
                        if gone and noise3(x, y, z, 3.0, sd + 4) < 0.8:
                            continue
                        if y == y0 and noise3(x, y, z, 1.7, sd + 5) > 0.7:
                            continue  # a lump of rubble on the floor (a step up)
                        n = noise3(x, y, z, 2.3, sd)
                        top = y == y1 and h >= 3
                        if top and (ex or ez):
                            if n < 0.5:
                                continue
                        elif top:
                            if n < 0.18:
                                continue
                        elif ex and ez and y > y0:
                            if n < 0.4:
                                continue
                        elif (ex or ez) and y > y0:
                            if n < 0.16:
                                continue
                    W.carve(p, who, check=False)
    # -- chambers: the walls between their cells go too (owned by the nearest cell)
    for l, cx0, cz0, cx1, cz1 in st.chambers:
        a, b = box((cx0, cz0, l)), box((cx1, cz1, l))
        for x in range(a[0], b[3] + 1):
            for z in range(a[2], b[5] + 1):
                lx = min(max(cx0, round((x - ox - wall - (w - 1) / 2) / geo.pitch)), cx1)
                lz = min(max(cz0, round((z - oz - wall - (w - 1) / 2) / geo.pitch)), cz1)
                c = (lx, lz, l)
                if c not in cells:
                    continue
                for y in range(a[1], a[4] + 1):
                    p = P(x, y, z)
                    if y == a[4] and noise3(x, y, z, 2.3, sd) < 0.3:
                        continue
                    W.carve(p, cid(c), check=False)
    # -- passages between cells (same level)
    for k, e in sorted(st.edges.items()):
        a, b = k
        if a[2] != b[2]:
            continue
        ob = wbox(geo.opening_box(a, b, e["lure"]))
        along_x = a[0] != b[0]
        lat0, lat1 = (ob[2], ob[5]) if along_x else (ob[0], ob[3])
        mid = (lat0 + lat1) // 2
        squeeze = e["lure"] < 0
        # inviting passages keep the full width; plain ones narrow to w - 2 (at least 2), off centre a little
        kw = lat1 - lat0 + 1 if e["lure"] > 0 or e.get("chamber") else max(2, lat1 - lat0 - 1)
        off = lat0 + (lat1 - lat0 + 1 - kw) // 2
        if kw < lat1 - lat0 + 1:
            off += round((_hash(v.id, a[0] + b[0], a[1] + b[1] + 50 * a[2], sd) - 0.5) * 2)
            off = max(lat0, min(off, lat1 - kw + 1))
            if not (off <= mid < off + kw):
                off = max(lat0, min(mid, lat1 - kw + 1))
        for x in range(ob[0], ob[3] + 1):
            for z in range(ob[2], ob[5] + 1):
                lat = z if along_x else x
                for y in range(ob[1], ob[4] + 1):
                    p = P(x, y, z)
                    if squeeze:
                        if y > ob[1] + 1 or abs(lat - mid) > (0 if (x + z) % 3 else 1):
                            continue
                    elif not (off <= lat < off + kw):
                        continue
                    elif not (abs(lat - mid) == 0 and y <= ob[1] + 1):
                        n = noise3(x, y, z, 2.0, sd + 1)
                        side = lat in (off, off + kw - 1)
                        if y == ob[4] and side and n < 0.55:
                            continue
                        if y == ob[4] and n < 0.2:
                            continue
                        if side and y > ob[1] and n < 0.18:
                            continue
                    W.carve(p, eid(k), check=False)
    # -- holes: vertical links
    for k, H in holes.items():
        ub, lb = box(H["upper"]), box(H["lower"])
        for x, z in H["cols"]:
            for y in range(lb[4] + 1, ub[1]):
                W.carve(P(x, y, z), eid(k), check=False)
            if H["kind"] == "drop":
                W.water[P(x, lb[1] - 1, z)] = cid(H["lower"])
            else:
                for y in range(lb[1], ub[1]):
                    W.vine.add(P(x, y, z))
    # -- mouths: through the vein's outer wall
    for k, m in enumerate(v.mouths):
        c, d = m["cell"], m["dir"]
        ob = wbox(geo.opening_box(c, (c[0] + d[0], c[1] + d[1], c[2]), 0))
        for x in range(ob[0], ob[3] + 1):
            for z in range(ob[2], ob[5] + 1):
                for y in range(ob[1], ob[4] + 1):
                    W.carve(P(x, y, z), ("m", v.id, k), check=False)
    # -- alcoves: dig into the walls where there's rock to spare
    for c in sorted(cells):
        x0, y0, z0, x1, y1, z1 = box(c)
        who = cid(c)
        for d, (fx, fz) in (((1, 0), (x1, None)), ((-1, 0), (x0, None)), ((0, 1), (None, z1)), ((0, -1), (None, z0))):
            n_cell = (c[0] + d[0], c[1] + d[1], c[2])
            kmax = (wall - 1) // 2 if n_cell in cells else wall - 1
            if kmax <= 0:
                continue
            lat = range(z0 + 1, z1) if d[0] else range(x0 + 1, x1)
            for t in lat:
                for y in range(y0, y1 + 1):
                    bx, bz = (fx, t) if d[0] else (t, fz)
                    n = noise3(bx * 1.0, y, bz, 2.6, sd + 2)
                    depth = kmax if n > 0.72 else (1 if n > 0.6 else 0)
                    for dd in range(1, depth + 1):
                        if not W.carve(P(bx + d[0] * dd, y, bz + d[1] * dd), who):
                            break
        up = (c[0], c[1], c[2] - 1)
        kup = (rock - 1) // 2 if up in cells else rock - 1
        if kup > 0 and h >= 3:
            for x in range(x0 + 1, x1):
                for z in range(z0 + 1, z1):
                    n = noise3(x, y1, z, 2.6, sd + 3)
                    depth = kup if n > 0.62 else (1 if n > 0.42 else 0)
                    for dd in range(1, depth + 1):
                        if not W.carve(P(x, y1 + dd, z), who):
                            break
    return holes


# --------------------------------------------------------------------------- tunnels

STEP = 3  # a one-way exit's tunnel floor drops this much on the way out: a wall you can't climb back up


def build_tunnel(W, v, k, cav, seed, lure=0):
    """From mouth k of vein v to its cavern. Returns the arrival (where it meets the cavern).
    A one-way exit's floor drops STEP blocks a little way along, so coming back from the cavern
    you meet a wall you can't climb, whatever the cavern looks like at that end."""
    m = v.mouths[k]
    geo = v.geo
    b = geo.cell_box(m["cell"])
    w, h = b[3] - b[0] + 1, b[4] - b[1] + 1
    ox, oy, oz = round(v.x), round(v.y), round(v.z)
    my = oy + b[1]
    lo = my - STEP if m["one_way"] else my
    dx, dz = m["dir"]
    if dx:
        bx = ox + v.size[0] if dx > 0 else ox - w
        bz = oz + b[2]
    else:
        bz = oz + v.size[2] if dz > 0 else oz - w
        bx = ox + b[0]
    who = ("m", v.id, k)
    W.link(who, ("R", cav.j))
    brushes = []
    steps = 0
    while True:
        brushes.append((bx, bz))
        if steps >= 2 and cav.inside(int(bx + w / 2), int(bz + w / 2), margin=1 + w / 2):
            break
        if steps > 160:
            break
        # straight out of the face; sideways only as far as needed to meet the cavern, so tunnels
        # from neighbouring mouths stay apart instead of all running for the middle
        ddx, ddz = cav.x - (bx + w / 2), cav.z - (bz + w / 2)
        along = ddx * dx + ddz * dz
        lateral = ddz if dx else ddx
        slack = max(2.0, cav.r * 0.45)
        if steps >= 2 and abs(lateral) > slack and (abs(lateral) - slack) * 1.2 >= along:
            if dx:
                bz += 1 if lateral > 0 else -1
            else:
                bx += 1 if lateral > 0 else -1
        else:
            bx += dx
            bz += dz
        steps += 1

    def brush_ok(bx, bz):
        return all(cav.inside(x, z) or W.ok(P(x, y, z), who)
                   for x in range(bx, bx + w) for z in range(bz, bz + w) for y in range(lo, my + h))

    if not all(brush_ok(*q) for q in brushes):
        alt = tunnel_search(brushes, brush_ok, cav, w, (dx, dz))
        if alt:
            brushes = alt
    # floor height per column: one-way tunnels drop STEP blocks, at least 3 brushes before the cavern
    n_out = sum(1 for bx, bz in brushes if not cav.inside(bx + w // 2, bz + w // 2))
    drop_i = (1 if n_out < 5 else n_out - 3) if m["one_way"] else len(brushes)
    # a hidden mouth (lure -1) ends in a crack: the last few blocks only 2 wide and 2 high
    crack = lure < 0 and w >= 3
    c_start = max(drop_i + 1 if m["one_way"] else 1, n_out - 2)
    floor, ceil = {}, {}
    skel = []  # the tunnel before it is worn: one box per brush (build_plan.py carves these)
    for i, (bx, bz) in enumerate(brushes):
        f = lo if i >= drop_i else my
        if crack and i >= c_start:
            o = (w - 2) // 2
            foot = [(x, z) for x in range(bx + o, bx + o + 2) for z in range(bz + o, bz + o + 2)]
            top = f + 1
        else:
            foot = [(x, z) for x in range(bx, bx + w) for z in range(bz, bz + w)]
            top = my + h - 1
        for q in foot:
            floor[q] = min(floor.get(q, 999), f)
            ceil[q] = max(ceil.get(q, -999), top)
        skel.append((foot[0][0], f, foot[0][1], foot[-1][0], top, foot[-1][1]))
    centre = {(bx + w // 2, bz + w // 2) for bx, bz in brushes}
    inside = {q for q in floor if cav.inside(*q)}
    outside = set(floor) - inside
    sd = int(_hash(v.id, k, 11, num(seed)) * 1e6)
    refused = []
    for (x, z), f in sorted(floor.items()):
        if (x, z) in inside:
            continue  # the cavern carves these
        for y in range(f, ceil[(x, z)] + 1):
            edge = any((x + a, z + c) not in floor or floor[(x + a, z + c)] > y or ceil[(x + a, z + c)] < y
                       for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            top = y == ceil[(x, z)]
            if top and ceil[(x, z)] - f < 3:
                top = False  # never wear a crack down to less than 2 high
            if not ((x, z) in centre and y <= f + 1):
                n = noise3(x, y, z, 2.2, sd)
                if top and edge and n < 0.5:
                    continue
                if edge and y > f and n < 0.15:
                    continue
                if top and n < 0.15:
                    continue
            if not W.carve(P(x, y, z), who):
                refused.append((x, y, z))
    # the arrival: cavern columns this tunnel opens onto, and the tunnel columns next to them
    lip = [q for q in inside if any((q[0] + a, q[1] + c) in outside for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    arr = {"vein": v.id, "k": k, "who": who, "cols": inside, "lip": lip or list(inside), "my": lo, "my_up": my,
           "h": 2 if crack else h + my - lo, "crack": crack,
           "w": w, "one_way": m["one_way"], "role": m["role"], "dir": (dx, dz), "outside": outside, "refused": refused,
           "upper": {q for q in outside if floor[q] == my}, "skel": skel,
           "centre": (sum(x for x, _ in inside) / max(1, len(inside)), sum(z for _, z in inside) / max(1, len(inside)))}
    cav.arrivals.append(arr)
    return arr


def tunnel_search(brushes, brush_ok, cav, w, d):
    """A tunnel route around whatever is in the way: brush positions from the first two (straight
    out of the vein's face) to one well inside the cavern, every one clear. None if there isn't one."""
    import heapq
    if len(brushes) < 2 or not all(brush_ok(*q) for q in brushes[:2]):
        return None
    start = brushes[1]

    def goal(q):
        return cav.inside(int(q[0] + w / 2), int(q[1] + w / 2), margin=1 + w / 2)

    def hdist(q):
        return max(0.0, math.hypot(q[0] + w / 2 - cav.x, q[1] + w / 2 - cav.z) - cav.r * 0.8)

    prev = {start: None}
    cost = {start: 0}
    heap = [(hdist(start), 0, start)]
    n = 0
    while heap and n < 6000:
        _, g, q = heapq.heappop(heap)
        n += 1
        if goal(q):
            out = []
            while q is not None:
                out.append(q)
                q = prev[q]
            return [brushes[0]] + out[::-1]
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (a, b) == (-d[0], -d[1]):
                continue  # never back toward the vein
            nq = (q[0] + a, q[1] + b)
            ng = g + 1 + (0.4 if (a, b) != d else 0)
            if ng >= cost.get(nq, 1e9) or not brush_ok(*nq):
                continue
            cost[nq] = ng
            prev[nq] = q
            heapq.heappush(heap, (ng + hdist(nq), ng, nq))
    return None


# --------------------------------------------------------------------------- one stretch

def build(S, seed="vanta"):
    regions, veins, macro, G = S["macro"]["regions"], S["veins"], S["macro"], S["G"]
    W = World(seed)
    lures = S["lures"]
    tiles = macro.get("tiles")
    xs, zs = macro.get("tile_lines", (None, None))
    cav = []
    for j, reg in enumerate(regions):
        if tiles is not None:
            i, jj = reg["tile"]
            rect = (xs[i], zs[jj], xs[i + 1], zs[jj + 1])
        else:
            rect = (reg["x"] - reg["r"] - 2, reg["z"] - reg["r"] - 2, reg["x"] + reg["r"] + 2, reg["z"] + reg["r"] + 2)
        cav.append(Cavern(j, reg, rect, seed))
        W.style[("R", j)] = "cavern"
    # veins and their tunnels
    holes = {}
    for v in veins:
        holes[v.id] = build_vein(W, v, seed)
    # tunnels into the same cavern may touch: they all open into it anyway (check() still makes
    # sure no one-way exit can be reached from the cavern that way)
    into = defaultdict(list)
    two_way = set()
    for v in veins:
        for k, m in enumerate(v.mouths):
            into[m["region"]].append(("m", v.id, k))
            if not m["one_way"]:
                two_way.add(("m", v.id, k))
    for ws in into.values():
        for a in ws:
            for b in ws:
                if a < b and a in two_way and b in two_way:
                    W.link(a, b)
    for v in veins:
        for k, m in enumerate(v.mouths):
            build_tunnel(W, v, k, cav[m["region"]], seed, lures.mouth[(v.id, k)])
    # ledges between caverns (one way, from a to b)
    ledges = []
    for i, (a, b) in enumerate(macro["ledges"]):
        A, B = cav[a], cav[b]
        who = ("L", i)
        W.link(who, ("R", a))
        W.link(who, ("R", b))
        W.style[who] = "cavern"
        if tiles is not None:
            ia, ja = regions[a]["tile"]
            ib, jb = regions[b]["tile"]
            corner = (xs[max(ia, ib)], zs[max(ja, jb)])
        else:
            corner = ((A.x + B.x) / 2, (A.z + B.z) / 2)
        ledges.append({"a": a, "b": b, "who": who, "corner": corner})
    # cavern heights
    for C in cav:
        sd = int(_hash(C.j, 5, 5, num(seed)) * 1e6)
        for x, z in C.columns():
            tw = C.to_wall(x, z)
            talus = 2 if tw < 2 else (1 if tw < 4 else 0)
            bump = round((noise2(x, z, 7, sd) - 0.5) * 3)
            C.fl[(x, z)] = C.F + max(-1, min(3, talus + bump))
            d = math.hypot(x + 0.5 - C.x, z + 0.5 - C.z)
            R = C.radius(math.atan2(z + 0.5 - C.z, x + 0.5 - C.x))
            dome = C.height * math.sqrt(max(0.0, 1 - (d / R) ** 2))
            C.cl[(x, z)] = C.fl[(x, z)] + max(4, round(dome * (0.7 + 0.6 * noise2(x, z, 9, sd + 1))))
        cx, cz = round(C.x - 0.5), round(C.z - 0.5)
        C.reserve(cx, cz, 2, "centre")
        for q in [(cx + a, cz + b) for a in range(-2, 3) for b in range(-2, 3)]:
            if q in C.fl:
                C.fl[q] = C.F
    r0 = G.region_of[("start",)]
    rK = G.region_of[("finish",)]
    specials = {}
    sx, sz = G.pos[("start",)]
    c0 = cav[r0]
    specials["start"] = (r0, c0.x + (sx - c0.x) * 0.6, c0.z + (sz - c0.z) * 0.6)
    tx, tz = G.pos[("trigger",)]
    specials["trigger"] = (r0, tx, tz)
    specials["finish"] = (rK, cav[rK].x + 3, cav[rK].z)
    for name, (j, x, z) in specials.items():
        C = cav[j]
        x, z = round(x - 0.5), round(z - 0.5)
        C.reserve(x, z, 3, name)
        for a in range(-2, 3):
            for b in range(-2, 3):
                if (x + a, z + b) in C.fl:
                    C.fl[(x + a, z + b)] = C.F
    # arrivals: how each tunnel meets its cavern
    issues = []
    for C in cav:
        for A in C.arrivals:
            for (x, z) in A["cols"]:
                C.reserve(x, z, 3, "arrival")
    for C in cav:
        for A in C.arrivals:
            cols = [q for q in A["cols"] if q in C.fl]
            if not cols:
                issues.append(f"V{A['vein']} x{A['k']}: tunnel never reached cavern R{C.j}")
                A["kind"] = "broken"
                continue
            my, h = A["my"], A["h"]
            fa = min(C.fl[q] for q in cols)
            for q in cols:
                C.cl[q] = max(C.cl[q], my + h + 1)
            ring = {(x + a, z + b) for x, z in cols for a in range(-2, 3) for b in range(-2, 3)} - set(cols)
            for q in ring:
                if q in C.cl:
                    C.cl[q] = max(C.cl[q], my + h)
            if A["one_way"] and my >= fa + 2:
                # out of a one-way exit: a drop into the cavern (the wall in the tunnel keeps it one-way)
                land = min(C.fl[q] for q in cols)
                for q in cols:
                    C.fl[q] = land
                for q in ring:
                    if q in C.fl and C.fl[q] < land:
                        C.fl[q] = land
                A["kind"] = "drop"
                A["land"] = land
            elif abs(my - fa) <= 1 or (A["one_way"] and my > fa):
                for q in cols:
                    C.fl[q] = my
                A["kind"] = "walk"
            elif my < fa:
                for q in cols:
                    C.fl[q] = my
                A["kind"] = "pit"
            else:
                A["kind"] = "climb"
    # ledges between caverns: a passage from a that rises a little, then drops into b
    for C in cav:
        C.pools = []
    for L in ledges:
        A, B = cav[L["a"]], cav[L["b"]]
        cx, cz = L["corner"]
        found, best = None, None
        vias = [(cx, cz)] + [(cx + a, cz + b) for d in (8, 16) for a in (-d, 0, d) for b in (-d, 0, d) if (a, b) != (0, 0)] + [None]
        for lift, via in [(lift, via) for lift in (0, 6, 10) for via in vias]:
            pts = [(A.x, A.z)] + ([via] if via else []) + [(B.x, B.z)]
            path = []
            for (px, pz), (qx, qz) in zip(pts, pts[1:]):
                n = int(math.dist((px, pz), (qx, qz)) * 2) + 1
                for t in range(n + 1):
                    q = (math.floor(px + (qx - px) * t / n), math.floor(pz + (qz - pz) * t / n))
                    if not path or path[-1] != q:
                        path.append(q)
            a_last = max((i for i, q in enumerate(path) if q in A.fl and A.to_wall(*q) < 3), default=None)
            b_first = min((i for i, q in enumerate(path) if q in B.fl and B.to_wall(*q) < 3 and i > (a_last or 0)), default=None)
            if a_last is None or b_first is None:
                continue
            h0 = A.fl[path[a_last]]
            top = max(h0, B.F + 3) + lift  # climbing over whatever is in the way if need be
            cols = [(path[i], min(top, h0 + (i - a_last) // (4 if lift == 0 else 2))) for i in range(a_last, b_first + 1)]
            bad = sum(1 for (x, z), hh in cols for a in (-1, 0, 1) for b in (-1, 0, 1) for y in range(hh, hh + 3)
                      if not W.ok(P(x + a, y, z + b), L["who"]))
            if bad == 0:
                found = (path, a_last, b_first, cols)
                break
            if best is None or bad < best[0]:
                best = (bad, (path, a_last, b_first, cols))
        if found is None and best is not None:
            found = best[1]  # the least blocked; check() says whether it still works
        if found is None:
            issues.append(f"ledge R{L['a']}->R{L['b']}: no way through the rock")
            continue
        path, a_last, b_first, cols = found
        hend = cols[-1][1]
        land = [(path[b_first][0] + a, path[b_first][1] + b) for a in range(-3, 4) for b in range(-3, 4)]
        for q in land:
            if q in B.fl:
                B.fl[q] = min(B.fl[q], hend - 2)
                B.cl[q] = max(B.cl[q], hend + 3)  # room for the passage to open into the cavern
        B.reserve(*path[b_first], 4, "ledge")
        A.reserve(*path[a_last], 3, "ledge")
        lx, lz = path[b_first]
        pool = [(lx + a, lz + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (lx + a, lz + b) in B.fl]
        if pool and hend - min(B.fl[q] for q in pool) > 3:
            B.pools.append(pool)
        L["cols"] = cols
        L["land"] = path[b_first]
    # ledge paths up to mouths above the floor (vines where a path won't fit); they keep clear
    # of the other mouths, the start, trigger, finish and ledges, and of each other
    for C in cav:
        keep = set(C.keep)
        near, far = {}, {}
        for A in C.arrivals:
            near[id(A)] = {(x + a, z + b) for x, z in A["cols"] for a in range(-2, 3) for b in range(-2, 3)}
        taken = set()
        for A in sorted(C.arrivals, key=lambda A: -A["my"]):
            if A.get("kind") != "climb":
                continue
            blocked = keep | taken
            for B in C.arrivals:
                if B is not A:
                    blocked |= near[id(B)]
            A["path"] = ledge_path(C, A, blocked)
            if A["path"]:
                A["kind"] = "ramp"
                taken |= {(x + a, z + b) for (x, z), _ in A["path"] for a in (-1, 0, 1) for b in (-1, 0, 1)}
            else:
                A["kind"] = "vines"
                vine_climb(W, C, A, blocked, taken, issues)
                if A.get("shelf"):
                    taken |= {(x + a, z + b) for x, z in A["shelf"] for a in (-1, 0, 1) for b in (-1, 0, 1)}
    # boulders in front of hidden mouths, pools to land in, a pool or two for looks
    for C in cav:
        sd = int(_hash(C.j, 9, 9, num(seed)) * 1e6)
        rng = random.Random(f"{seed}:deco:{C.j}")
        climbs = set()  # vines need solid ground, so no water under or beside them
        for A in C.arrivals:
            if A.get("kind") == "vines":
                climbs.add(A["vine_col"])
            elif A.get("kind") == "pit":
                climbs |= set(A["cols"])
        climbs = {(x + a, z + b) for x, z in climbs for a in (-1, 0, 1) for b in (-1, 0, 1)}
        for A in C.arrivals:
            if A.get("kind") == "drop" and A["my"] - A["land"] > 3:
                pool = [q for q in A["cols"] if q in C.fl and q not in climbs]
                if pool:
                    C.pools.append(pool)
                # next to a climb: a tuft of vines breaks the fall instead (landing in vines is safe)
                A["tuft"] = [q for q in A["cols"] if q in C.fl and q in climbs]
            lure = lures.mouth[(A["vein"], A["k"])]
            A["lure"] = lure
            if A.get("kind") == "walk" and lure < 0:
                ax, az = A["centre"]
                nx, nz = C.x - ax, C.z - az
                d = math.hypot(nx, nz) or 1
                bx, bz = ax + nx / d * (A["w"] / 2 + 3.5), az + nz / d * (A["w"] / 2 + 3.5)
                blob = [(x, z) for x in range(math.floor(bx - 3), math.ceil(bx + 4)) for z in range(math.floor(bz - 3), math.ceil(bz + 4))
                        if math.hypot(x + 0.5 - bx, z + 0.5 - bz) < 2.0 + 0.8 * noise2(x, z, 2, sd) and (x, z) in C.fl]
                oneway = set()
                if blob and not any(C.reserved.get(q) in ("centre", "start", "trigger", "finish", "ledge", "ramp", "shelf") or q in oneway
                                    for q in blob) \
                        and not any(q in A["cols"] for q in blob):
                    for q in blob:
                        C.fl[q] += 3 + round(noise2(q[0], q[1], 2, sd + 1) * 2)
                        C.cl[q] = max(C.cl[q], C.fl[q] + 2)
                        C.reserved[q] = "boulder"
                    A["boulder"] = blob
        opts = [q for q in C.fl if q not in C.reserved and C.to_wall(*q) > 5]
        rng.shuffle(opts)
        made = 0
        for q in opts[:20]:
            if made >= 2:
                break
            r = rng.uniform(1.5, 2.8)
            pool = [(x, z) for x in range(q[0] - 3, q[0] + 4) for z in range(q[1] - 3, q[1] + 4)
                    if math.hypot(x - q[0], z - q[1]) <= r and (x, z) in C.fl and (x, z) not in C.reserved]
            ring = {(x + a, z + b) for x, z in pool for a in (-1, 0, 1) for b in (-1, 0, 1)} - set(pool)
            if len(pool) < 5 or any(t not in C.fl or t in C.reserved for t in ring):
                continue
            lvl = min(C.fl[t] for t in pool + list(ring))
            for t in pool + list(ring):
                C.fl[t] = lvl
            C.pools.append(pool)
            for t in pool:
                C.reserved[t] = "pool"
            for t in ring:
                C.reserved.setdefault(t, "pool")
            made += 1
        # every pool: one level, a rim at least that high so the water stays put, and a way out
        others = {q for A in C.arrivals if A.get("kind") in ("walk", "pit", "ramp", "vines") for q in A["cols"]}
        for pool in C.pools:
            lvl = min(C.fl[q] for q in pool)
            ps = set(pool)
            for q in pool:
                C.fl[q] = lvl
            rim = set()
            for x, z in pool:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    t = (x + a, z + b)
                    if t not in ps and t in C.fl:
                        rim.add(t)
                        if C.fl[t] < lvl:
                            C.fl[t] = lvl
            if not any(C.fl[t] <= lvl for t in rim):  # feet in the water are a block below the floor
                # a slope out toward the middle, rising a block every two steps
                sx, sz = min(pool, key=lambda q: math.hypot(q[0] - C.x, q[1] - C.z))
                d = math.hypot(C.x - sx, C.z - sz) or 1
                for i in range(1, int(d)):
                    cx, cz = sx + (C.x - sx) * i / d, sz + (C.z - sz) * i / d
                    done = True
                    for a in (-1, 0, 1):
                        for b in (-1, 0, 1):
                            t = (math.floor(cx) + a, math.floor(cz) + b)
                            if t in ps or t not in C.fl or t in others or C.reserved.get(t) in ("ramp", "shelf"):
                                continue
                            cap = lvl + i // 2
                            if C.fl[t] > cap:
                                C.fl[t] = cap
                                done = False
                    if done and i > 2:
                        break
    # carve the caverns
    for C in cav:
        who = ("R", C.j)
        for (x, z), f in C.fl.items():
            for y in range(f, max(C.cl[(x, z)], f + 3)):
                W.carve(P(x, y, z), who)
        for A in C.arrivals:
            if A.get("kind") in ("walk", "pit", "drop", "ramp", "vines"):
                for q in A["cols"]:
                    if q in C.fl:
                        for y in range(C.fl[q], A["my"] + A["h"]):
                            W.carve(P(q[0], y, q[1]), who)
            if A.get("kind") == "ramp":
                for (x, z), hh in A["path"]:
                    for y in range(hh, hh + 3):
                        W.carve(P(x, y, z), who)
            if A.get("kind") == "vines":
                x, z = A["vine_col"]
                for y in range(C.fl[(x, z)], A["my"] + 3):
                    W.carve(P(x, y, z), who)
                for x, z in A.get("shelf", []):
                    for y in (A["my"] - 2, A["my"] - 1):
                        if W.owner.get(P(x, y, z)) == who:
                            W.air.discard(P(x, y, z))
                            del W.owner[P(x, y, z)]
                    for y in range(A["my"], A["my"] + 3):
                        W.carve(P(x, y, z), who)
        for pool in C.pools:
            for x, z in pool:
                W.water[P(x, C.fl[(x, z)] - 1, z)] = who
    # ledge passages
    for L in ledges:
        if "cols" not in L:
            continue
        bad = 0
        for (x, z), hh in L["cols"]:
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for y in range(hh, hh + 3):
                        if not W.carve(P(x + a, y, z + b), L["who"]):
                            bad += 1
        if bad:
            W.notes.append(f"ledge R{L['a']}->R{L['b']}: {bad} blocks left as rock (too close to something else)")
    # vines: climbs to mouths above the floor, and pits
    for C in cav:
        for A in C.arrivals:
            if A.get("kind") == "vines":
                x, z = A["vine_col"]
                for y in range(C.fl[(x, z)], A["my"]):
                    W.vine.add(P(x, y, z))
            if A.get("tuft"):
                for x, z in A["tuft"]:
                    p = P(x, C.fl[(x, z)], z)
                    if p in W.air and p not in W.water and (p - 1) not in W.air:
                        W.vine.add(p)
                        if (p + 1) in W.air:
                            W.vine.add(p + 1)
            if A.get("kind") == "pit":
                for x, z in A["cols"]:
                    top = max(C.fl.get((x + a, z + b), 0) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    for y in range(A["my"], top):
                        W.vine.add(P(x, y, z))
    # dripstone, and glow lichen round the inviting mouths
    for C in cav:
        rng = random.Random(f"{seed}:drip:{C.j}")
        for (x, z), f in C.fl.items():
            if (x, z) in C.reserved:
                continue
            c = C.cl[(x, z)]
            if c - f >= 8 and rng.random() < 0.035:
                n = rng.randint(1, min(4, c - f - 4))
                states = ["tip"] if n == 1 else ["frustum", "tip"] if n == 2 else ["base", "frustum", "tip"] if n == 3 else ["base", "middle", "frustum", "tip"]
                for i, s in enumerate(states):
                    W.drip[P(x, c - 1 - i, z)] = f"minecraft:pointed_dripstone[vertical_direction=down,thickness={s}]"
            elif C.to_wall(x, z) > 2 and rng.random() < 0.018 and P(x, f - 1, z) not in W.water:
                n = rng.randint(1, 3)
                states = ["tip"] if n == 1 else ["frustum", "tip"] if n == 2 else ["base", "frustum", "tip"]
                for i, s in enumerate(states):
                    W.drip[P(x, f + i, z)] = f"minecraft:pointed_dripstone[vertical_direction=up,thickness={s}]"
        for A in C.arrivals:
            if A.get("lure", 0) > 0:
                ax, az = A["centre"]
                spots = []
                for x in range(math.floor(ax) - 4, math.floor(ax) + 5):
                    for z in range(math.floor(az) - 4, math.floor(az) + 5):
                        for y in range(A["my"], A["my"] + A["h"] + 3):
                            p = P(x, y, z)
                            if p in W.air and p not in W.drip and p not in W.vine:
                                for d, face in ((SX, "east"), (-SX, "west"), (SZ, "south"), (-SZ, "north"), (1, "up")):
                                    if W.solid(p + d) and (p + d) not in W.water:
                                        spots.append((p, face))
                                        break
                rng.shuffle(spots)
                for p, face in spots[:10]:
                    W.lichen[p] = f"minecraft:glow_lichen[{face}=true]"
    # dripstone only where it hangs from (or stands on) rock, all of it in open air
    groups = defaultdict(list)
    for p, st in W.drip.items():
        x, y, z = U(p)
        groups[(x, z, "down" in st)].append(p)
    for (x, z, down), ps in groups.items():
        ps.sort()
        ok = all(p in W.air and p not in W.vine for p in ps)
        ok = ok and (W.solid(ps[-1] + 1) if down else W.solid(ps[0] - 1))
        ok = ok and (ps[-1] - ps[0] == len(ps) - 1)
        if not ok:
            for p in ps:
                del W.drip[p]
    for p in list(W.lichen):
        if p not in W.air or p in W.vine or p in W.drip or p in W.water:
            del W.lichen[p]
    W.caverns = cav
    W.into = into
    W.specials = specials
    light_up(W, S, seed)
    W.ledges = ledges
    W.holes = holes
    W.specials = specials
    W.issues = issues
    return W


def vine_climb(W, C, A, blocked, taken, issues):
    """Vines up the cavern wall to a mouth above the floor. Right at the mouth when that's safe;
    otherwise a few blocks along the wall, with a shelf of rock at the mouth's height from the top of
    the vines to the mouth. Never within jumping distance of a one-way exit the climb passes."""
    my = A["my"]
    who = ("R", C.j)
    # keep clear of the upper part of one-way tunnels (past their step) at the heights the climb passes
    avoid = {(x + a, z + b) for B in C.arrivals if B is not A and B["one_way"] and B["my_up"] - 1 <= my + 4
             for x, z in B["upper"] for a in range(-5, 6) for b in range(-5, 6)}
    avoid_shelf = {(x + a, z + b) for B in C.arrivals if B is not A and B["one_way"] and B["my_up"] - 2 <= my <= B["my_up"] + 5
                   for x, z in B["upper"] for a in range(-5, 6) for b in range(-5, 6)}
    lip = set(A["lip"])

    def clear(x, z):
        return (x, z) in C.fl and all(W.ok(P(x, y, z), who) for y in range(C.fl[(x, z)], my + 3))

    for x, z in A["lip"]:
        if (x, z) not in avoid and clear(x, z):
            A["vine_col"] = (x, z)
            return
    # along the wall: search outward from the mouth over columns near the wall
    start = list(lip)
    prev = {q: None for q in start}
    dq = deque(start)
    found = None
    while dq:
        q = dq.popleft()
        if q not in lip and q not in avoid and q not in blocked and clear(*q):
            found = q
            break
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (q[0] + a, q[1] + b)
            if n in prev or n not in C.fl or C.to_wall(*n) > 4 or n in avoid_shelf or n in taken:
                continue
            if not all(W.ok(P(n[0], y, n[1]), who) for y in range(my, my + 3)):
                continue
            prev[n] = q
            dq.append(n)
    if found is None:
        A["vine_col"] = A["lip"][0]
        issues.append(f"V{A['vein']} x{A['k']}: no safe place for the vines")
        return
    shelf = []
    q = prev[found]
    while q is not None and q not in lip:
        shelf.append(q)
        q = prev[q]
    A["vine_col"] = found
    A["shelf"] = shelf
    for q in shelf + [found]:
        C.cl[q] = max(C.cl[q], my + 3)
        C.reserved[q] = "shelf"


def ledge_path(C, A, blocked=frozenset()):
    """A path up along the cavern wall from the floor to a mouth above it: 2 to 3 wide, rising a
    block every one or two steps, raising the floor under it. Returns [((x, z), floor), ...] or None."""
    my = A["my"]
    ax, az = A["centre"]
    th0 = math.atan2(az + 0.5 - C.z, ax + 0.5 - C.x)
    for s in (1, -1):
        path = {}
        t = 0.0
        ok = True
        hgt = my
        while True:
            th = th0 + s * t / max(4.0, C.r - 3)
            rr = C.radius(th) - 3.2
            px, pz = C.x + rr * math.cos(th), C.z + rr * math.sin(th)
            hgt = my - int(t / 1.4)
            q = (math.floor(px), math.floor(pz))
            if q not in C.fl:
                ok = False
                break
            # done once the ramp is down to the floor beside it (inside edge included)
            low = min(C.fl.get((math.floor(C.x + (rr + k * 0.8) * math.cos(th)), math.floor(C.z + (rr + k * 0.8) * math.sin(th))), 999)
                      for k in (-2, -1, 0))
            if t > 2 and hgt <= low + 1:
                break
            if t > 2 * math.pi * C.r * 0.6:
                ok = False
                break
            for k in range(0, 5):
                for wob in (-0.6, 0.0, 0.6):
                    qx = math.floor(C.x + (rr + k * 0.8) * math.cos(th + wob / max(4.0, rr)))
                    qz = math.floor(C.z + (rr + k * 0.8) * math.sin(th + wob / max(4.0, rr)))
                    if (qx, qz) in C.fl:
                        if (qx, qz) in blocked:
                            ok = False
                        path[(qx, qz)] = max(path.get((qx, qz), -999), hgt)
            if not ok:
                break
            t += 0.5
        if ok and path:
            out = []
            for q, hh in path.items():
                if hh > C.fl[q]:
                    C.fl[q] = hh
                    C.cl[q] = max(C.cl[q], hh + 3)
                C.reserved[q] = "ramp"
                out.append((q, C.fl[q]))
            for q in A["cols"]:
                C.fl[q] = my
            return out
    return None


# --------------------------------------------------------------------------- light

MIN_LIGHT = 5      # the dimmest a walkable spot may be (light level at head height; user, 2026-12-19: 3 was too dark)
FILL_LIGHT = 8     # the invisible light blocks that top dark spots up to MIN_LIGHT
EMBER_GLOW = 10    # invisible light in front of a magma seam, so the embers light a pool
LICHEN_GLOW = 11   # invisible light among a patch of glow lichen (lichen alone only gives 7)
LURE_POOL = 0.75   # chance that a cell or mouth with an inviting (lure +1) way gets a pool of light
PLAIN_POOL = 0.25  # chance for a plain one; hidden ways (lure -1) get none


def light_sources(W):
    out = dict(W.lights)
    for p in W.lichen:
        out[p] = max(out.get(p, 0), 7)
    for p in W.magma:
        out[p] = max(out.get(p, 0), 3)
    for p, st in W.deco.items():
        if "candle" in st and "lit=true" in st:
            n = int(st.split("candles=")[1][0])
            out[p] = max(out.get(p, 0), 3 * n)
        elif "soul_lantern" in st:
            out[p] = max(out.get(p, 0), 10)
    return out


def spread(W, lvl, starts):
    """Minecraft block light: one level less per block, through air and water, not rock."""
    buckets = defaultdict(list)
    for p, L in starts:
        if lvl.get(p, 0) <= L:
            lvl[p] = L
            buckets[L].append(p)
    air, water = W.air, W.water
    for L in range(15, 1, -1):
        for p in buckets[L]:
            if lvl.get(p) != L:
                continue
            for d in N6:
                q = p + d
                if (q in air or q in water) and lvl.get(q, 0) < L - 1:
                    lvl[q] = L - 1
                    buckets[L - 1].append(q)
    return lvl


def place_deco(W, p, st, r=3):
    """Put a small block (candle, lantern) at p only if every walking spot nearby can still reach
    all it could before (checked in a box r blocks round p)."""
    x0, y0, z0 = U(p)

    def local(start):
        seen = {start}
        dq = deque([start])
        while dq:
            q = dq.popleft()
            for n, safe in W.moves(q):
                if n in seen or not safe:
                    continue
                x, y, z = U(n)
                if abs(x - x0) > r or abs(y - y0) > r or abs(z - z0) > r:
                    continue
                seen.add(n)
                dq.append(n)
        return seen

    starts = [q for q in [p + d + e for d in H4 + (0,) for e in (-1, 0, 1)] if W.standable(q)]
    before = {q: local(q) for q in starts}
    W.deco[p] = st
    for q, seen in before.items():
        if not W.standable(q):
            continue
        after = local(q)
        if not all(n in after for n in seen if W.standable(n)):
            del W.deco[p]
            return False
    return True


def light_up(W, S, seed):
    """Pools of light by the lure plan, each place lit its own way, then invisible light so that no
    walkable spot is darker than MIN_LIGHT. Crypt: black candles. Mine: soul lanterns. Ash tubes:
    magma seams. Caverns: glow lichen and ember cracks."""
    rng = random.Random(f"{seed}:light")
    route_cells = {(n[1], n[2]) for n in S["route"] if n[0] == "cell"}
    lures = S["lures"]

    def wall_spots(cells_xyz, y_lo, y_hi):
        """Air next to rock (for lichen) inside a set of columns and heights."""
        out = []
        for x, z in cells_xyz:
            for y in range(y_lo, y_hi + 1):
                p = P(x, y, z)
                if p in W.air and p not in W.drip and p not in W.deco and p not in W.vine:
                    for d, face in ((SX, "east"), (-SX, "west"), (SZ, "south"), (-SZ, "north"), (1, "up")):
                        if W.solid(p + d) and (p + d) not in W.water:
                            out.append((p, face))
                            break
        return out

    def lichen_patch(spots, glow):
        for p, face in spots:
            W.lichen[p] = f"minecraft:glow_lichen[{face}=true]"
        # the glow sits in open air right by the patch, so it looks like the lichen shining
        free = [p + d for p, _ in spots for d in N6 if (p + d) in W.air and (p + d) not in W.lichen
                and (p + d) not in W.lights and (p + d) not in W.deco and (p + d) not in W.drip and (p + d) not in W.vine]
        if free:
            W.lights[free[len(free) // 2]] = glow

    def ember_seam(cands, n):
        """Magma in the rock beside the floor (never underfoot), with a glow in front of it."""
        rng.shuffle(cands)
        done = 0
        for p in cands:
            if done >= n:
                break
            for d in H4:
                q = p + d
                if q not in W.air and q not in W.water and (q - 1) not in W.air and q not in W.magma:
                    W.magma.add(q)
                    done += 1
                    if p not in W.lights and p not in W.deco and p not in W.drip:
                        W.lights[p] = max(W.lights.get(p, 0), EMBER_GLOW)
                    break
        return done

    # --- veins
    for v in S["veins"]:
        ox, oy, oz = round(v.x), round(v.y), round(v.z)
        lure_at = defaultdict(set)
        for (a, b), e in v.st.edges.items():
            lure_at[a].add(e["lure"])
            lure_at[b].add(e["lure"])
        for k, m in enumerate(v.mouths):
            lure_at[m["cell"]].add(lures.mouth[(v.id, k)])
        for c in sorted(v.st.cells):
            ls = lure_at[c]
            chance = LURE_POOL if 1 in ls else (0.0 if -1 in ls else PLAIN_POOL)
            if (v.id, c) in route_cells:
                chance *= 0.7
            if rng.random() >= chance:
                continue
            b = v.geo.cell_box(c)
            x0, y0, z0, x1, y1, z1 = b[0] + ox, b[1] + oy, b[2] + oz, b[3] + ox, b[4] + oy, b[5] + oz
            if v.style == "grid":
                # black candles against the walls
                spots = [P(x, y0, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                         if W.standable(P(x, y0, z)) and P(x, y0, z) not in W.vine
                         and any(W.solid(P(x, y0, z) + d) for d in H4)]
                rng.shuffle(spots)
                want = rng.randint(2, 4)
                for p in spots:
                    if want and place_deco(W, p, f"minecraft:black_candle[candles={rng.randint(2, 4)},lit=true]"):
                        want -= 1
            elif v.style == "shafts":
                # a soul lantern hanging from the roof, well above head height
                spots = [P(x, y, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0 + 3, y1 + 4)
                         if P(x, y, z) in W.air and W.solid(P(x, y, z) + 1) and P(x, y, z) not in W.vine]
                if spots:
                    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
                    for p in sorted(spots, key=lambda q: abs(U(q)[0] - cx) + abs(U(q)[2] - cz))[:6]:
                        if place_deco(W, p, "minecraft:soul_lantern[hanging=true]"):
                            break
            else:
                # ash tubes: a magma seam along the bottom of the wall
                cands = [P(x, y0, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if P(x, y0, z) in W.air]
                ember_seam(cands, rng.randint(2, 4))
    # --- caverns
    for C in W.caverns:
        crng = random.Random(f"{seed}:light:{C.j}")
        for A in C.arrivals:
            lure = A.get("lure", 0)
            if lure < 0:
                continue
            if lure > 0 and crng.random() >= LURE_POOL:
                continue
            if lure == 0 and crng.random() >= PLAIN_POOL * 2:
                continue
            ax, az = A["centre"]
            cols = [(x, z) for x in range(math.floor(ax) - 4, math.floor(ax) + 5) for z in range(math.floor(az) - 4, math.floor(az) + 5)]
            spots = wall_spots(cols, A["my"], A["my"] + A["h"] + 2)
            crng.shuffle(spots)
            lichen_patch(spots[:12 if lure > 0 else 6], LICHEN_GLOW + (1 if lure > 0 else -2))
        # natural pools round the cavern: lichen seams and ember cracks in the walls
        wallcols = [q for q in C.fl if C.to_wall(*q) < 2.5]
        crng.shuffle(wallcols)
        for q in wallcols[:3 + int(C.r // 6)]:
            f = C.fl[q]
            near = [(q[0] + a, q[1] + b) for a in range(-3, 4) for b in range(-3, 4)]
            if crng.random() < 0.55:
                hy = f + crng.randint(1, 6)
                spots = wall_spots(near, hy - 2, hy + 2)
                crng.shuffle(spots)
                lichen_patch(spots[:crng.randint(6, 14)], LICHEN_GLOW)
            else:
                cands = [P(x, C.fl[(x, z)], z) for x, z in near if (x, z) in C.fl]
                ember_seam(cands, crng.randint(3, 6))
    for p in list(W.lights):
        if p in W.lichen or p in W.deco or p in W.drip or p in W.vine or p in W.water or p not in W.air:
            del W.lights[p]
    # --- top up anything darker than MIN_LIGHT with invisible light (the "sourceless" glow)
    lvl = spread(W, {}, light_sources(W).items())
    sp = special_spots(W)
    walk = sorted(W.reach_set(P(*sp["start"]), None))
    added = 0
    for p in walk:
        head = p + 1
        if lvl.get(head, 0) >= MIN_LIGHT:
            continue
        for q in (p + 2, head, p):
            if q in W.air and q not in W.deco and q not in W.drip and q not in W.lights:
                W.lights[q] = FILL_LIGHT
                spread(W, lvl, [(q, FILL_LIGHT)])
                added += 1
                break
    W.light = lvl
    W.fill_lights = added
    dark = sum(1 for p in walk if lvl.get(p + 1, 0) < MIN_LIGHT)
    W.light_stats = {"walkable": len(walk), "fill_lights": added, "still_dark": dark,
                     "pooled": sum(1 for p in walk if lvl.get(p + 1, 0) >= 8)}


def spot(W, C, ax, az):
    """The standing spot in cavern C nearest to (ax, az), with room all round (3 x 3)."""
    for x, z in sorted(C.fl, key=lambda q: math.dist((q[0] + 0.5, q[1] + 0.5), (ax, az))):
        y = C.fl[(x, z)]
        if all(W.standable(P(x + a, y, z + b)) and W.owner.get(P(x + a, y, z + b)) == ("R", C.j)
               and P(x + a, y, z + b) not in W.water for a in (-1, 0, 1) for b in (-1, 0, 1)):
            return x, y, z
    raise ValueError(f"no standing spot in cavern {C.j}")


def special_spots(W):
    return {name: spot(W, W.caverns[j], x, z) for name, (j, x, z) in W.specials.items()}


# --------------------------------------------------------------------------- checks

def check(W, S):
    """Walk it like an adventure-mode player. Returns a list of problems (empty is good)."""
    probs = list(W.issues)
    veins = S["veins"]

    def spot_in(cols_y, allowed):
        for x, y, z in cols_y:
            for dy in (0, 1, -1, 2):
                p = P(x, y + dy, z)
                if W.standable(p) and W.owner.get(p) in allowed:
                    return p
        return None

    def cell_spot(v, c):
        b = v.geo.cell_box(c)
        ox, oy, oz = round(v.x), round(v.y), round(v.z)
        cx, cz = ox + (b[0] + b[3]) // 2, oz + (b[2] + b[5]) // 2
        pts = sorted(((x, oy + b[1], z) for x in range(ox + b[0], ox + b[3] + 1) for z in range(oz + b[2], oz + b[5] + 1)),
                     key=lambda q: abs(q[0] - cx) + abs(q[2] - cz))
        return spot_in(pts, {("c", v.id, c)})

    anchors = {}
    for C in W.caverns:
        cx, cz = round(C.x - 0.5), round(C.z - 0.5)
        pts = sorted(((x, C.fl[(x, z)], z) for x, z in C.fl), key=lambda q: abs(q[0] - cx) + abs(q[2] - cz))
        anchors[C.j] = spot_in(pts[:200], {("R", C.j)})
        if anchors[C.j] is None:
            probs.append(f"R{C.j}: nowhere to stand near the middle")
    # passages, climbs and drops inside veins
    for v in veins:
        for k, e in v.st.edges.items():
            a, b = k
            al = {("c", v.id, a), ("c", v.id, b), ("e", v.id, k)}
            sa, sb = cell_spot(v, a), cell_spot(v, b)
            if sa is None or sb is None:
                probs.append(f"V{v.id} {a}/{b}: nowhere to stand")
                continue
            if e["kind"] == "drop":
                up = e["down_from"]
                lo = b if up == a else a
                su, sl = (sa, sb) if up == a else (sb, sa)
                if not W.reach(su, {sl}, al):
                    probs.append(f"V{v.id} drop {up}->{lo}: can't get down safely")
                if W.reach(sl, {su}, al, safe_only=False):
                    probs.append(f"V{v.id} drop {up}->{lo}: can climb back up")
            else:
                if not W.reach(sa, {sb}, al) or not W.reach(sb, {sa}, al):
                    probs.append(f"V{v.id} {e['kind']} {a}<->{b}: not walkable both ways")
        # mouths
        for k, m in enumerate(v.mouths):
            j = m["region"]
            al = {("c", v.id, m["cell"]), ("R", j)} | set(W.into[j])
            sc = cell_spot(v, m["cell"])
            an = anchors.get(j)
            if sc is None or an is None:
                continue
            fwd = W.reach(sc, {an}, al)
            back = W.reach(an, {sc}, al, safe_only=False)
            if not fwd:
                probs.append(f"V{v.id} x{k} ({m['role']}): can't get from the vein into R{j}")
            if m["one_way"] and back:
                probs.append(f"V{v.id} x{k}: one-way, but can be entered from R{j}")
            if m["one_way"] and not back:
                # could a player jump into it? anywhere they can stand within 4 blocks of its floor, no lower than 1 below
                A = next(A for A in W.caverns[j].arrivals if A["vein"] == v.id and A["k"] == k)
                open_cols = A["upper"]
                cav_only = {("R", j)} | set(W.into[j])
                for p in W.reach_set(an, cav_only):
                    x, y, z = U(p)
                    if not (A["my_up"] - 1 <= y <= A["my_up"] + 4):
                        continue
                    tgt = [(x + a, z + b) for a in range(-4, 5) for b in range(-4, 5) if (x + a, z + b) in open_cols]
                    if any(W.open_line(x, y, z, tx, A["my_up"], tz) for tx, tz in tgt):
                        probs.append(f"V{v.id} x{k}: one-way, but a player at {(x, y, z)} could jump into it")
                        break
            if not m["one_way"] and not W.reach(an, {sc}, al):
                probs.append(f"V{v.id} x{k} ({m['role']}): can't get from R{j} into the vein")
    # ledges between caverns
    for L in W.ledges:
        if "cols" not in L:
            continue
        al = {("R", L["a"]), ("R", L["b"]), L["who"]}
        sa, sb = anchors.get(L["a"]), anchors.get(L["b"])
        if sa and sb:
            if not W.reach(sa, {sb}, al):
                probs.append(f"ledge R{L['a']}->R{L['b']}: can't get across")
            if W.reach(sb, {sa}, al, safe_only=False):
                probs.append(f"ledge R{L['a']}->R{L['b']}: works both ways")
    # the whole stretch, start to finish
    sp = special_spots(W)
    seen = W.reach_set(P(*sp["start"]), None)
    if P(*sp["finish"]) not in seen:
        probs.append("can't walk from the start to the finish")
    W.walkable = len(seen)
    # water stays put
    for p in W.water:
        for d in (SX, -SX, SZ, -SZ, -1):
            q = p + d
            if q in W.air and q not in W.water and q not in W.drip:
                probs.append(f"water at {U(p)} can spill")
                break
    # nothing unrelated touches
    bad = 0
    for p in W.air:
        o = W.owner[p]
        for d in N6:
            q = p + d
            o2 = W.owner.get(q)
            if o2 is not None and o2 != o and o2 not in W.rel[o]:
                bad += 1
    if bad:
        probs.append(f"{bad} block faces where unrelated spaces touch")
    return probs, anchors


# --------------------------------------------------------------------------- blocks for the surfaces

def materials(W):
    """Block for every rock face that can be seen, from the palettes (patchy, not salt and pepper)."""
    mats = {}
    seen = set()
    weights = {k: (list(v), [v[b] for b in v]) for k, v in PALETTES.items()}
    cum = {}
    for k, (names, ws) in weights.items():
        tot = sum(ws)
        acc, c = 0.0, []
        for wgt in ws:
            acc += wgt / tot
            c.append(acc)
        cum[k] = (names, c)
    sd = W.nseed
    open_ = W.air | set(W.water)
    for p in open_:
        cls = W.style.get(W.owner.get(p) or W.water.get(p), "cavern")
        for d in N6:
            q = p + d
            if q in open_ or q in seen:
                continue
            seen.add(q)
            floor = d == -1
            base = "cavern" if cls in ("cavern", "tunnel") else cls
            key = base + ("_floor" if floor else "_wall")
            names, c = cum[key]
            x, y, z = U(q)
            jx = _hash(x, y, z, sd + 1) * 2
            u = _hash(math.floor((x + jx) / PATCH), math.floor((y + jx) / PATCH), math.floor((z + jx) / PATCH), sd + num(key) % 997)
            i = 0
            while i < len(c) - 1 and u > c[i]:
                i += 1
            b = names[i]
            if b == "black_concrete_powder" and ((q - 1) in open_ or any((q + e) in W.water for e in N6)):
                b = "black_concrete"  # powder only with solid under it, and never touching water
            if b != BASE:
                mats[q] = "minecraft:" + b
    return mats
