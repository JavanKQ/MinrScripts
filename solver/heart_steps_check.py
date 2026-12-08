"""Checks a heart_plan steps file against known plans: every part of a known plan must fit inside
at least one search area (box) of the step it is mapped to, or the planner can't rediscover it.

Usage: .venv/Scripts/python heart_steps_check.py LEVEL STEPS.json PLAN PART=STEP[,STEP] ...
  PART is the part number (1 = first '==' section); the part's touched cells must fit one box of
  the first listed step that has a box containing them.  Prints the touched cells outside the
  closest box when none fits.
"""
import sys, json
import cw
from heart_plan import box_cells


def main():
    level, steps_path, plan_path = sys.argv[1:4]
    mapping = {}
    for a in sys.argv[4:]:
        p, s = a.split('=')
        mapping[int(p)] = s.split(',')
    lv = cw.Level(level)
    steps = {s['name']: s for s in json.load(open(steps_path))}
    parts, cur = [], None
    for p in cw.parse_plan(lv, open(plan_path).read()):
        if p[0] == '=':
            cur = [p[1] if len(p) > 1 else '', []]; parts.append(cur)
        else:
            if cur is None:
                cur = ['', []]; parts.append(cur)
            cur[1].append(p)
    st = lv.init
    for i, (title, acts) in enumerate(parts, 1):
        touched = set()
        bam = 0
        for a, x in acts:
            s2 = cw.click(lv, st, x) if a == 'c' else cw.bamboo(st, x)
            assert s2 is not None, (i, a, lv.names[x])
            touched |= {k for k in range(lv.n) if s2[k] != st[k]} | {x}
            bam += a == 'b'
            st = s2
        if i not in mapping:
            continue
        res = []
        for sn in mapping[i]:
            boxes = steps[sn]['box']
            for bx in (boxes if isinstance(boxes, list) else [boxes]):
                cells = set(box_cells(lv, bx))
                miss = touched - cells
                res.append((len(miss), sn, bx, miss))
        res.sort(key=lambda r: r[0])
        lay = {}
        for k in touched:
            x, y, z = lv.coord[k]
            lay.setdefault(-y, []).append((z, x))
        tight = '+'.join('L%d,R%d-%d,C%d-%d' % (L, min(r for r, c in v), max(r for r, c in v),
                                                   min(c for r, c in v), max(c for r, c in v))
                         for L, v in sorted(lay.items()))
        n, sn, bx, miss = res[0]
        print('part %2d %-45s %d bamboo -> %s  %s' % (i, title[:45], bam, sn,
              'OK (%s)' % bx if n == 0 else 'MISSING %d: %s' % (n, ' '.join(sorted(
                  'L%d(%d,%d)' % (-lv.coord[k][1], lv.coord[k][2] - 1, lv.coord[k][0]) for k in miss)))))
        if n:
            print('         tight box: %s' % tight)


if __name__ == '__main__':
    main()
