"""Reach-aware capped weighted A* over clicks from the end of a prefix plan, toward conditions (Yellow 2).
Usage: reach_stage.py LEVEL PREFIX OUT MAXSTATES MAXMEM_MB WEIGHT COND,COND,...
  COND: CELL=. (empty), CELL=r (red concrete), CELL=x (occupied), CELL=o (empty and reachable from an open face).
  Reach rule (open faces): a block can be clicked if it lies on an open face of the cube (top layer,
  bottom layer, left or right column) or touches an empty cell connected through empty cells to an
  open face.  Open faces are set by OPEN (default 'tblr'; add 'fk' for front/back rows).
  RADIUS=N (env): only click blocks within N of a condition cell (makes 3D stages fast).
  RED=k: the red pair in column 5 of layer 6 must reach row k (Yellow 2's heuristic).
  Writes PREFIX + found clicks to OUT.  Yellow 2 was solved row by row:
    RADIUS=2 PYTHONPATH=. .venv/Scripts/python reach_stage.py levels/source/Yellow2.txt PREFIX OUT 2500000 3500 1 RED=7"""
import heapq
import os
import sys
import time
import zlib

import numpy as np
from numba import njit

import cw

lv = cw.Level(sys.argv[1])
PREFIX, OUT = sys.argv[2], sys.argv[3]
MAX, MEM, W = int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
OPEN = os.environ.get('OPEN', 'tblr')
RC = cw.enc(cw.RED, True)
conds = []
REDK = None
for c in sys.argv[7].split(','):
    cell, v = c.split('=')
    if cell == 'RED':                       # RED=k: red front in column 5 of layer 6 must reach row k
        REDK = int(v)
        for r in range(REDK, 11):
            conds.append((lv.cell('YL6R%dC5' % r), 'path'))
        continue
    conds.append((lv.cell(cell), v))
COL = [lv.cell('YL6R%dC5' % r) for r in range(1, 12)]

# open-face cells: on the cube's boundary in an open direction (no neighbour that way)
xs = [p[0] for p in lv.coord]; ys = [p[1] for p in lv.coord]; zs = [p[2] for p in lv.coord]
NB = np.array(lv.nb, dtype=np.int32)
face = np.zeros(lv.n, dtype=np.bool_)
for k, p in enumerate(lv.coord):
    x, y, z = p
    if ('l' in OPEN and x == min(xs)) or ('r' in OPEN and x == max(xs)) or \
       ('t' in OPEN and y == max(ys)) or ('b' in OPEN and y == min(ys)) or \
       ('f' in OPEN and z == min(zs)) or ('k' in OPEN and z == max(zs)):
        face[k] = True


@njit(cache=True)
def clickable(st, nb, face):
    n = st.shape[0]
    seen = np.zeros(n, dtype=np.bool_)
    stack = np.empty(n, dtype=np.int32)
    sp = 0
    for k in range(n):
        if face[k] and st[k] == 0:
            seen[k] = True
            stack[sp] = k; sp += 1
    while sp > 0:
        sp -= 1
        k = stack[sp]
        for d in range(6):
            q = nb[k, d]
            if q >= 0 and not seen[q] and st[q] == 0:
                seen[q] = True
                stack[sp] = q; sp += 1
    out = np.zeros(n, dtype=np.bool_)
    for k in range(n):
        v = st[k]
        if v != 0 and (v & 1):
            if face[k]:
                out[k] = True
            else:
                for d in range(6):
                    q = nb[k, d]
                    if q >= 0 and seen[q]:
                        out[k] = True
                        break
    return out, seen


RADIUS = int(os.environ.get('RADIUS', '99'))
_tc = [lv.coord[k] for k, v in conds]
NEAR = np.array([min(max(abs(a - b) for a, b in zip(lv.coord[k], c)) for c in _tc) <= RADIUS
                 for k in range(lv.n)], dtype=np.bool_)
AIR = any(v == 'o' for k, v in conds)


def h(s):
    if REDK is not None:
        front = next(r for r in range(1, 12) if s[COL[r - 1]] == RC)
        return (front - REDK) + sum(1 for r in range(REDK, front) if s[COL[r - 1]])
    seen = clickable(np.frombuffer(s, dtype=np.uint8), NB, face)[1] if AIR else None
    return sum(1 for k, v in conds if not ((v == '.' and s[k] == 0) or (v == 'r' and s[k] == RC) or (v == 'x' and s[k])
                                          or (v == 'o' and s[k] == 0 and seen[k])))


plan = [p for p in cw.load_plan(lv, PREFIX) if p[0] != '='] if PREFIX != '-' else []
s0, used, err = cw.replay(lv, lv.init, plan)
assert not err, err
s0 = s0[-1]
par = {hash(s0): None}
heap = [(h(s0) * W, 0, 0, zlib.compress(s0, 1))]
cnt, t0, best, bests = 0, time.time(), 99, s0
while heap:
    _, g, _, zs_ = heapq.heappop(heap)
    s = zlib.decompress(zs_)
    hv = h(s)
    if hv < best:
        best, bests = hv, s
        print('best %d unmet, depth %d, states %d, %.0fs' % (hv, g, len(par), time.time() - t0), flush=True)
    if hv == 0:
        path, k = [], hash(s)
        while par[k]:
            k, x = par[k]
            path.append(x)
        path.reverse()
        txt = open(PREFIX).read() if PREFIX != '-' else ''
        open(OUT, 'w').write(txt + ''.join('c %s\n' % lv.names[x] for x in path))
        print('DONE clicks', len(path), 'won', cw.won(lv, s))
        sys.exit()
    ok = clickable(np.frombuffer(s, dtype=np.uint8), NB, face)[0] & NEAR
    hs = hash(s)
    for x in np.nonzero(ok)[0]:
        n = cw.click(lv, s, int(x))
        if n is None:
            continue
        hn = hash(n)
        if hn in par:
            continue
        par[hn] = (hs, int(x))
        cnt += 1
        heapq.heappush(heap, (h(n) * W + g + 1, g + 1, cnt, zlib.compress(n, 1)))
    if len(par) > MAX or (cnt % 5000 < 40 and cw._mem_mb() > MEM):
        print('CAP reached: states %d, memory %d MB, best %d' % (len(par), cw._mem_mb(), best))
        print(lv.show(bests))
        sys.exit(1)
print('exhausted: impossible from here')
sys.exit(1)
