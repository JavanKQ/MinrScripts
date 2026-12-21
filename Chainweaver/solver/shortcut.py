"""Shortcut finder: from each state of a winning plan, BFS up to DEPTH clicks looking for any
later state of the plan (or a win) reachable in fewer clicks; splice and repeat.
Usage: PYTHONPATH=. .venv/Scripts/python shortcut.py LEVEL PLAN OUT DEPTH MAXSTATES_PER_BFS MAXMEM_MB"""
import sys

import cw

lv = cw.Level(sys.argv[1])
OUT, D, CAP, MEM = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
plan = [p for p in cw.load_plan(lv, sys.argv[2]) if p[0] != '=']
bam = [p for p in plan if p[0] == 'b']
clicks = [p[1] for p in plan if p[0] == 'c']
s0 = lv.init
for _, x in bam:
    s0 = cw.bamboo(s0, x)


def states(cl):
    out = [s0]
    for x in cl:
        out.append(cw.click(lv, out[-1], x))
        assert out[-1] is not None
    return out


improved = True
while improved:
    improved = False
    st = states(clicks)
    assert cw.won(lv, st[-1])
    idx = {}
    for i, s in enumerate(st):
        idx[s] = i          # last occurrence
    for i in range(len(st)):
        par = {st[i]: None}
        front = [st[i]]
        found = None
        for d in range(1, D + 1):
            nxt = []
            for s in front:
                for x in range(lv.n):
                    v = s[x]
                    if not v or not v & 1:
                        continue
                    n = cw.click(lv, s, x)
                    if n is None or n in par:
                        continue
                    par[n] = (s, x)
                    j = len(st) - 1 if cw.won(lv, n) else idx.get(n, -1)
                    if j - i > d:
                        if found is None or j - i - d > found[1] - i - found[2]:
                            found = (n, j, d)
                    nxt.append(n)
            if found or len(par) > CAP or cw._mem_mb() > MEM:
                break
            front = nxt
        if found:
            n, j, d = found
            path = []
            while par[n]:
                n, x = par[n]
                path.append(x)
            path.reverse()
            print('shortcut at %d: %d clicks replace %d' % (i, d, j - i), flush=True)
            clicks = clicks[:i] + path + (clicks[j:] if not cw.won(lv, st[j]) or j < len(st) - 1 else [])
            if j == len(st) - 1 and cw.won(lv, states(clicks)[-1]) is False:
                clicks = clicks + []
            improved = True
            break
st = states(clicks)
win = next(k for k, s in enumerate(st) if cw.won(lv, s))
clicks = clicks[:win]
open(OUT, 'w').write(''.join('b %s\n' % lv.names[x] for _, x in bam) + ''.join('c %s\n' % lv.names[x] for x in clicks))
print('final clicks', len(clicks), 'won', cw.won(lv, states(clicks)[-1]))
