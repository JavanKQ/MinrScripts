"""Strict reach check (open faces top/bottom/left/right): every click must be on an open face or touch
air connected to one.  Usage: reach_check.py LEVEL PLAN"""
import sys, os
sys.argv = [sys.argv[0], sys.argv[1], '-', os.devnull, '1', '1', '1', 'YL6R1C5=r'] + sys.argv[2:3]
PLAN = sys.argv.pop()
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reach_stage.py')).read().split("plan = [p for p")[0].replace("cache=True", "cache=False"))
plan = [p for p in cw.load_plan(lv, PLAN) if p[0] != '=']
st, bad = lv.init, []
for i, (a, x) in enumerate(plan, 1):
    ok = clickable(np.frombuffer(st, dtype=np.uint8), NB, face)[0]
    if not ok[x]:
        bad.append((i, lv.names[x]))
    st = cw.click(lv, st, x)
    assert st is not None, (i, lv.names[x])
print('clicks %d, strict reach violations %d %s, won %s' % (len(plan), len(bad), bad, cw.won(lv, st)))
