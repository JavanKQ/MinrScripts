"""Speed pass for a winning plan: the same moves in a faster order, minus moves that get undone.

Hand speed is lost on switching between blocks, not on clicking: clicking one chain end three times
as it moves is quicker than purple, black, purple, yellow, purple.  This tool
  1. regroups: whenever a later click continues the last one (the same block again, the block where
     the clicked end just moved to, or bamboo then click on the same block), it is pulled forward,
     if every click it jumps over still works and the board ends up exactly the same;
  2. moves whole switch-free stretches earlier or later so they join another stretch of the same
     chain (kept only if the cost drops);
  3. cuts loops: any stretch that brings the board back to a position it was already in;
  4. cuts undone clicks: a click whose cells a later click changes straight back (both go), and
     bamboo that turns out not to be needed;
  5. cuts detours: a push and a later push back (or a single push) whose removal still wins with
     no more bamboo (as shorten.py);
and repeats until nothing improves.  On 3D levels a click must stay as reachable as it was in the
original order (an empty neighbour; and open face or air connected to one, if it had that).

Cost = (actions, switches, cursor travel); only improvements are kept.  Part headers are kept: each
part starts at the first action that belongs to it or to a later part.

Usage: .venv/Scripts/python reorder.py LEVEL PLAN OUT [--window 80] [--minutes 10]
"""
import re
import sys
import time

import cw


class Rules:
    def __init__(self, lv):
        self.lv = lv
        self.cube = any(g['kind'] == 'cube' for g in lv.grids)
        if self.cube:
            xs = [p[0] for p in lv.coord]; ys = [p[1] for p in lv.coord]
            self.face = [p[0] in (min(xs), max(xs)) or p[1] in (min(ys), max(ys)) for p in lv.coord]
        self._air = {}

    def do(self, st, act):
        a, x = act
        return cw.click(self.lv, st, x) if a == 'c' else cw.bamboo(st, x)

    def air(self, st):          # empty cells connected to an open face
        got = self._air.get(st)
        if got is not None:
            return got
        nb, seen = self.lv.nb, set()
        stack = [k for k in range(self.lv.n) if self.face[k] and st[k] == 0]
        seen.update(stack)
        while stack:
            k = stack.pop()
            for q in nb[k]:
                if q >= 0 and q not in seen and st[q] == 0:
                    seen.add(q); stack.append(q)
        if len(self._air) > 20000:
            self._air.clear()
        self._air[st] = seen
        return seen

    def reach(self, st, x):
        """(has an empty neighbour, on an open face or touching air connected to one)"""
        if not self.cube:
            return (True, True)
        nb = self.lv.nb[x]
        simple = any(q >= 0 and st[q] == 0 for q in nb)
        if self.face[x]:
            return (simple, True)
        if not simple:
            return (False, False)
        air = self.air(st)
        return (True, any(q in air for q in nb))


def follows(lv, st, act):
    """Actions that continue act (done from st) without moving the cursor to a new block."""
    a, x = act
    out = {('c', x), ('b', x)}
    if a == 'c':
        for p, d in cw.chains_at(lv, st, x):
            t = lv.nb[x][d]
            if t >= 0 and st[t] == 0:
                out.add(('c', t))
    else:
        out.update(('b', q) for q in lv.nb[x] if q >= 0)
    return out


def cost(R, acts, order):
    lv = R.lv
    st, sw, travel = lv.init, 0, 0
    prev = None
    for i in order:
        if prev is not None:
            if acts[i] not in follows(lv, pst, acts[prev]):
                sw += 1
            p, q = lv.coord[acts[prev][1]], lv.coord[acts[i][1]]
            travel += max(abs(p[0] - q[0]), abs(p[1] - q[1]), abs(p[2] - q[2]))
        pst, prev = st, i
        st = R.do(st, acts[i])
    return (len(order), sw, travel)


def check(R, acts, need, order, budget):
    """Replays order: winning, legal, no more bamboo, every action as reachable as originally."""
    st, used = R.lv.init, 0
    for i in order:
        r = R.reach(st, acts[i][1])
        if (need[i][0] and not r[0]) or (need[i][1] and not r[1]):
            return False
        st = R.do(st, acts[i])
        if st is None:
            return False
        used += acts[i][0] == 'b'
    return used <= budget and cw.won(R.lv, st)


def regroup(R, acts, need, order, window):
    lv, out, rest, st = R.lv, [], list(order), R.lv.init
    prev_st = None
    while rest:
        pick = 0
        if out:
            F = follows(lv, prev_st, acts[out[-1]])
            cands = [j for j in range(1, min(window, len(rest))) if acts[rest[j]] in F]
            if cands:
                seq = [st]                      # states along rest from st, as far as needed
                for j in range(max(cands) + 1):
                    seq.append(R.do(seq[-1], acts[rest[j]]))
                for j in cands:
                    t, good = st, True
                    for i in [rest[j]] + rest[:j]:
                        r = R.reach(t, acts[i][1])
                        if (need[i][0] and not r[0]) or (need[i][1] and not r[1]):
                            good = False; break
                        t = R.do(t, acts[i])
                        if t is None:
                            good = False; break
                    if good and t == seq[j + 1]:
                        pick = j
                        break
        i = rest.pop(pick)
        prev_st = st
        st = R.do(st, acts[i])
        out.append(i)
    return out


def segments(R, acts, order):
    """[(i, j)]: stretches of order clicked without a switch."""
    lv, st, out, i0 = R.lv, R.lv.init, [], 0
    for k in range(1, len(order) + 1):
        nxt = R.do(st, acts[order[k - 1]])
        if k == len(order) or acts[order[k]] not in follows(lv, st, acts[order[k - 1]]):
            out.append((i0, k)); i0 = k
        st = nxt
    return out


def merge_runs(R, acts, need, order, budget, best, deadline):
    """Move one switch-free stretch elsewhere (earlier or later) so it joins another; keep the first
    move that lowers the cost."""
    lv = R.lv
    near = lambda a, b: max(abs(p - q) for p, q in zip(lv.coord[a], lv.coord[b])) <= 1
    for i, j in sorted(segments(R, acts, order), key=lambda s: s[0] - s[1]):
        if time.time() > deadline:
            break
        seg, rest = order[i:j], order[:i] + order[j:]
        x0, x1 = acts[seg[0]][1], acts[seg[-1]][1]
        for p in range(len(rest) + 1):
            if p == i:
                continue
            if not ((p > 0 and near(acts[rest[p - 1]][1], x0)) or (p < len(rest) and near(x1, acts[rest[p]][1]))):
                continue
            cand = rest[:p] + seg + rest[p:]
            if check(R, acts, need, cand, budget):
                c = cost(R, acts, cand)
                if c < best:
                    return cand, c
    return order, best


def cut_undone(R, acts, need, order, budget, deadline):
    """A click exactly undone by a later click (the same cells changed straight back): drop both,
    if the plan still wins.  Also tries dropping single bamboo uses.  -> (order, actions cut)"""
    lv, st, diffs = R.lv, R.lv.init, []
    for i in order:
        nx = R.do(st, acts[i])
        diffs.append(frozenset((k, st[k], nx[k]) for k in range(lv.n) if st[k] != nx[k]))
        st = nx
    inv = lambda d: frozenset((k, b, a) for k, a, b in d)
    by = {}
    for p, d in enumerate(diffs):
        by.setdefault(d, []).append(p)
    pairs = []
    for p2, d in enumerate(diffs):
        for p1 in by.get(inv(d), []):
            if p1 < p2 and acts[order[p1]][0] == 'c' and acts[order[p2]][0] == 'c':
                pairs.append((p2 - p1, p1, p2))
    for _, p1, p2 in sorted(pairs):
        if time.time() > deadline:
            break
        cand = order[:p1] + order[p1 + 1:p2] + order[p2 + 1:]
        if check(R, acts, need, cand, budget):
            return cand, 2
    for p, i in enumerate(order):
        if acts[i][0] == 'b':
            cand = order[:p] + order[p + 1:]
            if check(R, acts, need, cand, budget):
                return cand, 1
    return order, 0


def cut_loops(R, acts, order):
    st, seen, k = R.lv.init, {}, 0
    seen[st] = 0
    for k, i in enumerate(order, 1):
        st = R.do(st, acts[i])
        if st in seen:
            return order[:seen[st]] + order[k:], k - seen[st]
        seen[st] = k
        if cw.won(R.lv, st) and k < len(order):
            return order[:k], len(order) - k
    return order, 0


def runs(R, acts, order):
    lv, out, i = R.lv, [], 0
    while i < len(order):
        j = i + 1
        if acts[order[i]][0] == 'c':
            while j < len(order) and acts[order[j]][0] == 'c' and \
                    any(lv.nb[acts[order[j - 1]][1]][d] == acts[order[j]][1] for d in range(6)) and \
                    (j == i + 1 or _same_dir(lv, acts, order, i, j)):
                j += 1
        out.append((i, j))
        i = j
    return out


def _same_dir(lv, acts, order, i, j):
    a, b, c = (lv.coord[acts[order[k]][1]] for k in (i, i + 1, j))
    return tuple(b[n] - a[n] for n in range(3)) == tuple(c[n] - b[n] for n in range(3))


def cut_detours(R, acts, need, order, budget, deadline):
    rs = runs(R, acts, order)
    def fast_ok(o):        # cheap test first (no reach), the full one only for survivors
        st = R.lv.init
        for i in o:
            st = R.do(st, acts[i])
            if st is None:
                return False
        return cw.won(R.lv, st) and check(R, acts, need, o, budget)
    for i, j in sorted(rs, key=lambda r: r[0] - r[1]):
        cand = order[:i] + order[j:]
        if fast_ok(cand):
            return cand, j - i
    for a in range(len(rs)):
        if time.time() > deadline:
            break
        for b in range(a + 1, len(rs)):
            (i1, j1), (i2, j2) = rs[a], rs[b]
            cand = order[:i1] + order[j1:i2] + order[j2:]
            if fast_ok(cand):
                return cand, j1 - i1 + j2 - i2
    return order, 0


def main(argv):
    window, minutes = 80, 10.0
    if '--window' in argv:
        k = argv.index('--window'); window = int(argv[k + 1]); del argv[k:k + 2]
    if '--minutes' in argv:
        k = argv.index('--minutes'); minutes = float(argv[k + 1]); del argv[k:k + 2]
    level, plan_path, out_path = argv
    lv = cw.Level(level)
    src = open(plan_path, encoding='utf-8').read()
    hashed = bool(re.search(r'^\s*#\s*==', src, flags=re.M))
    first = src.splitlines()[0] if src.startswith('#') and not re.match(r'^\s*#\s*==', src) else ''
    plan = cw.parse_plan(lv, re.sub(r'^\s*#\s*==', '==', src, flags=re.M))
    titles, acts, part = [], [], []
    for a, x in plan:
        if a == '=':
            titles.append(x)
            continue
        acts.append((a, x)); part.append(max(len(titles) - 1, 0))
    untitled = not titles
    if untitled:
        titles = ['plan']
    R = Rules(lv)
    order = list(range(len(acts)))
    budget = sum(a == 'b' for a, _ in acts)
    st, need = lv.init, []
    for i in order:
        need.append(R.reach(st, acts[i][1]))
        st = R.do(st, acts[i])
        assert st is not None, 'illegal action %d' % (i + 1)
    assert cw.won(lv, st), 'plan does not win to begin with'
    c0 = best = cost(R, acts, order)
    print('start: %d actions, %d switches, travel %d' % best)
    deadline = time.time() + minutes * 60
    while time.time() < deadline:
        improved = False
        o2 = regroup(R, acts, need, order, window)
        if o2 != order and check(R, acts, need, o2, budget):
            c = cost(R, acts, o2)
            if c < best:
                order, best, improved = o2, c, True
                print('  regroup -> %d actions, %d switches, travel %d' % best)
        while time.time() < deadline:
            o2, c = merge_runs(R, acts, need, order, budget, best, deadline)
            if o2 is order:
                break
            order, best, improved = o2, c, True
            print('  run moved -> %d actions, %d switches, travel %d' % best)
        while True:
            o2, n = cut_loops(R, acts, order)
            if not n or not check(R, acts, need, o2, budget):
                break
            order, best, improved = o2, cost(R, acts, o2), True
            print('  loop of %d cut -> %d actions, %d switches' % (n, best[0], best[1]))
        while time.time() < deadline:
            o2, n = cut_undone(R, acts, need, order, budget, deadline)
            if not n:
                break
            order, best, improved = o2, cost(R, acts, o2), True
            print('  %s -> %d actions, %d switches' % ('undone pair cut' if n == 2 else 'spare bamboo cut', best[0], best[1]))
        o2, n = cut_detours(R, acts, need, order, budget, deadline)
        if n:
            order, best, improved = o2, cost(R, acts, o2), True
            print('  detour of %d cut -> %d actions, %d switches' % (n, best[0], best[1]))
        if not improved:
            break
    assert check(R, acts, need, order, budget)
    # write, keeping the parts (a part starts at the first action of it or of any later part)
    used = sum(acts[i][0] == 'b' for i in order)
    nb_ = sum(acts[i][0] == 'c' for i in order)
    head = first or '# %s solution' % lv.path
    head = re.sub(r'\s*\[reordered.*\]$', '', head) + ' [reordered for speed: %d actions, %d switches (was %d, %d)]' % (
        best[0], best[1], c0[0], c0[1])
    lines, shown = [head], -1
    for i in order:
        p = part[i]
        if p > shown:
            shown = p
            if not untitled:
                lines.append(('# == ' if hashed else '== ') + titles[p])
        lines.append('%s %s' % (acts[i][0], lv.names[acts[i][1]].rstrip('*')))
    open(out_path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('%d -> %d actions (%d clicks, %d bamboo), switches %d -> %d; written %s' % (
        c0[0], best[0], nb_, used, c0[1], best[1], out_path))


if __name__ == '__main__':
    main(sys.argv[1:])
