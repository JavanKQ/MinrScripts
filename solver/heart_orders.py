"""Order search for The Heart: try the remaining steps in every allowed order, each step found by
the whole-map novelty search (heart_nov.py, reach rule on), depth-first, cheapest answer first.

Every step's goal also requires everything already finished to still hold (lit lamps, drops done,
held pieces), so a step can borrow a lamp's red but must put it back.  Branches whose bamboo plus
the minimum still needed exceed the budget are cut.  Positions already seen with no more bamboo
are skipped.  One heart_nov process at a time, memory-capped.

Usage: .venv/Scripts/python heart_orders.py LEVEL PREFIX DONE --budget 32 --out-dir DIR [--mem 4000]
  DONE: comma-separated names of steps already finished in PREFIX (or '-').
"""
import sys, os, re, subprocess, hashlib, time
import cw

FR, BK, RT, LT, FL = 'HL8R2C9=R', 'HL8R18C9=R', 'HL8R10C17=R', 'HL8R10C1=R', 'HL16R10C9=R'
# name: (goal, condition kept afterwards (None = nothing), needs, minimum bamboo, cap, released by)
STEPS = {
    'BF': (FR + '&' + BK, FR + '&' + BK, [], 2, 4, None),
    'LB': ('HL13R7C13!~', 'HL13R7C13!~', [], 1, 5, None),
    'RB': ('HL9R10C17=.', 'HL9R10C17=.', [], 1, 5, 'RT'),
    'FB': ('HL14R10C9!BL', 'HL14R10C9!BL', ['LB'], 3, 4, None),
    'RT': (RT, RT, ['RB'], 1, 3, None),
    'LT': (LT, LT, [], 1, 3, None),
    'YD': ('HL13R11C10!~', 'HL13R11C10!~', [], 2, 4, None),
    'FP': ('HL10R10C9=R&HL11R10C9=R', 'HL10R10C9=R&HL11R10C9=R', ['YD'], 0, 3, 'FL'),
    'YC': ('HL12R10C9=.&HL13R10C9=.&HL14R10C9=.&HL15R10C9=.&HL16R10C9=.', None, ['YD', 'FB'], 4, 5, None),
    'FL': (FL, FL, ['YC', 'FP'], 0, 2, None),
}
LAMPS = {'BF', 'RT', 'LT', 'FL'}


def main():
    args = sys.argv[1:]
    def opt(n, d):
        if n in args:
            i = args.index(n); v = args[i + 1]; del args[i:i + 2]; return v
        return d
    budget = int(opt('--budget', 32)); out_dir = opt('--out-dir', 'levels/orders'); mem = opt('--mem', '4000')
    level, prefix, done0 = args
    os.makedirs(out_dir, exist_ok=True)
    lv = cw.Level(level)
    log = open(os.path.join(out_dir, 'log.txt'), 'a', encoding='utf-8')
    def say(*a):
        s = ' '.join(str(x) for x in a); print(s, flush=True); log.write(s + '\n'); log.flush()

    def replay(path):
        S, u, err = cw.replay(lv, lv.init, [p for p in cw.parse_plan(lv, open(path).read()) if p[0] != '='])
        return (None, 0) if err else (S[-1], u)

    seen = {}
    best = [None]
    count = [0]

    def keep(done):
        conds = []
        for d in done:
            k = STEPS[d][1]
            rel = STEPS[d][5]
            if k and not (rel and rel in done):
                conds.append(k)
        return conds

    def run_nov(prefix_path, goal, cap, out_path):
        cmd = [sys.executable, 'heart_nov.py', level, prefix_path, goal, 'L1-17,R0-19,C0-18',
               '--width', '2', '--bamboo', str(cap), '--colors', 'r,bl,y', '--click', 'r,bl,y', '--reach',
               '--mem', mem, '--out', out_path]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        except subprocess.TimeoutExpired:
            return None
        m = re.search(r'FOUND: (\d+) actions, (\d+) bamboo', r.stdout)
        if not m or 'NOT FOUND' in r.stdout:
            return None
        return int(m.group(2))

    def dfs(path, used, done, depth):
        st, u = replay(path)
        h = hashlib.sha1(st).digest()
        if seen.get(h, 99) <= used:
            return
        seen[h] = used
        if all(n in done for n in STEPS):
            say('*** ALL DONE at %d bamboo: %s' % (used, path))
            if best[0] is None or used < best[0][0]:
                best[0] = (used, path)
            return
        rest_min = sum(STEPS[n][3] for n in STEPS if n not in done)
        if used + rest_min > budget:
            return
        tries = []
        for n, (goal, k, needs, mn, cap, rel) in STEPS.items():
            if n in done or not all(x in done for x in needs):
                continue
            room = budget - used - (rest_min - mn)
            c = min(cap, room)
            if c < mn:
                continue
            full = '&'.join([goal] + keep(done))
            count[0] += 1
            out = os.path.join(out_dir, 'n%05d_%s.txt' % (count[0], n))
            t = time.time()
            b = run_nov(path, full, c, out)
            say('%s%s +%s: %s  (%.0fs)' % ('  ' * depth, '/'.join(sorted(done)) or '-', n,
                                          'none<=%d' % c if b is None else '%d bamboo -> %d' % (b, used + b), time.time() - t))
            if b is not None:
                tries.append((b, n, out))
        for b, n, out in sorted(tries):
            dfs(out, used + b, done | {n}, depth + 1)

    st, used = replay(prefix)
    done = frozenset() if done0 == '-' else frozenset(done0.split(','))
    say('start %s used %d done %s' % (prefix, used, sorted(done)))
    dfs(prefix, used, done, 0)
    say('finished; best %s' % (best[0],))


if __name__ == '__main__':
    main()
