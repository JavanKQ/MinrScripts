"""Minecraft preview of a v2 cave maze pick: a datapack for a singleplayer creative world.

Run:  py make_datapack.py tight-7        (writes out/v2-tight-7/vanta_preview.zip)

The pack builds both stretches at real scale with /fill: solid rock, every vein carved (each
vein style in its own stone so you can tell where you are), the caverns roughed in as domes,
the tunnels from each vein mouth to its cavern, and the ledges. Floating labels and a gold
trail along the correct route can be switched on and off. This is a preview of the layout,
not the build: cavern shapes, chasms, lighting and decoration are still hand work, and the
chute back to the start is only marked, not carved.

In game (Minecraft 26.x, also 1.21.9 and later):
  1. Create a new world: Creative, World Type "Superflat", preset "The Void", cheats on.
     On the Create World screen, Data Packs: drop vanta_preview.zip in (or later, copy it to
     <world>/datapacks/ and run /reload).
  2. /function vanta_preview:build_1     (stretch 1; watch chat, it takes a minute or two)
     /function vanta_preview:build_2     (stretch 2, built next to it)
  3. /function vanta_preview:goto_1      (teleports you to the start, with night vision)
     The finish of each stretch has a 3-tall gold pillar; the reset trigger is a lodestone.
     (Built before 2026-12-19? Reload the new pack, then /function vanta_preview:markers_1 and markers_2.)
  4. /function vanta_preview:labels_on   and  labels_off
     /function vanta_preview:trail_on_1  and  trail_off_1   (same for _2)
     /function vanta_preview:unload      (stops keeping the area loaded when you are done)

vanta_maze2.py also writes this pack for every new pick.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import vanta_maze as v1  # noqa: E402
import vanta_maze2 as m2  # noqa: E402

NS = "vanta_preview"
MAX_VOL = 32768          # the vanilla /fill limit
ROCK = "minecraft:deepslate"
FLOOR = "minecraft:cobbled_deepslate"
STYLE_STONE = {"grid": "minecraft:deepslate_bricks", "crawl": "minecraft:tuff", "shafts": "minecraft:blackstone"}
TRAIL = "minecraft:raw_gold_block"
ORIGIN_X = 1000          # away from the void world's spawn platform
GAP = 64                 # between the two stretches


# --------------------------------------------------------------------------- geometry helpers

def chunks(box, block, side=32):
    """Split an inclusive box into /fill commands of at most 32 x 32 x 32 (32,768 blocks)."""
    x0, y0, z0, x1, y1, z1 = box
    for x in range(x0, x1 + 1, side):
        for z in range(z0, z1 + 1, side):
            for y in range(y0, y1 + 1, side):
                yield (x, y, z, min(x + side - 1, x1), min(y + side - 1, y1), min(z + side - 1, z1), block)


def greedy_boxes(vox, side=32):
    """Cover a set of voxels with boxes (no side over `side`, so each fits one /fill)."""
    vox = set(vox)
    out = []
    for p in sorted(vox, key=lambda q: (q[1], q[2], q[0])):
        if p not in vox:
            continue
        x, y, z = p
        x1 = x
        while x1 - x + 1 < side and (x1 + 1, y, z) in vox:
            x1 += 1
        z1 = z
        while z1 - z + 1 < side and all((xx, y, z1 + 1) in vox for xx in range(x, x1 + 1)):
            z1 += 1
        y1 = y
        while y1 - y + 1 < side and all((xx, y1 + 1, zz) in vox for xx in range(x, x1 + 1) for zz in range(z, z1 + 1)):
            y1 += 1
        for xx in range(x, x1 + 1):
            for yy in range(y, y1 + 1):
                for zz in range(z, z1 + 1):
                    vox.discard((xx, yy, zz))
        out.append((x, y, z, x1, y1, z1))
    return out


def split_box(b, side=32):
    x0, y0, z0, x1, y1, z1 = b
    for c in chunks(b, None, side):
        yield c[:6]


class Cavern:
    """A region roughed in as a dome with a wavy outline, kept inside its tile."""

    def __init__(self, reg, tile_rect, rng):
        self.x, self.z, self.r, self.floor = reg["x"], reg["z"], reg["r"], reg["floor"]
        self.ph = [rng.uniform(0, 2 * math.pi) for _ in range(3)]
        self.height = round(14 + self.r * 0.45)
        self.rect = tile_rect

    def radius(self, ang):
        p = self.ph
        return self.r * (1 + 0.09 * math.sin(3 * ang + p[0]) + 0.06 * math.sin(5 * ang + p[1]) + 0.04 * math.sin(7 * ang + p[2]))

    def inside(self, x, z, margin=0.0):
        dx, dz = x + 0.5 - self.x, z + 0.5 - self.z
        x0, z0, x1, z1 = self.rect
        if not (x0 + 1 <= x <= x1 - 2 and z0 + 1 <= z <= z1 - 2):
            return False
        return math.hypot(dx, dz) < self.radius(math.atan2(dz, dx)) - margin

    def column_height(self, x, z):
        dx, dz = x + 0.5 - self.x, z + 0.5 - self.z
        R = self.radius(math.atan2(dz, dx))
        t = max(0.0, 1 - (math.hypot(dx, dz) / R) ** 2)
        return max(4, round(self.height * math.sqrt(t)))

    def columns(self):
        for x in range(math.floor(self.x - self.r * 1.25), math.ceil(self.x + self.r * 1.25) + 1):
            for z in range(math.floor(self.z - self.r * 1.25), math.ceil(self.z + self.r * 1.25) + 1):
                if self.inside(x, z):
                    yield x, z


# --------------------------------------------------------------------------- one stretch

def stretch_world(S, ox, oz):
    """Everything to place for one stretch, in world coordinates (plan + offset)."""
    regions, veins, macro, G = S["macro"]["regions"], S["veins"], S["macro"], S["G"]
    rng = random.Random(f"preview:{S['num']}")
    tiles = macro.get("tiles")
    xs, zs = macro.get("tile_lines", (None, None))
    caverns = []
    for reg in regions:
        if tiles is not None:
            i, j = reg["tile"]
            rect = (xs[i], zs[j], xs[i + 1], zs[j + 1])
        else:
            rect = (reg["x"] - reg["r"] - 2, reg["z"] - reg["r"] - 2, reg["x"] + reg["r"] + 2, reg["z"] + reg["r"] + 2)
        caverns.append(Cavern(reg, rect, rng))
    vboxes = [(v.id, (v.x - 1, v.y - 1, v.z - 1, v.x + v.size[0], v.y + v.size[1], v.z + v.size[2])) for v in veins]

    def in_vein(x, y, z, skip=None):
        """Inside (or touching) a vein's block of rock, other than vein `skip`."""
        return any(vid != skip and b[0] <= x <= b[3] and b[1] <= y <= b[4] and b[2] <= z <= b[5] for vid, b in vboxes)

    air, floor_cols = set(), {}
    for cv in caverns:
        for x, z in cv.columns():
            floor_cols[(x, z)] = cv.floor - 1
            for y in range(cv.floor, cv.floor + cv.column_height(x, z)):
                air.add((x, y, z))
    arrivals = {}  # (vein id, mouth k) -> where its tunnel meets the cavern (x, y, z)
    tunnels = {}   # (vein id, mouth k) -> (region, set of its voxels outside the cavern)
    tunnel_air, tunnel_blocked = set(), []
    failed = []
    for v in veins:
        for k, m in enumerate(v.mouths):
            cv = caverns[m["region"]]
            b = v.geo.cell_box(m["cell"])
            w, h = b[3] - b[0] + 1, b[4] - b[1] + 1
            my = v.y + b[1]
            dx, dz = m["dir"]
            if dx:
                bx = v.x + v.size[0] if dx > 0 else v.x - w
                bz = v.z + b[2]
            else:
                bz = v.z + v.size[2] if dz > 0 else v.z - w
                bx = v.x + b[0]

            mine = set()

            def brush(bx, bz, y0, y1):
                for x in range(bx, bx + w):
                    for z in range(bz, bz + w):
                        for y in range(y0, y1 + 1):
                            mine.add((x, y, z))

            steps = 0
            while True:
                cx, cz = bx + w / 2, bz + w / 2
                brush(bx, bz, my, my + h - 1)
                if steps >= 2 and cv.inside(int(cx), int(cz), margin=1 + w / 2):
                    break
                if steps > 160:
                    failed.append((v.id, k))
                    break
                ddx, ddz = cv.x - cx, cv.z - cz
                along = ddx * dx + ddz * dz
                lateral = ddz if dx else ddx
                if steps < 2 or abs(along) >= abs(lateral):
                    bx += dx
                    bz += dz
                else:
                    if dx:
                        bz += 1 if lateral > 0 else -1
                    else:
                        bx += 1 if lateral > 0 else -1
                steps += 1
            if my > cv.floor:
                brush(bx, bz, cv.floor, my + h - 1)   # a chimney down the cavern wall: a drop or a climb
            elif my < cv.floor:
                brush(bx, bz, my, cv.floor + 3)       # a hole in the cavern floor
            arrivals[(v.id, k)] = (bx + w // 2, max(my, cv.floor), bz + w // 2)
            tunnels[(v.id, k)] = (m["region"], {q for q in mine if not cv.inside(q[0], q[2])})
            for q in mine:
                if in_vein(*q, skip=v.id):
                    tunnel_blocked.append((v.id, k))
                else:
                    tunnel_air.add(q)
    ledge_pts = []
    for a, b in macro["ledges"]:
        A, B = caverns[a], caverns[b]
        if tiles is not None:
            ia, ja = regions[a]["tile"]
            ib, jb = regions[b]["tile"]
            corner = (xs[max(ia, ib)], zs[max(ja, jb)])
        else:
            corner = ((A.x + B.x) / 2, (A.z + B.z) / 2)
        pts = [(A.x, A.z), corner, (B.x, B.z)]
        for leg, ((px, pz), (qx, qz)) in enumerate(zip(pts, pts[1:])):
            ylo, yhi = A.floor, A.floor + 3
            if leg == 1 and B.floor > A.floor:
                yhi = B.floor + 3  # rare: the landing is higher, so the passage rises into it
            n = int(math.dist((px, pz), (qx, qz)) * 2) + 1
            for t in range(n + 1):
                x = math.floor(px + (qx - px) * t / n)
                z = math.floor(pz + (qz - pz) * t / n)
                for ex in (-1, 0, 1):
                    for ez in (-1, 0, 1):
                        for y in range(ylo, yhi + 1):
                            air.add((x + ex, y, z + ez))
        ledge_pts.append((a, b, (A.x, A.floor, A.z), (B.x, B.floor, B.z)))
    blocked = sum(1 for p in air if in_vein(*p))
    air = {p for p in air if not in_vein(*p)} | tunnel_air
    # Tunnels into different caverns must not touch, or they make a shortcut the plan doesn't know.
    near = lambda q: {(q[0] + a, q[1] + b, q[2] + c) for a, b, c in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))}
    owner = {}
    for key, (reg, vox) in tunnels.items():
        for q in vox:
            owner.setdefault(q, set()).add((key, reg))
    crossings = set()
    for key, (reg, vox) in tunnels.items():
        for q in vox:
            for n in near(q):
                for k2, r2 in owner.get(n, ()):
                    if r2 != reg and k2[0] != key[0]:
                        crossings.add(tuple(sorted((key, k2))))
    checks = {"tunnels": len(tunnels), "failed": failed, "blocked_voxels": blocked,
              "tunnels_into_other_veins": sorted(set(tunnel_blocked)), "crossings": sorted(crossings)}
    for p in [p for p in floor_cols if (p[0], floor_cols[p], p[1]) in air]:
        del floor_cols[p]
    # --- bounds
    top = max([v.y + v.size[1] for v in veins] + [p[1] for p in air]) + 4
    W = max([v.x + v.size[0] for v in veins] + [p[0] for p in air]) + 4
    D = max([v.z + v.size[2] for v in veins] + [p[2] for p in air]) + 4
    lo_x = min([v.x for v in veins] + [p[0] for p in air]) - 4
    lo_z = min([v.z for v in veins] + [p[2] for p in air]) - 4
    lo_y = min([v.y for v in veins] + [p[1] for p in air]) - 4
    T = lambda x, y, z: (x + ox, y, z + oz)
    cmds_rock = [c for c in chunks((lo_x + ox, lo_y, lo_z + oz, W + ox, top, D + oz), ROCK)]
    cmds_vein = []
    for v in veins:
        cmds_vein += list(chunks((v.x + ox, v.y, v.z + oz, v.x + v.size[0] - 1 + ox, v.y + v.size[1] - 1, v.z + v.size[2] - 1 + oz),
                                 STYLE_STONE[v.style]))
        for bb in v1.merge_boxes(m2.vein_air_boxes(v), MAX_VOL, 1000):
            for c in split_box(bb):
                x0, y0, z0, x1, y1, z1 = c
                cmds_vein.append((x0 + v.x + ox, y0 + v.y, z0 + v.z + oz, x1 + v.x + ox, y1 + v.y, z1 + v.z + oz, "minecraft:air"))
    # floor layer: 2D boxes per height
    byh = defaultdict(set)
    for (x, z), y in floor_cols.items():
        byh[y].add((x, 0, z))
    cmds_floor = []
    for y, cols in byh.items():
        for b in greedy_boxes(cols):
            cmds_floor.append((b[0] + ox, y, b[2] + oz, b[3] + ox, y, b[5] + oz, FLOOR))
    cmds_air = [(b[0] + ox, b[1], b[2] + oz, b[3] + ox, b[4], b[5] + oz, "minecraft:air") for b in greedy_boxes(air)]

    # --- labels and trail
    labels = []
    for j, reg in enumerate(regions):
        cv = caverns[j]
        title = reg["name"] + (f"  ·  route stop {reg['route'] + 1}" if reg["route"] is not None else "  ·  off route")
        notes = [f"rank {reg['rank']} of {macro['K']}"]
        if j == G.region_of[("start",)]:
            notes.append("START + reset trigger")
        if j == G.region_of[("finish",)]:
            notes.append("FINISH")
        if j == S["metrics"]["viewpoint"]:
            notes.append("viewpoint: the collapse should be visible from here")
        if reg["side"]:
            notes.append("past the collapse")
        col = "gold" if reg["route"] is not None else "white"
        labels.append((T(cv.x, cv.floor + 6, cv.z), title, col, 2.0))
        labels.append((T(cv.x, cv.floor + 4.8, cv.z), " · ".join(notes), "gray", 1.2))
    route_mouths = {(n[1], n[2]) for n in S["route"] if n[0] == "mouth"}
    for v in veins:
        for k, m in enumerate(v.mouths):
            ax, ay, az = arrivals[(v.id, k)]
            rn = regions[m["region"]]["name"]
            on = (v.id, k) in route_mouths
            if m["role"] == "entrance":
                txt, col = f"V{v.id} entrance ({v.style})", "aqua"
            else:
                txt = f"V{v.id} exit x{k} comes out here" + (" (one-way drop)" if m["one_way"] else "")
                col = "green" if m["role"] == "correct" else "gray"
            if on:
                txt += "  [ROUTE]"
                col = "gold"
            labels.append((T(ax + 0.5, ay + 3.2, az + 0.5), txt, col, 1.0))
            b = v.geo.cell_box(m["cell"])
            inside = f"V{v.id}: " + ("entrance from " + rn if m["role"] == "entrance" else
                                     f"exit x{k} → {rn} ({m['role']}{', one-way' if m['one_way'] else ''})")
            labels.append((T(v.x + (b[0] + b[3] + 1) / 2, v.y + b[1] + 2.2, v.z + (b[2] + b[5] + 1) / 2), inside,
                           "gold" if on else "white", 0.8))
    for a, b, pa, pb in ledge_pts:
        labels.append((T(pa[0], pa[1] + 3.5, pa[2] + 3), f"ledge drop to {regions[b]['name']} (one way)", "gold", 0.9))
    if macro["chute"]:
        a, b = macro["chute"]
        labels.append((T(caverns[a].x - 4, caverns[a].floor + 3.5, caverns[a].z), "chute back to the start goes from here (not carved)", "light_purple", 0.9))
    def spot(j, ax, az):
        """The standing spot in cavern j nearest to (ax, az): solid floor, two blocks of air above."""
        cv = caverns[j]
        F = cv.floor
        cols = sorted(cv.columns(), key=lambda q: math.dist((q[0] + 0.5, q[1] + 0.5), (ax, az)))
        for x, z in cols:
            if (x, F, z) in air and (x, F + 1, z) in air and (x, F - 1, z) not in air and \
                    all((x + a, F, z + b) in air for a in (-1, 0, 1) for b in (-1, 0, 1)):
                return x, F, z
        raise ValueError(f"no standing spot in cavern {regions[j]['name']}")

    r0 = G.region_of[("start",)]
    rK = G.region_of[("finish",)]
    c0 = caverns[r0]
    sx, sz = G.pos[("start",)]
    st_spot = spot(r0, c0.x + (sx - c0.x) * 0.6, c0.z + (sz - c0.z) * 0.6)
    tx, tz = G.pos[("trigger",)]
    tr_spot = spot(r0, tx, tz)
    fin_spot = spot(rK, caverns[rK].x, caverns[rK].z)
    labels.append((T(tr_spot[0] + 0.5, tr_spot[1] + 2.5, tr_spot[2] + 0.5), "reset trigger (collapse)", "aqua", 1.0))
    labels.append((T(fin_spot[0] + 0.5, fin_spot[1] + 4.2, fin_spot[2] + 0.5), "FINISH of this stretch", "gold", 1.4))
    markers = [f"fill {fin_spot[0] + ox} {fin_spot[1]} {fin_spot[2] + oz} {fin_spot[0] + ox} {fin_spot[1] + 2} {fin_spot[2] + oz} minecraft:gold_block",
               f"setblock {tr_spot[0] + ox} {tr_spot[1]} {tr_spot[2] + oz} minecraft:lodestone"]
    trail = []
    vby = {v.id: v for v in veins}
    seq = [n for n in S["route"] if n[0] == "cell"]
    for a, b in zip(seq, seq[1:]):
        if a[1] != b[1] or a[2][2] != b[2][2]:
            continue
        v = vby[a[1]]
        ba, bb = v.geo.cell_box(a[2]), v.geo.cell_box(b[2])
        y = v.y + ba[1] - 1
        xa, za = v.x + (ba[0] + ba[3]) // 2, v.z + (ba[2] + ba[5]) // 2
        xb, zb = v.x + (bb[0] + bb[3]) // 2, v.z + (bb[2] + bb[5]) // 2
        trail.append((xa + ox, y, za + oz, xb + ox, y, zb + oz, v.style))
    start = T(st_spot[0] + 0.5, st_spot[1], st_spot[2] + 0.5)
    look = T(c0.x, c0.floor + 1.6, c0.z)
    return {"markers": markers, "look": look, "rock": cmds_rock, "vein": cmds_vein, "floor": cmds_floor, "air": cmds_air, "labels": labels,
            "trail": trail, "start": start, "area": (lo_x + ox, lo_z + oz, W + ox, D + oz), "width": W - lo_x,
            "size": (W - lo_x + 1, top - lo_y + 1, D - lo_z + 1), "corner": (lo_x + ox, lo_y, lo_z + oz),
            "checks": checks, "_air": air, "_tunnels": tunnels, "_arrivals": arrivals, "_caverns": caverns}


# --------------------------------------------------------------------------- the pack

def fill(c):
    return f"fill {c[0]} {c[1]} {c[2]} {c[3]} {c[4]} {c[5]} {c[6]}"


def vol(c):
    return (c[3] - c[0] + 1) * (c[4] - c[1] + 1) * (c[5] - c[2] + 1)


def say(text, color="gray"):
    return 'tellraw @a {"text":' + json.dumps(text, ensure_ascii=False) + ',"color":"' + color + '"}'


def write_pack(res, path):
    files = {}
    seed = res["seed"]
    ox = ORIGIN_X
    info = {}
    for k in ("1", "2"):
        S = res[k]
        W = stretch_world(S, ox, 0)
        info[k] = W
        ox += W["width"] + GAP
        # forceload in pieces of at most 16 x 16 chunks
        x0, z0, x1, z1 = W["area"]
        fl = []
        for cx in range(x0 >> 4, (x1 >> 4) + 1, 16):
            for cz in range(z0 >> 4, (z1 >> 4) + 1, 16):
                fl.append(f"forceload add {cx * 16} {cz * 16} {min(cx + 15, x1 >> 4) * 16} {min(cz + 15, z1 >> 4) * 16}")
        # parts: rock, vein stone + carving, cavern floors, cavern and tunnel air
        cmds = [fill(c) for c in W["rock"]] + [fill(c) for c in W["vein"]] + \
               [fill(c) for c in W["floor"]] + [fill(c) for c in W["air"]]
        vols = [vol(c) for c in W["rock"] + W["vein"] + W["floor"] + W["air"]]
        parts, cur, budget = [], [], 0
        for c, vv in zip(cmds, vols):
            if cur and (budget + vv > 400_000 or len(cur) >= 400):
                parts.append(cur)
                cur, budget = [], 0
            cur.append(c)
            budget += vv
        if cur:
            parts.append(cur)
        n = len(parts)
        for i, p in enumerate(parts, start=1):
            body = list(p)
            if i % 5 == 0 or i == n:
                body.append(say(f"Vanta preview: stretch {k}, part {i} of {n}"))
            if i < n:
                body.append(f"schedule function {NS}:s{k}/p{i + 1:03d} 3t")
            else:
                body.append(f"function {NS}:markers_{k}")
                body.append(say(f"Stretch {k} is built. /function {NS}:goto_{k} takes you to the start; "
                                f"/function {NS}:labels_on shows labels, /function {NS}:trail_on_{k} the route.", "gold"))
            files[f"s{k}/p{i:03d}"] = body
        sx, sy, sz = W["start"]
        files[f"build_{k}"] = fl + [
            say(f"Vanta preview ({seed}): building stretch {k}, {W['size'][0]} x {W['size'][2]} blocks and {W['size'][1]} tall, "
                f"in {n} parts. Keep the game open until it says it is built.", "gold"),
            f"schedule function {NS}:s{k}/p001 40t"]
        files[f"goto_{k}"] = [f"gamemode creative @s", "effect give @s minecraft:night_vision infinite 0 true",
                              f"tp @s {sx:.1f} {sy:.1f} {sz:.1f} facing {W['look'][0]:.1f} {W['look'][1]:.1f} {W['look'][2]:.1f}",
                              say(f"Start of stretch {k}. Each vein's stone shows its style: deepslate bricks = corridor grid, "
                                  f"tuff = crawlway, blackstone = shaft maze. Caverns have cobbled deepslate floors. "
                                  f"The finish has a gold pillar; the reset trigger is a lodestone.")]
        files[f"markers_{k}"] = W["markers"]
        lab = []
        for (x, y, z), text, color, scale in W["labels"]:
            comp = '{"text":' + json.dumps(text, ensure_ascii=False) + ',"color":"' + color + '"}'
            lab.append(f"summon minecraft:text_display {x:.1f} {y:.1f} {z:.1f} {{text:{comp},billboard:\"center\","
                       f"see_through:1b,view_range:3.0f,Tags:[\"{NS}\"],transformation:{{left_rotation:[0f,0f,0f,1f],"
                       f"right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[{scale}f,{scale}f,{scale}f]}}}}")
        files[f"labels_{k}"] = lab
        files[f"trail_on_{k}"] = [f"fill {a} {y} {b} {c} {y} {d} {TRAIL}" for a, y, b, c, _, d, _ in W["trail"]]
        files[f"trail_off_{k}"] = [f"fill {a} {y} {b} {c} {y} {d} {STYLE_STONE[s]}" for a, y, b, c, _, d, s in W["trail"]]
        files[f"unload_{k}"] = [l.replace("forceload add", "forceload remove") for l in fl]
    files["labels_on"] = [f"kill @e[type=minecraft:text_display,tag={NS}]", f"function {NS}:labels_1", f"function {NS}:labels_2"]
    files["labels_off"] = [f"kill @e[type=minecraft:text_display,tag={NS}]"]
    files["unload"] = [f"function {NS}:unload_1", f"function {NS}:unload_2"]
    mcmeta = {"pack": {"description": f"Vanta cave maze preview ({seed})", "min_format": 88, "max_format": 200}}
    readme = (__doc__ or "").strip() + "\n"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("pack.mcmeta", json.dumps(mcmeta, indent=2) + "\n")
        z.writestr("README.txt", readme)
        for name, lines in files.items():
            z.writestr(f"data/{NS}/function/{name}.mcfunction", "\n".join(lines) + "\n")
    return {k: {"fills": len(info[k]["rock"]) + len(info[k]["vein"]) + len(info[k]["floor"]) + len(info[k]["air"]),
                "size": info[k]["size"], "corner": info[k]["corner"], "labels": len(info[k]["labels"]),
                "checks": info[k]["checks"]} for k in info}


def main():
    ap = argparse.ArgumentParser(description="Write a Minecraft preview datapack for a v2 maze pick.")
    ap.add_argument("seed", help="The pick's seed, e.g. tight-7.")
    ap.add_argument("--config", type=Path, default=HERE / "config_v2.json")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    args = ap.parse_args()
    cfg = m2.DEFAULTS
    if args.config.exists():
        cfg = m2.merge(m2.DEFAULTS, json.loads(args.config.read_text(encoding="utf-8")))
    res = {"seed": args.seed, "cfg": cfg, "1": m2.generate_stretch(1, cfg, args.seed),
           "2": m2.generate_stretch(2, cfg, args.seed)}
    outdir = args.out / f"v2-{args.seed}"
    outdir.mkdir(parents=True, exist_ok=True)
    stats = write_pack(res, outdir / "vanta_preview.zip")
    for k, s in stats.items():
        print(f"stretch {k}: {s['fills']} fills, {s['size'][0]} x {s['size'][2]} x {s['size'][1]} tall, "
              f"corner {s['corner']}, {s['labels']} labels")
        c = s["checks"]
        print(f"  checks: {c['tunnels']} tunnels, {len(c['failed'])} never reached their cavern {c['failed']}, "
              f"{c['blocked_voxels']} cavern/ledge air blocks kept out of veins, "
              f"{len(c['tunnels_into_other_veins'])} tunnels running into another vein {c['tunnels_into_other_veins'][:6]}, "
              f"{len(c['crossings'])} crossings {c['crossings'][:6]}")
    print(f"Wrote {outdir / 'vanta_preview.zip'}")


if __name__ == "__main__":
    main()
