"""Step planner for The Heart: best-first search over a menu of sub-goals ("steps").

Each step is a small exact search (heart_nb2.search) with its own goal, box and bamboo cap.  Unlike
a single search, it keeps several *different* ways to do each step (the first answer often uses up
reds a later step needs), tries the steps in every order their prerequisites allow, and prunes any
branch whose bamboo plus the minimum still needed for the unfinished lamps goes over the budget.
Lamps already lit are frozen.  Every finished plan is replayed on cw.py's rules and written out.

Usage: .venv/Scripts/python heart_plan.py LEVEL STEPS.json [--prefix PLAN] [--budget 32] [--k 3]
                                          [--max-nodes N] [--beam B] [--out-dir DIR] [--resume]
STEPS.json: list of {"name", "goal", "box" (string or list of alternatives), "bamboo", "colors": "r,bl", "click": null,
                     "needs": [...], "lamp": true/false, "min": 0, "mem": 3000, "extra": 1}
  goal syntax as heart_nb2 (CELL=VAL&...|...); lamp steps' goal is the lamp's neighbour cell.
"""
import sys, os, time, re, heapq, pickle, json, hashlib
import numpy as np
import cw
from heart_nb2 import search, WATER, POWDER

PER_STATE = 4 + 4 + 1 + 4 + 8 + 1 + 8 + 4 + 8 + 30


def val(t):
    if t == '.': return 0
    if t == '~': return WATER
    if t[0] == '*': return cw.powder(cw.CIDX[t[1:].lower()])
    return cw.enc(cw.CIDX[t.lower()], t[0].isupper())


def parse_goal(lv, goal_s):
    alts = []
    for alt in goal_s.split('|'):
        conds = []
        for c in alt.split('&'):
            mm = re.fullmatch(r'(\w+)([=!])(.+)', c)
            conds.append((lv.cell(mm.group(1)), mm.group(2) == '=', val(mm.group(3))))
        alts.append(conds)
    return alts


def goal_holds(alts, st):
    return any(all((st[k] == v) == eq for k, eq, v in conds) for conds in alts)


def box_cells(lv, box_s, freeze=()):
    def rng(p):
        a = p[1:].split('-')
        return int(a[0]), int(a[-1])
    boxes = [[rng(p) for p in b.split(',')] for b in box_s.split('+')]
    fz = set(freeze)
    return [k for k in range(lv.n)
            if k not in fz and any(z1 <= -lv.coord[k][1] <= z2 and r1 <= lv.coord[k][2] <= r2 and c1 <= lv.coord[k][0] <= c2
                                   for (z1, z2), (r1, r2), (c1, c2) in boxes)]


class Finder:
    """Runs heart_nb2.search for one step and returns up to maxg goal plans."""
    def __init__(self, lv):
        self.lv = lv
        self.nb = np.array(lv.nb, np.int32)
        self.below = self.nb[:, 3].copy()

    def find(self, s0, goal_s, box_s, max_b, colors='r', click=None, freeze=(), reach=True,
             mem=3000, maxg=200, extra=1):
        lv = self.lv
        alts = parse_goal(lv, goal_s)
        if goal_holds(alts, s0):
            return 'met', 0, [([], s0)]
        box = box_cells(lv, box_s, freeze)
        pos_d = {k: i for i, k in enumerate(box)}
        gc, ge, gv, gg = [], [], [], []
        ngrp = 0
        for conds in alts:
            possible, cc = True, []
            for k, eq, v in conds:
                if k not in pos_d:
                    if (s0[k] == v) != eq:
                        possible = False
                    continue
                cc.append((pos_d[k], eq, v))
            if not possible or not cc:
                continue
            for p, e, v in cc:
                gc.append(p); ge.append(e); gv.append(v); gg.append(ngrp)
            ngrp += 1
        if ngrp == 0:
            return 'impossible', 0, []
        ok_glass = {cw.enc(cw.CIDX[c], False) for c in colors.split(',')}
        bam_ok = np.array([not (s0[k] and not s0[k] & 1 and s0[k] < POWDER and s0[k] not in ok_glass)
                           for k in box], np.bool_)
        inbox = np.zeros(lv.n, np.bool_); inbox[box] = True
        pw = sorted((k for k in range(lv.n) if cw.is_powder(s0[k])), key=lambda k: lv.coord[k][1])
        cand = set(pw)
        for k in pw:
            p = self.below[k]
            while p >= 0:
                cand.add(int(p)); p = self.below[p]
        powder_cells = np.array(sorted(cand, key=lambda k: lv.coord[k][1]), np.int32)
        click_ok = np.ones(256, np.bool_)
        if click:
            click_ok[:] = False
            for c in click.split(','):
                click_ok[cw.enc(cw.CIDX[c], True)] = True
        m = len(box)
        cap = int(mem * 1e6 / PER_STATE)
        rng = np.random.default_rng(12345)
        Z = rng.integers(0, 2 ** 63, size=(m, 256), dtype=np.int64).astype(np.uint64)
        Z ^= rng.integers(0, 2 ** 63, size=(m, 256), dtype=np.int64).astype(np.uint64) << np.uint64(1)
        pos = np.full(lv.n, -1, np.int32)
        for i, k in enumerate(box):
            pos[k] = i
        base = np.frombuffer(s0, np.uint8).copy()
        status, u, parent, act, n, goals, ng = search(
            self.nb, base, np.array(box, np.int32), pos, inbox, self.below, powder_cells,
            np.array(gc, np.int32), np.array(ge, np.bool_), np.array(gv, np.uint8), np.array(gg, np.int32),
            ngrp, max_b, bam_ok, click_ok, cap, cap * 10, Z, reach, maxg, extra)
        out = []
        for gi in range(ng):
            u = int(goals[gi])
            acts = []
            while parent[u] >= 0:
                a = int(act[u])
                acts.append(('c', box[a]) if a >= 0 else ('b', box[-a - 1]))
                u = int(parent[u])
            acts.reverse()
            s = s0
            for a, x in acts:
                s = cw.click(lv, s, x) if a == 'c' else cw.bamboo(s, x)
                if s is None:
                    break
            if s is not None and goal_holds(alts, s):
                out.append((acts, s))
        tag = {0: 'none', 1: 'found', 2: 'cap'}[status]
        return tag, n, out


def diverse(results, s0, k, score=None):
    """Up to k results per bamboo count, chosen far apart (cells changed from s0).
    With score (state -> number of extra steps it also finishes), the k come from the best-scoring
    results, plus the most different lower-scoring one, so a free bonus step is never thrown away."""
    byb = {}
    for acts, s in results:
        byb.setdefault(sum(a == 'b' for a, _ in acts), []).append((acts, s))
    pick = []
    for b in sorted(byb):
        rs = byb[b]
        if score is not None:
            sc = [score(s) for _, s in rs]
            top = max(sc)
            rest = [r for r, x in zip(rs, sc) if x < top]
            rs = [r for r, x in zip(rs, sc) if x == top]
            pick += [(b, a, s) for _, a, s in diverse(rs, s0, k)]
            if rest:
                pick += [(b, a, s) for _, a, s in diverse(rest, s0, 1)]
            continue
        sigs = [frozenset((i, s[i]) for i in range(len(s)) if s[i] != s0[i]) for _, s in rs]
        chosen = [0]
        while len(chosen) < min(k, len(rs)):
            best, bd = -1, -1
            for i in range(len(rs)):
                if i in chosen:
                    continue
                d = min(len(sigs[i] ^ sigs[j]) for j in chosen)
                if d > bd:
                    best, bd = i, d
            if bd <= 0:
                break
            chosen.append(best)
        pick += [(b, rs[i][0], rs[i][1]) for i in chosen]
    return pick


def main():
    args = sys.argv[1:]
    def opt(name, default):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
        return default
    prefix = opt('--prefix', None)
    budget = int(opt('--budget', 32))
    K = int(opt('--k', 3))
    max_nodes = int(opt('--max-nodes', 400))
    beam = int(opt('--beam', 4))      # positions expanded per (finished steps, bamboo) combination
    out_dir = opt('--out-dir', 'levels/plan')
    W = float(opt('--w', 1))          # weight on the estimate of bamboo still ahead
    order = opt('--order', 'progress')  # progress: most lamps + required steps done first; cost: cheapest first
    resume = '--resume' in args
    if resume:
        args.remove('--resume')
    dump = '--dump' in args      # write every expanded position's plan to node_N.txt
    if dump:
        args.remove('--dump')
    level, steps_path = args
    os.makedirs(out_dir, exist_ok=True)
    log = open(os.path.join(out_dir, 'log.txt'), 'a', encoding='utf-8')
    def say(*a):
        line = ' '.join(str(x) for x in a)
        print(line, flush=True)
        log.write(line + '\n'); log.flush()

    lv = cw.Level(level)
    steps = json.load(open(steps_path))
    for s in steps:
        s['alts'] = parse_goal(lv, s['goal'])
        s.setdefault('needs', []); s.setdefault('lamp', False); s.setdefault('min', 0)
        s.setdefault('colors', 'r'); s.setdefault('click', None); s.setdefault('mem', 1500)
        s.setdefault('extra', 1); s.setdefault('freeze', [])
        s.setdefault('hold', False); s.setdefault('uses', [])
    names = [s['name'] for s in steps]
    lamps = [s for s in steps if s['lamp']]
    finder = Finder(lv)

    def mark(st, done):
        done = set(done)
        changed = True
        while changed:
            changed = False
            for s in steps:
                if s['name'] not in done and all(n in done for n in s['needs']) and goal_holds(s['alts'], st):
                    done.add(s['name']); changed = True
        return frozenset(done)

    def est(done):        # ordering only (never prunes): typical cost still ahead for unlit lamps
        return sum(s.get('est', 0) for s in steps if s['name'] not in done)

    # progress = lamps plus steps marked "progress" (the floor-blue chain); ties are broken by bamboo
    # and estimate only (never by "more steps done", which rewarded free drops that waste reds)
    progress_names = {s['name'] for s in steps if s['lamp'] or s.get('progress')}

    def rank(u, done):
        c = u + W * est(done)
        if order == 'progress':
            return (-len(progress_names & done), c, 0)
        return (c, 0, 0)

    def lower(done):
        return sum(s['min'] for s in lamps if s['name'] not in done) + \
               sum(s['min'] for s in steps if not s['lamp'] and s.get('required') and s['name'] not in done)

    ckpt = os.path.join(out_dir, 'frontier.pkl')
    if resume and os.path.exists(ckpt):
        heap, seen, counter, nodes, best, per = pickle.load(open(ckpt, 'rb'))
        say('resumed: %d open, %d seen, %d expanded' % (len(heap), len(seen), nodes))
    else:
        s0, plan, used = lv.init, [], 0
        if prefix:
            for p in cw.parse_plan(lv, open(prefix).read()):
                if p[0] == '=':
                    plan.append(('=', p[1] if len(p) > 1 else ''))
                    continue
                s0 = cw.click(lv, s0, p[1]) if p[0] == 'c' else cw.bamboo(s0, p[1])
                assert s0 is not None, 'prefix fails'
                plan.append(p); used += p[0] == 'b'
        done0 = mark(s0, ())
        say('start: used %d, done %s' % (used, sorted(done0)))
        counter = 0
        heap = [(rank(used, done0), counter, used, s0, tuple(plan), done0)]
        seen = {hashlib.sha1(s0).digest(): used}
        nodes = 0
        best = None
        per = {}

    t_start = time.time()
    while heap and nodes < max_nodes:
        key, _, used, st, plan, done = heapq.heappop(heap)
        if per.get((done, used), 0) >= beam:
            continue
        per[(done, used)] = per.get((done, used), 0) + 1
        nodes += 1
        lit = [s['name'] for s in lamps if s['name'] in done]
        say('\n#%d  key %s  used %d  done %s' % (nodes, key, used, ','.join(sorted(done))))
        if dump:
            write_plan(lv, plan, os.path.join(out_dir, 'node_%d.txt' % nodes), 'node %d, %d bamboo' % (nodes, used))
        if best is None or (len(lit), -used) > (best[0], -best[1]):
            best = (len(lit), used)
            write_plan(lv, plan, os.path.join(out_dir, 'best_partial.txt'), '%d lamps, %d bamboo' % best)
        if all(s['name'] in done for s in lamps):
            ok = cw_win(lv, plan)
            path = os.path.join(out_dir, 'solution_%d.txt' % used)
            write_plan(lv, plan, path, 'all lamps, %d bamboo, replay win %s' % (used, ok))
            say('*** SOLUTION: %d bamboo, replay win %s -> %s' % (used, ok, path))
            if ok:
                break
            continue
        def frozen(user):
            # lit lamps, and finished "hold" pieces still in place, can't change (except for the step that uses them)
            out = []
            for h in steps:
                if (h['lamp'] or h['hold']) and h['name'] in done and h['name'] not in user['uses']:
                    for conds in h['alts']:
                        if all((st[k] == v) == eq for k, eq, v in conds):
                            out += [k for k, eq, v in conds]
                            break
            return out
        rest_min = lower(done)
        for s in steps:
            if s['name'] in done or not all(n in done for n in s['needs']) or s.get('auto'):
                continue   # "auto" steps are only recorded when they happen as a side effect
            room = budget - used - (rest_min - (s['min'] if s['name'] not in done and (s['lamp'] or s.get('required')) else 0))
            mb = min(s['bamboo'], room)
            if mb < 0:
                continue
            t0 = time.time()
            res, tags = [], []
            for bx in (s['box'] if isinstance(s['box'], list) else [s['box']]):
                tag, n, r = finder.find(st, s['goal'], bx, mb, s['colors'], s['click'],
                                        frozen(s) + [lv.cell(c) for c in s['freeze']], True, s['mem'], 200, s['extra'])
                res += r
                tags.append('%s/%d' % (tag, n))
            base = len(done) + 1
            picks = diverse(res, st, K, lambda s2, nm=s['name']: len(mark(s2, done | {nm})) - base)
            say('  %-10s max %d: %s, %d goals -> %s  (%.1fs)' % (
                s['name'], mb, ' '.join(tags), len(res), ' '.join('%db/%da' % (b, len(a)) for b, a, _ in picks), time.time() - t0))
            for b, acts, s2 in picks:
                d2 = mark(s2, done | {s['name']})
                u2 = used + b
                h = hashlib.sha1(s2).digest()
                if seen.get(h, 99) <= u2:
                    continue
                seen[h] = u2
                if u2 + lower(d2) > budget:
                    continue
                counter += 1
                heapq.heappush(heap, (rank(u2, d2), counter, u2, s2,
                                      plan + (('=', s['name']),) + tuple(acts), d2))
        if nodes % 5 == 0:
            pickle.dump((heap, seen, counter, nodes, best, per), open(ckpt, 'wb'))
    pickle.dump((heap, seen, counter, nodes, best, per), open(ckpt, 'wb'))
    say('stopped after %d nodes, %d open, %.0fs' % (nodes, len(heap), time.time() - t_start))


def write_plan(lv, plan, path, title):
    with open(path, 'w') as f:
        f.write('# %s\n' % title)
        for p in plan:
            if p[0] == '=':
                f.write('== %s\n' % p[1])
            else:
                f.write('%s %s\n' % (p[0], lv.names[p[1]]))


def cw_win(lv, plan):
    s = lv.init
    for p in plan:
        if p[0] == '=':
            continue
        s = cw.click(lv, s, p[1]) if p[0] == 'c' else cw.bamboo(s, p[1])
        if s is None:
            return False
    return cw.won(lv, s) if hasattr(cw, 'won') else None


if __name__ == '__main__':
    main()
