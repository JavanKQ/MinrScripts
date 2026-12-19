"""Vanta maze generator, v2: the Hollow and its veins (maze stretches 1 and 2).

Plain Python 3 (standard library only). Run:  py vanta_maze2.py [--config config_v2.json] [--origin X,Y,Z]

The layered design from DESIGN.md ("v1 is too easy: the layered direction"):
- The Hollow: a big natural cavern split into regions that can't be crossed directly
  (chasms, cliffs, walls). Regions are built by hand; the generator places them on a plan.
- Veins: pocket mazes in the rock, each in a style (corridor grid, crawlway, shaft maze),
  carved with v1's machinery. Each vein has one entrance and 2 to 4 exits that come out in
  different regions, some of them one-way drops.
- Progress is ranked: region r0 (the entrance) to rK (the finish). Only the correct exit of
  the correct vein moves you up a rank. Every wrong exit or ledge lands you in a region of the
  same rank or lower, so a wrong choice always leads somewhere that looks new or costs a
  long way round, never a short dead end.
- Decoy regions hang off each rank, with their own veins, so a wrong way can run through
  several places that look as if they could be right.
- The collapse: one route vein about `collapse_at` of the way along the route (by time). Nothing
  after it can be reached any other way. A reset trigger sits in the entrance region, and a
  one-way chute from the region before the collapse leads back near it.
- Inside veins, short dead ends (under `min_dead_end` cells) are joined into loops or removed,
  so a wrong branch is either long or loops round.
- Simulated players at sprint-jump speed: a mapper (perfect memory) and an explorer (forgets
  after `explorer_memory_min` minutes). Times are reported in minutes and hours, and so is the
  cost of a wrong choice: the time from leaving the correct route until back on it.
- Output (out/v2-<seed>/): a plan per stretch (with and without the solution), a map per vein
  (all levels side by side), a WorldEdit checklist per stretch for the veins, layout.json and
  report.md.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import random
import sys
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vanta_maze as v1  # noqa: E402

DEFAULTS = {
    "seed": "hollow",
    "candidates": 10,
    # Sprint-jumping is about 7.1 blocks a second on flat ground.
    "speed": {"run": 7.1, "climb": 2.5, "drop_s": 1.0, "junction_pause_s": 1.0,
              "cavern_factor": 1.35, "tunnel_factor": 1.15},
    "targets_hours": {"1": 3, "2": 5},
    "explorer_max_total_hours": 30,
    "stretches": {
        # regions and plan_size only matter for the "free" layout; "tiles" takes them from tiles.grid.
        "1": {"regions": 12, "route_veins": 8, "extra_decoy_veins": 1, "ledges": 3, "shifting_veins": 1, "plan_size": 220},
        "2": {"regions": 14, "route_veins": 9, "extra_decoy_veins": 1, "ledges": 4, "shifting_veins": 2, "plan_size": 260},
    },
    "region_radius": [16, 28],
    # The Hollow's floors sit above the vein layer, so most veins lie under it (the underworld).
    "region_floor": [24, 34],
    "hollow_height": 75,
    "high_vein_share": 0.2,
    "exits_per_vein": [2, 4],
    "link_max": 110,  # a vein only opens into regions within this many blocks of its entrance region
    "extra_mouth_share": 0.3,
    "one_way_exit_share": 0.6,
    "wrong_exit_to_decoy": 0.5,
    "lookalike_share": 0.5,
    "styles": {"grid": 0.45, "crawl": 0.35, "shafts": 0.2},
    # "tiles": veins packed against the caverns on a checkerboard (short tunnels; since 2026-12-16).
    # "free": the first v2 layout (veins pushed around on an open plan; long tunnels), kept so
    # older picks such as hollow-10 can be rebuilt with {"layout": "free"} in the config.
    "layout": "tiles",
    "tiles": {"grid": {"1": [6, 6], "2": [6, 7]}, "pitch": [56, 64], "region_radius": [18, 26],
              "region_floor": [6, 13], "veins_per_tile": 2, "stack_gap": 3, "two_way_band": [-12, 14]},
    "style_specs": {
        "grid": {"grid": {"nx": 6, "nz": 6, "levels": 3}, "cell": {"width": 5, "height": 5, "wall": 3, "floor_rock": 4},
                 "squeeze": {"width": 3, "height": 3}, "vertical_bias": 0.9, "chambers": 2},
        "crawl": {"grid": {"nx": 9, "nz": 9, "levels": 4}, "cell": {"width": 3, "height": 3, "wall": 2, "floor_rock": 2},
                  "squeeze": {"width": 3, "height": 3}, "vertical_bias": 0.4, "chambers": 1},
        "shafts": {"grid": {"nx": 5, "nz": 5, "levels": 6}, "cell": {"width": 4, "height": 4, "wall": 2, "floor_rock": 2},
                   "squeeze": {"width": 4, "height": 4}, "vertical_bias": -0.6, "chambers": 0},
    },
    "vein": {"pillar_share": 0.1, "spine_share": 0.35, "min_route_share": 0.85, "chamber_sizes": [[2, 2], [3, 2], [2, 3]],
             "loops_percent": 8, "extra_drops": 3, "tree_drop_chance": 0.3, "min_dead_end": 4, "braid_share": 0.5,
             "vertical_step_cost": 6, "spine_vertical_detour": 0.15},
    "collapse_at": 0.7,
    "collapse_clock_slack": 1.3,
    "teleport_at": {"1": 0.4, "2": 0.5},
    "mislead": {"early": 0.25, "late": 0.6, "stretch2": 0.75, "early_fraction": 0.4},
    "offpath_lure": {"plus": 0.25, "minus": 0.2},
    "bots": {"mapper_runs": 3, "explorer_runs": 6, "explorer_memory_min": 60, "cap_hours": 60},
    "worldedit": {"max_volume": 64000, "max_side": 100,
                  "rock_pattern": "30%deepslate,20%cobbled_deepslate,15%tuff,15%blackstone,10%basalt,10%smooth_basalt"},
}


def merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = merge(base[k], v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return out


# --------------------------------------------------------------------------- veins

def vein_cfg(cfg, style):
    spec = cfg["style_specs"][style]
    vc = cfg["vein"]
    return {
        "grid": dict(spec["grid"]), "cell": dict(spec["cell"]), "squeeze": dict(spec["squeeze"]),
        "pillar_share": vc["pillar_share"], "vertical_bias": spec["vertical_bias"],
        "min_route_share": vc["min_route_share"],
        "chambers": {"1": spec["chambers"], "sizes": vc["chamber_sizes"]},
        "loops_percent": {"1": vc["loops_percent"]}, "extra_drops": {"1": vc["extra_drops"]},
        "tree_drop_chance": vc["tree_drop_chance"],
    }


class Vein:
    def __init__(self, vid, style, vcfg, st, mouth_cells):
        self.id = vid
        self.style = style
        self.cfg = vcfg
        self.geo = v1.Geometry(vcfg)
        self.st = st
        self.mouth_cells = mouth_cells  # [entrance, primary exit, other mouths...]
        self.mouths = []  # filled by the stretch: {"cell", "dir", "region", "role", "one_way", "lookalike"}
        self.tags = []
        self.route_index = None
        self.x = self.z = 0.0  # plan position of the north-west corner
        self.y = 0
        self.size = (self.geo.size_x, self.geo.size_y, self.geo.size_z)

    @property
    def rect(self):
        return (self.x, self.z, self.x + self.size[0], self.z + self.size[2])

    def mouth_world(self, k):
        """Plan (x, z) and height y of mouth k, on the vein's outer face."""
        m = self.mouths[k]
        b = self.geo.cell_box(m["cell"])
        dx, dz = m["dir"]
        cx = (b[0] + b[3] + 1) / 2
        cz = (b[2] + b[5] + 1) / 2
        if dx:
            cx = 0 if dx < 0 else self.size[0]
        if dz:
            cz = 0 if dz < 0 else self.size[2]
        return self.x + cx, self.z + cz, self.y + b[1]


def undirected(st):
    nb = defaultdict(set)
    for a, b in st.edges:
        nb[a].add(b)
        nb[b].add(a)
    return nb


def prune_and_braid(st, protected, vc, rng):
    """Short dead ends tell a player they're wrong too quickly: loop them or remove them."""
    for _ in range(2000):
        nb = undirected(st)
        short = []
        for leaf in sorted(c for c in st.cells if len(nb[c]) == 1 and c not in protected):
            branch, prev, cur = [leaf], None, leaf
            while True:
                nxt = [n for n in nb[cur] if n != prev]
                if len(nxt) != 1:
                    break
                n = nxt[0]
                if len(nb[n]) >= 3 or n in protected:
                    break
                branch.append(n)
                prev, cur = cur, n
            if len(branch) < vc["min_dead_end"]:
                short.append(branch)
        if not short:
            return
        branch = rng.choice(short)
        leaf = branch[0]
        if rng.random() < vc["braid_share"]:
            opts = [n for n in v1.lattice_neighbors(leaf, st.cells) if n not in nb[leaf]]
            opts.sort(key=lambda n: (n[2] != leaf[2], rng.random()))
            if opts:
                n = opts[0]
                st.edges[v1.ekey(leaf, n)] = {"kind": "shaft" if n[2] != leaf[2] else "pass", "lure": 0, "braid": True}
                continue
        gone = set(branch)
        st.cells = st.cells - gone
        for k in [k for k in st.edges if k[0] in gone or k[1] in gone]:
            del st.edges[k]


def on_face(c, face, g):
    x, z, _ = c
    return {(0, -1): z == 0, (1, 0): x == g["nx"] - 1, (0, 1): z == g["nz"] - 1, (-1, 0): x == 0}[tuple(face)]


def build_vein(vid, style, n_mouths, cfg, rng, faces=None, levels=None):
    """faces/levels (tiles layout): for each mouth, the side of the vein it must open from and the
    levels it may sit on (so a one-way exit is high enough above its cavern floor to be a drop)."""
    vc = vein_cfg(cfg, style)
    g = vc["grid"]
    vin = cfg["vein"]
    for _ in range(12):
        try:
            cells = v1.build_lattice(vc, rng)
            border = sorted(c for c in cells if v1.on_border(c, g))
            if faces:
                def spots(k):
                    out = [c for c in border if on_face(c, faces[k], g) and (levels is None or c[2] in levels[k])]
                    if not out:
                        raise ValueError("no cell for a mouth")
                    return out
                entrance = rng.choice(spots(0))
                dist = v1.bfs_dist_undirected(cells, entrance)
                far = sorted(spots(1), key=lambda c: -(dist[c] + rng.random() * 3))
                primary = rng.choice(far[:5])
                path = v1.random_path(cells, entrance, primary, rng, vertical_cost=vin["vertical_step_cost"])
                if path is None:
                    continue
                spine = v1.inflate_path(path, cells, int(len(cells) * vin["spine_share"]), rng,
                                        vertical_share=vin["spine_vertical_detour"])
                st = v1.Stretch(1, cells, entrance, primary)
                v1.carve(st, vc, rng, spine)
                mouths = [entrance, primary]
                for k in range(2, n_mouths):
                    cand = [c for c in spots(k) if c not in mouths]
                    if not cand:
                        raise ValueError("no cell for a mouth")
                    mouths.append(max(cand, key=lambda c: min(abs(c[0] - m[0]) + abs(c[1] - m[1]) + 2 * abs(c[2] - m[2])
                                                              for m in mouths) + rng.random() * 3))
                prune_and_braid(st, set(mouths), vin, rng)
                if not st.reach_ok():
                    continue
                return Vein(vid, style, vc, st, mouths)
            entrance = rng.choice([c for c in border if c[2] == 0])
            dist = v1.bfs_dist_undirected(cells, entrance)
            far = sorted(border, key=lambda c: -(dist[c] + rng.random() * 3))
            primary = rng.choice(far[:5])
            path = v1.random_path(cells, entrance, primary, rng, vertical_cost=vin["vertical_step_cost"])
            if path is None:
                continue
            spine = v1.inflate_path(path, cells, int(len(cells) * vin["spine_share"]), rng,
                                    vertical_share=vin["spine_vertical_detour"])
            st = v1.Stretch(1, cells, entrance, primary)
            v1.carve(st, vc, rng, spine)
            mouths = [entrance, primary]
            while len(mouths) < n_mouths:
                cand = [c for c in border if c not in mouths]
                best = max(cand, key=lambda c: min(abs(c[0] - m[0]) + abs(c[1] - m[1]) + 2 * abs(c[2] - m[2])
                                                    for m in mouths) + rng.random() * 3)
                mouths.append(best)
            prune_and_braid(st, set(mouths), vin, rng)
            if not st.reach_ok():
                continue
            return Vein(vid, style, vc, st, mouths)
        except ValueError:
            continue
    raise ValueError(f"vein {vid}: could not build")


# --------------------------------------------------------------------------- the Hollow (macro plan)

def place_regions(n, size, cfg, rng):
    rmin, rmax = cfg["region_radius"]
    for spacing in (110, 100, 92, 85, 78, 70, 62, 55, 50, 45, 40):
        pts, tries = [], 0
        while len(pts) < n and tries < 5000:
            tries += 1
            p = (rng.uniform(rmax, size - rmax), rng.uniform(rmax, size - rmax))
            if all(math.dist(p, q) >= spacing for q in pts):
                pts.append(p)
        if len(pts) == n:
            break
    else:
        raise ValueError("could not place the regions")
    return [{"x": x, "z": z, "r": rng.uniform(rmin, rmax), "floor": rng.randint(*cfg["region_floor"])}
            for x, z in pts]


def route_through(regions, K, size, rng, inner_end, nbr=None):
    n = len(regions)
    pos = [(r["x"], r["z"]) for r in regions]
    if nbr is None:
        nbr = defaultdict(set)
        for i in range(n):
            for j in sorted(range(n), key=lambda j: math.dist(pos[i], pos[j]))[1:5]:
                nbr[i].add(j)
                nbr[j].add(i)

    def border(i):
        x, z = pos[i]
        return min(x, z, size - x, size - z)

    starts = sorted(range(n), key=border)[:3]
    found = []
    budget = [0]

    def dfs(path):
        budget[0] += 1
        if budget[0] > 20000 or len(found) >= 40:
            return
        if len(path) == K + 1:
            found.append(list(path))
            return
        opts = sorted(nbr[path[-1]] - set(path))
        rng.shuffle(opts)
        for j in opts:
            path.append(j)
            dfs(path)
            path.pop()

    for _ in range(6):
        budget[0] = 0
        dfs([rng.choice(starts)])
    if not found:
        raise ValueError("no route through the regions")
    if inner_end:
        return max(found, key=lambda p: (border(p[-1]), rng.random()))
    return max(found, key=lambda p: (math.dist(pos[p[0]], pos[p[-1]]), rng.random()))


def pick_style(cfg, rng):
    styles = sorted(cfg["styles"])
    return rng.choices(styles, weights=[cfg["styles"][s] for s in styles])[0]


def plan_macro(num, cfg, rng):
    sc = cfg["stretches"][str(num)]
    K = sc["route_veins"]
    size = sc["plan_size"]
    regions = place_regions(sc["regions"], size, cfg, rng)
    route = route_through(regions, K, size, rng, inner_end=(num == 1))
    c = min(range(1, K + 1), key=lambda i: abs((i - 0.5) / K - cfg["collapse_at"]))
    for i, r in enumerate(route):
        regions[r]["rank"] = i
        regions[r]["route"] = i
    for j, reg in enumerate(regions):
        if "rank" in reg:
            continue
        near = min(route, key=lambda r: math.dist((reg["x"], reg["z"]), (regions[r]["x"], regions[r]["z"])))
        reg["rank"] = min(regions[near]["rank"], K - 1)
        reg["route"] = None
    for reg in regions:
        reg["side"] = 1 if reg["rank"] >= c else 0

    def lo(rank):
        return c if rank >= c else 0

    def allowed(rank, exclude=()):
        return [j for j, r in enumerate(regions) if lo(rank) <= r["rank"] <= rank and j not in exclude]

    def d(a, b):
        return math.dist((regions[a]["x"], regions[a]["z"]), (regions[b]["x"], regions[b]["z"]))

    def near(src, opts):
        """Pick a region close to `src` (within `link_max` blocks if possible), so a vein only
        opens into the regions around it and its tunnels stay short."""
        close = [j for j in opts if d(src, j) <= cfg["link_max"]] or sorted(opts, key=lambda j: d(src, j))[:2]
        w = [1 / (1 + (d(src, j) / 60) ** 2) for j in close]
        return rng.choices(close, weights=w)[0]

    entered = set()
    specs = []  # {"entrance": r, "exits": [(r, role)], "extra": r|None, "route_index": i|None}
    for i in range(1, K + 1):
        ent, cor = route[i - 1], route[i]
        n_ex = rng.randint(*cfg["exits_per_vein"])
        exits = [(cor, "correct")]
        rank = i - 1
        decoys_here = [j for j, r in enumerate(regions) if r["route"] is None and r["rank"] == rank]
        for _ in range(n_ex - 1):
            used = {e[0] for e in exits} | {ent}
            fresh = [j for j in decoys_here if j not in used and j not in entered]
            pool = [j for j in decoys_here if j not in used]
            if pool and rng.random() < cfg["wrong_exit_to_decoy"]:
                t = near(ent, fresh or pool)
            else:
                opts = allowed(rank, exclude=used)
                if not opts:
                    continue
                t = near(ent, opts)
            exits.append((t, "wrong"))
        entered.update(e[0] for e in exits)
        specs.append({"entrance": ent, "exits": exits, "route_index": i})
    # Decoy veins: one from every decoy region, one more from every route region (so each region
    # on the route offers at least two veins), plus a few extra anywhere.
    starts = [j for j, r in enumerate(regions) if r["route"] is None] + list(route[:K])
    for _ in range(sc["extra_decoy_veins"]):
        starts.append(rng.choice([j for j, r in enumerate(regions) if r["rank"] < K]))
    for s in starts:
        rank = regions[s]["rank"]
        n_ex = rng.randint(*cfg["exits_per_vein"])
        exits = []
        back = [j for j in allowed(rank - 1) if j != s] if rank > lo(rank) else []
        if back:
            exits.append((near(s, back), "back"))
        for _ in range(n_ex - len(exits)):
            used = {e[0] for e in exits} | {s}
            opts = allowed(rank, exclude=used)
            fresh = [j for j in opts if regions[j]["route"] is None and j not in entered]
            if not opts:
                break
            exits.append((near(s, fresh or opts), "decoy"))
        if not exits:
            exits.append((s, "loop"))
        entered.update(e[0] for e in exits)
        specs.append({"entrance": s, "exits": exits, "route_index": None})
    missing = [j for j, r in enumerate(regions) if r["route"] is None and j not in entered]
    if missing:
        raise ValueError(f"decoy regions never entered: {missing}")
    for sp in specs:
        rank = regions[sp["entrance"]]["rank"]
        same = [j for j, r in enumerate(regions) if r["rank"] == rank and j != sp["entrance"]
                and j not in {e[0] for e in sp["exits"]} and d(sp["entrance"], j) <= cfg["link_max"]]
        sp["extra"] = rng.choice(same) if same and rng.random() < cfg["extra_mouth_share"] else None
    # Ledges: one-way drops across the Hollow, never forward in rank.
    ledges = []
    for _ in range(sc["ledges"] * 4):
        if len(ledges) >= sc["ledges"]:
            break
        a = rng.randrange(len(regions))
        opts = [j for j in allowed(regions[a]["rank"], exclude=(a,)) if (a, j) not in ledges]
        if not opts:
            continue
        opts.sort(key=lambda j: d(a, j))
        ledges.append((a, rng.choice(opts[:2])))
    chute = (route[c - 1], route[0]) if c - 1 > 0 else None
    return {"regions": regions, "route": route, "K": K, "c": c, "specs": specs, "ledges": ledges,
            "chute": chute, "size": size}


def build_veins(macro, num, cfg, rng):
    regions = macro["regions"]
    K, c = macro["K"], macro["c"]
    sc = cfg["stretches"][str(num)]
    tp_index = min((i for i in range(1, K + 1) if i != c),
                   key=lambda i: abs((i - 0.5) / K - cfg["teleport_at"][str(num)]))
    veins = []
    for vid, sp in enumerate(macro["specs"], start=1):
        tags = []
        if sp["route_index"] == c:
            tags.append("collapse")
        if sp["route_index"] == tp_index:
            tags.append(f"teleport {num}")
            if num == 2:
                tags.append("shifting wall")
        style = "grid" if any(t.startswith("teleport") for t in tags) else pick_style(cfg, rng)
        n_m = len(sp["exits"]) + 1 + (1 if sp["extra"] is not None else 0)
        v = build_vein(vid, style, n_m, cfg, rng)
        v.tags = tags
        v.route_index = sp["route_index"]
        g = v.cfg["grid"]
        v.mouths.append({"cell": v.mouth_cells[0], "region": sp["entrance"], "role": "entrance", "one_way": False})
        ent_rank = regions[sp["entrance"]]["rank"]
        for k, (r, role) in enumerate(sp["exits"]):
            # An exit into a lower rank must be a one-way drop, or it becomes a back door that
            # skips ahead (enter from the earlier region, leave by the correct exit).
            one = rng.random() < cfg["one_way_exit_share"] or regions[r]["rank"] < ent_rank
            v.mouths.append({"cell": v.mouth_cells[1 + k], "region": r, "role": role, "one_way": one,
                             "lookalike": role == "wrong" and rng.random() < cfg["lookalike_share"]})
        if sp["extra"] is not None:
            v.mouths.append({"cell": v.mouth_cells[-1], "region": sp["extra"], "role": "side", "one_way": False})
        for m in v.mouths:
            m["dir"] = v1.outward_dir(m["cell"], g)
            m.setdefault("lookalike", False)
        veins.append(v)
    free = [v for v in veins if not v.tags]
    rng.shuffle(free)
    for v in free[: sc["shifting_veins"] - (1 if num == 2 else 0)]:
        v.tags.append("shifting wall")
    return veins


def layout(macro, veins, cfg, rng):
    """Push regions and veins apart on the plan; veins stay near the regions they join."""
    regions = macro["regions"]
    H = cfg["hollow_height"]
    for v in veins:
        # Aim for the middle of every region the vein opens into (the entrance counts twice).
        rs = [v.mouths[0]["region"]] + [m["region"] for m in v.mouths]
        cx = sum(regions[r]["x"] for r in rs) / len(rs) + rng.uniform(-15, 15)
        cz = sum(regions[r]["z"] for r in rs) / len(rs) + rng.uniform(-15, 15)
        v.x, v.z = cx - v.size[0] / 2, cz - v.size[2] / 2
        if rng.random() < cfg["high_vein_share"]:
            v.y = rng.randint(max(0, H - v.size[1] - 10), max(0, H - v.size[1]))  # in the walls between regions
        else:
            v.y = rng.randint(0, 4)  # under the Hollow
        v.target = (cx, cz)
    gap = 5
    for it in range(600):
        moved = 0.0
        for i, a in enumerate(regions):
            for b in regions[i + 1:]:
                d = math.dist((a["x"], a["z"]), (b["x"], b["z"])) or 0.01
                need = a["r"] + b["r"] + 16
                if d < need:
                    push = (need - d) / 2
                    ux, uz = (b["x"] - a["x"]) / d, (b["z"] - a["z"]) / d
                    a["x"] -= ux * push
                    a["z"] -= uz * push
                    b["x"] += ux * push
                    b["z"] += uz * push
                    moved += push
        for v in veins:
            x0, z0, x1, z1 = v.rect
            for r in regions:
                if v.y + v.size[1] <= r["floor"] - 3:
                    continue  # the vein lies under this region's floor
                px = min(max(r["x"], x0 - gap), x1 + gap)
                pz = min(max(r["z"], z0 - gap), z1 + gap)
                d = math.dist((px, pz), (r["x"], r["z"]))
                if d < r["r"]:
                    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
                    dd = math.dist((cx, cz), (r["x"], r["z"])) or 0.01
                    push = (r["r"] - d) + 1
                    v.x += (cx - r["x"]) / dd * push
                    v.z += (cz - r["z"]) / dd * push
                    moved += push
        for i, a in enumerate(veins):
            for b in veins[i + 1:]:
                if a.y + a.size[1] + 2 <= b.y or b.y + b.size[1] + 2 <= a.y:
                    continue
                ax0, az0, ax1, az1 = a.rect
                bx0, bz0, bx1, bz1 = b.rect
                ox = min(ax1, bx1) - max(ax0, bx0) + gap
                oz = min(az1, bz1) - max(az0, bz0) + gap
                if ox > 0 and oz > 0:
                    if ox < oz:
                        s = 1 if (ax0 + ax1) < (bx0 + bx1) else -1
                        a.x -= s * ox / 2
                        b.x += s * ox / 2
                        moved += ox
                    else:
                        s = 1 if (az0 + az1) < (bz0 + bz1) else -1
                        a.z -= s * oz / 2
                        b.z += s * oz / 2
                        moved += oz
        if it < 400:
            for v in veins:
                cx, cz = v.x + v.size[0] / 2, v.z + v.size[2] / 2
                v.x += (v.target[0] - cx) * 0.02
                v.z += (v.target[1] - cz) * 0.02
        elif moved < 0.5:
            break
    # Shift everything so the plan starts at 0,0.
    xs = [r["x"] - r["r"] for r in regions] + [v.x for v in veins]
    zs = [r["z"] - r["r"] for r in regions] + [v.z for v in veins]
    ox, oz = min(xs) - 6, min(zs) - 6
    for r in regions:
        r["x"] -= ox
        r["z"] -= oz
    for v in veins:
        v.x = round(v.x - ox)
        v.z = round(v.z - oz)
    w = max([r["x"] + r["r"] for r in regions] + [v.x + v.size[0] for v in veins]) + 6
    d = max([r["z"] + r["r"] for r in regions] + [v.z + v.size[2] for v in veins]) + 6
    overlaps = 0
    for i, a in enumerate(veins):
        for b in veins[i + 1:]:
            if a.y + a.size[1] <= b.y or b.y + b.size[1] <= a.y:
                continue
            ax0, az0, ax1, az1 = a.rect
            bx0, bz0, bx1, bz1 = b.rect
            if min(ax1, bx1) > max(ax0, bx0) and min(az1, bz1) > max(az0, bz0):
                overlaps += 1
    macro["plan"] = (math.ceil(w), math.ceil(d))
    macro["vein_overlaps"] = overlaps


# --------------------------------------------------------------------------- tiles layout (veins packed against caverns)
# The plan is a checkerboard of tiles with uneven sizes: caverns (regions) on one colour, blocks of
# rock holding one or two veins (a low one and one stacked above it) on the other. A vein only
# opens into the caverns on its four sides, straight through the wall, so tunnels stay short.

DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]


def plan_macro_tiles(num, cfg, rng):
    tc = cfg["tiles"]
    sc = cfg["stretches"][str(num)]
    cols, rows = tc["grid"][str(num)]
    K = sc["route_veins"]
    wx = [rng.randint(*tc["pitch"]) for _ in range(cols)]
    wz = [rng.randint(*tc["pitch"]) for _ in range(rows)]
    xs = [sum(wx[:i]) for i in range(cols + 1)]
    zs = [sum(wz[:j]) for j in range(rows + 1)]
    regions, rtile = [], {}
    for j in range(rows):
        for i in range(cols):
            if (i + j) % 2:
                continue
            half = min(wx[i], wz[j]) / 2
            r = min(rng.uniform(*tc["region_radius"]), half - 4)
            jit = max(0.0, half - 4 - r)
            rtile[(i, j)] = len(regions)
            regions.append({"x": (xs[i] + xs[i + 1]) / 2 + rng.uniform(-jit, jit),
                            "z": (zs[j] + zs[j + 1]) / 2 + rng.uniform(-jit, jit),
                            "r": r, "floor": rng.randint(*tc["region_floor"]), "tile": [i, j]})
    vtiles = {}
    for j in range(rows):
        for i in range(cols):
            if (i + j) % 2 == 0:
                continue
            adj = {d: rtile[(i + d[0], j + d[1])] for d in DIRS if (i + d[0], j + d[1]) in rtile}
            if len(adj) >= 2:
                vtiles[(i, j)] = {"rect": (xs[i], zs[j], xs[i + 1], zs[j + 1]), "adj": adj, "specs": []}
    nbr = defaultdict(set)
    for T in vtiles.values():
        for a in T["adj"].values():
            for b in T["adj"].values():
                if a != b:
                    nbr[a].add(b)
    route = route_through(regions, K, min(xs[-1], zs[-1]), rng, inner_end=(num == 1), nbr=nbr)
    c = min(range(1, K + 1), key=lambda i: abs((i - 0.5) / K - cfg["collapse_at"]))
    for i, r in enumerate(route):
        regions[r]["rank"] = i
        regions[r]["route"] = i
    for reg in regions:
        if "rank" in reg:
            continue
        near = min(route, key=lambda r: math.dist((reg["x"], reg["z"]), (regions[r]["x"], regions[r]["z"])))
        reg["rank"] = min(regions[near]["rank"], K - 1)
        reg["route"] = None
    for reg in regions:
        reg["side"] = 1 if reg["rank"] >= c else 0

    def lo(rank):
        return c if rank >= c else 0

    def allowed(rank):
        return {j for j, r in enumerate(regions) if lo(rank) <= r["rank"] <= rank}

    cap = tc["veins_per_tile"]

    def around(t):
        return set(vtiles[t]["adj"].values())

    def free_tiles(*must):
        out = [t for t in vtiles if len(vtiles[t]["specs"]) < cap and all(m in around(t) for m in must)]
        rng.shuffle(out)
        out.sort(key=lambda t: len(vtiles[t]["specs"]))
        return out

    entered = set()
    specs = []
    for i in range(1, K + 1):
        ent, cor = route[i - 1], route[i]
        ts = free_tiles(ent, cor)
        if not ts:
            raise ValueError("no free tile for a route vein")
        t = ts[0]
        rank = i - 1
        ok = sorted(around(t) & allowed(rank) - {ent, cor})
        rng.shuffle(ok)
        ok.sort(key=lambda j: (regions[j]["route"] is not None and rng.random() < cfg["wrong_exit_to_decoy"], j in entered))
        exits = [(cor, "correct")] + [(j, "wrong") for j in ok[: rng.randint(*cfg["exits_per_vein"]) - 1]]
        entered.update(e[0] for e in exits)
        sp = {"entrance": ent, "exits": exits, "route_index": i, "tile": t}
        vtiles[t]["specs"].append(sp)
        specs.append(sp)
    # Decoy veins: one from every decoy region, one more from every route region, plus extras.
    starts = [j for j, r in enumerate(regions) if r["route"] is None] + list(route[:K])
    for _ in range(sc["extra_decoy_veins"]):
        starts.append(rng.choice([j for j, r in enumerate(regions) if r["rank"] < K]))
    for s in starts:
        rank = regions[s]["rank"]

        def value(t):
            same = around(t) & allowed(rank) - {s}
            return len(same) + 2 * len([j for j in same if regions[j]["route"] is None and j not in entered]) + rng.random()

        ts = free_tiles(s)
        if not ts:
            continue
        t = max(ts, key=value)
        others = around(t) - {s}
        exits = []
        back = sorted(others & allowed(rank - 1)) if rank > lo(rank) else []
        if back:
            exits.append((rng.choice(back), "back"))
        opts = sorted(others & allowed(rank) - {e[0] for e in exits})
        rng.shuffle(opts)
        opts.sort(key=lambda j: (regions[j]["route"] is not None, j in entered))
        n_ex = rng.randint(*cfg["exits_per_vein"])
        exits += [(j, "decoy") for j in opts[: max(0, n_ex - len(exits))]]
        if not exits:
            exits.append((s, "loop"))
        entered.update(e[0] for e in exits)
        sp = {"entrance": s, "exits": exits, "route_index": None, "tile": t}
        vtiles[t]["specs"].append(sp)
        specs.append(sp)
    # Every decoy region must be reachable: add an exit into it from a vein next to it if needed.
    for m in [j for j, r in enumerate(regions) if r["route"] is None and j not in entered]:
        for sp in sorted(specs, key=lambda q: (len(q["exits"]), rng.random())):
            if m in around(sp["tile"]) and m in allowed(regions[sp["entrance"]]["rank"]) \
                    and m not in {sp["entrance"]} | {e[0] for e in sp["exits"]} and len(sp["exits"]) < 4:
                sp["exits"].append((m, "wrong" if sp["route_index"] else "decoy"))
                entered.add(m)
                break
        else:
            raise ValueError(f"decoy region {m} never entered")
    for sp in specs:
        rank = regions[sp["entrance"]]["rank"]
        used = {sp["entrance"]} | {e[0] for e in sp["exits"]}
        same = sorted(j for j in around(sp["tile"]) if regions[j]["rank"] == rank and j not in used)
        sp["extra"] = rng.choice(same) if same and rng.random() < cfg["extra_mouth_share"] else None
    # Ledges: one-way drops through the rock where two caverns meet at a corner, never forward in rank.
    diag = [(a, b) for ta, a in rtile.items() for tb, b in rtile.items()
            if abs(ta[0] - tb[0]) == 1 and abs(ta[1] - tb[1]) == 1 and b in allowed(regions[a]["rank"])]
    diag.sort(key=lambda p: (regions[p[0]]["floor"] <= regions[p[1]]["floor"], rng.random()))
    ledges = []
    for a, b in diag:
        if len(ledges) >= sc["ledges"]:
            break
        if (b, a) not in ledges and not any(a == x for x, _ in ledges):
            ledges.append((a, b))
    chute = (route[c - 1], route[0]) if c - 1 > 0 else None
    return {"regions": regions, "route": route, "K": K, "c": c, "specs": specs, "ledges": ledges,
            "chute": chute, "size": max(xs[-1], zs[-1]), "tiles": vtiles, "tile_lines": (xs, zs),
            "plan": (xs[-1], zs[-1]), "vein_overlaps": 0}


def build_veins_tiles(macro, num, cfg, rng):
    regions = macro["regions"]
    K, c = macro["K"], macro["c"]
    tc = cfg["tiles"]
    sc = cfg["stretches"][str(num)]
    tp_index = min((i for i in range(1, K + 1) if i != c),
                   key=lambda i: abs((i - 0.5) / K - cfg["teleport_at"][str(num)]))
    order = sorted(range(len(macro["specs"])),
                   key=lambda n: macro["tiles"][macro["specs"][n]["tile"]]["specs"].index(macro["specs"][n]))
    veins = {}
    below = {}  # tile -> the vein in its low slot
    for n in order:
        sp = macro["specs"][n]
        vid = n + 1
        t = sp["tile"]
        T = macro["tiles"][t]
        tags = []
        if sp["route_index"] == c:
            tags.append("collapse")
        if sp["route_index"] == tp_index:
            tags.append(f"teleport {num}")
            if num == 2:
                tags.append("shifting wall")
        style = "grid" if any(x.startswith("teleport") for x in tags) else pick_style(cfg, rng)
        ent_rank = regions[sp["entrance"]]["rank"]
        plan = [(sp["entrance"], "entrance", False, False)]
        for r, role in sp["exits"]:
            one = rng.random() < cfg["one_way_exit_share"] or regions[r]["rank"] < ent_rank
            plan.append((r, role, one, role == "wrong" and rng.random() < cfg["lookalike_share"]))
        if sp["extra"] is not None:
            plan.append((sp["extra"], "side", False, False))
        geo = v1.Geometry(vein_cfg(cfg, style))
        y = 0 if t not in below else below[t].y + below[t].size[1] + tc["stack_gap"]
        lv_floor = {l: y + geo.cell_box((0, 0, l))[1] for l in range(geo.levels)}
        faces, levels = [], []
        side = {r: d for d, r in T["adj"].items()}
        lo_b, hi_b = tc["two_way_band"]
        for r, role, one, _ in plan:
            faces.append(side[r])
            F = regions[r]["floor"]
            if one:
                ok = {l for l, fy in lv_floor.items() if fy >= F + 4}
            else:
                ok = {l for l, fy in lv_floor.items() if F + lo_b <= fy <= F + hi_b}
                if not ok:
                    best = min(abs(fy - F) for fy in lv_floor.values())
                    ok = {l for l, fy in lv_floor.items() if abs(fy - F) == best}
            levels.append(ok)
        v = build_vein(vid, style, len(plan), cfg, rng, faces=faces, levels=levels)
        v.tags = tags
        v.route_index = sp["route_index"]
        for k, (r, role, one, look) in enumerate(plan):
            v.mouths.append({"cell": v.mouth_cells[k], "region": r, "role": role, "one_way": one,
                             "lookalike": look, "dir": faces[k]})
        x0, z0, x1, z1 = T["rect"]
        v.x = round(x0 + 2 + rng.uniform(0, max(0, (x1 - x0) - v.size[0] - 4)))
        v.z = round(z0 + 2 + rng.uniform(0, max(0, (z1 - z0) - v.size[2] - 4)))
        v.y = y
        v.tile = t
        if t not in below:
            below[t] = v
        veins[vid] = v
    veins = [veins[k] for k in sorted(veins)]
    free = [v for v in veins if not v.tags]
    rng.shuffle(free)
    for v in free[: sc["shifting_veins"] - (1 if num == 2 else 0)]:
        v.tags.append("shifting wall")
    return veins


# --------------------------------------------------------------------------- movement graph (seconds)

class Graph:
    def __init__(self):
        self.adj = defaultdict(list)
        self.pos = {}  # node -> (x, z) on the plan
        self.region_of = {}

    def add(self, u, v, w, eid):
        self.adj[u].append([v, w, eid])

    def nodes(self):
        out = set(self.adj)
        for outs in self.adj.values():
            out.update(v for v, _, _ in outs)
        return out


def edge_point(reg, toward):
    dx, dz = toward[0] - reg["x"], toward[1] - reg["z"]
    d = math.hypot(dx, dz) or 1
    return reg["x"] + dx / d * reg["r"], reg["z"] + dz / d * reg["r"]


def build_graph(macro, veins, cfg, rng):
    sp = cfg["speed"]
    run, climb = sp["run"], sp["climb"]
    regions = macro["regions"]
    G = Graph()
    pts = defaultdict(list)  # region -> nodes in it

    def point(node, r, xz):
        G.pos[node] = xz
        G.region_of[node] = r
        pts[r].append(node)

    for v in veins:
        adj = v.st.adjacency()
        pitch, vpitch = v.geo.pitch, v.geo.vpitch
        for c, outs in adj.items():
            b = v.geo.cell_box(c)
            G.pos[("cell", v.id, c)] = (v.x + (b[0] + b[3]) / 2, v.z + (b[2] + b[5]) / 2)
            for n, key in outs:
                if n[2] == c[2]:
                    w = pitch / run
                elif n[2] > c[2]:  # down (level numbers grow downward)
                    w = sp["drop_s"] if v.st.edges[key]["kind"] == "drop" else vpitch / run * 1.5
                else:
                    w = vpitch / climb
                G.add(("cell", v.id, c), ("cell", v.id, n), w, ("v", v.id, key))
        for k, m in enumerate(v.mouths):
            reg = regions[m["region"]]
            mx, mz, my = v.mouth_world(k)
            ex, ez = edge_point(reg, (mx, mz))
            flat = max(4.0, math.dist((mx, mz), (reg["x"], reg["z"])) - reg["r"]) * sp["tunnel_factor"]
            rise = my - reg["floor"]  # positive: the mouth is above the region floor
            node = ("mouth", v.id, k)
            point(node, m["region"], (ex, ez))
            cell = ("cell", v.id, m["cell"])
            out_w = flat / run + (sp["drop_s"] if m["one_way"] else max(0, -rise) / climb + max(0, rise) / run)
            G.add(cell, node, out_w, ("m", v.id, k))
            if not m["one_way"]:
                G.add(node, cell, flat / run + max(0, rise) / climb + max(0, -rise) / run, ("m", v.id, k))
    route = macro["route"]
    r0, rK = regions[route[0]], regions[route[-1]]
    cx = sum(r["x"] for r in regions) / len(regions)
    cz = sum(r["z"] for r in regions) / len(regions)
    point(("start",), route[0], edge_point(r0, (2 * r0["x"] - cx, 2 * r0["z"] - cz)))
    point(("finish",), route[-1], (rK["x"], rK["z"]))
    ang = rng.uniform(0, 2 * math.pi)
    point(("trigger",), route[0], (r0["x"] + math.cos(ang) * r0["r"] * 0.6, r0["z"] + math.sin(ang) * r0["r"] * 0.6))
    for i, (a, b) in enumerate(macro["ledges"]):
        ra, rb = regions[a], regions[b]
        top = edge_point(ra, (rb["x"], rb["z"]))
        land = edge_point(rb, (ra["x"], ra["z"]))
        point(("ledge", i, "top"), a, top)
        point(("ledge", i, "land"), b, land)
        G.add(("ledge", i, "top"), ("ledge", i, "land"), math.dist(top, land) / run + sp["drop_s"], ("l", i))
    if macro["chute"]:
        a, b = macro["chute"]
        top = edge_point(regions[a], (regions[b]["x"], regions[b]["z"]))
        land = G.pos[("trigger",)]
        land = ((land[0] + r0["x"]) / 2 + 4, (land[1] + r0["z"]) / 2 + 4)
        point(("chute", "top"), a, top)
        point(("chute", "land"), b, land)
        G.add(("chute", "top"), ("chute", "land"), math.dist(top, land) / run * 0.6 + sp["drop_s"], ("c",))
    # A region is open cavern: from anywhere in it you can see and walk to any mouth. Model it as
    # a hub in the middle, so the choice in a region is "which mouth next", not every pair.
    for r, nodes in pts.items():
        hub = ("hub", r)
        G.pos[hub] = (regions[r]["x"], regions[r]["z"])
        G.region_of[hub] = r
        for a in nodes:
            w = math.dist(G.pos[a], G.pos[hub]) * sp["cavern_factor"] / run
            G.add(a, hub, w, ("w", a, hub))
            G.add(hub, a, w, ("w", hub, a))
    pause = sp["junction_pause_s"]
    for u, outs in G.adj.items():
        if len(outs) >= 3 and u[0] == "cell":
            for o in outs:
                o[1] += pause
    G.pts = pts
    return G


def dijkstra(G, start, goal=None, reverse=False):
    adj = G.adj
    if reverse:
        radj = defaultdict(list)
        for u, outs in G.adj.items():
            for v, w, eid in outs:
                radj[v].append([u, w, eid])
        adj = radj
    dist = {start: 0.0}
    prev = {}
    heap = [(0.0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if u == goal:
            break
        if d > dist[u]:
            continue
        for v, w, _ in adj.get(u, ()):
            nd = d + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def path_to(prev, start, goal):
    p = [goal]
    while p[-1] != start:
        p.append(prev[p[-1]])
    return p[::-1]


def reach(G, start, reverse=False):
    adj = G.adj
    if reverse:
        adj = defaultdict(list)
        for u, outs in G.adj.items():
            for v, _, _ in outs:
                adj[v].append((u,))
    seen = {start}
    q = deque([start])
    while q:
        u = q.popleft()
        for o in adj.get(u, ()):
            if o[0] not in seen:
                seen.add(o[0])
                q.append(o[0])
    return seen


# --------------------------------------------------------------------------- lures

class Lures:
    """Lures live on things a player sees: a vein passage, a vein mouth, a ledge."""

    def __init__(self, veins, macro, cfg, rng):
        self.veins = {v.id: v for v in veins}
        self.mouth = {}
        self.ledge = {}
        plus, minus = cfg["offpath_lure"]["plus"], cfg["offpath_lure"]["minus"]

        def roll():
            r = rng.random()
            return 1 if r < plus else (-1 if r < plus + minus else 0)

        for v in veins:
            for e in v.st.edges.values():
                e["lure"] = roll()
            for k in range(len(v.mouths)):
                self.mouth[(v.id, k)] = roll()
        for i in range(len(macro["ledges"])):
            self.ledge[i] = rng.choice((0, 1))

    def owner(self, eid):
        t = eid[0]
        if t == "v":
            return ("v", eid[1], eid[2])
        if t == "m":
            return ("m", eid[1], eid[2])
        if t == "l":
            return ("l", eid[1])
        if t == "w":
            target = eid[2]
            if target[0] == "mouth":
                return ("m", target[1], target[2])
            if target[0] == "ledge" and target[2] == "top":
                return ("l", target[1])
            if target == ("finish",):
                return ("finish",)
        return None

    def get(self, eid):
        o = self.owner(eid)
        if o is None:
            return 0
        if o[0] == "v":
            return self.veins[o[1]].st.edges[o[2]]["lure"]
        if o[0] == "m":
            return self.mouth[(o[1], o[2])]
        if o[0] == "l":
            return self.ledge[o[1]]
        return 3  # the finish, once seen, pulls hardest

    def set(self, o, value):
        if o[0] == "v":
            self.veins[o[1]].st.edges[o[2]]["lure"] = value
        elif o[0] == "m":
            self.mouth[(o[1], o[2])] = value
        elif o[0] == "l":
            self.ledge[o[1]] = value


def assign_route_lures(G, lures, route, times, num, cfg, rng):
    m = cfg["mislead"]
    fixed = set()
    decisions = []
    total = times[-1] or 1
    for i in range(len(route) - 1):
        u, nxt = route[i], route[i + 1]
        came = route[i - 1] if i else None
        opts = [(v, eid) for v, _, eid in G.adj[u] if v != came]
        if len(opts) < 2:
            continue
        frac = times[i] / total
        p = (m["early"] if frac < m["early_fraction"] else m["late"]) if num == 1 else m["stretch2"]
        mislead = rng.random() < p
        right = lures.owner(next(eid for v, eid in opts if v == nxt))
        wrong = [lures.owner(eid) for v, eid in opts if v != nxt]
        wrong = [o for o in wrong if o is not None and o != right and o not in fixed]
        if right is not None and right not in fixed and right[0] != "finish":
            lures.set(right, -1 if mislead else 1)
            fixed.add(right)
        rng.shuffle(wrong)
        for j, o in enumerate(wrong):
            if o[0] == "finish":
                continue
            lures.set(o, (1 if j == 0 else rng.choice((0, 1))) if mislead else rng.choice((0, -1)))
            fixed.add(o)
        decisions.append({"index": i, "node": u, "mislead": mislead})
    return decisions


# --------------------------------------------------------------------------- bots

def classify(eid):
    return "corridor" if eid[0] == "v" else "big"


def bot_mapper(G, lure, start, finish, rng, cap, route_idx):
    tried = set()
    visited = {start}
    known = defaultdict(list)
    cur, t = start, 0.0
    exc = None
    excursions = []

    def step(u, v, w, eid, explore):
        nonlocal t, exc
        t += w
        if exc is not None and route_idx.get(v, -1) > exc[0]:
            excursions.append((exc[1], t - exc[2]))
            exc = None
        if exc is None and explore and u in route_idx and route_idx.get(v, -1) <= route_idx[u]:
            exc = (route_idx[u], classify(eid), t - w)

    while cur != finish and t < cap:
        new = [o for o in G.adj[cur] if (cur, o[0]) not in tried]
        if new:
            v, w, eid = max(new, key=lambda o: ((o[0] not in visited), lure(o[2]) + rng.random() * 0.9))
            tried.add((cur, v))
            known[cur].append((v, w, eid))
            step(cur, v, w, eid, True)
            cur = v
            visited.add(v)
            continue
        dist = {cur: 0.0}
        prev = {}
        heap = [(0.0, cur)]
        goal = None
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            if any((u, o[0]) not in tried for o in G.adj[u]):
                goal = u
                break
            for v, w, eid in known[u]:
                if d + w < dist.get(v, math.inf):
                    dist[v] = d + w
                    prev[v] = (u, w, eid)
                    heapq.heappush(heap, (d + w, v))
        if goal is None:
            break
        steps = []
        n = goal
        while n != cur:
            u, w, eid = prev[n]
            steps.append((u, n, w, eid))
            n = u
        for u, v, w, eid in reversed(steps):
            step(u, v, w, eid, False)
        cur = goal
    return t, cur == finish, excursions


def bot_explorer(G, lure, start, finish, rng, cap, memory):
    """A realistic player: maps as it goes, but corridors inside veins fade from memory after
    `memory` seconds. The Hollow's landmarks (which mouth of which cavern it has tried, ledges)
    stay remembered: those are big, distinct places. So does a vein once every exit of it has
    been found ("V2 comes out in R3 and R7"), even after its corridors are forgotten."""
    used = {}
    lasting = set()
    exits_left = defaultdict(set)
    for u, outs in G.adj.items():
        for v, _, eid in outs:
            if u[0] == "cell" and v[0] == "mouth":
                exits_left[u[1]].add(v)
    done = set()
    cur, t = start, 0.0

    def fresh(u, v):
        if (u, v) in lasting:
            return False
        if u[0] == "cell" and u[1] in done:
            return False
        s = used.get((u, v))
        return s is None or t - s > memory

    while cur != finish and t < cap:
        new = [o for o in G.adj[cur] if fresh(cur, o[0])]
        if new:
            v, w, eid = max(new, key=lambda o: 0.6 * lure(o[2]) + rng.random() * 1.5)
            used[(cur, v)] = t
            if eid[0] != "v":
                lasting.add((cur, v))
            if cur[0] == "cell" and v[0] == "mouth":
                exits_left[cur[1]].discard(v)
                if not exits_left[cur[1]]:
                    done.add(cur[1])
            t += w
            cur = v
            continue
        dist = {cur: 0.0}
        prev = {}
        heap = [(0.0, cur)]
        goal = None
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            if u != cur and any(fresh(u, o[0]) for o in G.adj[u]):
                goal = u
                break
            for v, w, _ in G.adj[u]:
                if not fresh(u, v) and d + w < dist.get(v, math.inf):
                    dist[v] = d + w
                    prev[v] = (u, w)
                    heapq.heappush(heap, (d + w, v))
        if goal is None:
            v, w, _ = rng.choice(G.adj[cur])
            used[(cur, v)] = t
            t += w
            cur = v
            continue
        n = goal
        while n != cur:
            u, w = prev[n]
            used[(u, n)] = t
            t += w
            n = u
        cur = goal
    return t, cur == finish


# --------------------------------------------------------------------------- one stretch

def median(xs):
    xs = sorted(xs)
    if not xs:
        return 0.0
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def generate_stretch(num, cfg, seed):
    rng = random.Random(f"{seed}:s{num}")
    for _ in range(20):
        try:
            if cfg.get("layout", "free") == "tiles":
                macro = plan_macro_tiles(num, cfg, rng)
                veins = build_veins_tiles(macro, num, cfg, rng)
            else:
                macro = plan_macro(num, cfg, rng)
                veins = build_veins(macro, num, cfg, rng)
        except ValueError:
            continue
        if cfg.get("layout", "free") != "tiles":
            layout(macro, veins, cfg, rng)
        G = build_graph(macro, veins, cfg, rng)
        nodes = G.nodes()
        if reach(G, ("start",)) != nodes or reach(G, ("finish",), reverse=True) != nodes:
            continue
        # Everywhere before the collapse must lead back to the reset trigger. (Players inside the
        # collapse vein itself are teleported out when it falls.)
        c = macro["c"]
        cvid = next(v.id for v in veins if "collapse" in v.tags)
        pre = {n for n in nodes if (n[0] == "cell" and n[1] != cvid and _vein_rank(veins, n[1], macro) < c)
               or (n in G.region_of and macro["regions"][G.region_of[n]]["side"] == 0)}
        if not pre <= reach(G, ("trigger",), reverse=True):
            continue
        break
    else:
        raise ValueError(f"stretch {num}: no valid plan")
    dist, prev = dijkstra(G, ("start",), ("finish",))
    route = path_to(prev, ("start",), ("finish",))
    times = [dist[n] for n in route]
    lures = Lures(veins, macro, cfg, rng)
    decisions = assign_route_lures(G, lures, route, times, num, cfg, rng)
    lure = lures.get
    route_idx = {n: i for i, n in enumerate(route)}
    b = cfg["bots"]
    cap = b["cap_hours"] * 3600
    brng = random.Random(f"{seed}:bots:{num}")
    maps = [bot_mapper(G, lure, ("start",), ("finish",), brng, cap, route_idx) for _ in range(b["mapper_runs"])]
    exps = [bot_explorer(G, lure, ("start",), ("finish",), brng, cap, b["explorer_memory_min"] * 60)
            for _ in range(b["explorer_runs"])]
    exc = defaultdict(list)
    for _, _, ex in maps:
        for kind, dt in ex:
            exc[kind].append(dt / 60)
    # The collapse: where it sits on the route, and how long a player who knows the way needs.
    cv = next(v for v in veins if "collapse" in v.tags)
    k_exit = next(k for k, m in enumerate(cv.mouths) if m["role"] == "correct")
    exit_node = ("mouth", cv.id, k_exit)
    t_exit = dist[exit_node] if exit_node in route_idx else None
    t_enter = min(dist[n] for n in route if n[0] == "cell" and n[1] == cv.id)
    dt, _ = dijkstra(G, ("trigger",), exit_node)
    clock = dt[exit_node] * cfg["collapse_clock_slack"]
    regions = macro["regions"]
    view = None
    before = [macro["route"][i] for i in range(0, max(0, c - 1))]
    if before:
        cxz = (cv.x + cv.size[0] / 2, cv.z + cv.size[2] / 2)
        view = min(before, key=lambda r: math.dist((regions[r]["x"], regions[r]["z"]), cxz))
    # Name regions by plan position (west to east, north to south) so names don't give the route away.
    order = sorted(range(len(regions)), key=lambda j: (round(regions[j]["z"] / 60), regions[j]["x"]))
    for n, j in enumerate(order, start=1):
        regions[j]["name"] = f"R{n}"
    metrics = {
        "regions": len(regions), "veins": len(veins), "route_veins": macro["K"], "ledges": len(macro["ledges"]),
        "styles": {s: sum(1 for v in veins if v.style == s) for s in sorted(cfg["styles"])},
        "vein_cells": sum(len(v.st.cells) for v in veins),
        "plan": macro["plan"], "vein_overlaps": macro["vein_overlaps"],
        "route_min": times[-1] / 60,
        "route_decisions": len(decisions), "route_misleads": sum(d["mislead"] for d in decisions),
        "mapper_h": sum(t for t, _, _ in maps) / len(maps) / 3600,
        "mapper_success": sum(ok for _, ok, _ in maps) / len(maps),
        "explorer_h": sum(t for t, _ in exps) / len(exps) / 3600,
        "explorer_success": sum(ok for _, ok in exps) / len(exps),
        "cap_h": b["cap_hours"],
        "big_wrong_per_run": len(exc["big"]) / len(maps), "big_cost_median_min": median(exc["big"]),
        "big_cost_mean_min": (sum(exc["big"]) / len(exc["big"])) if exc["big"] else 0.0,
        "big_cost_max_min": max(exc["big"], default=0.0),
        "corr_wrong_per_run": len(exc["corridor"]) / len(maps), "corr_cost_median_min": median(exc["corridor"]),
        "corr_cost_mean_min": (sum(exc["corridor"]) / len(exc["corridor"])) if exc["corridor"] else 0.0,
        "collapse_vein": cv.id, "collapse_enter_frac": t_enter / times[-1],
        "collapse_exit_frac": (t_exit / times[-1]) if t_exit is not None else None,
        "collapse_from_trigger_min": dt[exit_node] / 60, "collapse_clock_min": clock / 60,
        "viewpoint": view,
    }
    return {"num": num, "macro": macro, "veins": veins, "G": G, "route": route, "times": times,
            "lures": lures, "decisions": decisions, "metrics": metrics}


def _vein_rank(veins, vid, macro):
    v = veins[vid - 1]
    return macro["regions"][v.mouths[0]["region"]]["rank"]


def score(m, cfg):
    s = 0.0
    for k in ("1", "2"):
        t = cfg["targets_hours"][k]
        s += min(m[k]["mapper_h"] / t, 1.3)
        s += 0.3 * min(m[k]["big_cost_median_min"] / 15, 1.0)
    # Hard but fair: a realistic player has to finish, and not take far longer than the hardest
    # maze on the server (about 30 hours in total).
    if min(m["1"]["explorer_success"], m["2"]["explorer_success"]) < 0.66:
        s *= 0.3
    total = m["1"]["explorer_h"] + m["2"]["explorer_h"]
    if total > cfg["explorer_max_total_hours"]:
        s *= cfg["explorer_max_total_hours"] / total
    if m["1"]["vein_overlaps"] + m["2"]["vein_overlaps"]:
        s *= 0.5  # veins that cross each other would need hand fixing
    if min(m["1"]["mapper_success"], m["2"]["mapper_success"]) < 1:
        s *= 0.1
    return s


# --------------------------------------------------------------------------- output

STYLE_COL = {"grid": "#7d8794", "crawl": "#94806f", "shafts": "#6f9478"}


def svg_open(W, H):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" '
            f'font-family="sans-serif">', f'<rect width="{W:.0f}" height="{H:.0f}" fill="#16161a"/>',
            '<defs>'
            '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#e0a040"/></marker>'
            '<marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#d9534f"/></marker>'
            '<marker id="ahp" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#b07cf0"/></marker>'
            '<marker id="ahs" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#ff5a5a"/></marker>'
            '</defs>']


def write_plan(S, outdir, seed):
    macro, veins, G = S["macro"], S["veins"], S["G"]
    regions = macro["regions"]
    num = S["num"]
    sc = 2.6
    pad = 40
    W = macro["plan"][0] * sc + 2 * pad
    H = macro["plan"][1] * sc + 2 * pad + 120
    files = []

    def P(xz):
        return pad + xz[0] * sc, pad + xz[1] * sc

    for show in (False, True):
        el = svg_open(W, H)
        for j, r in enumerate(regions):
            x, z = P((r["x"], r["z"]))
            stroke = "#c9a227" if show and r["route"] is not None else "#55555f"
            el.append(f'<circle cx="{x:.1f}" cy="{z:.1f}" r="{r["r"] * sc:.1f}" fill="#2e2e36" stroke="{stroke}" stroke-width="2"/>')
            el.append(f'<text x="{x:.1f}" y="{z + 5:.1f}" font-size="14" font-weight="bold" fill="#cfcfd8" '
                      f'text-anchor="middle">{r["name"]}</text>')
            el.append(f'<text x="{x:.1f}" y="{z + 19:.1f}" font-size="9" fill="#888" text-anchor="middle">floor y+{r["floor"]}</text>')
        for v in veins:
            x0, z0 = P((v.x, v.z))
            col = STYLE_COL[v.style]
            el.append(f'<rect x="{x0:.1f}" y="{z0:.1f}" width="{v.size[0] * sc:.1f}" height="{v.size[2] * sc:.1f}" '
                      f'fill="{col}" fill-opacity="0.35" stroke="{col}" stroke-width="1.5"/>')
            tag = ""
            if "collapse" in v.tags:
                tag += " ⚠collapse"
            if any(t.startswith("teleport") for t in v.tags):
                tag += f" TP{num}"
            if "shifting wall" in v.tags:
                tag += " ⇄shift"
            el.append(f'<text x="{x0 + 4:.1f}" y="{z0 + 13:.1f}" font-size="11" font-weight="bold" fill="#eee">V{v.id}</text>')
            el.append(f'<text x="{x0 + 4:.1f}" y="{z0 + 25:.1f}" font-size="9" fill="#ddd">{v.style} y{v.y}-{v.y + v.size[1]}{tag}</text>')
            if "collapse" in v.tags:
                el.append(f'<rect x="{x0:.1f}" y="{z0:.1f}" width="{v.size[0] * sc:.1f}" height="{v.size[2] * sc:.1f}" '
                          f'fill="none" stroke="#d9534f" stroke-width="3" stroke-dasharray="8,4"/>')
            for k, m in enumerate(v.mouths):
                mx, mz, _ = v.mouth_world(k)
                a = P((mx, mz))
                b = P(G.pos[("mouth", v.id, k)])
                if m["one_way"]:
                    el.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#e0a040" '
                              f'stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#ah)"/>')
                else:
                    el.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#bbbbbb" stroke-width="1.6"/>')
                lab = "in" if m["role"] == "entrance" else ("side" if m["role"] == "side" else f"x{k}")
                el.append(f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="3" fill="#bbb"/>')
                el.append(f'<text x="{(a[0] + b[0]) / 2 + 3:.1f}" y="{(a[1] + b[1]) / 2 - 3:.1f}" font-size="8" fill="#aaa">'
                          f'V{v.id}{lab}</text>')
        for i, (a, b) in enumerate(macro["ledges"]):
            p, q = P(G.pos[("ledge", i, "top")]), P(G.pos[("ledge", i, "land")])
            el.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#d9534f" '
                      f'stroke-width="2.5" marker-end="url(#ahr)"/>')
        if macro["chute"]:
            p, q = P(G.pos[("chute", "top")]), P(G.pos[("chute", "land")])
            el.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#b07cf0" '
                      f'stroke-width="2.5" stroke-dasharray="10,4" marker-end="url(#ahp)"/>')
        for node, label, col in ((("start",), "IN", "#5cb85c"), (("finish",), "A" if num == 1 else "B", "#c9a227"),
                                 (("trigger",), "✦", "#5bc0de")):
            x, z = P(G.pos[node])
            el.append(f'<text x="{x:.1f}" y="{z + 6:.1f}" font-size="17" font-weight="bold" fill="{col}" '
                      f'text-anchor="middle" stroke="#000" stroke-width="0.7">{label}</text>')
        view = S["metrics"]["viewpoint"]
        if view is not None:
            r = regions[view]
            x, z = P((r["x"], r["z"] - r["r"] * 0.55))
            el.append(f'<text x="{x:.1f}" y="{z:.1f}" font-size="15" fill="#d9534f" text-anchor="middle">◉</text>')
        if show:
            route = S["route"]
            pts = []
            for n in route:
                if n[0] == "cell":
                    continue
                pts.append(P(G.pos[n]))
            # Show vein crossings as straight hops between their mouths.
            line = " ".join(f"{x:.0f},{z:.0f}" for x, z in pts)
            el.append(f'<polyline points="{line}" fill="none" stroke="#ff5a5a" stroke-width="3" stroke-opacity="0.8" '
                      f'marker-mid="url(#ahs)" marker-end="url(#ahs)"/>')
            k = 0
            for i, n in enumerate(route[:-1]):
                nxt = route[i + 1]
                if n[0] == "mouth" and nxt[0] == "cell":
                    k += 1
                    x, z = P(G.pos[n])
                    el.append(f'<circle cx="{x:.1f}" cy="{z:.1f}" r="9" fill="#ff5a5a" stroke="#000"/>')
                    el.append(f'<text x="{x:.1f}" y="{z + 4:.1f}" font-size="11" font-weight="bold" fill="#000" '
                              f'text-anchor="middle">{k}</text>')
        for t in range(0, macro["plan"][0] + 1, 50):
            el.append(f'<text x="{pad + t * sc:.1f}" y="{pad - 10}" font-size="10" fill="#888" text-anchor="middle">{t}</text>')
        for t in range(0, macro["plan"][1] + 1, 50):
            el.append(f'<text x="{pad - 6}" y="{pad + t * sc + 3:.1f}" font-size="10" fill="#888" text-anchor="end">{t}</text>')
        legend = [
            f"Vanta cave maze v2, seed {seed} | stretch {num} plan ({macro['plan'][0]} x {macro['plan'][1]} blocks, "
            f"the Hollow {cfg_hh(S)} tall) | x right, z down | {'solution shown' if show else 'no solution'}",
            "circles: regions of the Hollow (built by hand; can't be crossed into each other directly) | boxes: veins "
            "(grey: corridor grid, brown: crawlway, green: shaft maze), with their height range",
            "grey line: two-way mouth | orange dashed arrow: one-way exit (a drop into the region) | red arrow: one-way ledge "
            "across the Hollow | purple dashed: chute back to the start",
            "IN: entrance | A/B: finish | ✦: collapse reset trigger | ◉: viewpoint where the collapse should be visible | "
            "red dashed box: the collapse vein",
        ]
        if show:
            legend.append("red line: correct route (straight hops across veins; see each vein's map for the way through); "
                          "numbered circles: the veins in order")
        for i, line in enumerate(legend):
            el.append(f'<text x="{pad}" y="{H - 100 + i * 15:.0f}" font-size="11" fill="#bbb">{line}</text>')
        el.append("</svg>")
        name = f"plan_stretch{num}{'_solution' if show else ''}.svg"
        (outdir / name).write_text("\n".join(el), encoding="utf-8")
        files.append(name)
    return files


def cfg_hh(S):
    return S["hollow_height"]


def write_vein_svgs(S, outdir):
    veins, macro, G = S["veins"], S["macro"], S["G"]
    regions = macro["regions"]
    num = S["num"]
    vdir = outdir / "veins"
    vdir.mkdir(exist_ok=True)
    route_cells = defaultdict(list)
    for n in S["route"]:
        if n[0] == "cell":
            route_cells[n[1]].append(n[2])
    for v in veins:
        geo = v.geo
        sc = 5 if v.style != "crawl" else 6
        pad = 26
        panel_w = geo.size_x * sc
        W = pad + geo.levels * (panel_w + pad)
        H = geo.size_z * sc + 2 * pad + 110
        for show in (False, True):
            if show and not route_cells.get(v.id):
                continue
            el = svg_open(W, H)
            col = STYLE_COL[v.style]
            for lvl in range(geo.levels):
                ox = pad + lvl * (panel_w + pad)
                el.append(f'<rect x="{ox}" y="{pad}" width="{panel_w}" height="{geo.size_z * sc}" fill="#2a2a30"/>')
                el.append(f'<text x="{ox}" y="{pad - 8}" font-size="11" fill="#ccc">level {lvl + 1} '
                          f'(floor y+{v.y + geo.cell_box((0, 0, lvl))[1]})</text>')

                def rect(b, fill, ox=ox):
                    return (f'<rect x="{ox + b[0] * sc}" y="{pad + b[2] * sc}" width="{(b[3] - b[0] + 1) * sc}" '
                            f'height="{(b[5] - b[2] + 1) * sc}" fill="{fill}"/>')

                def center(c, ox=ox):
                    b = geo.cell_box(c)
                    return ox + (b[0] + b[3] + 1) / 2 * sc, pad + (b[2] + b[5] + 1) / 2 * sc

                for c in v.st.cells:
                    if c[2] == lvl:
                        el.append(rect(geo.cell_box(c), col))
                for (a, b), e in v.st.edges.items():
                    if a[2] == b[2] == lvl:
                        el.append(rect(geo.opening_box(a, b, e["lure"]), col))
                        if e["lure"] > 0:
                            ob = geo.opening_box(a, b, 1)
                            el.append(f'<circle cx="{ox + (ob[0] + ob[3] + 1) / 2 * sc}" cy="{pad + (ob[2] + ob[5] + 1) / 2 * sc}" '
                                      f'r="2.5" fill="#ffd24d"/>')
                for l, x0, z0, x1, z1 in v.st.chambers:
                    if l == lvl:
                        a, b = geo.cell_box((x0, z0, l)), geo.cell_box((x1, z1, l))
                        el.append(rect((a[0], 0, a[2], b[3], 0, b[5]), col))
                for (a, b), e in v.st.edges.items():
                    if a[2] == b[2]:
                        continue
                    upper = a if a[2] < b[2] else b
                    lower = b if upper == a else a
                    if lvl not in (upper[2], lower[2]):
                        continue
                    cx, cz = center(upper)
                    if e["kind"] == "shaft":
                        el.append(f'<rect x="{cx - 5}" y="{cz - 5}" width="10" height="10" fill="none" stroke="#e8e8e8" stroke-width="1.5"/>')
                        el.append(f'<text x="{cx}" y="{cz + 3.5}" font-size="9" fill="#e8e8e8" text-anchor="middle">'
                                  f'{"▼" if lvl == upper[2] else "▲"}</text>')
                    elif lvl == upper[2]:
                        el.append(f'<polygon points="{cx - 6},{cz - 4} {cx + 6},{cz - 4} {cx},{cz + 6}" fill="#d9534f"/>')
                    else:
                        el.append(f'<circle cx="{cx}" cy="{cz}" r="5" fill="none" stroke="#d9534f" stroke-width="1.5"/>')
                for k, m in enumerate(v.mouths):
                    c = m["cell"]
                    if c[2] != lvl:
                        continue
                    d = m["dir"]
                    ob = geo.opening_box(c, (c[0] + d[0], c[1] + d[1], c[2]), 0)
                    el.append(rect(ob, "#c9a227"))
                    reg = regions[m["region"]]["name"]
                    if m["role"] == "entrance":
                        lab = f"in ⇄ {reg}"
                    else:
                        lab = f"x{k} {'↓' if m['one_way'] else '⇄'} {reg}"
                    cx, cz = center(c)
                    tx, tz = cx + d[0] * (geo.w + geo.wall) * sc * 0.9, cz + d[1] * (geo.w + geo.wall) * sc * 0.9
                    el.append(f'<text x="{tx:.0f}" y="{tz + 4:.0f}" font-size="10" font-weight="bold" fill="#c9a227" '
                              f'text-anchor="middle" stroke="#000" stroke-width="0.5">{lab}</text>')
                if show:
                    path = route_cells[v.id]
                    seg = []
                    for c in path + [None]:
                        if c is not None and c[2] == lvl:
                            seg.append(center(c))
                            continue
                        if len(seg) > 1:
                            pts = " ".join(f"{x:.0f},{z:.0f}" for x, z in seg)
                            el.append(f'<polyline points="{pts}" fill="none" stroke="#ff5a5a" stroke-width="2.5" '
                                      f'stroke-opacity="0.85" marker-mid="url(#ahs)" marker-end="url(#ahs)"/>')
                        seg = []
                    labels = defaultdict(list)
                    for k, (c, n) in enumerate(v1.route_level_changes(path), start=1):
                        labels[c].append(f"{k}{'↓' if n[2] > c[2] else '↑'}")
                        labels[n].append(f"{k}")
                    for c, parts in labels.items():
                        if c[2] != lvl:
                            continue
                        text = "→".join(sorted(parts, key=lambda s: s[-1] in "↓↑"))
                        cx, cz = center(c)
                        wdt = 8 + 6 * len(text)
                        el.append(f'<rect x="{cx - wdt / 2}" y="{cz - 15}" width="{wdt}" height="13" rx="6" fill="#ff5a5a" stroke="#000"/>')
                        el.append(f'<text x="{cx}" y="{cz - 5}" font-size="10" font-weight="bold" fill="#000" text-anchor="middle">{text}</text>')
            title = (f"Stretch {num}, vein V{v.id}: {v.style}, {geo.size_x} x {geo.size_y} x {geo.size_z} blocks "
                     f"(corridors {geo.w} wide, {geo.h} tall), at plan x {v.x}, z {v.z}, y {v.y}"
                     f"{' | ' + ', '.join(v.tags) if v.tags else ''} | {'route shown' if show else 'no route'}")
            legend = ["gold: mouths (in ⇄ = entrance, x ↓ = one-way exit, a drop into that region; x ⇄ = two-way) | "
                      "yellow dot: lit, inviting passage | narrow gap: squeeze",
                      "white square: climb (▼ down / ▲ up) | red ▼: one-way drop, red ring where it lands"]
            if show:
                legend.append("red line: the correct way through; numbered tags: level changes in order")
            el.append(f'<text x="{pad}" y="{H - 82}" font-size="12" fill="#ddd">{title}</text>')
            for i, line in enumerate(legend):
                el.append(f'<text x="{pad}" y="{H - 62 + i * 14}" font-size="10" fill="#aaa">{line}</text>')
            el.append("</svg>")
            (vdir / f"s{num}_V{v.id}{'_solution' if show else ''}.svg").write_text("\n".join(el), encoding="utf-8")


def vein_air_boxes(v):
    geo, st = v.geo, v.st
    out = [geo.cell_box(c) for c in sorted(st.cells)]
    for (a, b), e in sorted(st.edges.items()):
        if a[2] == b[2]:
            out.append(geo.opening_box(a, b, e["lure"]))
        else:
            upper = a if a[2] < b[2] else b
            lower = b if upper == a else a
            out.append(geo.shaft_box(upper, lower))
    for l, x0, z0, x1, z1 in st.chambers:
        a, b = geo.cell_box((x0, z0, l)), geo.cell_box((x1, z1, l))
        out.append((a[0], a[1], a[2], b[3], b[4], b[5]))
    for m in v.mouths:
        c, d = m["cell"], m["dir"]
        out.append(geo.opening_box(c, (c[0] + d[0], c[1] + d[1], c[2]), 0))
    return out


def write_worldedit(S, cfg, origin, path):
    we = cfg["worldedit"]
    num = S["num"]
    lines = [f"# Vanta cave maze v2: WorldEdit checklist for the veins of stretch {num}",
             f"# Origin {origin} = the plan's lowest north-west corner (relative until set with --origin).",
             f"# Every edit is under {we['max_volume']:,} blocks with no side over {we['max_side']}.",
             "# The Hollow's regions and the tunnels from each mouth to its region are shaped by hand (see the plan).",
             "# Per vein: fill its box with rock, then carve the air.", ""]
    n = 0
    total = 0
    for v in S["veins"]:
        o = (origin[0] + v.x, origin[1] + v.y, origin[2] + v.z)
        chunks = v1.rock_chunks(v.geo, we["max_volume"], we["max_side"])
        boxes = v1.merge_boxes(vein_air_boxes(v), we["max_volume"], we["max_side"])
        boxes.sort(key=lambda b: (-b[4], b[0], b[2]))
        lines.append(f"## V{v.id} ({v.style}{', ' + ', '.join(v.tags) if v.tags else ''}): "
                     f"{len(chunks)} rock edits, {len(boxes)} carving edits")
        for b in chunks:
            n += 1
            lines += [f"[{n}] //pos1 {v1.fmt(b[:3], o)}", f"    //pos2 {v1.fmt(b[3:], o)}", f"    //set {we['rock_pattern']}"]
        for b in boxes:
            n += 1
            lines += [f"[{n}] //pos1 {v1.fmt(b[:3], o)}", f"    //pos2 {v1.fmt(b[3:], o)}", "    //set air"]
        lines.append("")
        total += len(chunks) + len(boxes)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return total


def describe_route(S):
    G, route, veins = S["G"], S["route"], {v.id: v for v in S["veins"]}
    regions = S["macro"]["regions"]
    lures = S["lures"]
    words = {1: "lit, inviting", 0: "plain", -1: "hidden, low"}
    out = []
    r0 = regions[G.region_of[("start",)]]["name"]
    out.append(f"Start in {r0} (the entrance). The reset trigger for the collapse is also in {r0}.")
    k = 0
    for i, n in enumerate(route[:-1]):
        nxt = route[i + 1]
        t = S["times"][i] / 60
        if n[0] == "mouth" and nxt[0] == "cell":
            k += 1
            v = veins[n[1]]
            reg = regions[v.mouths[n[2]]["region"]]["name"]
            cells = [c for c in route if c[0] == "cell" and c[1] == v.id]
            lc = len(v1.route_level_changes([c[2] for c in cells]))
            out.append(f"**{k}.** ({t:.1f} min) In {reg}, enter **V{v.id}** ({v.style}"
                       f"{', ' + ', '.join(v.tags) if v.tags else ''}) by its {words[lures.mouth[(v.id, n[2])]]} mouth. "
                       f"Inside: {len(cells)} cells, {lc} level changes.")
        elif n[0] == "cell" and nxt[0] == "mouth":
            v = veins[nxt[1]]
            m = v.mouths[nxt[2]]
            reg = regions[m["region"]]["name"]
            out.append(f"    Leave V{v.id} by exit x{nxt[2]} into {reg} "
                       f"({'a one-way drop' if m['one_way'] else 'two-way'}).")
        elif n[0] == "ledge" and nxt[0] == "ledge":
            out.append(f"    Drop off the ledge from {regions[G.region_of[n]]['name']} to {regions[G.region_of[nxt]]['name']}.")
    out.append(f"Finish in {regions[G.region_of[('finish',)]]['name']} after {S['times'][-1] / 60:.1f} min.")
    return out


def write_report(res, cfg, ranking, path):
    st = {k: res[k] for k in ("1", "2")}
    m = {k: st[k]["metrics"] for k in st}
    sp = cfg["speed"]

    def row(label, f):
        return f"| {label} | {f(m['1'])} | {f(m['2'])} |"

    lines = [f"# Vanta cave maze v2 (the Hollow and its veins): seed `{res['seed']}`", "",
             f"Times assume **sprint-jumping at {sp['run']} blocks a second**, climbing at {sp['climb']}, "
             f"{sp['junction_pause_s']} s to look around at each corridor junction, and walking across the Hollow "
             f"{sp['cavern_factor']}x the straight line. Targets for a player with a perfect memory: "
             f"{cfg['targets_hours']['1']} h (stretch 1), {cfg['targets_hours']['2']} h (stretch 2).", "",
             "| | Stretch 1 | Stretch 2 |", "|---|---|---|",
             row("Plan (blocks, x by z)", lambda x: f"{x['plan'][0]} x {x['plan'][1]}"),
             row("Regions of the Hollow", lambda x: x["regions"]),
             row("Veins (on the route)", lambda x: f"{x['veins']} ({x['route_veins']})"),
             row("Vein styles", lambda x: ", ".join(f"{n} {s}" for s, n in x["styles"].items())),
             row("Vein corridor cells", lambda x: f"{x['vein_cells']:,}"),
             row("One-way ledges", lambda x: x["ledges"]),
             row("Veins overlapping in the plan", lambda x: x["vein_overlaps"]),
             row("**Correct route** (knowing the way)", lambda x: f"{x['route_min']:.1f} min"),
             row("Decisions on the route (of which mislead)", lambda x: f"{x['route_decisions']} ({x['route_misleads']})"),
             row("**Perfect memory** (mapper bot)", lambda x: f"{x['mapper_h']:.1f} h"),
             row("**Realistic player** (explorer bot, forgets after "
                 f"{cfg['bots']['explorer_memory_min']} min)", lambda x: f"{x['explorer_h']:.1f} h"),
             row(f"Explorer finished within {cfg['bots']['cap_hours']} h", lambda x: f"{x['explorer_success']:.0%}"),
             row("Big wrong choices per mapper run (vein, exit, ledge)", lambda x: f"{x['big_wrong_per_run']:.0f}"),
             row("**Cost of a big wrong choice** (median / mean / worst)",
                 lambda x: f"{x['big_cost_median_min']:.0f} / {x['big_cost_mean_min']:.0f} / {x['big_cost_max_min']:.0f} min"),
             row("Wrong turns in corridors per mapper run", lambda x: f"{x['corr_wrong_per_run']:.0f}"),
             row("Cost of a corridor wrong turn (median / mean)",
                 lambda x: f"{x['corr_cost_median_min']:.1f} / {x['corr_cost_mean_min']:.1f} min"),
             "",
             "The cost of a wrong choice is the mapper's time from leaving the correct route until it is further "
             "along the route than where it left. It includes everything explored on the way, so it's what a "
             "careful player loses, not a player who already knows.", ""]
    lines += ["## The collapse", ""]
    for k in ("1", "2"):
        x = m[k]
        regions = st[k]["macro"]["regions"]
        chute = st[k]["macro"]["chute"]
        view = x["viewpoint"]
        lines.append(f"- **Stretch {k}:** V{x['collapse_vein']} collapses. On the correct route you enter it at "
                     f"{x['collapse_enter_frac']:.0%} of the route's time and leave it at "
                     f"{(x['collapse_exit_frac'] or 0):.0%}. From the reset trigger to its far exit takes "
                     f"{x['collapse_from_trigger_min']:.1f} min for a player who knows the way; a clock of "
                     f"**{math.ceil(x['collapse_clock_min'] * 2) / 2:.1f} min** ({cfg['collapse_clock_slack']}x) fits a "
                     f"learned route and not exploring. Nothing after it can be reached another way."
                     + (f" Viewpoint: {regions[view]['name']}, where the collapse zone should be visible early." if view is not None else "")
                     + (f" Chute: one-way from {regions[chute[0]]['name']} back to {regions[chute[1]]['name']}, near the trigger."
                        if chute else ""))
    lines += ["", "## Set pieces", ""]
    for k in ("1", "2"):
        for v in st[k]["veins"]:
            if v.tags:
                lines.append(f"- Stretch {k}, V{v.id} ({v.style}): {', '.join(v.tags)}"
                             f"{' (on the route, vein ' + str(v.route_index) + ')' if v.route_index else ' (off the route)'}.")
        look = [(v.id, kk) for v in st[k]["veins"] for kk, mm in enumerate(v.mouths) if mm.get("lookalike")]
        if look:
            lines.append(f"- Stretch {k}, lookalike landings (a wrong exit built to look like the correct one's landing): "
                         + ", ".join(f"V{a} x{b}" for a, b in look) + ".")
    for k in ("1", "2"):
        lines += ["", f"## Stretch {k} route", ""]
        lines += [f"- {s}" if not s.startswith("    ") else f"  - {s.strip()}" for s in describe_route(st[k])]
    for k in ("1", "2"):
        regions = st[k]["macro"]["regions"]
        lines += ["", f"## Stretch {k} veins", "", "| Vein | Style | Size (x, y, z) | Plan x, z, y | Cells | Mouths | Tags |",
                  "|---|---|---|---|---|---|---|"]
        for v in st[k]["veins"]:
            mouths = "; ".join(
                ("in " if mm["role"] == "entrance" else f"x{kk} ") + ("↓" if mm["one_way"] else "⇄") + regions[mm["region"]]["name"]
                for kk, mm in enumerate(v.mouths))
            lines.append(f"| V{v.id} | {v.style} | {v.size[0]} x {v.size[1]} x {v.size[2]} | {v.x}, {v.z}, {v.y} | "
                         f"{len(v.st.cells)} | {mouths} | {', '.join(v.tags)} |")
    lines += ["", f"WorldEdit checklists: stretch 1 {res['we']['1']:,} edits, stretch 2 {res['we']['2']:,} edits "
                  "(veins only; the Hollow is shaped by hand).", "",
              "## Candidates tried", "", "| Seed | Score | Mapper h (1 / 2) | Explorer h (1 / 2) | Big wrong choice, median min (1 / 2) |",
              "|---|---|---|---|---|"]
    for seed, sc, mm in ranking:
        lines.append(f"| `{seed}` | {sc:.2f} | {mm['1']['mapper_h']:.1f} / {mm['2']['mapper_h']:.1f} | "
                     f"{mm['1']['explorer_h']:.1f} / {mm['2']['explorer_h']:.1f} | "
                     f"{mm['1']['big_cost_median_min']:.0f} / {mm['2']['big_cost_median_min']:.0f} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_layout(res, path):
    def stretch(S):
        G = S["G"]
        return {
            "regions": S["macro"]["regions"],
            "route_regions": S["macro"]["route"],
            "ledges": S["macro"]["ledges"], "chute": S["macro"]["chute"],
            "points": {"start": G.pos[("start",)], "finish": G.pos[("finish",)], "trigger": G.pos[("trigger",)]},
            "veins": [{
                "id": v.id, "style": v.style, "tags": v.tags, "route_index": v.route_index,
                "plan": [v.x, v.y, v.z], "size": list(v.size),
                "mouths": [{**{k: (list(x) if isinstance(x, tuple) else x) for k, x in m.items()},
                            "lure": S["lures"].mouth[(v.id, k)]} for k, m in enumerate(v.mouths)],
                "cells": [list(c) for c in sorted(v.st.cells)],
                "edges": [{"a": list(a), "b": list(b), **{k: (list(x) if isinstance(x, tuple) else x) for k, x in e.items()}}
                          for (a, b), e in sorted(v.st.edges.items())],
            } for v in S["veins"]],
            "route": [list(n) if n[0] != "cell" else ["cell", n[1], list(n[2])] for n in S["route"]],
            "metrics": S["metrics"],
        }

    data = {"seed": res["seed"], "config": res["cfg"], "stretches": {k: stretch(res[k]) for k in ("1", "2")}}
    path.write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Generate the Vanta cave maze v2 (the Hollow and its veins).")
    ap.add_argument("--config", type=Path, default=HERE / "config_v2.json")
    ap.add_argument("--origin", default="0,0,0", help="World x,y,z of the plan's lowest north-west corner.")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    args = ap.parse_args()
    cfg = DEFAULTS
    if args.config.exists():
        cfg = merge(DEFAULTS, json.loads(args.config.read_text(encoding="utf-8")))
    origin = tuple(int(v) for v in args.origin.split(","))
    best, ranking = None, []
    for i in range(cfg["candidates"]):
        seed = f"{cfg['seed']}-{i + 1}"
        try:
            res = {"seed": seed, "1": generate_stretch(1, cfg, seed), "2": generate_stretch(2, cfg, seed)}
        except ValueError as err:
            print(f"{seed}: skipped ({err})")
            continue
        m = {k: res[k]["metrics"] for k in ("1", "2")}
        sc = score(m, cfg)
        ranking.append((seed, sc, m))
        print(f"{seed}: score {sc:.2f} | route {m['1']['route_min']:.1f}/{m['2']['route_min']:.1f} min | "
              f"mapper {m['1']['mapper_h']:.1f}/{m['2']['mapper_h']:.1f} h | "
              f"explorer {m['1']['explorer_h']:.1f}/{m['2']['explorer_h']:.1f} h "
              f"({m['1']['explorer_success']:.0%}/{m['2']['explorer_success']:.0%}) | "
              f"big wrong choice {m['1']['big_cost_median_min']:.0f}/{m['2']['big_cost_median_min']:.0f} min | "
              f"plan {m['1']['plan']}/{m['2']['plan']} | overlaps {m['1']['vein_overlaps']}/{m['2']['vein_overlaps']}",
              flush=True)
        if best is None or sc > best[0]:
            best = (sc, res)
    if best is None:
        raise SystemExit("No valid candidate.")
    res = best[1]
    res["cfg"] = cfg
    outdir = args.out / f"v2-{res['seed']}"
    outdir.mkdir(parents=True, exist_ok=True)
    res["we"] = {}
    for k in ("1", "2"):
        S = res[k]
        S["hollow_height"] = cfg["hollow_height"]
        write_plan(S, outdir, res["seed"])
        write_vein_svgs(S, outdir)
        res["we"][k] = write_worldedit(S, cfg, origin, outdir / f"worldedit_stretch{k}.txt")
    write_layout(res, outdir / "layout.json")
    import make_viewer  # the interactive 3D viewer (viewer.html)
    make_viewer.write_viewer(res, outdir / "viewer.html")
    import make_datapack  # the Minecraft preview (vanta_preview.zip)
    make_datapack.write_pack(res, outdir / "vanta_preview.zip")
    ranking.sort(key=lambda r: -r[1])
    write_report(res, cfg, ranking, outdir / "report.md")
    print(f"Kept {res['seed']}. Output in {outdir}")


if __name__ == "__main__":
    main()
