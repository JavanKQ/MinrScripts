"""Meet-in-the-middle shortcuts for a click-only plan: from state i search FWD clicks forward; from each
later state j (up to LOOKAHEAD) search BACK clicks 'backward' (states u with a click u -> ... -> state j,
found by clicking from state j and checking each step can be clicked back).  Where they meet with
fewer clicks than j - i, splice.  Repeats until nothing is found.
Usage: mitm.py LEVEL PLAN OUT FWD BACK LOOKAHEAD MAXFWDSTATES"""
import sys

import cw

lv = cw.Level(sys.argv[1])
OUT, F, B, LA, CAP = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
plan = [p[1] for p in cw.load_plan(lv, sys.argv[2]) if p[0] == 'c']


def moves(s):
    for x in range(lv.n):
        v = s[x]
        if v and v & 1:
            n = cw.click(lv, s, x)
            if n is not None:
                yield x, n


def states(cl):
    out = [lv.init]
    for x in cl:
        out.append(cw.click(lv, out[-1], x))
    return out


def back_ball(t):
    """{u: [clicks from u to t]} for u within B reversible steps of t."""
    ball = {t: []}
    front = [t]
    for _ in range(B):
        nxt = []
        for s in front:
            for _, u in moves(s):
                if u in ball:
                    continue
                y = next((y for y, w in moves(u) if w == s), None)   # a click taking u back to s
                if y is None:
                    continue
                ball[u] = [y] + ball[s]
                nxt.append(u)
        front = nxt
    return ball


def fwd_ball(s0):
    ball = {s0: []}
    front = [s0]
    for _ in range(F):
        nxt = []
        for s in front:
            for x, n in moves(s):
                if n not in ball:
                    ball[n] = ball[s] + [x]
                    nxt.append(n)
        front = nxt
        if len(ball) > CAP:
            break
    return ball


improved = True
start = 0
cache = {}
while improved:
    improved = False
    st = states(plan)
    win = next(k for k, s in enumerate(st) if cw.won(lv, s))
    plan, st = plan[:win], st[:win + 1]
    for i in range(start, len(plan)):
        fw = fwd_ball(st[i])
        best = None
        for j in range(min(len(plan), i + LA), i + 1, -1):
            if best and j - i <= best[0]:
                break
            bb = cache.get(st[j]) or cache.setdefault(st[j], back_ball(st[j]))
            for u, tail in bb.items():
                head = fw.get(u)
                if head is not None and len(head) + len(tail) < j - i:
                    if best is None or (j - i) - len(head) - len(tail) > best[0]:
                        best = ((j - i) - len(head) - len(tail), j, head + tail)
        if best:
            save, j, path = best
            new = plan[:i] + path + plan[j:]
            s = st[i]
            for x in path:
                s = cw.click(lv, s, x)
            assert s == st[j]
            print('at click %d: %d clicks replace %d (plan %d -> %d)' % (i + 1, len(path), j - i, len(plan), len(new)), flush=True)
            plan = new
            improved = True
            cache = {}
            start = max(0, i - 3)
            break
st = states(plan)
win = next(k for k, s in enumerate(st) if cw.won(lv, s))
plan = plan[:win]
open(OUT, 'w').write(''.join('c %s\n' % lv.names[x] for x in plan))
print('final clicks', len(plan), 'won', cw.won(lv, states(plan)[-1]))
