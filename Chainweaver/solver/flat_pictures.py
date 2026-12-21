"""Add a picture of the board under every step of a flat-level walkthrough.

Usage: .venv/Scripts/python flat_pictures.py LEVEL WALKTHROUGH OUT
  WALKTHROUGH is the text from cube_walkthrough.py.  Its step sentences and [bamboo ...; click ...]
  lines are kept; under each step comes the board BEFORE the step with the blocks to bamboo in
  [ ] and the block to click in ( ).  Every step is replayed on the real rules while writing.
"""
import re
import sys

import cw
from pictures import picture, moving

LEVEL, WALK, OUT = sys.argv[1:4]
lv = cw.Level(LEVEL)
grids = [g['name'] for g in lv.grids]
KIND = {g['name']: g['kind'] for g in lv.grids}

LEGEND = [
    'Pictures: each one is the board BEFORE the step, drawn the way you typed it (row numbers down',
    'the left, column numbers along the top).  Lowercase = glass, UPPERCASE = concrete, . = empty,',
    '# = wall, SEA = sea lantern.  [bl] = use bamboo on this block.  (BL) = click this block.',
]
if len(grids) > 1:
    LEGEND.append('Both grids are drawn: %s.' % ', '.join(
        '%s (%s)' % (g, {'flat': 'lying flat', 'vertical': 'standing up'}.get(KIND[g], KIND[g])) for g in grids))


def board(st, marks):
    out = []
    for g in grids:
        lab = None if len(grids) == 1 else 'Grid %s (%s)' % (
            g, {'flat': 'lying flat', 'vertical': 'standing up; its shared row is drawn from grid A'}.get(KIND[g], KIND[g]))
        out += ['    ' + l for l in picture(lv, st, g, marks=marks, label=lab)]
    return out


BR = re.compile(r'^\s*\[(.*)\]\s*$')
lines = open(WALK).read().splitlines()
TITLE = re.sub(r'(?<=[a-z])(?=[A-Z0-9])', ' ', LEVEL.replace('\\', '/').split('/')[-1].replace('.txt', ''))   # Blue1 -> Blue 1
lines[0] = re.sub(r'^\S+\.txt', TITLE, lines[0])
res, st = [], lv.init
legend_done = False
for i, line in enumerate(lines):
    m = BR.match(line)
    if not m:
        if not legend_done and line.startswith('PART '):
            res += LEGEND + ['']
            legend_done = True
        res.append(line)
        continue
    res.append(line)
    acts = []
    for part in m.group(1).split(';'):
        w = part.split()
        if w[0] == 'bamboo':
            acts += [('b', lv.cell(x)) for x in w[1:]]
        elif w[0] == 'click':
            x = lv.cell(w[1])
            n = int(w[2][1:]) if len(w) > 2 and w[2].startswith('x') else 1
            acts.append(('c', x, n))
    marks = {}
    for a in acts:
        marks[a[1]] = 'b' if a[0] == 'b' else marks.get(a[1], 'c')
    res += board(st, marks)
    res.append('')
    for a in acts:
        if a[0] == 'b':
            st = cw.bamboo(st, a[1])
            continue
        x, n = a[1], a[2]
        for j in range(n):
            ch = moving(lv, st, x)
            new = cw.click(lv, st, x)
            assert new is not None, line
            if j < n - 1:
                assert len(ch) == 1, line
                x = lv.nb[x][ch[0][1]]
            st = new
res += ['', 'FINAL BOARD - %s' % ('won' if cw.won(lv, st) else 'NOT WON')]
res += board(st, {})
assert cw.won(lv, st)
open(OUT, 'w').write('\n'.join(res) + '\n')
print('written', OUT)
