"""Text pictures of a level, shared by flat_pictures.py and walkthrough3d.py.

Every cell is 4 characters wide and uses the in-game notation: lowercase = glass, UPPERCASE =
concrete, *r = powder, ~ = water, . = empty, # = wall, SEA = sea lantern, LMP = lamp.
A cell can be marked:  [bl] = use bamboo on it,  (BL) = click it,  {Y } = the landmark named in
the text.
"""
import cw

MARKS = {'b': '[]', 'c': '()', 'l': '{}'}


def sym(v):
    if v == 0:
        return '.'
    if v == cw.WATER:
        return '~'
    if cw.is_powder(v):
        return '*' + cw.COLORS[(v - cw.POWDER) // 2]
    cn = cw.COLORS[cw.color_of(v)]
    return cn.upper() if v & 1 else cn


def cell_text(lv, st, p, tok, marks):
    if p is None:
        return {'SEA': 'SEA ', 'LAMP': 'LMP ', '#': ' #  '}.get(tok, '    ')
    k = lv.index[p]
    s = sym(st[k])
    m = marks.get(k)
    if m:
        a, b = MARKS[m]
        return (a + s + b).ljust(4)
    return (' ' + s).ljust(4)


def grid_rows(lv, gname, layer=None):
    """[(row number, [(col, coord or None, token)])] for one grid (one layer of a cube grid).
    A vertical grid's shared row is filled in from the flat grid's cells."""
    g, rows = lv.layout[gname]
    nums = getattr(lv, 'rownums', {}).get(gname, {})
    out, cur, r = [], None, 0
    for i, row in enumerate(rows):
        if isinstance(row, tuple) and row[0] == 'layer':
            cur, r = row[1], 0
            continue
        r = nums.get(i, r + 1)                           # true row number ('0:' rows in front of row 1)
        if layer is not None and cur != layer:
            continue
        if row is None:                                  # vertical grid's shared row
            flat = next(gg for gg in lv.grids if gg['kind'] == 'flat')
            frow = dict(grid_rows(lv, flat['name']))[flat['shared']]
            row = [(c, (c, 0, 0) if p is not None else None, t) for c, p, t in frow]
        out.append((r, row))
    return out


def picture(lv, st, gname, layer=None, marks=None, rows=None, cols=None, label=None):
    """Lines of text for one grid (or one layer).  rows/cols: (lo, hi) to crop, inclusive."""
    marks = marks or {}
    data = grid_rows(lv, gname, layer)
    if rows:
        data = [(r, row) for r, row in data if rows[0] <= r <= rows[1]]
    allc = [c for _, row in data for c, _, _ in row]
    if not allc:
        return []
    c0, c1 = min(allc), max(allc)
    if cols:
        c0, c1 = max(c0, cols[0]), min(c1, cols[1])
    lines = []
    if label:
        lines.append(label)
    lines.append('     ' + ''.join((' %-3d' % c) for c in range(c0, c1 + 1)).rstrip())
    for r, row in data:
        at = {c: (p, t) for c, p, t in row}
        cells = ''.join(cell_text(lv, st, *at[c], marks) if c in at else '    ' for c in range(c0, c1 + 1))
        lines.append('%4d ' % r + cells.rstrip())
    return lines


def moving(lv, st, x):
    """Chains that a click on x would move: [(cells from x outward, move direction)]."""
    return [(p, d) for p, d in cw.chains_at(lv, st, x) if lv.nb[x][d] >= 0 and st[lv.nb[x][d]] == 0]


def side_by_side(left, right, gap=6, title_l='BEFORE', title_r='AFTER'):
    w = max((len(l) for l in left), default=0)
    out = [title_l.ljust(w + gap) + title_r]
    for i in range(max(len(left), len(right))):
        a = left[i] if i < len(left) else ''
        b = right[i] if i < len(right) else ''
        out.append((a.ljust(w + gap) + b).rstrip())
    return out
