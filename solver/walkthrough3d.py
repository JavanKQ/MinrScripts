"""Speedrun walkthrough for 3D levels: landmark directions plus before/after pictures.

Usage: .venv/Scripts/python walkthrough3d.py LEVEL PLAN OUT

  PLAN: 'b CELL' = bamboo, 'c CELL' = click; '== Title' or '# == Title' starts a part.

Each step says what to do in words a player standing in the level can follow, for example
"Bamboo the red pair running front-to-back, 2 left of the only yellow concrete on this layer".
A landmark is a block or clump that is one of a kind on that layer (by colour and size), so it
can be found at a glance; it is drawn in { } in the picture.  Bamboo on neighbouring blocks is
one step, and a click that walks a chain several cells is one step.  Every layer the step
touches is drawn BEFORE and AFTER.  Every step is replayed on the real rules while writing.
If LEVEL's <Name>_stations.json exists (stations.py), each step also says where to hover.
"""
import json
import os
import re
import sys

import cw
from pictures import cell_text, grid_rows, moving, side_by_side

LEVEL, PLAN, OUT = sys.argv[1:4]
lv = cw.Level(LEVEL)
SRC = open(LEVEL).read()
G = lv.grids[0]['name']
HEART = G == 'H'
TITLE = re.sub(r'(?<=[a-z])(?=[A-Z0-9])', ' ', LEVEL.replace('\\', '/').split('/')[-1].replace('.txt', ''))   # TheHeart -> The Heart
ABOVE = 'view: above' in SRC
BAMBOO = lv.bamboo or 0
RC = cw.enc(cw.RED, True)
_sp = LEVEL[:-4] + '_stations.json'
STATIONS = json.load(open(_sp))['actions'] if os.path.exists(_sp) else None
NAMES = {'bk': 'black', 'bn': 'brown', 'bl': 'blue', 'pk': 'pink', 'l': 'lime', 'r': 'red',
         'p': 'purple', 'o': 'orange', 'y': 'yellow', 'g': 'green', 'w': 'white', 'a': 'aqua', 'm': 'magenta', 'gr': 'gray'}

# ---------------------------------------------------------------- geometry and words
POS = {}
for k, (c, ml, r) in enumerate(lv.coord):
    POS[(-ml, r, c)] = k


def lrc(k):
    c, ml, r = lv.coord[k]
    return -ml, r, c


LAYERS = sorted({lrc(k)[0] for k in range(lv.n)})
ROWS = {}                                          # layer -> {file row: (first col, last col)}
for (L, r, c) in POS:
    lo, hi = ROWS.setdefault(L, {}).get(r, (c, c))
    ROWS[L][r] = (min(lo, c), max(hi, c))

if ABOVE:
    MOVE = {0: 'right', 1: 'left', 2: 'up (toward you)', 3: 'down (deeper)', 4: 'back (away from the front)',
            5: 'forward (toward the front)'}
    END = {0: 'right', 1: 'left', 2: 'top', 3: 'bottom', 4: 'back', 5: 'front'}
    ZW = ('forward', 'back')
    ZLINE = 'running front-to-back'
else:
    MOVE = {0: 'right', 1: 'left', 2: 'up', 3: 'down', 4: 'toward you', 5: 'toward the wall'}
    END = {0: 'right', 1: 'left', 2: 'top', 3: 'bottom', 4: 'near', 5: 'wall-side'}
    ZW = ('toward the wall', 'toward you')
    ZLINE = 'running from the wall toward you'


def rowno(L, r):
    """Row number as shown in the pictures (Heart: counted from the layer's own first row)."""
    return r - min(ROWS[L]) + 1 if HEART else r


def ordinal(n):
    return '%d%s' % (n, {1: 'st', 2: 'nd', 3: 'rd'}.get(n if n < 20 else n % 10, 'th'))


def exact(k):
    L, r, c = lrc(k)
    if HEART:
        return 'layer %d, row %d, %s block from the left' % (L, rowno(L, r), ordinal(c - ROWS[L][r][0] + 1))
    return 'layer %d, row %d, column %d' % (L, r, c)


def ckey(v):
    if v == cw.WATER:
        return 'water'
    if cw.is_powder(v):
        return ('*', (v - cw.POWDER) // 2)
    return cw.color_of(v)


def colname(key):
    if key == 'water':
        return 'water'
    if isinstance(key, tuple):
        return NAMES[cw.COLORS[key[1]]] + ' powder'
    return NAMES[cw.COLORS[key]]


def kind(st, cells):
    v = st[cells[0]]
    if v == cw.WATER or cw.is_powder(v):
        return ''
    ks = {st[k] & 1 for k in cells}
    return ' concrete' if ks == {1} else ' glass' if ks == {0} else ''


def line_word(cells):
    Ls, rs, cs = zip(*(lrc(k) for k in cells))
    if len(set(Ls)) == 1 and len(set(rs)) == 1:
        return 'running left-right'
    if len(set(Ls)) == 1 and len(set(cs)) == 1:
        return ZLINE
    if len(set(rs)) == 1 and len(set(cs)) == 1:
        return 'standing upright'
    return None


def phrase(st, cells, only=False):
    """'lone yellow concrete', 'red glass pair running front-to-back', 'clump of 4 green glass'."""
    key = ckey(st[cells[0]])
    col, kd, n = colname(key), kind(st, cells), len(cells)
    if key == 'water':
        return 'water' if n == 1 else '%d water blocks' % n
    if n == 1:
        return ('%s%s block' if only else 'lone %s%s') % (col, kd)
    lw = line_word(cells)
    if n == 2:
        return '%s%s pair %s' % (col, kd, lw)
    if lw:
        return 'line of %d %s%s %s' % (n, col, kd, lw)
    return 'clump of %d %s%s' % (n, col, kd)


def comps(st, L):
    """Same-colour clumps on one layer (blocks touching left/right/front/back)."""
    seen, out = set(), []
    for (L2, r, c), k in sorted(POS.items()):
        if L2 != L or k in seen or st[k] == 0:
            continue
        key, todo, comp = ckey(st[k]), [k], []
        seen.add(k)
        while todo:
            p = todo.pop()
            comp.append(p)
            for d in (0, 1, 4, 5):
                q = lv.nb[p][d]
                if q >= 0 and q not in seen and st[q] and ckey(st[q]) == key:
                    seen.add(q)
                    todo.append(q)
        out.append(sorted(comp))
    return out


def unique_comps(st, L):
    cs = comps(st, L)
    count = {}
    for c in cs:
        sig = (ckey(st[c[0]]), len(c))
        count[sig] = count.get(sig, 0) + 1
    return cs, [c for c in cs if count[(ckey(st[c[0]]), len(c))] == 1]


def offset_words(dr, dc):
    parts = []
    if dc:
        parts.append('%d %s' % (abs(dc), 'right' if dc > 0 else 'left'))
    if dr:
        parts.append('%d %s' % (abs(dr), ZW[1] if dr > 0 else ZW[0]))
    return ' and '.join(parts)


def locate(st, cells, avoid=()):
    """(mode, words, landmark cells) saying where `cells` (all on one layer) are.
    mode 'only': the cells are a whole clump that is one of a kind (words = its phrase)."""
    L = lrc(cells[0])[0]
    cs, uniq = unique_comps(st, L)
    own = [c for c in cs if set(c) & set(cells)]
    if len(own) == 1 and own[0] in uniq:
        whole = set(own[0]) == set(cells)
        if whole:
            return ('only', phrase(st, own[0], True), [])
        return ('part', 'part of the only %s on that layer' % phrase(st, own[0], True), [])
    best = None
    for u in uniq:
        if set(u) & set(cells) or set(u) & set(avoid):
            continue
        for a in u:
            La, ra, ca = lrc(a)
            for t in cells:
                _, rt, ct = lrc(t)
                d = abs(rt - ra) + abs(ct - ca)
                score = (d + (0.5 if rt != ra and ct != ca else 0) + (0.3 if len(u) > 3 else 0)
                         + (0.2 if ckey(st[a]) == cw.RED else 0))
                if best is None or score < best[0]:
                    best = (score, rt - ra, ct - ca, u)
    if best is None or best[0] > 5.5:
        return ('edge', edge_words(cells), [])
    _, dr, dc, u = best
    return ('mark', '%s from the only %s on that layer' % (offset_words(dr, dc), phrase(st, u, True)), u)


def edge_words(cells):
    """Fallback: count from the nearest edge of the layer."""
    L, r, c = lrc(cells[0])
    rows = sorted(ROWS[L])
    i, j = rows.index(r) + 1, len(rows) - rows.index(r)
    fw = ('front' if ABOVE else 'wall') if i <= j else ('back' if ABOVE else 'near side')
    rw = '%s row from the %s' % ('the' if min(i, j) == 1 else ordinal(min(i, j)), fw)
    if min(i, j) == 1:
        rw = '%s row' % fw if fw != 'wall' else 'row against the wall'
    lo, hi = ROWS[L][r]
    a, b = c - lo + 1, hi - c + 1
    if a == b:
        cw_ = 'the middle block'
    elif a == 1 or b == 1:
        cw_ = 'the %s end' % ('left' if a == 1 else 'right')
    else:
        cw_ = '%s block from the %s' % (ordinal(min(a, b)), 'left' if a < b else 'right')
    return 'in the %s, %s' % (rw.replace('the the', 'the'), cw_)


RED_LM = 'landmark: red' in SRC     # '// landmark: red' in the map: say where blocks are from the front red


def red_ref(st):
    """The red concrete block nearest the target (the 'front red')."""
    reds = [k for k in range(lv.n) if st[k] == RC]
    if not reds or not lv.targets:
        return None
    tg = [lrc(t) for t in lv.targets]
    return min(reds, key=lambda k: min(sum(abs(a - b) for a, b in zip(lrc(k), t)) for t in tg))


def red_words(st, x):
    """'1 up, 2 right and 1 toward the wall from the front red block' (None if x is red)."""
    ref = red_ref(st)
    if ref is None or ckey(st[x]) == ckey(RC):
        return None, None
    (L0, r0, c0), (L, r, c) = lrc(ref), lrc(x)
    parts = []
    if L != L0:
        parts.append('%d %s' % (abs(L - L0), 'up' if L < L0 else 'down'))
    if c != c0:
        parts.append('%d %s' % (abs(c - c0), 'right' if c > c0 else 'left'))
    if r != r0:
        parts.append('%d %s' % (abs(r - r0), ZW[1] if r > r0 else ZW[0]))
    words = ', '.join(parts[:-1]) + ' and ' + parts[-1] if len(parts) > 1 else parts[0]
    return words + ' from the front red block', ref


# ---------------------------------------------------------------- lamps and powder
LAMPW = {'HL8R2C9': 'FRONT', 'HL8R10C1': 'LEFT', 'HL8R10C17': 'RIGHT', 'HL8R18C9': 'BACK',
         'HL16R10C9': 'FLOOR'} if HEART else {}
ALLR = [lrc(k)[1] for k in range(lv.n)]
ALLC = [lrc(k)[2] for k in range(lv.n)]


def lamp_name(i):
    nm = next((s for c, s in LAMPW.items() if lv.cell(c) in lv.lamp_groups[i]), None)
    if nm:
        return nm + ' lamp'
    c, ml, r = lv.lamps[i]
    L = -ml
    if L < LAYERS[0]:
        return 'ceiling lamp'
    if L > LAYERS[-1]:
        return 'floor lamp'
    wall = ('front' if ABOVE else 'back') if r < min(ALLR) else ('back' if ABOVE else 'near') if r > max(ALLR)         else 'left' if c < min(ALLC) else 'right'
    spot = 'column %d' % c if wall in ('front', 'back', 'near') else 'row %d' % r
    return '%s-wall lamp on layer %d, %s' % (wall, L, spot)


LAMPNAME = [lamp_name(i) for i in range(len(lv.lamp_groups))]


def lamps_lit(st):
    return [i for i, grp in enumerate(lv.lamp_groups) if any(st[k] == RC for k in grp)]


def falls(before, after):
    cols = {}
    for k in range(lv.n):
        L, r, c = lrc(k)
        cols.setdefault((c, r), []).append((L, k))
    out = []
    for cells in cols.values():
        cells.sort()
        gone = [k for _, k in cells if cw.is_powder(before[k]) and after[k] != before[k]]
        land = [k for _, k in cells if after[k] != before[k] and after[k] != 0
                and (cw.is_powder(after[k]) or before[k] == cw.WATER)]
        for k, p in zip(gone, land):
            col = colname(ckey(before[k])).replace(' powder', '')
            if cw.is_powder(after[p]):
                out.append('The %s powder on layer %d falls to layer %d (still powder).' % (col, lrc(k)[0], lrc(p)[0]))
            else:
                out.append('The %s powder on layer %d falls into the water on layer %d and turns into concrete.'
                           % (col, lrc(k)[0], lrc(p)[0]))
    return out


# ---------------------------------------------------------------- pictures
def layer_lines(st, L, marks, rows=None):
    data = grid_rows(lv, G, L)
    keep = []
    for r, row in data:
        has_cell = any(p is not None for _, p, _ in row)
        has_lamp = any(t in ('LAMP', 'SEA') for _, _, t in row)
        if not (has_cell or has_lamp):
            continue
        if rows and not (rows[0] <= r <= rows[1]):
            continue
        keep.append((r, row))
    allc = [c for r, row in data for c, p, t in row if p is not None or t in ('LAMP', 'SEA')]
    c0, c1 = min(allc), max(allc)
    out = []
    if not HEART:
        out.append('     ' + ''.join(' %-3d' % c for c in range(c0, c1 + 1)).rstrip())
    for r, row in keep:
        at = {c: (p, t) for c, p, t in row}
        lab = ('%4d ' % rowno(L, r)) if r in ROWS[L] else '     '
        if HEART and r not in ROWS[L]:
            at = {c: v for c, v in at.items() if v[1] != '#'}
        out.append((lab + ''.join(cell_text(lv, st, *at[c], marks) if c in at else '    '
                                  for c in range(c0, c1 + 1))).rstrip())
    return out


def draw(before, after, marks, extra=()):
    changed = [k for k in range(lv.n) if before[k] != after[k]]
    hot = set(changed) | set(marks) | set(extra)
    out = []
    for L in sorted({lrc(k)[0] for k in hot}):
        rows = None
        if len(ROWS[L]) > 9:
            rs = [lrc(k)[1] for k in hot if lrc(k)[0] == L]
            rows = (min(rs) - 1, max(rs) + 1)
        b = layer_lines(before, L, marks, rows)
        a = layer_lines(after, L, {}, rows)
        out.append('  Layer %d%s' % (L, '' if rows is None else '  (rows %d-%d of %d)' % (
            max(rowno(L, rows[0]), 1), min(rowno(L, rows[1]), len(ROWS[L])), len(ROWS[L]))))
        w = max(len(x) for x in b + a)
        if 2 * w + 6 <= 124:
            out += ['    ' + x for x in side_by_side(b, a)]
        else:
            out += ['    BEFORE'] + ['    ' + x for x in b] + ['    AFTER'] + ['    ' + x for x in a]
    return out


# ---------------------------------------------------------------- read the plan
parts = []
for raw in open(PLAN):
    s = raw.strip()
    m = re.match(r'^(?:#\s*)?==\s*(.*)$', s)
    if m:
        parts.append((m.group(1).strip(), []))
        continue
    s = s.split('#')[0].strip()
    if not s:
        continue
    if not parts:
        parts.append(('The whole level', []))
    for piece in s.split(';'):
        a, x = piece.split()
        parts[-1][1].append((a.lower()[0], lv.cell(x)))


def nice_title(t):
    m = re.match(r'clear (\w+) ([A-Z0-9 ]+?)\s*\((\d+) bamboo\)', t)
    if m:
        n = len(m.group(2).split())
        return 'Move %d %s block%s off the red\'s path (%s bamboo)' % (
            n, NAMES.get(m.group(1), m.group(1)), '' if n == 1 else 's', m.group(3))
    return t[0].upper() + t[1:]


def adjacent_groups(cells):
    groups = []
    for k in cells:
        hit = [g for g in groups if any(q in g for q in lv.nb[k] if q >= 0)]
        g = {k}
        for h in hit:
            g |= h
            groups.remove(h)
        groups.append(g)
    return [sorted(g, key=lambda k: cells.index(k)) for g in groups]


def simple(st, x):
    """Clicking x moves exactly one chain and no powder: (new state, direction)."""
    mv = moving(lv, st, x)
    if len(mv) != 1:
        return None
    n = cw.click(lv, st, x)
    if n is None or any(cw.is_powder(st[k]) or cw.is_powder(n[k]) for k in range(lv.n) if st[k] != n[k]):
        return None
    return n, mv[0][1]


# ---------------------------------------------------------------- write
res = []
w = res.append
tot_b = sum(a == 'b' for _, acts in parts for a, _ in acts)
tot_c = sum(a == 'c' for _, acts in parts for a, _ in acts)
w('%s - speedrun walkthrough' % TITLE)
w('%d clicks and %d bamboo (of %d).' % (tot_c, tot_b, BAMBOO))
w('')
w('How to read it')
if ABOVE:
    w('  You look down from above.  Layer 1 is the top layer (nearest you); bigger numbers are deeper.')
    w('  In the pictures the front is at the top: "forward" = toward the front, "back" = away from it,')
    w('  "up" = toward you (a smaller layer number), "down" = deeper.')
else:
    w('  You stand facing the wall.  Layer 1 is the top layer.  In the pictures the wall is at the top')
    w('  (row 1) and you are at the bottom: "toward the wall" / "toward you" are along the rows.')
    w('  The "near" end of a chain is the end on your side, the "wall-side" end the one toward the wall.')
if HEART:
    w('  Rows are counted from each layer\'s own front row, and blocks from the left end of the row,')
    w('  exactly as you typed the map.')
if RED_LM:
    w('  Every block is found from the FRONT RED block (the red block nearest the sea lantern, {R } in')
    w('  the pictures): "2 up, 1 left and 1 toward the wall from the front red block" = go 2 layers up,')
    w('  1 column left and 1 row toward the wall from it.  The layer number is given too.')
else:
    w('  Landmarks: "the only X on this layer" means nothing else on that layer has that colour and size,')
    w('  so you can spot it at a glance.  Distances are counted in blocks from the landmark.')
w('  Pictures show each layer the step touches, BEFORE and AFTER.  In BEFORE:')
w('    [bl] = use bamboo on it    (BL) = click it    {Y } = the landmark named in the text')
w('  Lowercase = glass, UPPERCASE = concrete, *r = powder, ~ = water, . = empty, LMP = lamp.')
w('  "Click N times" = keep clicking the same end of the chain as it moves, N clicks in all.')
w('  A chain moves toward the end you click; where several chains end on one block, one click moves')
w('  them all.')
w('')

st = lv.init
used = 0
n = 0
prev_end = None                       # where the last walked end stopped (for "that same end")
acount = 0                            # actions done before this step (indexes STATIONS)
for pi, (title, acts) in enumerate(parts, 1):
    w('=' * 78)
    w('PART %d: %s' % (pi, nice_title(title)))
    w('=' * 78)
    i = 0
    while i < len(acts):
        n += 1
        before = st
        lines, marks, extra = [], {}, []
        nb_ = 0
        run = []
        while i < len(acts) and acts[i][0] == 'b':
            run.append(acts[i][1])
            i += 1
        click = None
        if i < len(acts) and acts[i][0] == 'c':
            x = acts[i][1]
            if not run or x in run or any(q in run for q in lv.nb[x] if q >= 0):
                click = x
        # bamboo lines
        for grp in adjacent_groups(run):
            for L in sorted({lrc(k)[0] for k in grp}):
                cells = [k for k in grp if lrc(k)[0] == L]
                what = phrase(before, cells).replace('lone ', '')
                mode, where, lm = locate(before, cells, avoid=run)
                for k in cells:
                    marks[k] = 'b'
                for k in lm:
                    marks.setdefault(k, 'l')
                if mode == 'only':
                    lines.append('Bamboo the only %s on layer %d.' % (where, L))
                else:
                    lines.append('Bamboo the %s on layer %d, %s.' % (
                        what if len(cells) > 1 else what.replace(' glass', ' glass block'), L, where))
                lines.append('    (exact: %s)' % '; '.join(exact(k) for k in cells))
        for k in run:
            st = cw.bamboo(st, k)
        nb_ = len(run)
        used += nb_
        nclicks = 0
        if click is not None:
            x = click
            mid = st
            mv = moving(lv, mid, x)
            new = cw.click(lv, mid, x)
            assert new is not None, (n, lv.names[x])
            i += 1
            nclicks = 1
            st = new
            last, d = x, None
            r = simple(mid, x)
            if r:
                d = r[1]
                while i < len(acts) and acts[i][0] == 'c' and acts[i][1] == lv.nb[last][d]:
                    r2 = simple(st, acts[i][1])
                    if not r2 or r2[1] != d:
                        break
                    st, last = r2[0], acts[i][1]
                    nclicks += 1
                    i += 1
            marks[x] = 'c' if x not in run else 'b'
            col = colname(ckey(mid[x]))
            times = '' if nclicks == 1 else ' %d times' % nclicks
            cx = 'Click' if nclicks == 1 else 'Click %dx:' % nclicks
            if x in run:
                groups = adjacent_groups(run)
                which = ''
                if len(groups) > 1:
                    g = next(g for g in groups if x in g)
                    which = ' of the layer-%d %s' % (lrc(x)[0], phrase(before, [k for k in g if lrc(k)[0] == lrc(x)[0]]).replace('lone ', ''))
                if len(mv) == 1:
                    lines.append('Then click the %s end%s%s.' % (END[mv[0][1]], which, times))
                else:
                    lines.append('Then click the block you just bamboo\'d%s.' % times)
            elif x == prev_end:
                lines.append('%s the same %s end you clicked in the last step, again.' % (cx, col))
            else:
                if len(mv) == 1:
                    path, dd = mv[0]
                    lw = line_word(path)
                    what = '%s %s' % (col, 'pair' if len(path) == 2 else 'chain of %d' % len(path))
                    what += (' ' + lw) if lw else ''
                    head = 'the %s end of the %s' % (END[dd], what)
                else:
                    head = 'the %s block where %d %s chains meet' % (col, len(mv), col)
                rw, ref = red_words(mid, x) if RED_LM else (None, None)
                if RED_LM and ckey(mid[x]) == ckey(RC) and len(mv) == 1:
                    lines.append('%s the %s end of the red %s.' % (cx, END[mv[0][1]], 'pair' if len(mv[0][0]) == 2 else 'chain'))
                elif rw:
                    marks.setdefault(ref, 'l')
                    lines.append('%s %s: %s (layer %d).' % (cx, head, rw, lrc(x)[0]))
                else:
                    mode, where, lm = locate(mid, [x])
                    for k in lm:
                        marks.setdefault(k, 'l')
                    if mode == 'only':
                        where = 'the only %s on that layer' % where
                    lines.append('%s %s on layer %d, %s.' % (cx, head, lrc(x)[0], where))
                lines.append('    (exact: %s)' % exact(x))
            if len(mv) == 1:
                lines.append('  -> the %s moves %d %s.' % ('pair' if len(mv[0][0]) == 2 else 'chain', nclicks, MOVE[mv[0][1]]))
            elif mv:
                lines.append('  -> %d chains move at once: %s.' % (len(mv), ', '.join('one ' + MOVE[dd] for _, dd in mv)))
            prev_end = lv.nb[last][d] if d is not None and lv.nb[last][d] >= 0 and nclicks else None
        elif run:
            prev_end = None
        if not run and click is None:                       # lone click not attached (should not happen)
            raise AssertionError('empty step %d' % n)
        lines += falls(before, st)
        lit_b, lit_a = set(lamps_lit(before)), set(lamps_lit(st))
        for j in sorted(lit_a - lit_b) if len(LAMPNAME) <= 6 else ():
            lines.append('** %s%s is lit **' % (LAMPNAME[j][0].upper(), LAMPNAME[j][1:]))
        for j in sorted(lit_b - lit_a) if len(LAMPNAME) <= 6 else ():
            lines.append('(The %s goes out here - it comes back later.)' % LAMPNAME[j])
        bits = []
        if nb_:
            bits.append('%d bamboo' % nb_)
        if nclicks:
            bits.append('%d click%s' % (nclicks, '' if nclicks == 1 else 's'))
        head = 'STEP %d   (%s)   bamboo used: %d of %d' % (n, ', '.join(bits), used, BAMBOO)
        if lv.lamp_groups:
            head += '   lamps lit: %d of %d' % (len(lit_a), len(lv.lamp_groups))
        w(head)
        if STATIONS is not None:
            sts = STATIONS[acount:acount + nb_ + nclicks]
            if len(sts) != nb_ + nclicks:
                raise SystemExit('stations file does not match the plan - rerun stations.py')
            hv = sts[0]['w'] + '.'
            if sts[0]['same']:
                hv = 'Stay where you are.'
            if any(not t['same'] for t in sts[1:]):
                hv += '  Follow it along as it moves.'
            lines.insert(0, hv)
        acount += nb_ + nclicks
        for l in lines:
            w('  ' + l)
        res.extend(draw(before, st, marks))
        w('')
    lit = lamps_lit(st)
    w('-' * 78)
    w('END OF PART %d.  Bamboo used: %d of %d.%s' % (
        pi, used, BAMBOO, ('  Lamps lit: %s.' % (', '.join(LAMPNAME[j].replace(' lamp', '') for j in lit) or 'none')) if HEART else
        ('  Lamps lit: %d of %d.' % (len(lit), len(lv.lamp_groups)) if lv.lamp_groups else '')))
    w('')

assert used == tot_b
w('=' * 78)
w('FINISH - %s' % ('every lamp lit / goal reached.  Press check answer.' if cw.won(lv, st) else 'NOT WON'))
w('=' * 78)
for L in LAYERS:
    w('  Layer %d' % L)
    res.extend('    ' + x for x in layer_lines(st, L, {}))
assert cw.won(lv, st), 'plan does not win'


def wrap(line, width=100):
    if len(line) <= width or line.lstrip()[:1] in '.~#[({' or re.match(r'\s*\d+ ', line) or 'BEFORE' in line:
        return [line]
    ind = len(line) - len(line.lstrip())
    import textwrap
    return textwrap.wrap(line.strip(), width, initial_indent=' ' * ind, subsequent_indent=' ' * (ind + 2)) or [line]


final = []
for line in res:
    final += wrap(line)
open(OUT, 'w').write('\n'.join(final) + '\n')
print('written', OUT, '-', n, 'steps,', used, 'bamboo, won', cw.won(lv, st))
