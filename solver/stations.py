"""Where to hover for each click of a 3D (cube) level, so you can fly the route without hunting.

Model (Minecraft): you are a 1x2 column (eye block + the block under it), you fly, and you only fit
through gaps that take that column.  A click needs the centre of an open face of the block within
REACH (4.5) of your eye, seen at most ~70 degrees off square-on, with the straight line missing
every other block (exact test, small margin).  Open sides: left/right and top/bottom
(front and back are walls).  For every click the tool picks a spot that works, choosing the spots
so the whole route needs the least flying (moves inside the cube count INSIDE times).

Writes levels/source/<Name>_stations.json, read by walkthrough3d.py ("Hover:" lines) and
viewer.py (green player marker and the Eye view button, E).

Usage: .venv/Scripts/python stations.py LEVEL PLAN [OUT.json] [--reach 4.5]
"""
import heapq
import json
import os
import sys
from collections import deque

import numpy as np

import cw

PAD = 7
INSIDE = 3.0
EYE_UP = 0.2          # eye height above the centre of the eye block
MIN_COS = 0.34        # look at the face at most ~70 degrees off square-on
MARGIN = 0.06         # the sight line must miss other blocks by this much


class Space:
    def __init__(self, lv, reach=4.5):
        self.lv, self.reach = lv, reach
        xs = [p[0] for p in lv.coord]; ys = [p[1] for p in lv.coord]; zs = [p[2] for p in lv.coord]
        self.x0, self.x1, self.y0, self.y1 = min(xs), max(xs), min(ys), max(ys)
        cnt = {z: zs.count(z) for z in set(zs)}          # rows only partly there (e.g. inside a wall) are wall
        full = [z for z, n in cnt.items() if n * 2 >= max(cnt.values())]
        self.z0, self.z1 = min(full), max(full)
        self.ox, self.oy = self.x0 - PAD, self.y0 - PAD
        self.shape = (self.x1 - self.x0 + 1 + 2 * PAD, self.y1 - self.y0 + 1 + 2 * PAD, self.z1 + 2)

    def occ(self, st):
        o = np.zeros(self.shape, dtype=bool)
        o[:, :, :self.z0] = True; o[:, :, self.z1 + 1:] = True        # front and back walls
        for k, p in enumerate(self.lv.coord):
            if st[k] and self.z0 <= p[2] <= self.z1:
                o[p[0] - self.ox, p[1] - self.oy, p[2]] = True
        return o

    def inside(self, x, y):
        return self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1

    def bodies(self, o):
        """Body positions (eye cell, as array index) reachable from outside -> True if outside."""
        X, Y, Z = o.shape
        free = ~o
        body = np.zeros_like(free)
        body[:, 1:, :] = free[:, 1:, :] & free[:, :-1, :]          # eye at j, feet at j-1
        out, q = {}, deque()
        for i, j, k in zip(*(a.tolist() for a in np.nonzero(body))):
            x, y = i + self.ox, j + self.oy
            if not self.inside(x, y) and not self.inside(x, y - 1):
                out[(i, j, k)] = True; q.append((i, j, k))
        while q:
            i, j, k = q.popleft()
            for n in ((i+1, j, k), (i-1, j, k), (i, j+1, k), (i, j-1, k), (i, j, k+1), (i, j, k-1)):
                if 0 <= n[0] < X and 1 <= n[1] < Y and 0 <= n[2] < Z and body[n] and n not in out:
                    out[n] = False; q.append(n)
        return out

    def spots(self, o, bod, x):
        """{body position: aim point} for every spot from which block x can be clicked: the eye
        (centre of the eye block) sees the centre of an open face of x within REACH, at most
        MAX_ANGLE off square-on, and the straight line misses every other block by MARGIN."""
        bx, by, bz = self.lv.coord[x]
        bi, bj = bx - self.ox, by - self.oy
        aims, nrm = [], []
        for n in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            if not o[bi + n[0], bj + n[1], bz + n[2]]:
                aims.append((bi + 0.5 * n[0], bj + 0.5 * n[1], bz + 0.5 * n[2])); nrm.append(n)
        R = self.reach
        cells = [tuple(int(t) for t in c) for c in bod
                 if abs(c[0] - bi) <= R + 1 and abs(c[1] - bj) <= R + 1 and abs(c[2] - bz) <= R + 1]
        if not aims or not cells:
            return {}
        A, Nn = np.array(aims, float), np.array(nrm, float)
        E = np.array(cells, float) + np.array([0, EYE_UP, 0])
        v = E[:, None, :] - A[None, :, :]                           # aim -> eye
        L = np.linalg.norm(v, axis=2)
        cos = (v * Nn[None]).sum(2) / np.maximum(L, 1e-9)
        ei, fi = np.nonzero((L <= R) & (cos >= MIN_COS))
        if len(ei) == 0:
            return {}
        r = int(np.ceil(R)) + 1                                      # blocks that could be in the way
        lo = [max(bi - r, 0), max(bj - r, 0), max(bz - r, 0)]
        sub = o[lo[0]:bi + r + 1, lo[1]:bj + r + 1, lo[2]:bz + r + 1]
        occ = np.argwhere(sub) + np.array(lo)
        occ = occ[~((occ[:, 0] == bi) & (occ[:, 1] == bj) & (occ[:, 2] == bz))].astype(float)
        h = 0.5 + MARGIN
        got = {}
        for s0 in range(0, len(ei), 400):
            e, f = ei[s0:s0 + 400], fi[s0:s0 + 400]
            P, Q = E[e], A[f]                                        # segment eye P -> aim Q
            d = (Q - P)[:, None, :]
            lo_ = occ[None] - h - P[:, None, :]
            hi_ = occ[None] + h - P[:, None, :]
            with np.errstate(divide='ignore', invalid='ignore'):
                t1, t2 = lo_ / d, hi_ / d
            tmin, tmax = np.minimum(t1, t2), np.maximum(t1, t2)
            par = np.abs(d) < 1e-12                                  # parallel to that axis
            inside = (lo_ < 0) & (hi_ > 0)
            tmin = np.where(par, np.where(inside, -np.inf, np.inf), tmin)
            tmax = np.where(par, np.where(inside, np.inf, -np.inf), tmax)
            enter = np.maximum(tmin.max(2), 0.0)
            leave = np.minimum(tmax.min(2), 1.0)
            blocked = (leave > enter + 1e-9).any(1)
            for k in np.nonzero(~blocked)[0]:
                c = cells[e[k]]
                q = tuple(float(t) for t in A[f[k]])
                if c not in got or L[e[k], f[k]] < got[c][1]:
                    got[c] = (q, L[e[k], f[k]])
        return {c: q for c, (q, _) in got.items()}


def route(sp, lv, plan):
    """Spot (array index) per action minimising total flight; None if some action can't be reached."""
    st, layers = lv.init, []
    for a, x in plan:
        o = sp.occ(st)
        bod = sp.bodies(o)
        S = sp.spots(o, bod, x)
        if not S:
            return None, lv.names[x], None
        layers.append((bod, S))
        st = cw.click(lv, st, x) if a == 'c' else cw.bamboo(st, x)
    V = {c: 0.0 for c in layers[0][1]}
    back = [None]
    for i in range(1, len(layers)):
        bod, S = layers[i]
        dist, par = dict(V), {c: c for c in V}
        h = [(d, c) for c, d in V.items()]; heapq.heapify(h)
        left, newV, nb = set(S), {}, {}
        while h and left:
            d, c = heapq.heappop(h)
            if d > dist.get(c, 1e18):
                continue
            if c in left:
                left.discard(c); newV[c] = d; nb[c] = par[c]
            i_, j_, k_ = c
            for n in ((i_+1, j_, k_), (i_-1, j_, k_), (i_, j_+1, k_), (i_, j_-1, k_), (i_, j_, k_+1), (i_, j_, k_-1)):
                if n in bod:
                    w = 1.0 if bod[n] else INSIDE
                    if d + w < dist.get(n, 1e18):
                        dist[n] = d + w; par[n] = par[c]; heapq.heappush(h, (d + w, n))
        V = newV; back.append(nb)
    end = min(V, key=V.get)
    path = [end]
    for i in range(len(layers) - 1, 0, -1):
        path.append(back[i][path[-1]])
    path = path[::-1]
    return path, V[end], [layers[i][1][c] for i, c in enumerate(path)]


def front_red(lv, st):
    reds = [k for k in range(lv.n) if cw.is_red(st[k]) and st[k] & 1]
    if not reds or not lv.targets:
        return None
    tg = [lv.coord[t] for t in lv.targets]
    return min(reds, key=lambda k: min(sum(abs(a - b) for a, b in zip(lv.coord[k], t)) for t in tg))


def words(sp, lv, st, cell):
    """'Hover outside the left face, eye 1 above the red, 4 toward the wall from the red'."""
    x, y, z = cell[0] + sp.ox, cell[1] + sp.oy, cell[2]
    ref = front_red(lv, st)
    if y - 1 > sp.y1:
        vert = 'above the cube'
    elif y - 1 == sp.y1:
        vert = 'just above the cube, feet 1 block into it'
    elif y < sp.y0:
        vert = 'under the cube'
    elif y == sp.y0:
        vert = 'just under the cube, head 1 block up into it'
    else:
        vert = None
    if x < sp.x0:
        hor = 'outside the left face' if x == sp.x0 - 1 else '%d out from the left face' % (sp.x0 - x)
    elif x > sp.x1:
        hor = 'outside the right face' if x == sp.x1 + 1 else '%d out from the right face' % (x - sp.x1)
    else:
        dl, dr = x - sp.x0 + 1, sp.x1 - x + 1
        d = min(dl, dr)
        hor = '%d block%s into the %s face' % (d, 's' if d > 1 else '', 'left' if dl <= dr else 'right')
    side_h = x < sp.x0 or x > sp.x1
    where = hor if side_h or vert is None else vert
    if ref is None:
        return 'Hover %s (eye at layer %d, row %d, column %d)' % (where, -y, z, x)
    rx, ry, rz = lv.coord[ref]
    bits = []
    if where == vert:
        dx = x - rx
        bits.append('in line with the red' if dx == 0 else '%d %s of the red' % (abs(dx), 'right' if dx > 0 else 'left'))
    else:
        dy = y - ry
        bits.append('eye level with the red' if dy == 0 else 'eye %d %s the red' % (abs(dy), 'above' if dy > 0 else 'below'))
    dz = rz - z
    bits.append('in the red\'s row' if dz == 0 else '%d %s from the red' % (abs(dz), 'toward the wall' if dz > 0 else 'toward you'))
    return 'Hover %s, %s' % (where, ', '.join(bits))


def stations(level, plan_path, reach=4.5):
    lv = cw.Level(level)
    plan = [p for p in cw.load_plan(lv, plan_path) if p[0] != '=']
    sp = Space(lv, reach)
    path, flight, aims = route(sp, lv, plan)
    if path is None:
        raise SystemExit('no spot can reach %s' % flight)
    out, st, prev = [], lv.init, None
    for (a, x), c, q in zip(plan, path, aims):
        eye = [c[0] + sp.ox, c[1] + sp.oy + EYE_UP, c[2]]
        aim = [q[0] + sp.ox, q[1] + sp.oy, q[2]]
        out.append({'eye': eye, 'aim': aim, 'w': words(sp, lv, st, c), 'same': c == prev})
        prev = c
        st = cw.click(lv, st, x) if a == 'c' else cw.bamboo(st, x)
    return {'reach': reach, 'flight': flight, 'actions': out}


def main(argv):
    reach = 4.5
    if '--reach' in argv:
        i = argv.index('--reach'); reach = float(argv[i + 1]); del argv[i:i + 2]
    if len(argv) not in (2, 3):
        sys.exit(__doc__)
    level, plan = argv[:2]
    out = argv[2] if len(argv) == 3 else os.path.join(os.path.dirname(level),
                                                       os.path.basename(level)[:-4] + '_stations.json')
    data = stations(level, plan, reach)
    json.dump(data, open(out, 'w'), indent=0)
    moves = sum(1 for a in data['actions'] if not a['same'])
    print('written %s - %d actions, %d places to hover, flight %.0f' % (out, len(data['actions']), moves, data['flight']))


if __name__ == '__main__':
    main(sys.argv[1:])
