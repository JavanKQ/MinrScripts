"""Replay a plan on cw.py's rules and check every action against the reach rule: the clicked or
bambooed block must have an empty neighbour inside the map.  Prints any violations and the result.
Usage: .venv/Scripts/python check_reach.py LEVEL PLAN"""
import sys, cw
lv = cw.Level(sys.argv[1])
plan = [p for p in cw.parse_plan(lv, open(sys.argv[2]).read()) if p[0] != '=']
st, bad, used = lv.init, [], 0
for i, (a, x) in enumerate(plan):
    if not any(y >= 0 and st[y] == 0 for y in lv.nb[x]):
        bad.append((i + 1, a, lv.names[x]))
    st2 = cw.click(lv, st, x) if a == 'c' else cw.bamboo(st, x)
    if st2 is None:
        print('ILLEGAL MOVE at action %d: %s %s' % (i + 1, a, lv.names[x])); sys.exit(1)
    used += a == 'b'
    st = st2
print('actions %d, bamboo %d, reach violations %d %s, won %s' % (len(plan), used, len(bad), bad[:10], cw.won(lv, st)))
lit = [lv.names[g[0]] for g in lv.lamp_groups if any(st[t] == cw.enc(cw.RED, True) for t in g)]
print('lamps lit:', len(lit), lit)
