"""Vanta maze generator, v1: the cave map (maze stretches 1 and 2).

Plain Python 3 (standard library only). Run:  py vanta_maze.py [--config config.json] [--origin X,Y,Z]

What it does
- A 3D lattice of roomy corridor cells (default 5 wide x 5 tall, 3 blocks of rock between
  corridors, 4 blocks of rock between levels). Level 0 is the top; the maze goes down.
- Rock "pillars" are knocked out of the lattice so each level has its own outline.
- The lattice is split into stretch 1 and stretch 2. They interleave in 3D, and the only link
  between them is the key gate at finish A. Stretch 1 runs from the entrance (top level, outer
  edge) to finish A (near the middle, so the maze can't be solved by following one wall).
  Stretch 2 runs from A to finish B (outer edge, as low as possible), where a passage leads on
  to the glass cavern (a separate maze).
- Each stretch is carved as a random spanning tree, plus loops, plus one-way drops. Every cell
  is reachable from the stretch's start, and the finish is reachable from every cell, so a
  player can never get permanently stuck.
- Every passage gets a "lure" (+1 inviting: wide and lit; 0 normal; -1 a squeeze: 3x3).
  Junctions on the solution path are set up per the design doc: early stretch 1 is mostly
  honest (it trains "the inviting way is right"), late stretch 1 is mixed, stretch 2 mostly
  betrays the habit.
- Simulated players measure difficulty: an instinct bot (follows lures, short memory), a mapper
  bot (perfect memory, explores the most inviting unexplored way first), right- and left-hand
  wall followers, and a random walker. Several candidate seeds are generated and the hardest
  valid one is kept.
- Output (in out/<seed>/): one SVG per level (and one with the solution drawn on it), a WorldEdit
  checklist that fills the rock in chunks and carves the air in boxes (each under the user's
  limits: 64,000 blocks, side 100), layout.json, and report.md.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import random
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent

DEFAULTS = {
    "seed": "vanta",
    "candidates": 8,
    "grid": {"nx": 20, "nz": 20, "levels": 4},
    "cell": {"width": 5, "height": 5, "wall": 3, "floor_rock": 4},
    "squeeze": {"width": 3, "height": 3},
    "pillar_share": 0.12,
    "stretch1_share": 0.5,
    "a_border_margin": 4,
    "vertical_bias": 0.9,
    "spine_length": {"1": 90, "2": 110},
    "min_route_share": 0.85,
    "spine_vertical_detour": 0.08,
    "vertical_step_cost": 10,
    "max_route_level_changes": 10,
    "chambers": {"1": 8, "2": 10, "sizes": [[2, 2], [3, 2], [2, 3], [3, 3]]},
    "loops_percent": {"1": 8, "2": 10},
    "extra_drops": {"1": 6, "2": 10},
    "tree_drop_chance": 0.35,
    "mislead": {"stretch1_early": 0.25, "stretch1_late": 0.6, "stretch2": 0.75, "early_fraction": 0.4},
    "offpath_lure": {"plus": 0.25, "minus": 0.2},
    "windows": 8,
    "bots": {"explorer_runs": 12, "explorer_memory": 800, "mapper_runs": 12, "random_runs": 3, "cap_per_cell": 40},
    "worldedit": {"max_volume": 64000, "max_side": 100,
                  "rock_pattern": "30%deepslate,20%cobbled_deepslate,15%tuff,15%blackstone,10%basalt,10%smooth_basalt"},
}

HORIZ = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # N, E, S, W  (z grows to the south)


def merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = merge(base[k], v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return out


# --------------------------------------------------------------------------- lattice

def lattice_neighbors(c, cells):
    x, z, l = c
    for dx, dz in HORIZ:
        n = (x + dx, z + dz, l)
        if n in cells:
            yield n
    for dl in (-1, 1):
        n = (x, z, l + dl)
        if n in cells:
            yield n


def is_connected(cells):
    if not cells:
        return False
    start = next(iter(cells))
    seen = {start}
    q = deque([start])
    while q:
        c = q.popleft()
        for n in lattice_neighbors(c, cells):
            if n not in seen:
                seen.add(n)
                q.append(n)
    return len(seen) == len(cells)


def build_lattice(cfg, rng):
    g = cfg["grid"]
    cells = {(x, z, l) for x in range(g["nx"]) for z in range(g["nz"]) for l in range(g["levels"])}
    target = int(len(cells) * cfg["pillar_share"])
    removed = 0
    tries = 0
    ordered = sorted(cells)
    while removed < target and tries < 2000:
        tries += 1
        seed = rng.choice(ordered)
        if seed not in cells:
            continue
        blob = {seed}
        frontier = [seed]
        size = rng.randint(2, 6)
        while frontier and len(blob) < size:
            x, z, l = frontier.pop(rng.randrange(len(frontier)))
            for dx, dz in HORIZ:
                n = (x + dx, z + dz, l)
                if n in cells and n not in blob and len(blob) < size:
                    blob.add(n)
                    frontier.append(n)
        rest = cells - blob
        if is_connected(rest):
            cells = rest
            removed += len(blob)
    return cells


def on_border(c, g):
    x, z, _ = c
    return x == 0 or z == 0 or x == g["nx"] - 1 or z == g["nz"] - 1


def outward_dir(c, g):
    x, z, _ = c
    if z == 0:
        return (0, -1)
    if x == g["nx"] - 1:
        return (1, 0)
    if z == g["nz"] - 1:
        return (0, 1)
    return (-1, 0)


def border_distance(c, g):
    x, z, _ = c
    return min(x, z, g["nx"] - 1 - x, g["nz"] - 1 - z)


def random_path(cells, start, goal, rng, avoid=(), vertical_cost=0):
    """Dijkstra with random edge weights: a winding but sensible path."""
    dist = {start: 0.0}
    prev = {}
    heap = [(0.0, start)]
    while heap:
        d, c = heapq.heappop(heap)
        if c == goal:
            break
        if d > dist[c]:
            continue
        for n in lattice_neighbors(c, cells):
            if n in avoid:
                continue
            nd = d + 1 + rng.random() * 6 + (vertical_cost if n[2] != c[2] else 0)
            if nd < dist.get(n, math.inf):
                dist[n] = nd
                prev[n] = c
                heapq.heappush(heap, (nd, n))
    if goal not in dist:
        return None
    path = [goal]
    while path[-1] != start:
        path.append(prev[path[-1]])
    return path[::-1]


def inflate_path(path, cells, target, rng, blocked=(), vertical_share=0.0):
    """Lengthen a path with detours until it has `target` cells (or no detour fits).

    A detour swaps one step u->v for u->u2->v2->v, where u2 and v2 sit side by side next to
    u and v (same level or the level above/below). It keeps the path simple and connected.
    """
    path = list(path)
    used = set(path) | set(blocked)
    stuck = 0
    while len(path) < target and stuck < 400:
        i = rng.randrange(len(path) - 1)
        u, v = path[i], path[i + 1]
        step = tuple(b - a for a, b in zip(u, v))
        sides = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        sides = [d for d in sides if all(d[k] == 0 or step[k] == 0 for k in range(3))]
        # Mostly sideways detours: a route that keeps changing level is confusing, not clever.
        sides = [d for d in sides if d[2] == 0 or rng.random() < vertical_share]
        rng.shuffle(sides)
        done = False
        for d in sides:
            u2 = (u[0] + d[0], u[1] + d[1], u[2] + d[2])
            v2 = (v[0] + d[0], v[1] + d[1], v[2] + d[2])
            if u2 in cells and v2 in cells and u2 not in used and v2 not in used:
                path[i + 1:i + 1] = [u2, v2]
                used |= {u2, v2}
                done = True
                break
        stuck = 0 if done else stuck + 1
    return path


def partition(cells, cfg, rng):
    g = cfg["grid"]
    levels = g["levels"]
    tops = sorted(c for c in cells if c[2] == 0 and on_border(c, g))
    entrance = rng.choice(tops)
    mid_levels = range(1, levels - 1) if levels >= 3 else range(levels)
    margin = cfg["a_border_margin"]
    a_options = sorted(c for c in cells if c[2] in mid_levels and border_distance(c, g) >= margin)
    if not a_options:
        raise ValueError("No cell for finish A away from the border; lower a_border_margin.")
    finish_a = rng.choice(a_options)
    a2_options = sorted(n for n in lattice_neighbors(finish_a, cells) if n[2] == finish_a[2])
    if not a2_options:
        raise ValueError("Finish A has no horizontal neighbour.")
    a2 = rng.choice(a2_options)
    # Finish B: on the outer edge, on the lowest level, far from the entrance.
    b_options = sorted(c for c in cells if on_border(c, g) and c[2] == levels - 1)
    finish_b = max(b_options, key=lambda c: (abs(c[0] - entrance[0]) + abs(c[1] - entrance[1]), rng.random()))
    vc = cfg["vertical_step_cost"]
    vs = cfg["spine_vertical_detour"]
    path = random_path(cells, entrance, finish_a, rng, avoid={a2, finish_b}, vertical_cost=vc)
    if path is None:
        raise ValueError("No path from the entrance to finish A.")
    spine1 = inflate_path(path, cells, cfg["spine_length"]["1"], rng, blocked={a2, finish_b}, vertical_share=vs)
    path2 = random_path(cells - set(spine1), a2, finish_b, rng, vertical_cost=vc)
    if path2 is None:
        raise ValueError("No path from A to finish B around stretch 1's route.")
    spine2 = inflate_path(path2, cells, cfg["spine_length"]["2"], rng, blocked=set(spine1), vertical_share=vs)
    owner = {c: 1 for c in spine1}
    owner.update({c: 2 for c in spine2})
    total = len(cells)
    target = {1: total * cfg["stretch1_share"], 2: total * (1 - cfg["stretch1_share"])}
    frontier = {1: [], 2: []}
    for c, r in owner.items():
        frontier[r].extend(n for n in lattice_neighbors(c, cells) if n not in owner)
    size = {1: len(spine1), 2: len(spine2)}
    while len(owner) < total:
        live = [r for r in (1, 2) if frontier[r]]
        if not live:
            break
        r = min(live, key=lambda k: size[k] / target[k])
        fr = frontier[r]
        c = fr.pop(rng.randrange(len(fr)))
        if c in owner:
            continue
        owner[c] = r
        size[r] += 1
        fr.extend(n for n in lattice_neighbors(c, cells) if n not in owner)
    if len(owner) != total:
        raise ValueError("Partition did not cover every cell.")
    s2 = {c for c, r in owner.items() if r == 2}
    s1 = {c for c, r in owner.items() if r == 1}
    if not (is_connected(s1) and is_connected(s2)):
        raise ValueError("A stretch is disconnected.")
    return {"s1": s1, "s2": s2, "entrance": entrance, "A": finish_a, "A2": a2, "B": finish_b,
            "spine1": spine1, "spine2": spine2}


def bfs_dist_undirected(cells, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        c = q.popleft()
        for n in lattice_neighbors(c, cells):
            if n not in dist:
                dist[n] = dist[c] + 1
                q.append(n)
    return dist


# --------------------------------------------------------------------------- carving

def ekey(a, b):
    return (a, b) if a < b else (b, a)


class Stretch:
    """One stretch's carved passages and its directed movement graph."""

    def __init__(self, number, cells, start, finish):
        self.number = number
        self.cells = cells
        self.start = start
        self.finish = finish
        self.edges = {}  # ekey -> {"kind": pass|shaft|drop, "lure": int, "down_from": cell (drops)}
        self.chambers = []  # (level, x0, z0, x1, z1): rooms where the walls between cells are gone

    def adjacency(self):
        adj = defaultdict(list)
        for (a, b), e in self.edges.items():
            if e["kind"] == "drop":
                upper = e["down_from"]
                lower = b if upper == a else a
                adj[upper].append((lower, (a, b)))
            else:
                adj[a].append((b, (a, b)))
                adj[b].append((a, (a, b)))
        for c in adj:
            adj[c].sort()
        return adj

    def reach_ok(self, adj=None):
        adj = adj or self.adjacency()
        fwd = {self.start}
        q = deque([self.start])
        while q:
            c = q.popleft()
            for n, _ in adj.get(c, ()):
                if n not in fwd:
                    fwd.add(n)
                    q.append(n)
        rev = defaultdict(list)
        for c, outs in adj.items():
            for n, _ in outs:
                rev[n].append(c)
        back = {self.finish}
        q = deque([self.finish])
        while q:
            c = q.popleft()
            for p in rev.get(c, ()):
                if p not in back:
                    back.add(p)
                    q.append(p)
        return fwd == self.cells and back == self.cells


def carve(st, cfg, rng, spine):
    cells = st.cells
    cand = []
    for c in sorted(cells):
        for n in lattice_neighbors(c, cells):
            if c < n:
                vertical = c[2] != n[2]
                cand.append((rng.random() + (cfg["vertical_bias"] if vertical else 0.0), c, n))
    cand.sort()
    parent = {c: c for c in cells}

    def find(c):
        while parent[c] != c:
            parent[c] = parent[parent[c]]
            c = parent[c]
        return c

    tree, rest = [], []
    for a, b in zip(spine, spine[1:]):
        parent[find(a)] = find(b)
        tree.append((a, b))
        st.edges[ekey(a, b)] = {"kind": "shaft" if a[2] != b[2] else "pass", "lure": 0}
    floor = math.ceil((len(spine) - 1) * cfg["min_route_share"])

    def keeps_route_long():
        p = shortest_path(st.adjacency(), st.start, st.finish)
        return p is not None and len(p) - 1 >= floor

    # Chambers: small rooms (2x2 to 3x3 cells) with the inner walls removed.
    key = str(st.number)
    in_chamber = set()
    ordered = sorted(cells)
    tries = 0
    while len(st.chambers) < cfg["chambers"][key] and tries < 300:
        tries += 1
        w, d = rng.choice(cfg["chambers"]["sizes"])
        x0, z0, l = rng.choice(ordered)
        room = [(x, z, l) for x in range(x0, x0 + w) for z in range(z0, z0 + d)]
        if any(c not in cells or c in in_chamber for c in room):
            continue
        new = [ekey(a, b) for a in room for b in room if a < b and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1]
        added = [k for k in new if k not in st.edges]
        for k in added:
            st.edges[k] = {"kind": "pass", "lure": 0, "chamber": True}
        if not keeps_route_long():
            for k in added:
                del st.edges[k]
            continue
        for a, b in new:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
        in_chamber.update(room)
        st.chambers.append((l, x0, z0, x0 + w - 1, z0 + d - 1))
    for _, a, b in cand:
        if ekey(a, b) in st.edges:
            continue
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            tree.append((a, b))
        else:
            rest.append((a, b))
    for a, b in tree:
        st.edges.setdefault(ekey(a, b), {"kind": "shaft" if a[2] != b[2] else "pass", "lure": 0})
    horiz_rest = [e for e in rest if e[0][2] == e[1][2]]
    vert_rest = [e for e in rest if e[0][2] != e[1][2]]
    n_loops = round(len(tree) * cfg["loops_percent"][key] / 100)
    rng.shuffle(horiz_rest)
    added = 0
    for a, b in horiz_rest:
        if added >= n_loops:
            break
        st.edges[ekey(a, b)] = {"kind": "pass", "lure": 0, "loop": True}
        if keeps_route_long():
            added += 1
        else:
            del st.edges[ekey(a, b)]
    rng.shuffle(vert_rest)
    added = 0
    for a, b in vert_rest:
        if added >= cfg["extra_drops"][key]:
            break
        upper = a if a[2] < b[2] else b
        st.edges[ekey(a, b)] = {"kind": "drop", "lure": 0, "down_from": upper}
        if keeps_route_long():
            added += 1
        else:
            del st.edges[ekey(a, b)]
    # Turn some climbable shafts into one-way drops, if nobody can get stuck.
    shafts = sorted(k for k, e in st.edges.items() if e["kind"] == "shaft")
    rng.shuffle(shafts)
    for k in shafts:
        if rng.random() >= cfg["tree_drop_chance"]:
            continue
        a, b = k
        upper = a if a[2] < b[2] else b
        st.edges[k] = {"kind": "drop", "lure": 0, "down_from": upper}
        if not st.reach_ok():
            st.edges[k] = {"kind": "shaft", "lure": 0}
    if not st.reach_ok():
        raise ValueError(f"Stretch {st.number}: reachability failed after carving.")


def shortest_path(adj, start, finish):
    prev = {start: None}
    q = deque([start])
    while q:
        c = q.popleft()
        if c == finish:
            break
        for n, _ in adj.get(c, ()):
            if n not in prev:
                prev[n] = c
                q.append(n)
    if finish not in prev:
        return None
    path = [finish]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    return path[::-1]


def assign_lures(st, cfg, rng):
    adj = st.adjacency()
    m = cfg["mislead"]
    plus, minus = cfg["offpath_lure"]["plus"], cfg["offpath_lure"]["minus"]
    for e in st.edges.values():
        r = rng.random()
        e["lure"] = 1 if r < plus else (-1 if r < plus + minus else 0)
    path = shortest_path(adj, st.start, st.finish)
    junctions = []
    fixed = set()
    for i in range(len(path) - 1):
        c, nxt = path[i], path[i + 1]
        came = path[i - 1] if i else None
        exits = [(n, k) for n, k in adj[c] if n != came]
        if len(exits) < 2:
            continue
        if st.number == 1:
            p = m["stretch1_early"] if i < m["early_fraction"] * len(path) else m["stretch1_late"]
        else:
            p = m["stretch2"]
        mislead = rng.random() < p
        right = next(k for n, k in exits if n == nxt)
        wrong = [k for n, k in exits if n != nxt and k not in fixed]
        if right not in fixed:
            st.edges[right]["lure"] = -1 if mislead else 1
            fixed.add(right)
        rng.shuffle(wrong)
        for j, k in enumerate(wrong):
            if mislead:
                st.edges[k]["lure"] = 1 if j == 0 else rng.choice((0, 1))
            else:
                st.edges[k]["lure"] = rng.choice((0, -1))
            fixed.add(k)
        honest = st.edges[right]["lure"] >= max([st.edges[k]["lure"] for n, k in exits if n != nxt] or [-9])
        junctions.append({"cell": c, "index": i, "mislead": not honest})
    return path, junctions


# --------------------------------------------------------------------------- bots

def bot_explorer(adj, lure, start, finish, rng, cap, memory):
    """A realistic player: a mapper whose memory fades.

    It remembers the passages it used in the last `memory` steps. Where a way it doesn't
    remember leads on, it takes one, leaning toward inviting passages (the lure biases the
    choice but doesn't decide it, so squeezes get tried sometimes). Where every way is
    remembered, it heads back to the nearest remembered place with an untried way. If it
    remembers none, it wanders."""
    used = {}  # (cell, next) -> step it was last used
    cur, steps = start, 0

    def fresh(c, n):
        t = used.get((c, n))
        return t is None or steps - t > memory

    while cur != finish and steps < cap:
        new = [o for o in adj[cur] if fresh(cur, o[0])]
        if new:
            o = max(new, key=lambda o: 0.6 * lure[o[1]] + rng.random() * 1.5)
            used[(cur, o[0])] = steps
            cur = o[0]
            steps += 1
            continue
        prev = {cur: None}
        q = deque([cur])
        goal = None
        while q and goal is None:
            c = q.popleft()
            for n, _ in adj[c]:
                if not fresh(c, n) and n not in prev:
                    prev[n] = c
                    if any(fresh(n, m) for m, _ in adj[n]):
                        goal = n
                        break
                    q.append(n)
        if goal is None:
            nxt = rng.choice(adj[cur])[0]
            used[(cur, nxt)] = steps
            cur = nxt
            steps += 1
            continue
        path = [goal]
        while prev[path[-1]] is not None:
            path.append(prev[path[-1]])
        for c, n in zip(path[::-1], path[-2::-1]):
            used[(c, n)] = steps
            steps += 1
        cur = goal
    return steps, cur == finish


def bot_mapper(adj, lure, start, finish, rng, cap):
    tried = set()
    visited = {start}
    known = defaultdict(set)
    cur, steps = start, 0
    while cur != finish and steps < cap:
        new = [o for o in adj[cur] if (cur, o[0]) not in tried]
        if new:
            o = max(new, key=lambda o: ((o[0] not in visited), lure[o[1]] + rng.random() * 0.9))
            tried.add((cur, o[0]))
            known[cur].add(o[0])
            cur = o[0]
            visited.add(cur)
            steps += 1
            continue
        # Walk (over passages it has used) to the nearest place with an untried way.
        prev = {cur: None}
        q = deque([cur])
        goal = None
        while q:
            c = q.popleft()
            if any((c, n) not in tried for n, _ in adj[c]):
                goal = c
                break
            for n in known[c]:
                if n not in prev:
                    prev[n] = c
                    q.append(n)
        if goal is None:
            break
        path = [goal]
        while prev[path[-1]] is not None:
            path.append(prev[path[-1]])
        steps += len(path) - 1
        cur = goal
    return steps, cur == finish


def bot_wall(adj, start, finish, hand, cap):
    heading = (0, 1)
    cur, steps = start, 0
    while cur != finish and steps < cap:
        outs = {n for n, _ in adj[cur]}
        x, z, l = cur
        dx, dz = heading
        right, left = (-dz, dx), (dz, -dx)
        turns = [right, heading, left] if hand == "right" else [left, heading, right]
        moved = False
        for d in turns:
            n = (x + d[0], z + d[1], l)
            if n in outs:
                cur, heading, moved = n, d, True
                break
        if not moved:
            for n in ((x, z, l + 1), (x, z, l - 1)):
                if n in outs:
                    cur, moved = n, True
                    break
        if not moved:
            back = (-dx, -dz)
            n = (x + back[0], z + back[1], l)
            if n in outs:
                cur, heading = n, back
            elif outs:
                cur = sorted(outs)[0]
            else:
                break
        steps += 1
    return steps, cur == finish


def bot_random(adj, start, finish, rng, cap):
    cur, steps = start, 0
    while cur != finish and steps < cap:
        cur = rng.choice(adj[cur])[0]
        steps += 1
    return steps, cur == finish


def measure(st, cfg, rng):
    adj = st.adjacency()
    lure = {k: e["lure"] for k, e in st.edges.items()}
    b = cfg["bots"]
    cap = b["cap_per_cell"] * len(st.cells)
    path = shortest_path(adj, st.start, st.finish)
    ins = [bot_explorer(adj, lure, st.start, st.finish, rng, cap, b["explorer_memory"]) for _ in range(b["explorer_runs"])]
    mapr = [bot_mapper(adj, lure, st.start, st.finish, rng, cap) for _ in range(b["mapper_runs"])]
    rnd = [bot_random(adj, st.start, st.finish, rng, cap) for _ in range(b["random_runs"])]
    wr = bot_wall(adj, st.start, st.finish, "right", cap)
    wl = bot_wall(adj, st.start, st.finish, "left", cap)
    undirected = defaultdict(set)
    for a, c in st.edges:
        undirected[a].add(c)
        undirected[c].add(a)
    kinds = defaultdict(int)
    for e in st.edges.values():
        kinds[e["kind"]] += 1
    short = len(path) - 1

    def avg(runs):
        return sum(s for s, _ in runs) / len(runs)

    return {
        "cells": len(st.cells),
        "shortest_cells": short,
        "dead_ends": sum(1 for c in st.cells if len(undirected[c]) == 1 and c not in (st.start, st.finish)),
        "junctions": sum(1 for c in st.cells if len(undirected[c]) >= 3),
        "passages": kinds["pass"],
        "loops": sum(1 for e in st.edges.values() if e.get("loop")),
        "chambers": len(st.chambers),
        "route_level_changes": len(route_level_changes(path)),
        "shafts": kinds["shaft"],
        "drops": kinds["drop"],
        "explorer_steps": avg(ins),
        "explorer_success": sum(ok for _, ok in ins) / len(ins),
        "mapper_steps": avg(mapr),
        "random_steps": avg(rnd),
        "random_success": sum(ok for _, ok in rnd) / len(rnd),
        "wall_right": wr[1],
        "wall_left": wl[1],
        "cap": cap,
        "mapper_ratio": avg(mapr) / max(short, 1),
        "explorer_ratio": avg(ins) / max(short, 1),
    }


# --------------------------------------------------------------------------- geometry

class Geometry:
    def __init__(self, cfg):
        c = cfg["cell"]
        g = cfg["grid"]
        self.w, self.h, self.wall, self.rock = c["width"], c["height"], c["wall"], c["floor_rock"]
        self.pitch = self.w + self.wall
        self.vpitch = self.h + self.rock
        self.levels = g["levels"]
        self.size_x = self.wall + g["nx"] * self.pitch
        self.size_z = self.wall + g["nz"] * self.pitch
        self.size_y = self.rock + self.levels * self.vpitch
        self.sq = cfg["squeeze"]

    def cell_box(self, c):
        x, z, l = c
        x0 = self.wall + x * self.pitch
        z0 = self.wall + z * self.pitch
        y0 = self.rock + (self.levels - 1 - l) * self.vpitch
        return (x0, y0, z0, x0 + self.w - 1, y0 + self.h - 1, z0 + self.w - 1)

    def opening_box(self, a, b, lure):
        """Air through the wall between two horizontally adjacent cells (or out of the maze)."""
        ax0, ay0, az0, ax1, ay1, az1 = self.cell_box(a)
        if lure < 0:
            sw, sh = self.sq["width"], self.sq["height"]
        else:
            sw, sh = self.w, self.h
        off = (self.w - sw) // 2
        dx, dz = b[0] - a[0], b[1] - a[1]
        if dx:
            xs = (ax1 + 1, ax1 + self.wall) if dx > 0 else (ax0 - self.wall, ax0 - 1)
            return (xs[0], ay0, az0 + off, xs[1], ay0 + sh - 1, az0 + off + sw - 1)
        zs = (az1 + 1, az1 + self.wall) if dz > 0 else (az0 - self.wall, az0 - 1)
        return (ax0 + off, ay0, zs[0], ax0 + off + sw - 1, ay0 + sh - 1, zs[1])

    def shaft_box(self, upper, lower):
        """A 3x3 hole through the rock between two stacked cells."""
        ux0, uy0, uz0, *_ = self.cell_box(upper)
        lx0, ly0, lz0, lx1, ly1, lz1 = self.cell_box(lower)
        off = (self.w - 3) // 2
        return (ux0 + off, ly1 + 1, uz0 + off, ux0 + off + 2, uy0 - 1, uz0 + off + 2)


def merge_boxes(boxes, max_vol, max_side):
    def vol(b):
        return (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1)

    def ok(b):
        return vol(b) <= max_vol and max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) + 1 <= max_side

    def merge_axis(boxes, axis):
        lo, hi = axis, axis + 3
        others = [i for i in range(3) if i != axis]
        groups = defaultdict(list)
        for b in boxes:
            groups[tuple((b[i], b[i + 3]) for i in others)].append(b)
        out = []
        for grp in groups.values():
            grp.sort(key=lambda b: b[lo])
            cur = list(grp[0])
            for b in grp[1:]:
                trial = list(cur)
                trial[hi] = b[hi]
                if b[lo] <= cur[hi] + 1 and ok(trial):
                    cur[hi] = max(cur[hi], b[hi])
                else:
                    out.append(tuple(cur))
                    cur = list(b)
            out.append(tuple(cur))
        return out

    boxes = list(dict.fromkeys(boxes))
    for axis in (0, 2, 0, 2):
        boxes = merge_axis(boxes, axis)
    return boxes


def split_axis(length, max_side):
    """Split a length into near-equal parts no longer than max_side."""
    parts = math.ceil(length / max_side)
    base, extra = divmod(length, parts)
    out, start = [], 0
    for i in range(parts):
        n = base + (1 if i < extra else 0)
        out.append((start, start + n - 1))
        start += n
    return out


def rock_chunks(geo, max_vol, max_side):
    best = None
    for px in range(1, 40):
        for pz in range(1, 40):
            sx = math.ceil(geo.size_x / px)
            sz = math.ceil(geo.size_z / pz)
            if sx > max_side or sz > max_side:
                continue
            sy = min(max_side, max_vol // (sx * sz))
            if sy < 1:
                continue
            py = math.ceil(geo.size_y / sy)
            count = px * pz * py
            if best is None or count < best[0]:
                best = (count, px, pz, py)
    _, px, pz, py = best
    xs = split_axis(geo.size_x, math.ceil(geo.size_x / px))
    zs = split_axis(geo.size_z, math.ceil(geo.size_z / pz))
    ys = split_axis(geo.size_y, math.ceil(geo.size_y / py))
    return [(x[0], y[0], z[0], x[1], y[1], z[1]) for y in ys for x in xs for z in zs]


# --------------------------------------------------------------------------- one candidate

def generate(cfg, seed):
    rng = random.Random(seed)
    g = cfg["grid"]
    cells = build_lattice(cfg, rng)
    part = partition(cells, cfg, rng)
    s1 = Stretch(1, part["s1"], part["entrance"], part["A"])
    s2 = Stretch(2, part["s2"], part["A2"], part["B"])
    carve(s1, cfg, rng, part["spine1"])
    carve(s2, cfg, rng, part["spine2"])
    paths, junctions = {}, {}
    for st in (s1, s2):
        paths[st.number], junctions[st.number] = assign_lures(st, cfg, rng)
    # Windows: cracks in the rock between the two stretches (visual only, never passable).
    boundary = sorted(
        ekey(a, b)
        for a in part["s1"]
        for b in lattice_neighbors(a, part["s2"])
        if a[2] == b[2] and ekey(a, b) != ekey(part["A"], part["A2"])
    )
    windows = rng.sample(boundary, min(cfg["windows"], len(boundary)))
    metrics = {st.number: measure(st, cfg, random.Random(f"{seed}:bots:{st.number}")) for st in (s1, s2)}
    return {
        "seed": seed, "cells": cells, "part": part, "stretches": (s1, s2),
        "paths": paths, "junctions": junctions, "windows": windows, "metrics": metrics,
    }


def score(m, cfg=DEFAULTS):
    """Cells a careful player (mapper) and a realistic player (explorer) walk before finishing."""
    s = 0.0
    for k in (1, 2):
        s += m[k]["mapper_steps"] + 0.5 * m[k]["explorer_steps"]
    if m[1]["wall_right"] or m[1]["wall_left"]:
        s *= 0.25
    # Hard but fair: a realistic player has to be able to finish. A stretch that the explorer
    # bot rarely finishes usually hides a trap (an obscure one-way region), which the Board
    # would see as frustration rather than difficulty.
    if min(m[1]["explorer_success"], m[2]["explorer_success"]) < 0.8:
        s *= 0.1
    # A route that keeps switching levels is hard to follow on the map and feels arbitrary.
    if max(m[1]["route_level_changes"], m[2]["route_level_changes"]) > cfg["max_route_level_changes"]:
        s *= 0.1
    return s


# --------------------------------------------------------------------------- output

def air_boxes(res, geo):
    """Every air box to carve, tagged by what it is."""
    out = []
    part = res["part"]
    g_cfg = res["cfg"]["grid"]
    for st in res["stretches"]:
        for c in sorted(st.cells):
            out.append(("cell", st.number, c, geo.cell_box(c)))
        for (a, b), e in sorted(st.edges.items()):
            if a[2] == b[2]:
                out.append(("opening", st.number, (a, b), geo.opening_box(a, b, e["lure"])))
            else:
                upper = a if a[2] < b[2] else b
                lower = b if upper == a else a
                out.append((e["kind"], st.number, (a, b), geo.shaft_box(upper, lower)))
        for l, x0, z0, x1, z1 in st.chambers:
            a, b = geo.cell_box((x0, z0, l)), geo.cell_box((x1, z1, l))
            out.append(("chamber", st.number, (x0, z0, l), (a[0], a[1], a[2], b[3], b[4], b[5])))
    gate = (part["A"], part["A2"])
    out.append(("gate", 0, gate, geo.opening_box(part["A"], part["A2"], 0)))
    for name in ("entrance", "B"):
        c = part[name]
        d = outward_dir(c, g_cfg)
        outside = (c[0] + d[0], c[1] + d[1], c[2])
        out.append((name, 0, (c, outside), geo.opening_box(c, outside, 0)))
    return out


def fmt(p, origin):
    return f"{p[0] + origin[0]},{p[1] + origin[1]},{p[2] + origin[2]}"


def write_worldedit(res, geo, origin, path):
    we = res["cfg"]["worldedit"]
    chunks = rock_chunks(geo, we["max_volume"], we["max_side"])
    boxes = merge_boxes([b for *_, b in air_boxes(res, geo)], we["max_volume"], we["max_side"])
    boxes.sort(key=lambda b: (-b[4], b[0], b[2]))
    lines = [
        "# Vanta cave maze: WorldEdit checklist",
        f"# Seed {res['seed']}. Origin {origin} (the maze's lowest north-west corner; relative until set with --origin).",
        f"# Whole maze: {geo.size_x} x {geo.size_y} x {geo.size_z} blocks (x, y, z). Every edit is under "
        f"{we['max_volume']:,} blocks with no side over {we['max_side']}.",
        "# Step 1 fills the volume with rock. Step 2 carves the air. Then shape it into a cave by hand.",
        "",
        f"## Step 1: rock ({len(chunks)} edits)",
    ]
    n = 0
    for b in chunks:
        n += 1
        lines += [f"[{n}] //pos1 {fmt(b[:3], origin)}", f"    //pos2 {fmt(b[3:], origin)}", f"    //set {we['rock_pattern']}"]
    lines += ["", f"## Step 2: carve ({len(boxes)} edits, top level first)"]
    for b in boxes:
        n += 1
        lines += [f"[{n}] //pos1 {fmt(b[:3], origin)}", f"    //pos2 {fmt(b[3:], origin)}", "    //set air"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(chunks), len(boxes)


COL = {1: "#8a8f98", 2: "#6f8fa8", 0: "#c9a227"}


def write_svgs(res, geo, outdir):
    S = 4  # pixels per block
    pad = 40
    files = []
    part = res["part"]
    by_level = defaultdict(list)
    for kind, num, ref, b in air_boxes(res, geo):
        lvl = ref[2] if kind in ("cell", "chamber") else ref[0][2]
        by_level[lvl].append((kind, num, ref, b))
    lights = {}
    for st in res["stretches"]:
        for (a, b), e in st.edges.items():
            if a[2] == b[2] and e["lure"] > 0:
                lights[(a, b)] = True
    for show in (False, True):
        for lvl in range(geo.levels):
            W = geo.size_x * S + 2 * pad
            H = geo.size_z * S + 2 * pad + 96
            el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                  f'font-family="sans-serif">',
                  f'<rect width="{W}" height="{H}" fill="#16161a"/>',
                  f'<rect x="{pad}" y="{pad}" width="{geo.size_x * S}" height="{geo.size_z * S}" fill="#2a2a30"/>']

            def rect(b, fill, extra=""):
                return (f'<rect x="{pad + b[0] * S}" y="{pad + b[2] * S}" width="{(b[3] - b[0] + 1) * S}" '
                        f'height="{(b[5] - b[2] + 1) * S}" fill="{fill}" {extra}/>')

            def center(c):
                x0, _, z0, x1, _, z1 = geo.cell_box(c)
                return pad + (x0 + x1 + 1) / 2 * S, pad + (z0 + z1 + 1) / 2 * S

            for kind, num, ref, b in by_level[lvl]:
                if kind in ("cell", "opening", "chamber"):
                    el.append(rect(b, COL[num]))
                elif kind in ("gate", "entrance", "B"):
                    el.append(rect(b, COL[0]))
            # Vertical links: drawn on both levels they join.
            for st in res["stretches"]:
                for (a, b), e in st.edges.items():
                    if a[2] == b[2]:
                        continue
                    upper = a if a[2] < b[2] else b
                    lower = b if upper == a else a
                    if lvl not in (upper[2], lower[2]):
                        continue
                    cx, cz = center(upper)
                    if e["kind"] == "shaft":
                        el.append(f'<rect x="{cx - 6}" y="{cz - 6}" width="12" height="12" fill="none" stroke="#e8e8e8" stroke-width="2"/>')
                        el.append(f'<text x="{cx}" y="{cz + 4}" font-size="10" fill="#e8e8e8" text-anchor="middle">'
                                  f'{"▼" if lvl == upper[2] else "▲"}</text>')
                    elif lvl == upper[2]:
                        el.append(f'<polygon points="{cx - 7},{cz - 5} {cx + 7},{cz - 5} {cx},{cz + 7}" fill="#d9534f"/>')
                    else:
                        el.append(f'<circle cx="{cx}" cy="{cz}" r="6" fill="none" stroke="#d9534f" stroke-width="2"/>')
            for (a, b) in lights:
                if a[2] != lvl:
                    continue
                ob = geo.opening_box(a, b, 1)
                el.append(f'<circle cx="{pad + (ob[0] + ob[3] + 1) / 2 * S}" cy="{pad + (ob[2] + ob[5] + 1) / 2 * S}" r="2.5" fill="#ffd24d"/>')
            for a, b in res["windows"]:
                if a[2] != lvl:
                    continue
                (ax, az), (bx, bz) = center(a), center(b)
                mx, mz = (ax + bx) / 2, (az + bz) / 2
                el.append(f'<line x1="{mx - (bz - az) / 6}" y1="{mz - (bx - ax) / 6}" x2="{mx + (bz - az) / 6}" '
                          f'y2="{mz + (bx - ax) / 6}" stroke="#9fd3ff" stroke-width="3" stroke-dasharray="4,2"/>')
            for label, key, colour in (("E", "entrance", "#5cb85c"), ("A", "A", "#c9a227"), ("A2", "A2", "#c9a227"), ("B", "B", "#f0ad4e")):
                c = part[key]
                if c[2] == lvl:
                    cx, cz = center(c)
                    el.append(f'<text x="{cx}" y="{cz + 5}" font-size="13" font-weight="bold" fill="{colour}" '
                              f'text-anchor="middle" stroke="#000" stroke-width="0.6">{label}</text>')
            if show:
                for num, colour in ((1, "#ff5a5a"), (2, "#5ab0ff")):
                    el.append(f'<defs><marker id="arrow{num}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" '
                              f'markerHeight="4" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{colour}"/></marker></defs>')
                    path = res["paths"][num]
                    seg = []
                    for c in path + [None]:
                        if c is not None and c[2] == lvl:
                            seg.append(center(c))
                            continue
                        if len(seg) > 1:
                            pts = " ".join(f"{x:.0f},{z:.0f}" for x, z in seg)
                            el.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="3" '
                                      f'stroke-opacity="0.85" marker-mid="url(#arrow{num})" marker-end="url(#arrow{num})"/>')
                        seg = []
                    # Number the level changes in order: "3↓" where you leave a level, "3" where you arrive.
                    labels = defaultdict(list)
                    for k, (c, n) in enumerate(route_level_changes(path), start=1):
                        labels[c].append(f"{k}{'↓' if n[2] > c[2] else '↑'}")
                        labels[n].append(f"{k}")
                    for c, parts in labels.items():
                        if c[2] != lvl:
                            continue
                        text = "→".join(parts) if len(parts) > 1 else parts[0]
                        # Arrival first, then departure, when a cell is both.
                        if len(parts) > 1 and parts[0][-1] in "↓↑" and parts[1][-1] not in "↓↑":
                            text = parts[1] + "→" + parts[0]
                        cx, cz = center(c)
                        wdt = 10 + 7 * len(text)
                        el.append(f'<rect x="{cx - wdt / 2}" y="{cz - 17}" width="{wdt}" height="15" rx="7" fill="{colour}" '
                                  f'stroke="#000" stroke-width="1"/>')
                        el.append(f'<text x="{cx}" y="{cz - 5.5}" font-size="11" font-weight="bold" fill="#000" '
                                  f'text-anchor="middle">{text}</text>')
            for t in range(0, geo.size_x + 1, 20):
                el.append(f'<text x="{pad + t * S}" y="{pad - 8}" font-size="10" fill="#888" text-anchor="middle">{t}</text>')
            for t in range(0, geo.size_z + 1, 20):
                el.append(f'<text x="{pad - 6}" y="{pad + t * S + 3}" font-size="10" fill="#888" text-anchor="end">{t}</text>')
            y_air = geo.cell_box((0, 0, lvl))[1]
            title = (f"Vanta cave maze, seed {res['seed']} | level {lvl + 1} of {geo.levels} (1 = top), "
                     f"floor at y+{y_air} | x right, z down | {'solution shown' if show else 'no solution'}")
            legend = ["grey: stretch 1 | blue-grey: stretch 2 | gold: gate A, entrance, B | narrow gaps: squeezes (3x3)",
                      "yellow dot: lit, inviting passage | white square: climb (▼ goes down / ▲ goes up) | red ▼: one-way drop",
                      "red ring: where a drop lands | dashed light blue: crack between the stretches | red/blue line: solution (arrows = direction)"]
            if show:
                legend.append("numbered tags: level changes in order. \"3↓\" = leave this level here (3rd change); \"3\" = arrive here, then follow the line to \"4↓\" or \"4↑\"")
            el.append(f'<text x="{pad}" y="{H - 78}" font-size="12" fill="#ddd">{title}</text>')
            for i, line in enumerate(legend):
                el.append(f'<text x="{pad}" y="{H - 58 + i * 14}" font-size="10" fill="#aaa">{line}</text>')
            el.append("</svg>")
            name = f"level_{lvl + 1}{'_solution' if show else ''}.svg"
            (outdir / name).write_text("\n".join(el), encoding="utf-8")
            files.append(name)
    return files


def route_level_changes(path):
    """The (from, to) cell pairs where a route moves to another level, in order."""
    return [(c, n) for c, n in zip(path, path[1:]) if c[2] != n[2]]


def write_layout(res, path):
    def c2s(c):
        return list(c)

    data = {
        "seed": res["seed"],
        "config": res["cfg"],
        "entrance": c2s(res["part"]["entrance"]), "A": c2s(res["part"]["A"]),
        "A2": c2s(res["part"]["A2"]), "B": c2s(res["part"]["B"]),
        "stretches": {
            str(st.number): {
                "cells": [c2s(c) for c in sorted(st.cells)],
                "edges": [{"a": c2s(a), "b": c2s(b), **{k: (c2s(v) if isinstance(v, tuple) else v) for k, v in e.items()}}
                          for (a, b), e in sorted(st.edges.items())],
                "solution": [c2s(c) for c in res["paths"][st.number]],
            }
            for st in res["stretches"]
        },
        "windows": [[c2s(a), c2s(b)] for a, b in res["windows"]],
        "metrics": res["metrics"],
    }
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def write_report(res, geo, we_counts, ranking, path):
    m = res["metrics"]
    rows = [
        ("Cells", "cells"), ("Shortest route (cells)", "shortest_cells"), ("Dead ends", "dead_ends"),
        ("Junctions (3+ ways)", "junctions"), ("Passages", "passages"), ("of which loops", "loops"), ("Chambers", "chambers"), ("Level changes on the route", "route_level_changes"),
        ("Climbs (two-way)", "shafts"), ("One-way drops", "drops"),
        ("Mapper bot: steps (avg)", "mapper_steps"), ("Mapper / shortest", "mapper_ratio"),
        ("Explorer bot: steps (avg)", "explorer_steps"), ("Explorer / shortest", "explorer_ratio"),
        ("Explorer bot: finished within cap", "explorer_success"),
        ("Random walker: steps (avg)", "random_steps"), ("Random walker: finished", "random_success"),
        ("Right-hand wall follower finishes", "wall_right"), ("Left-hand wall follower finishes", "wall_left"),
        ("Bot step cap", "cap"),
    ]

    def show(v):
        if isinstance(v, bool):
            return "yes" if v else "no"
        if isinstance(v, float):
            return f"{v:.2f}" if v < 10 else f"{v:,.0f}"
        return f"{v:,}"

    lines = [f"# Vanta cave maze: seed `{res['seed']}`", "",
             f"Whole maze: **{geo.size_x} x {geo.size_y} x {geo.size_z}** blocks (x, y, z), {geo.levels} levels. "
             f"Corridors {geo.w} wide and {geo.h} tall, {geo.wall} blocks of rock between corridors, "
             f"{geo.rock} between levels. One cell step is {geo.pitch} blocks.", "",
             f"Shortest routes: stretch 1 about {m[1]['shortest_cells'] * geo.pitch:,} blocks, "
             f"stretch 2 about {m[2]['shortest_cells'] * geo.pitch:,} blocks (walking distance, roughly).", "",
             "| | Stretch 1 | Stretch 2 |", "|---|---|---|"]
    for label, key in rows:
        lines.append(f"| {label} | {show(m[1][key])} | {show(m[2][key])} |")
    for num in (1, 2):
        j = res["junctions"][num]
        mis = sum(x["mislead"] for x in j)
        lines.append("")
        lines.append(f"Stretch {num}: {len(j)} junctions on the solution path, {mis} of them mislead "
                     f"(the right way is not the most inviting one).")
    for num in (1, 2):
        route = res["paths"][num]
        lines += ["", f"## Stretch {num} route, level by level", ""]
        start = route[0]
        lines.append(f"- Start on level {start[2] + 1} at block x {geo.cell_box(start)[0]}, z {geo.cell_box(start)[2]}"
                     f" ({'entrance' if num == 1 else 'behind gate A'}).")
        for k, (c, n) in enumerate(route_level_changes(route), start=1):
            e = next(st for st in res["stretches"] if st.number == num).edges[ekey(c, n)]
            how = "drop (one-way)" if e["kind"] == "drop" else "climb"
            way = "down" if n[2] > c[2] else "up"
            box = geo.cell_box(c)
            lines.append(f"- **{k}.** {how} {way} from level {c[2] + 1} to level {n[2] + 1} at block x {box[0]}, z {box[2]}.")
        end = route[-1]
        lines.append(f"- Finish on level {end[2] + 1} at block x {geo.cell_box(end)[0]}, z {geo.cell_box(end)[2]}"
                     f" ({'gate A' if num == 1 else 'finish B, the passage to the glass cavern'}).")
    lines += ["", f"WorldEdit checklist: {we_counts[0]} rock edits, then {we_counts[1]} carving edits.", "",
              "## Candidates tried", "", "| Seed | Score | Wall followers solve stretch 1? |", "|---|---|---|"]
    for seed, sc, wall in ranking:
        lines.append(f"| `{seed}` | {sc:,.0f} | {'yes' if wall else 'no'} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Generate the Vanta cave maze (stretches 1 and 2).")
    ap.add_argument("--config", type=Path, default=HERE / "config.json")
    ap.add_argument("--origin", default="0,0,0", help="World x,y,z of the maze's lowest north-west corner.")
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
            res = generate(cfg, seed)
        except ValueError as err:
            print(f"{seed}: skipped ({err})")
            continue
        sc = score(res["metrics"], cfg)
        wall = res["metrics"][1]["wall_right"] or res["metrics"][1]["wall_left"]
        ranking.append((seed, sc, wall))
        m = res["metrics"]
        print(f"{seed}: score {sc:,.0f} | route {m[1]['shortest_cells']}/{m[2]['shortest_cells']} cells, "
              f"{m[1]['route_level_changes']}/{m[2]['route_level_changes']} level changes | "
              f"mapper {m[1]['mapper_steps']:,.0f}/{m[2]['mapper_steps']:,.0f} | "
              f"explorer {m[1]['explorer_steps']:,.0f}/{m[2]['explorer_steps']:,.0f} "
              f"(finished {m[1]['explorer_success']:.0%}/{m[2]['explorer_success']:.0%}) | wall follower solves 1: {wall}")
        if best is None or sc > best[0]:
            best = (sc, res)
    if best is None:
        raise SystemExit("No valid candidate.")
    res = best[1]
    res["cfg"] = cfg
    geo = Geometry(cfg)
    outdir = args.out / res["seed"]
    outdir.mkdir(parents=True, exist_ok=True)
    we_counts = write_worldedit(res, geo, origin, outdir / "worldedit.txt")
    write_svgs(res, geo, outdir)
    write_layout(res, outdir / "layout.json")
    ranking.sort(key=lambda r: -r[1])
    write_report(res, geo, we_counts, ranking, outdir / "report.md")
    print(f"Kept {res['seed']}. Output in {outdir}")


if __name__ == "__main__":
    main()
