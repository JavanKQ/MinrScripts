"""Whole-map search for The Heart: fewest bamboo first, with novelty pruning (IW(1) / IW(2)).

heart_nb2.py keeps every position, so on the whole map it runs out of memory after about 4
bamboo.  This search keeps a new position only if it is "new" in a useful way:
  width 1: some block (concrete, glass or powder of a colour) sits in a cell where no kept
           position with at most as many bamboo had that block;
  width 2: or some pair of blocks (a block that just changed, with any concrete or powder block,
           or with another changed block) is together for the first time at that bamboo count
           or lower.
Positions are still expanded fewest bamboo first, then fewest clicks.  Not exact: it can miss a
plan, so a failure proves nothing.  Every plan it prints is replayed on the reference rules (cw.py).

Usage: .venv/Scripts/python heart_nov.py LEVEL PREFIX GOAL BOX [--width 2] [--bamboo N]
                                         [--colors r,bl,y] [--click r,bl,y] [--mem MB]
                                         [--out PLAN] [--only CELLS]
  GOAL and BOX as in heart_nb2.py; the whole map is  L1-17,R0-19,C0-18
"""
import sys, time, re
import numpy as np
from numba import njit
import cw
from heart_nb2 import click_inplace, settle_inplace, undo_log, WATER, POWDER, LOGMAX, MAXLEN


@njit(cache=True)
def search(nb, base, box, pos, inbox, below, powder_cells, gcell, geq, gval, ggrp, ngrp, max_b,
           bam_ok, click_ok, max_states, pool_max, Z, vcode, nv, ispair, width, reach):
    m = box.shape[0]
    parent = np.full(max_states, -1, np.int32)
    act = np.zeros(max_states, np.int32)          # >=0 click box index, <0: -(bamboo box index)-1
    bcost = np.zeros(max_states, np.int8)
    depth = np.zeros(max_states, np.int32)
    dstart = np.zeros(max_states, np.int64)
    dlen = np.zeros(max_states, np.uint8)
    hkey = np.zeros(max_states, np.uint64)
    nxtq = np.full(max_states, -1, np.int32)
    pcell = np.zeros(pool_max, np.uint16)
    pold = np.zeros(pool_max, np.uint8)
    pnew = np.zeros(pool_max, np.uint8)
    hsize = 1
    while hsize < 2 * max_states:
        hsize *= 2
    htab = np.full(hsize, -1, np.int32)
    mask = np.uint64(hsize - 1)
    head = np.full(max_b + 2, -1, np.int32)
    tail = np.full(max_b + 2, -1, np.int32)

    na = np.int64(m) * nv
    seen1 = np.full(na, 255, np.uint8)
    if width >= 2:
        seen2 = np.full(na * na, 255, np.uint8)
    else:
        seen2 = np.full(1, 255, np.uint8)
    plist = np.zeros(m, np.int64)      # pair atoms (concrete / powder) of the position being expanded
    plcell = np.zeros(m, np.int32)
    catom = np.zeros(LOGMAX, np.int64)  # atoms of the changed cells of a child
    cpair = np.zeros(LOGMAX, np.bool_)

    st = base.copy()
    pbuf = np.zeros((6, MAXLEN), np.int32)
    plen = np.zeros(6, np.int32)
    pdir = np.zeros(6, np.int32)
    wt = np.zeros(6 * MAXLEN, np.int32)
    wv = np.zeros(6 * MAXLEN, np.uint8)
    lc = np.zeros(LOGMAX, np.int32)
    lo = np.zeros(LOGMAX, np.uint8)
    stamp = np.zeros(st.shape[0], np.int32)
    firstold = np.zeros(st.shape[0], np.uint8)
    redo = np.zeros(1 << 16, np.int32)
    uc = np.zeros(LOGMAX, np.int32)
    tick = 0

    # the start position's atoms and pairs count as seen with 0 bamboo
    npl = 0
    for i in range(m):
        v = st[box[i]]
        c = vcode[v]
        if c >= 0:
            seen1[i * nv + c] = 0
            if ispair[v]:
                plist[npl] = i * nv + c
                npl += 1
    if width >= 2:
        for p in range(npl):
            for q in range(npl):
                seen2[plist[p] * na + plist[q]] = 0

    h0 = np.uint64(0)
    for i in range(m):
        h0 ^= Z[i, st[box[i]]]
    hkey[0] = h0
    htab[np.int64(h0 & mask)] = 0
    n = 1
    npool = 0
    head[0] = 0
    tail[0] = 0
    cur = 0
    for b in range(max_b + 1):
        u = head[b]
        while u >= 0:
            # move the working state from cur to u (undo up to the common ancestor, redo down)
            a = cur
            c = u
            nr = 0
            while depth[a] > depth[c]:
                for j in range(dlen[a] - 1, -1, -1):
                    q = dstart[a] + j
                    st[box[pcell[q]]] = pold[q]
                a = parent[a]
            while depth[c] > depth[a]:
                redo[nr] = c
                nr += 1
                c = parent[c]
            while a != c:
                for j in range(dlen[a] - 1, -1, -1):
                    q = dstart[a] + j
                    st[box[pcell[q]]] = pold[q]
                a = parent[a]
                redo[nr] = c
                nr += 1
                c = parent[c]
            for r in range(nr - 1, -1, -1):
                w = redo[r]
                for j in range(dlen[w]):
                    q = dstart[w] + j
                    st[box[pcell[q]]] = pnew[q]
            cur = u
            # goal?
            ok = False
            for grp in range(ngrp):
                good = True
                for g in range(gcell.shape[0]):
                    if ggrp[g] == grp:
                        same = st[box[gcell[g]]] == gval[g]
                        if same != geq[g]:
                            good = False
                            break
                if good:
                    ok = True
                    break
            if ok:
                return 1, u, parent, act, n
            # pair atoms of this position
            npl = 0
            for i in range(m):
                v = st[box[i]]
                if ispair[v]:
                    plist[npl] = i * nv + vcode[v]
                    plcell[npl] = box[i]
                    npl += 1
            hu = hkey[u]
            for i in range(m):
                x = box[i]
                v = st[x]
                if v == 0 or v == WATER or v >= POWDER:
                    continue
                if reach:                    # the player must see a face: some neighbour is empty
                    seen = False
                    for d in range(6):
                        y = nb[x, d]
                        if y >= 0 and st[y] == 0:
                            seen = True
                            break
                    if not seen:
                        continue
                nb_ = b
                aa = i
                nlog = 0
                if (v & 1) == 1:
                    if not click_ok[v]:
                        continue
                    r, nlog = click_inplace(nb, st, x, pbuf, plen, pdir, wt, wv, inbox, lc, lo, 0)
                    if r != 1:
                        continue
                    okk, nlog = settle_inplace(st, powder_cells, below, inbox, lc, lo, nlog)
                    if not okk:
                        undo_log(st, lc, lo, nlog)
                        continue
                else:
                    if b >= max_b or not bam_ok[i]:
                        continue
                    lc[0] = x
                    lo[0] = v
                    nlog = 1
                    st[x] = v | 1
                    nb_ = b + 1
                    aa = -i - 1
                # changed cells (deduplicated), hash
                tick += 1
                nu = 0
                for j in range(nlog):
                    cc = lc[j]
                    if stamp[cc] != tick:
                        stamp[cc] = tick
                        firstold[cc] = lo[j]
                        uc[nu] = cc
                        nu += 1
                h = hu
                nd = 0
                for j in range(nu):
                    cc = uc[j]
                    if firstold[cc] != st[cc]:
                        bi = pos[cc]
                        h ^= Z[bi, firstold[cc]] ^ Z[bi, st[cc]]
                        nd += 1
                if nd == 0:
                    undo_log(st, lc, lo, nlog)
                    continue
                # novelty
                nca = 0
                for j in range(nu):
                    cc = uc[j]
                    w = st[cc]
                    if firstold[cc] != w and vcode[w] >= 0:
                        catom[nca] = pos[cc] * nv + vcode[w]
                        cpair[nca] = ispair[w]
                        nca += 1
                novel = False
                for j in range(nca):
                    if seen1[catom[j]] > nb_:
                        novel = True
                        break
                if not novel and width >= 2:
                    for j in range(nca):
                        aj = catom[j] * na
                        for t in range(npl):
                            c2 = plcell[t]
                            if stamp[c2] == tick and firstold[c2] != st[c2]:
                                continue
                            if seen2[aj + plist[t]] > nb_:
                                novel = True
                                break
                        if novel:
                            break
                        for j2 in range(nca):
                            if j2 != j and cpair[j2] and seen2[aj + catom[j2]] > nb_:
                                novel = True
                                break
                        if novel:
                            break
                if not novel:
                    undo_log(st, lc, lo, nlog)
                    continue
                slot = np.int64(h & mask)
                dup = False
                while True:
                    idx = htab[slot]
                    if idx < 0:
                        break
                    if hkey[idx] == h:
                        dup = True
                        break
                    slot = (slot + 1) & np.int64(mask)
                if dup:
                    undo_log(st, lc, lo, nlog)
                    continue
                if n >= max_states or npool + nd > pool_max:
                    return 2, -1, parent, act, n
                # mark this position's new atoms and pairs
                for j in range(nca):
                    aj = catom[j]
                    if seen1[aj] > nb_:
                        seen1[aj] = nb_
                    if width >= 2:
                        for t in range(npl):
                            c2 = plcell[t]
                            if stamp[c2] == tick and firstold[c2] != st[c2]:
                                continue
                            bt = plist[t]
                            if seen2[aj * na + bt] > nb_:
                                seen2[aj * na + bt] = nb_
                                seen2[bt * na + aj] = nb_
                        for j2 in range(nca):
                            if j2 != j and cpair[j2]:
                                bt = catom[j2]
                                if seen2[aj * na + bt] > nb_:
                                    seen2[aj * na + bt] = nb_
                                    seen2[bt * na + aj] = nb_
                dstart[n] = npool
                for j in range(nu):
                    cc = uc[j]
                    if firstold[cc] != st[cc]:
                        pcell[npool] = pos[cc]
                        pold[npool] = firstold[cc]
                        pnew[npool] = st[cc]
                        npool += 1
                dlen[n] = nd
                hkey[n] = h
                htab[slot] = n
                parent[n] = u
                act[n] = aa
                bcost[n] = nb_
                depth[n] = depth[u] + 1
                if head[nb_] < 0:
                    head[nb_] = n
                else:
                    nxtq[tail[nb_]] = n
                tail[nb_] = n
                n += 1
                undo_log(st, lc, lo, nlog)
            u = nxtq[u]
    return 0, -1, parent, act, n


def main():
    args = sys.argv[1:]
    def opt(name, default):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
        return default
    max_b = int(opt('--bamboo', 4))
    colors = opt('--colors', 'r').split(',')
    mem = float(opt('--mem', 1200))
    out_path = opt('--out', None)
    only = opt('--only', None)
    click_colors = opt('--click', None)
    width = int(opt('--width', 2))
    reach = '--reach' in args
    if reach:
        args.remove('--reach')
    level, prefix, goal_s, box_s = args

    lv = cw.Level(level)
    plan = [] if prefix == '-' else [p for p in cw.parse_plan(lv, open(prefix).read()) if p[0] != '=']
    s0 = lv.init
    for a, x in plan:
        s0 = cw.click(lv, s0, x) if a == 'c' else cw.bamboo(s0, x)
        assert s0 is not None, ('prefix fails at', a, lv.names[x])
    used = sum(a == 'b' for a, _ in plan)

    def rng(p):
        a = p[1:].split('-')
        return int(a[0]), int(a[-1])
    boxes = [[rng(p) for p in b.split(',')] for b in box_s.split('+')]
    box = [k for k in range(lv.n)
           if any(z1 <= -lv.coord[k][1] <= z2 and r1 <= lv.coord[k][2] <= r2 and c1 <= lv.coord[k][0] <= c2
                  for (z1, z2), (r1, r2), (c1, c2) in boxes)]
    pos_d = {k: i for i, k in enumerate(box)}

    def val(t):
        if t == '.': return 0
        if t == '~': return WATER
        if t[0] == '*': return cw.powder(cw.CIDX[t[1:].lower()])
        return cw.enc(cw.CIDX[t.lower()], t[0].isupper())
    gc, ge, gv, gg = [], [], [], []
    ngrp = 0
    for alt in goal_s.split('|'):
        possible = True
        conds = []
        for c in alt.split('&'):
            mm = re.fullmatch(r'(\w+)([=!])(.+)', c)
            k = lv.cell(mm.group(1))
            if k not in pos_d:
                if (s0[k] == val(mm.group(3))) != (mm.group(2) == '='):
                    possible = False
                continue
            conds.append((pos_d[k], mm.group(2) == '=', val(mm.group(3))))
        if not possible:
            continue
        for p, e, v in conds:
            gc.append(p); ge.append(e); gv.append(v); gg.append(ngrp)
        if not conds:
            print('goal already met'); sys.exit(0)
        ngrp += 1
    if ngrp == 0:
        print('no goal alternative can be met (cells outside the box)'); sys.exit(1)

    ok_glass = {cw.enc(cw.CIDX[c], False) for c in colors}
    only_set = {lv.cell(c) for c in only.split(',')} if only else None
    bam_ok = np.array([(only_set is None or k in only_set) for k in box], np.bool_)
    for i, k in enumerate(box):
        if s0[k] and not s0[k] & 1 and s0[k] < POWDER and s0[k] not in ok_glass:
            bam_ok[i] = False
    nb = np.array(lv.nb, np.int32)
    below = nb[:, 3].copy()
    inbox = np.zeros(lv.n, np.bool_); inbox[box] = True
    pw = sorted((k for k in range(lv.n) if cw.is_powder(s0[k])), key=lambda k: lv.coord[k][1])
    cand = set(pw)
    for k in pw:
        p = below[k]
        while p >= 0:
            cand.add(int(p)); p = below[p]
    powder_cells = np.array(sorted(cand, key=lambda k: lv.coord[k][1]), np.int32)
    click_ok = np.ones(256, np.bool_)
    if click_colors:
        click_ok[:] = False
        for c in click_colors.split(','):
            click_ok[cw.enc(cw.CIDX[c], True)] = True
    # atom codes: glass, concrete and powder of every colour on the map
    cols = set()
    for v in lv.init:
        if v and v != WATER:
            cols.add((v - POWDER) // 2 if POWDER <= v < WATER else v // 2 - 1)
    vals = []
    for c in sorted(cols):
        vals += [cw.enc(c, False), cw.enc(c, True), cw.powder(c)]
    vcode = np.full(256, -1, np.int32)
    ispair = np.zeros(256, np.bool_)
    for i, v in enumerate(vals):
        vcode[v] = i
        ispair[v] = bool(v & 1) and v < POWDER or POWDER <= v < WATER
    nv = len(vals)
    m = len(box)
    assert m < 65000
    na = m * nv
    table = na + (na * na if width >= 2 else 0)
    per = 4 + 4 + 1 + 4 + 8 + 1 + 8 + 4 + 8 + 30
    cap = int((mem * 1e6 - table) / per)
    assert cap > 1000, 'not enough memory for the novelty table'
    pool_max = cap * 10
    rng_ = np.random.default_rng(12345)
    Z = rng_.integers(0, 2 ** 63, size=(m, 256), dtype=np.int64).astype(np.uint64)
    Z ^= rng_.integers(0, 2 ** 63, size=(m, 256), dtype=np.int64).astype(np.uint64) << np.uint64(1)
    pos = np.full(lv.n, -1, np.int32)
    for i, k in enumerate(box):
        pos[k] = i
    base = np.frombuffer(s0, np.uint8).copy()
    print('box cells %d, width %d, atom codes %d, table %.0f MB, bamboo used before %d, state cap %d (%.0f MB)'
          % (m, width, nv, table / 1e6, used, cap, mem), flush=True)
    t0 = time.time()
    status, u, parent, act, n = search(nb, base, np.array(box, np.int32), pos, inbox, below, powder_cells,
                                       np.array(gc, np.int32), np.array(ge, np.bool_), np.array(gv, np.uint8),
                                       np.array(gg, np.int32), ngrp, max_b, bam_ok, click_ok, cap, pool_max, Z,
                                       vcode, nv, ispair, width, reach)
    dt = time.time() - t0
    if status != 1:
        print('%s: %d states, %.1fs' % ('NOT FOUND (novelty search exhausted; proves nothing)' if status == 0
                                         else 'STATE CAP', n, dt))
        sys.exit(1)
    acts = []
    while parent[u] >= 0:
        a = int(act[u])
        acts.append(('c', box[a]) if a >= 0 else ('b', box[-a - 1]))
        u = parent[u]
    acts.reverse()
    s = s0
    for a, x in acts:
        s = cw.click(lv, s, x) if a == 'c' else cw.bamboo(s, x)
        assert s is not None, 'replay failed (hash collision?)'
    print('FOUND: %d actions, %d bamboo, %d states, %.1fs' % (len(acts), sum(a == 'b' for a, _ in acts), n, dt))
    print('  ' + ' '.join(('B:' if a == 'b' else '') + lv.names[x] for a, x in acts))
    if out_path:
        old = open(prefix).read() if prefix != '-' else ''
        open(out_path, 'w').write(old + '== ' + goal_s + '\n' + ''.join('%s %s\n' % (a, lv.names[x]) for a, x in acts))
        print('written', out_path)


if __name__ == '__main__':
    main()
