"""Interactive step-through viewer: one HTML page per level (2D and 3D).

The page shows the board in 3D (three.js, loaded from the web), highlights the block to click or
bamboo next, outlines the chains that will move with an arrow for the direction, and animates each
move.  The walkthrough's own wording is shown beside it (parsed from levels/<Name>.txt).

Usage:
    py Chainweaver/tools/viewer.py --all                       # every level -> Chainweaver/viewer/*.html
    py Chainweaver/tools/viewer.py LEVEL PLAN WALKTHROUGH OUT   # one level (WALKTHROUGH may be missing)

In the page: Right/Left = next/previous click, Shift+Right/Left = next/previous step, Space = play,
F = focus (fade blocks far from the action), W = walls, C = reset camera, drag = rotate,
right-drag = pan, wheel = zoom, click a step in the list to jump there.  page.html#12 opens after
12 actions.

P = practice sandbox: the game rules run in the page (same as cw.py), so any block can be clicked
(Shift+click = bamboo), with undo/redo.  K = check: on the solution route, a few clicks from it
(found by a short search, about 2 s at most), or off it (cells that differ from the closest
point on the route are marked).  H = the same plus the next click back toward the route.
"""
import glob
import json
import os
import re
import sys

import cw

NAMES = {'bk': 'black', 'bn': 'brown', 'bl': 'blue', 'pk': 'pink', 'l': 'lime', 'r': 'red', 'p': 'purple',
         'o': 'orange', 'y': 'yellow', 'g': 'green', 'w': 'white', 'a': 'aqua', 'm': 'magenta', 'gr': 'gray'}
HEX = {'bk': '#26262b', 'bn': '#835432', 'bl': '#3c44aa', 'pk': '#f38baa', 'l': '#80c71f', 'r': '#c0302a',
       'p': '#8932b8', 'o': '#f9801d', 'y': '#fed83d', 'g': '#5e7c16', 'w': '#ececec', 'a': '#169c9c',
       'm': '#c74ebd', 'gr': '#6b7376'}
MOVES = {
    'above': ['right', 'left', 'up (toward you)', 'down (deeper)', 'back', 'forward (toward the front)'],
    'wall': ['right', 'left', 'up', 'down', 'toward you', 'toward the wall'],
    'flat': ['right', 'left', 'up', 'down', 'out', 'in'],
    'iso': ['right', 'left', 'up', 'down', 'toward you', 'away from you'],
}


def value_info(v):
    if v == cw.WATER:
        return {'c': '#3a7bd5', 'k': 'water', 'n': 'water'}
    if cw.is_powder(v):
        c = cw.COLORS[(v - cw.POWDER) // 2]
        return {'c': HEX[c], 'k': 'powder', 'n': NAMES[c] + ' powder'}
    c = cw.COLORS[cw.color_of(v)]
    return {'c': HEX[c], 'k': 'conc' if v & 1 else 'glass', 'n': NAMES[c] + (' concrete' if v & 1 else ' glass')}


def pretty(lv, name):
    m = re.match(r'^([A-Z])L(-?\d+)R(-?\d+)C(-?\d+)$', name)
    if m and m.group(1) == 'H':      # The Heart: rows from the layer's own first row, blocks from the row's left end
        L, r, c = (int(v) for v in m.groups()[1:])
        if not hasattr(lv, '_heart_rows'):
            lv._heart_rows = {}
            for (x, ml, z) in lv.coord:
                rr = lv._heart_rows.setdefault(-ml, {})
                lo, hi = rr.get(z, (x, x))
                rr[z] = (min(lo, x), max(hi, x))
        rows = lv._heart_rows[L]
        n = c - rows[r][0] + 1
        return 'layer %d, row %d, %d%s block from the left' % (L, r - min(rows) + 1, n,
                                                               {1: 'st', 2: 'nd', 3: 'rd'}.get(n if n < 20 else n % 10, 'th'))
    if m:
        return 'layer %s, row %s, column %s' % m.groups()[1:]
    m = re.match(r'^([A-Z])(-?\d+)C(-?\d+)\*?$', name)
    if m:
        pre = 'grid %s, ' % m.group(1) if len(lv.grids) > 1 else ''
        return '%srow %s, column %s' % (pre, m.group(2), m.group(3))
    return name


def fixed_cells(lv):
    """Walls, sea lanterns and lamps with their 3D positions."""
    out, seen = [], set()
    for gname, (g, rows) in lv.layout.items():
        nums = lv.rownums.get(gname, {})
        layer, r = 0, 0
        for i, row in enumerate(rows):
            if isinstance(row, tuple) and row[0] == 'layer':
                layer, r = row[1], 0
                continue
            r = nums.get(i, r + 1)
            if row is None:
                continue
            for c, p, t in row:
                if p is None and t in ('#', 'SEA', 'LAMP'):
                    q = lv._coord(g, r, c, layer)
                    if q not in seen and q not in lv.index:
                        seen.add(q)
                        out.append([q[0], q[1], q[2], t])
    return out


def parse_walkthrough(path):
    """[(actions in step, [text lines])] from a walkthrough file, or [] if it can't be read."""
    if not os.path.exists(path):
        return []
    L = open(path, encoding='utf-8').read().split('\n')
    steps = []
    if any(re.match(r'^STEP \d+', l) for l in L):
        i = 0
        while i < len(L):
            m = re.match(r'^STEP \d+\s+\(([^)]*)\)', L[i])
            if not m:
                i += 1
                continue
            cnt = sum(int(n) for n, _ in re.findall(r'(\d+) (bamboo|clicks?)', m.group(1)))
            text = []
            i += 1
            while i < len(L) and L[i].strip() and not L[i].startswith(('STEP', '===', 'PART')) \
                    and not re.match(r'^\s*(Layer |BEFORE|-?\d)', L[i]):
                s, st = L[i], L[i].strip()
                if text and s.startswith('    ') and not st.startswith(('->', '(exact')):
                    text[-1] += ' ' + st
                else:
                    text.append(st)
                i += 1
            steps.append((cnt, text))
        return steps
    for i, l in enumerate(L):
        m = re.match(r'^\s{1,4}(\d+)\. (.*)', l)
        if not m:
            continue
        text = [m.group(2).strip()]
        br = next((L[j].strip() for j in range(i + 1, min(len(L), i + 4)) if L[j].strip().startswith('[')), None)
        if br is None:
            return []
        cnt = 0
        for part in br.strip('[]').split(';'):
            w = part.split()
            if not w:
                continue
            if w[0] == 'bamboo':
                cnt += len(w) - 1
            elif w[0] == 'click':
                mm = re.search(r'\bx(\d+)\b', part)
                cnt += int(mm.group(1)) if mm else 1
        steps.append((cnt, text))
    return steps


def build(level, plan_path, walk_path):
    lv = cw.Level(level)
    src = open(level, encoding='utf-8').read()
    is_cube = any(g['kind'] == 'cube' for g in lv.grids)
    flat2d = all(p[2] == 0 for p in lv.coord)
    view = ('above' if 'view: above' in src else 'wall') if is_cube else ('flat' if flat2d else 'iso')
    words = MOVES[view]

    text = open(plan_path, encoding='utf-8').read()
    text = re.sub(r'^\s*#\s*==', '==', text, flags=re.M)
    plan = cw.parse_plan(lv, text)
    parts, actions = [], []
    st = lv.init
    vals = set(v for v in st if v)
    part = -1
    for a, x in plan:
        if a == '=':
            parts.append(x)
            part = len(parts) - 1
            continue
        mv = []
        if a in 'cq':
            mv = [(p, d) for p, d in cw.chains_at(lv, st, x) if lv.nb[x][d] >= 0 and st[lv.nb[x][d]] == 0]
            new = cw.click(lv, st, x, a == 'q')
        else:
            new = cw.bamboo(st, x)
        assert new is not None, ('illegal action', a, lv.names[x])
        df = [[k, st[k], new[k]] for k in range(lv.n) if st[k] != new[k]]
        vals.update(v for v in new if v)
        what = value_info(st[x])['n']
        if a == 'b':
            desc = 'Bamboo %s (%s)' % (pretty(lv, lv.names[x]), what)
        else:
            desc = '%s %s (%s)' % ('Quick click' if a == 'q' else 'Click', pretty(lv, lv.names[x]), what)
            if len(mv) == 1:
                desc += ' - the %s moves 1 %s' % ('pair' if len(mv[0][0]) == 2 else 'chain of %d' % len(mv[0][0]),
                                                  words[mv[0][1]])
            elif mv:
                desc += ' - %d chains move at once: %s' % (len(mv), ', '.join(words[d] for _, d in mv))
        actions.append({'a': a, 'x': x, 'df': df, 'mv': [[p, d] for p, d in mv], 'p': max(part, 0),
                        'd': desc})
        st = new
    won = cw.won(lv, st)
    sp = level[:-4] + '_stations.json'          # where to hover for each action (made by stations.py, no longer kept)
    if os.path.exists(sp):
        sts = json.load(open(sp))['actions']
        if len(sts) == len(actions):
            for ac, t in zip(actions, sts):
                ac['eye'] = t['eye']; ac['aim'] = t.get('aim', list(lv.coord[ac['x']]))
        else:
            print('  note: %s does not match the plan - stations.py is gone; delete the file or recreate it from git history' % sp)

    steps = []
    parsed = parse_walkthrough(walk_path)
    if parsed and sum(c for c, _ in parsed) == len(actions):
        k = 0
        for c, t in parsed:
            if c == 0:
                continue
            steps.append({'t': t, 'a': k, 'n': c, 'p': actions[k]['p']})
            k += c
    else:
        if parsed:
            print('  note: %s has %d actions, plan has %d - using plain step text'
                  % (walk_path, sum(c for c, _ in parsed), len(actions)))
        steps = [{'t': [ac['d']], 'a': i, 'n': 1, 'p': ac['p']} for i, ac in enumerate(actions)]

    title = re.sub(r'(?<=[a-z])(?=[A-Z0-9])', ' ', os.path.basename(level).replace('.txt', ''))
    nb = sum(1 for a in actions if a['a'] == 'b')
    # practice sandbox: bamboo turns any glass to concrete, powder landing in water turns to concrete
    for v in list(vals):
        if cw.is_powder(v):
            vals.add(cw.enc((v - cw.POWDER) // 2, True))
        elif v != cw.WATER and not v & 1:
            vals.add(v | 1)
    data = {
        'title': title,
        'sub': ('no solution stored yet - practice only' if not actions else
                '%d clicks, %d bamboo%s' % (len(actions) - nb, nb, '' if won else ' (plan does not win!)')),
        'view': view, 'cube': is_cube,
        'cells': [list(p) for p in lv.coord],
        'names': [pretty(lv, nm) for nm in lv.names],
        'raw': list(lv.names),                    # cell names as cw.py writes them (for 'Copy my moves')
        'fixed': fixed_cells(lv),
        'targets': lv.targets,
        'pal': {str(v): value_info(v) for v in sorted(vals)},
        'init': list(lv.init),
        'actions': actions,
        'steps': steps,
        'parts': parts or ['Plan'],
        # for the practice sandbox (the game rules run in the page)
        'nb': [list(t) for t in lv.nb],
        'lamps': lv.lamp_groups,
        'bamboo': lv.bamboo if lv.bamboo is not None else 999,
        'powder': lv.has_powder,
        'collide': cw.COLLIDE,
    }
    return data


def write(data, out):
    blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    html = TEMPLATE.replace('/*TITLE*/', data['title']).replace('/*DATA*/', blob)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)


def main(argv):
    if argv and argv[0] == '--all':
        here = os.path.dirname(os.path.abspath(__file__))
        outdir = os.path.join(here, '..', 'viewer')
        rows = []
        for plan in sorted(glob.glob(os.path.join(here, 'levels', 'source', '*_solution.txt'))):
            name = os.path.basename(plan)[:-len('_solution.txt')]
            level = os.path.join(here, 'levels', 'source', name + '.txt')
            walk = os.path.join(here, 'levels', name + '.txt')
            if not os.path.exists(level):
                continue
            data = build(level, plan, walk)
            write(data, os.path.join(outdir, name + '.html'))
            rows.append((data['title'], name, data['sub'], 'cube' if data['cube'] else data['view']))
            print('written viewer/%s.html  (%s)' % (name, data['sub']))
        links = '\n'.join('<li><a href="%s.html">%s</a> <span>%s - %s</span></li>' % (n, t, s, 'flat' if k == 'flat' else '3D')
                          for t, n, s, k in rows)
        open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8').write(INDEX.replace('/*LINKS*/', links))
        print('written viewer/index.html')
        return
    if len(argv) != 4:
        sys.exit(__doc__)
    level, plan, walk, out = argv
    data = build(level, plan, walk)
    write(data, out)
    print('written %s  (%s)' % (out, data['sub']))


INDEX = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Chainweaver viewers</title>
<style>body{background:#15171c;color:#e8e8e8;font:15px/1.6 system-ui,Segoe UI,sans-serif;padding:24px 40px}
a{color:#8fb3ff;font-weight:600;text-decoration:none}a:hover{text-decoration:underline}span{color:#99a;margin-left:8px}
ul{list-style:none;padding:0}li{margin:6px 0}</style></head><body>
<h1>Chainweaver - step-through viewers</h1><ul>
/*LINKS*/
</ul><p style="color:#99a">Right/Left arrow = next/previous click &middot; Shift+arrows = whole steps &middot; Space = play &middot;
P = practice sandbox (K = check, H = hint, U = undo back to the route) &middot; F = focus &middot; W = walls &middot; C = reset camera &middot; drag to rotate, wheel to zoom.</p></body></html>
"""

TEMPLATE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>/*TITLE*/ - Chainweaver viewer</title>
<style>
html,body{margin:0;height:100%;overflow:hidden;background:#15171c;color:#e8e8e8;font:14px/1.45 system-ui,"Segoe UI",sans-serif}
#side{position:absolute;left:0;top:0;bottom:0;width:390px;display:flex;flex-direction:column;background:#1c1f26;border-right:1px solid #2f333d}
#view{position:absolute;left:390px;right:0;top:0;bottom:0}
#head{padding:12px 16px 10px}
h1{font-size:19px;margin:0}
#sub{color:#99a;font-size:12.5px}
#bar{height:4px;background:#2a2e38}#barin{height:4px;background:#4a8cff;width:0}
#now{padding:12px 16px;background:#232834;border-bottom:1px solid #2f333d}
#part{color:#8fb3ff;font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.04em}
#stepno{font-weight:700;font-size:15px;margin:3px 0 6px}
#steptext div{margin:3px 0}
#steptext .ex{color:#99a;font-size:12.5px}
#steptext .res{color:#9fd6a0;font-size:12.5px}
#steptext .hv{color:#a8ff8f;font-size:12.5px}
#next{margin-top:9px;padding:7px 9px;background:#2e3442;border-left:3px solid #fff04a;border-radius:3px;font-size:12.5px}
#next.b{border-left-color:#4cff6a}
#btns{padding:10px 16px 9px;background:#1f232c;border-bottom:1px solid #2f333d}
#btns .row{display:flex;gap:6px;align-items:center;height:30px}#btns button{white-space:nowrap}#pbtns button{padding:5px 7px}#btns .row+.row{margin-top:6px}
#speed{font-size:12.5px;color:#99a}#speed input{flex:1}#spdv{min-width:44px;text-align:right;color:#e8e8e8;font-variant-numeric:tabular-nums}
#btns #pbtns{display:none}.practice #btns #pbtns{display:flex}.practice #btns #speed{display:none}
button{background:#2e3442;color:#eee;border:1px solid #454c5c;border-radius:4px;padding:5px 10px;cursor:pointer;font:inherit;font-size:13px}
button:hover{background:#3a4254}button.on{background:#3d5a8c;border-color:#5b7fc0}
#list{flex:1;overflow:auto;padding:4px 0 10px}
.pt{padding:10px 16px 3px;color:#8fb3ff;font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.03em}
.st{padding:4px 16px 4px 22px;cursor:pointer;font-size:12.5px;color:#aab;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.st:hover{background:#262b36}.st.cur{background:#34405a;color:#fff}.st.done{color:#6c7180}
#ctl{padding:8px 16px 10px;border-top:1px solid #2f333d;font-size:12px;color:#99a}
#ctl .row{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px}
#slices label{display:grid;grid-template-columns:62px 1fr 1fr 54px;gap:6px;align-items:center;margin:1px 0}
#slices input{width:100%}
#tip{position:absolute;pointer-events:none;background:#000d;padding:3px 7px;border-radius:3px;font-size:12px;display:none;z-index:5}
#legend{position:absolute;right:12px;top:10px;font-size:12px;color:#99a;text-align:right;pointer-events:none}
#err{position:absolute;left:420px;top:20px;color:#f88;display:none}
#prac{display:none;margin-top:4px;font-size:12.5px}
#pout{display:none;width:100%;height:110px;margin-top:6px;background:#0d0f13;color:#cfe;border:1px solid #445;font:11px monospace}
#pstat{font-size:15px;font-weight:600;font-variant-numeric:tabular-nums}
#pmsg{min-height:18px;margin-top:4px;color:#e8e8e8}#pmsg.ok{color:#9fd6a0}#pmsg.bad{color:#ffb0b0}#pmsg.dim{color:#99a}
#bret{display:none;margin:4px 0 2px;font-size:12px;padding:3px 8px}
#pbest,#phelp{color:#99a;font-size:12px;margin-top:4px}
#bprev,#bnext{min-width:70px}
.practice #prac{display:block}
.practice #steptext{display:none}.practice #bplay{visibility:hidden}
.practice .st .tx{filter:blur(4px)}.practice .st:hover .tx{filter:none}
</style>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
</head><body>
<div id="side">
  <div id="head"><h1 id="title"></h1><div id="sub"></div></div>
  <div id="bar"><div id="barin"></div></div>
  <div id="btns">
    <div class="row"><button id="bprev">&#9664; Back</button><button id="bnext">Next &#9654;</button><button id="bplay">Play</button><button id="bprac">Practice (P)</button></div>
    <div class="row" id="speed">Speed <input id="spd" type="range" min="0.4" max="10" step="0.1" value="1.3"><span id="spdv"></span></div>
    <div class="row" id="pbtns"><button id="bchk">Check (K)</button><button id="bhint">Hint (H)</button><button id="brst">Restart (R)</button><button id="bexp" title="Copy my moves as plan text, to paste to Claude">Copy moves (M)</button></div>
  </div>
  <div id="now">
    <div id="part"></div><div id="stepno"></div><div id="steptext"></div>
    <div id="next"></div>
    <div id="prac"><div id="pstat"></div><div id="pmsg"></div><button id="bret">Undo back to the route (U)</button>
      <textarea id="pout" readonly></textarea>
      <div id="pbest"></div><div id="phelp"></div></div>
  </div>
  <div id="list"></div>
  <div id="ctl">
    <div class="row"><button id="bfocus">Focus (F)</button><button id="bwalls">Walls (W)</button><button id="bcam">Reset view (C)</button><button id="beye" style="display:none">Eye view (E)</button></div>
    <div id="slices"></div>
    <div>&rarr;/&larr; click by click &middot; Shift+&rarr;/&larr; whole steps &middot; Space play &middot; P practice &middot; E eye view (3D levels with hover spots) &middot; drag rotate &middot; right-drag pan &middot; wheel zoom</div>
  </div>
</div>
<div id="view"></div><div id="tip"></div>
<div id="legend"></div>
<div id="err">Could not load three.js (needs an internet connection the first time).</div>
<script id="data" type="application/json">/*DATA*/</script>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const D = JSON.parse(document.getElementById('data').textContent);
const $ = id => document.getElementById(id);
const DIRS = [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
const N = D.actions.length;
let ANIM = 260;
$('title').textContent = D.title; $('sub').textContent = D.sub;

// ---------------------------------------------------------------- scene
const view = $('view');
const renderer = new THREE.WebGLRenderer({antialias: true});
renderer.setPixelRatio(window.devicePixelRatio);
view.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x15171c);
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 2000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.dampingFactor = 0.15;
scene.add(new THREE.HemisphereLight(0xffffff, 0x50586a, 2.2));
const sun = new THREE.DirectionalLight(0xffffff, 1.4); sun.position.set(0.4, 0.8, 0.5); camera.add(sun); scene.add(camera);

const all = D.cells.concat(D.fixed.map(f => f.slice(0, 3)));
const lo = [0,1,2].map(i => Math.min(...all.map(p => p[i]))), hi = [0,1,2].map(i => Math.max(...all.map(p => p[i])));
const center = new THREE.Vector3((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, (lo[2]+hi[2])/2);
const size = Math.max(hi[0]-lo[0], hi[1]-lo[1], hi[2]-lo[2], 4) + 1;
function resetCam() {
  const dist = size * (D.view === 'flat' ? 2.0 : D.view === 'above' ? 2.6 : 2.3);
  if (D.view === 'above') camera.position.set(center.x, center.y + dist*0.85, center.z + dist*0.5);   // front wall at the top of the screen
  else if (D.view === 'iso') camera.position.set(center.x + dist*0.35, center.y + dist*0.55, center.z + dist*0.8);
  else if (D.view === 'wall') camera.position.set(center.x + dist*0.18, center.y + dist*0.38, center.z + dist);
  else camera.position.set(center.x, center.y, center.z + dist);
  controls.target.copy(center); controls.update();
}
function resize() { const w = view.clientWidth, h = view.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
new ResizeObserver(resize).observe(view); resize(); resetCam();

// ---------------------------------------------------------------- fixed parts: walls, lanterns, lamps, targets
const G = new THREE.BoxGeometry(0.92, 0.92, 0.92), GP = new THREE.BoxGeometry(0.72, 0.72, 0.72);
const EG = new THREE.EdgesGeometry(G), EGP = new THREE.EdgesGeometry(GP);
const walls = D.fixed.filter(f => f[3] === '#');
const wallMat = new THREE.MeshLambertMaterial({color: 0x5a5f6b, transparent: true, opacity: D.cube ? 0.10 : 0.55, depthWrite: !D.cube});
const wallMesh = new THREE.InstancedMesh(G, wallMat, Math.max(walls.length, 1));
const mtx = new THREE.Matrix4();
walls.forEach((f, i) => { mtx.makeTranslation(f[0], f[1], f[2]); wallMesh.setMatrixAt(i, mtx); });
wallMesh.count = walls.length; scene.add(wallMesh);
let wallsOn = !D.cube; wallMesh.visible = wallsOn;
const pickables = [];
for (const f of D.fixed) {
  if (f[3] === '#') continue;
  const sea = f[3] === 'SEA';
  const m = new THREE.Mesh(G, new THREE.MeshLambertMaterial({color: sea ? 0x9fe8e0 : 0xffb347, emissive: sea ? 0x2a8a85 : 0x8a4a00}));
  m.position.set(f[0], f[1], f[2]); m.userData = {fixed: sea ? 'sea lantern' : 'redstone lamp'};
  scene.add(m); pickables.push(m);
}
for (const t of D.targets) {
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.0, 1.0, 1.0)),
                                   new THREE.LineBasicMaterial({color: 0xffd700, transparent: true, opacity: 0.8}));
  e.position.set(...D.cells[t]); scene.add(e);
}

// ---------------------------------------------------------------- axis labels
function label(text, pos, scale = 0.55, color = '#8a93a6') {
  const c = document.createElement('canvas'); c.width = 128; c.height = 64;
  const g = c.getContext('2d'); g.fillStyle = color; g.font = 'bold 40px system-ui,sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 64, 32);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: new THREE.CanvasTexture(c), transparent: true, depthTest: false}));
  s.position.set(...pos); s.scale.set(scale * 2, scale, 1); scene.add(s); return s;
}
const xs = [...new Set(D.cells.map(p => p[0]))].sort((a, b) => a - b);
const ys = [...new Set(D.cells.map(p => p[1]))].sort((a, b) => a - b);
const zs = [...new Set(D.cells.map(p => p[2]))].sort((a, b) => a - b);
if (D.cube) {
  for (const x of xs) label('C' + x, D.view === 'above' ? [x, hi[1] + 1.2, lo[2] - 1.3] : [x, hi[1] + 1.3, hi[2] + 0.6]);
  for (const y of ys) label('L' + (-y), [lo[0] - 1.6, y, hi[2] + 0.6]);
  for (const z of zs) label('R' + z, D.view === 'above' ? [lo[0] - 1.6, hi[1] + 1.2, z] : [hi[0] + 1.4, lo[1] - 1.2, z], 0.45);
} else if (D.view === 'flat') {
  for (const x of xs) label(String(x), [x, hi[1] + 1.1, 0]);
  for (const y of ys) label(String(-y), [lo[0] - 1.3, y, 0]);
}
$('legend').innerHTML = D.cube ? (D.view === 'above' ? 'Seen from above &middot; L = layer (L1 top) &middot; R = row (R1 front) &middot; C = column'
                                                       : 'Facing the wall &middot; L = layer (L1 top) &middot; R = row (R1 at the wall) &middot; C = column')
                               : 'Solid = concrete &middot; see-through = glass &middot; gold outline = target';
if (D.view === 'flat') { $('legend').style.top = 'auto'; $('legend').style.bottom = '10px'; }

// ---------------------------------------------------------------- blocks
let state = Uint8Array.from(D.init), ai = 0;
const blocks = new Map(), group = new THREE.Group(); scene.add(group);
function makeBlock(k, v) {
  const p = D.pal[v], glass = p.k === 'glass', water = p.k === 'water', pw = p.k === 'powder';
  const mat = new THREE.MeshLambertMaterial({color: p.c, transparent: true, opacity: glass ? 0.38 : water ? 0.3 : 1,
                                             depthWrite: !(glass || water)});
  const m = new THREE.Mesh(pw ? GP : G, mat);
  const e = new THREE.LineSegments(pw ? EGP : EG, new THREE.LineBasicMaterial({color: glass ? p.c : 0x000000, transparent: true, opacity: glass ? 0.95 : 0.4}));
  m.add(e); m.position.set(...D.cells[k]);
  m.userData = {k, v, base: mat.opacity, ebase: e.material.opacity, edge: e};
  group.add(m); blocks.set(k, m); pickables.push(m);
}
function dropBlock(k) {
  const m = blocks.get(k); group.remove(m); m.material.dispose(); m.userData.edge.material.dispose();
  blocks.delete(k); pickables.splice(pickables.indexOf(m), 1);
}
function sync() {
  for (let k = 0; k < state.length; k++) {
    const v = state[k], b = blocks.get(k);
    if (b && b.userData.v !== v) dropBlock(k);
    if (v && !blocks.has(k)) makeBlock(k, v);
  }
  applyVis();
}

// ---------------------------------------------------------------- visibility: focus + slices
let focusOn = !!D.cube, focusCells = [];
const ranges = {0: [lo[0], hi[0]], 1: [lo[1], hi[1]], 2: [lo[2], hi[2]]};
function applyVis() {
  for (const m of blocks.values()) {
    const p = m.position, k = m.userData.k, c = D.cells[k];
    let vis = true;
    for (const i of [0,1,2]) if (c[i] < ranges[i][0] || c[i] > ranges[i][1]) vis = false;
    m.visible = vis;
    let far = false;
    if (focusOn && focusCells.length) {
      let best = 99;
      for (const f of focusCells) { const q = D.cells[f]; best = Math.min(best, Math.max(Math.abs(q[0]-c[0]), Math.abs(q[1]-c[1]), Math.abs(q[2]-c[2]))); }
      far = best > 2;
    }
    m.material.opacity = far ? 0.1 : m.userData.base;
    m.material.depthWrite = !far && m.userData.base === 1;
    m.userData.edge.material.opacity = far ? 0.04 : m.userData.ebase;
  }
}
if (D.cube || D.view === 'iso') {
  const names = D.cube ? ['Columns', 'Layers', 'Rows'] : ['X', 'Y', 'Z'];
  const disp = (i, v) => (D.cube && i === 1) ? -v : v;
  for (const i of [0, 1, 2]) {
    if (lo[i] === hi[i]) continue;
    const lab = document.createElement('label');
    const a = document.createElement('input'), b = document.createElement('input'), out = document.createElement('span');
    for (const inp of [a, b]) { inp.type = 'range'; inp.min = lo[i]; inp.max = hi[i]; inp.step = 1; }
    a.value = lo[i]; b.value = hi[i];
    const upd = () => {
      let x = +a.value, y = +b.value; if (x > y) [x, y] = [y, x];
      ranges[i] = [x, y];
      const s = [disp(i, x), disp(i, y)].sort((p, q) => p - q); out.textContent = s[0] + '-' + s[1];
      applyVis();
    };
    a.oninput = b.oninput = upd;
    lab.append(Object.assign(document.createElement('span'), {textContent: names[i]}), a, b, out);
    $('slices').append(lab); upd();
  }
}

// ---------------------------------------------------------------- highlight of the next action
const hl = new THREE.Group(); scene.add(hl);
let glow = [];
function clearHL() { while (hl.children.length) hl.remove(hl.children[0]); glow = []; }
function outline(k, color, s, opacity = 1) {
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(s, s, s)),
                                   new THREE.LineBasicMaterial({color, transparent: true, opacity, depthTest: false}));
  e.position.set(...D.cells[k]); e.renderOrder = 998; hl.add(e); return e;
}
function showNext() {
  if (!practice) return drawHL(ai < N ? D.actions[ai] : null);
  drawHL(pHint);
  for (const k of pMarks) {
    outline(k, 0xff3cdc, 1.1);
    const f = new THREE.Mesh(new THREE.BoxGeometry(1.04, 1.04, 1.04), new THREE.MeshBasicMaterial({color: 0xff3cdc, transparent: true, opacity: 0.22, depthTest: false}));
    f.position.set(...D.cells[k]); f.renderOrder = 997; hl.add(f);
  }
}
function drawHL(act) {
  clearHL(); focusCells = [];
  if (!act) { applyVis(); return; }
  const col = act.a === 'b' ? 0x4cff6a : 0xfff04a;
  const box = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.1, 1.1), new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: 0.3, depthTest: false}));
  box.position.set(...D.cells[act.x]); box.renderOrder = 999; hl.add(box); glow.push(box);
  outline(act.x, col, 1.14);
  focusCells = [act.x];
  if (act.eye && !practice) {        // where to hover: a player-sized column, eye dot and sight line
    const [ex, ey, ez] = act.eye;
    if (!eyeView) {
      const body = new THREE.Mesh(new THREE.BoxGeometry(0.6, 1.8, 0.6), new THREE.MeshBasicMaterial({color: 0x7dff5a, transparent: true, opacity: 0.32, depthTest: false}));
      body.position.set(ex, ey - 0.72, ez); body.renderOrder = 996; hl.add(body);
      const be = new THREE.LineSegments(new THREE.EdgesGeometry(body.geometry), new THREE.LineBasicMaterial({color: 0x7dff5a, depthTest: false}));
      be.position.copy(body.position); be.renderOrder = 996; hl.add(be);
      const dot = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 8), new THREE.MeshBasicMaterial({color: 0xffffff, depthTest: false}));
      dot.position.set(ex, ey, ez); dot.renderOrder = 996; hl.add(dot);
    }
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(ex, ey, ez), new THREE.Vector3(...act.aim)]),
                              new THREE.LineDashedMaterial({color: 0x7dff5a, dashSize: 0.25, gapSize: 0.15, depthTest: false}));
    ln.computeLineDistances(); ln.renderOrder = 996; if (!eyeView) hl.add(ln);
  }
  for (const [path, d] of act.mv) {
    for (const q of path) { if (q !== act.x) outline(q, 0xffa640, 1.04, 0.95); focusCells.push(q); }
    const ar = new THREE.ArrowHelper(new THREE.Vector3(...DIRS[d]), new THREE.Vector3(...D.cells[act.x]), 1.7, 0x40e0ff, 0.5, 0.32);
    ar.traverse(o => { if (o.material) { o.material.depthTest = false; o.material.transparent = true; } o.renderOrder = 1000; });
    hl.add(ar);
  }
  applyVis();
}

// ---------------------------------------------------------------- eye view: stand where the hover spot is
let eyeView = false;
const hasEye = D.actions.some(a => a.eye);
function applyEye() {
  if (!eyeView) return;
  const act = D.actions[Math.min(ai, N - 1)];
  if (!act.eye) return;
  camera.fov = 70; camera.updateProjectionMatrix();
  camera.position.set(...act.eye); controls.target.set(...act.aim); controls.update();
}
function setEye(v) {
  eyeView = v && hasEye; $('beye').classList.toggle('on', eyeView);
  if (eyeView) applyEye(); else { camera.fov = 32; camera.updateProjectionMatrix(); resetCam(); }
  showNext();
}

// ---------------------------------------------------------------- stepping
const stepOf = new Array(N + 1).fill(0);
D.steps.forEach((s, i) => { for (let j = s.a; j < s.a + s.n; j++) stepOf[j] = i; });
stepOf[N] = D.steps.length - 1;
let anim = null;
function setState(act, dir) { for (const [k, o, n] of act.df) state[k] = dir > 0 ? n : o; }
function next() {
  if (anim) finishAnim();
  ANIM = timer ? Math.min(450, secs * 350) : 260;     // slower slide while playing
  if (ai >= N) return;
  const act = D.actions[ai];
  slide(act.a !== 'b' ? act.mv : [], () => { setState(act, 1); ai++; sync(); refresh(); });
}
function slide(mv, then) {      // animate the moving chains one cell, then run then()
  if (!mv.length) return then();
  const movers = [];
  for (const [path, d] of mv) for (const q of path) { const m = blocks.get(q); if (m) movers.push([m, DIRS[d]]); }
  clearHL(); anim = {t0: performance.now(), movers, then};
}
function finishAnim() {
  const a = anim; anim = null;
  for (const [m] of a.movers) m.position.set(...D.cells[m.userData.k]);
  a.then();
}
function prev() { if (anim) finishAnim(); if (ai === 0) return; ai--; setState(D.actions[ai], -1); sync(); refresh(); }
function jump(t) {
  if (anim) finishAnim();
  t = Math.max(0, Math.min(N, t));
  while (ai < t) setState(D.actions[ai++], 1);
  while (ai > t) setState(D.actions[--ai], -1);
  sync(); refresh();
}
function nextStep() { const s = stepOf[Math.min(ai, N - 1)]; const st = D.steps[s]; jump(ai < st.a + st.n ? st.a + st.n : ai + 1); }
function prevStep() { const s = stepOf[Math.min(ai, N)]; const st = D.steps[s]; jump(ai > st.a ? st.a : (s > 0 ? D.steps[s - 1].a : 0)); }

// ---------------------------------------------------------------- side panel
const list = $('list'), rows = [];
const HOVER = /^(Hover |Stay where you are)/;
let lastPart = -1;
D.steps.forEach((s, i) => {
  if (s.p !== lastPart) { lastPart = s.p; list.append(Object.assign(document.createElement('div'), {className: 'pt', textContent: 'Part ' + (s.p + 1) + ': ' + D.parts[s.p]})); }
  const r = document.createElement('div'); r.className = 'st';
  r.append(Object.assign(document.createElement('span'), {className: 'tx', textContent: (i + 1) + '. ' + (s.t.find(t => !HOVER.test(t)) || s.t[0])}));
  r.title = s.t.join('\n');
  r.onclick = () => practice ? pBegin(s.a) : jump(s.a); list.append(r); rows.push(r);
});
function esc(t) { return t.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
let curRow = -1;
function markRows(s, done) {
  rows.forEach((r, i) => { r.classList.toggle('cur', i === s && !done); r.classList.toggle('done', i < s || done); });
  if (s !== curRow && s >= 0) { curRow = s; rows[s]?.scrollIntoView({block: 'nearest'}); }
}
function refresh() {
  if (practice) return practiceView();
  const done = ai >= N, s = stepOf[Math.min(ai, N - 1)], st = D.steps[s];
  $('barin').style.width = (100 * ai / N) + '%';
  $('part').textContent = done ? 'Finished' : 'Part ' + (st.p + 1) + ' of ' + D.parts.length + ': ' + D.parts[st.p];
  if (done) {
    $('stepno').textContent = 'Done - ' + D.sub;
    $('steptext').innerHTML = '<div>The red is in place. Press Home or Shift+&larr; to go back.</div>';
    $('next').textContent = ''; $('next').style.display = 'none';
  } else {
    const within = ai - st.a;
    $('stepno').textContent = 'Step ' + (s + 1) + ' of ' + D.steps.length + (st.n > 1 ? '   (action ' + (within + 1) + ' of ' + st.n + ')' : '');
    $('steptext').innerHTML = st.t.map(t => '<div class="' + (t.startsWith('(exact') ? 'ex' : t.startsWith('->') ? 'res' : HOVER.test(t) ? 'hv' : '') + '">' + esc(t) + '</div>').join('');
    const act = D.actions[ai];
    $('next').style.display = ''; $('next').className = act.a === 'b' ? 'b' : '';
    $('next').textContent = 'Next (' + (ai + 1) + ' of ' + N + '): ' + act.d;
  }
  markRows(s, done);
  showNext(); applyEye();
}

// ---------------------------------------------------------------- controls
// play speed: seconds per click (kept between visits)
let timer = null, secs = parseFloat(localStorage.getItem('cwSpeed') || '1.3');
$('spd').value = secs;
const showSpd = () => { $('spdv').textContent = secs.toFixed(1) + ' s'; };
$('spd').oninput = () => { secs = +$('spd').value; localStorage.setItem('cwSpeed', secs); showSpd(); };
showSpd();
function tick() { if (!timer) return; if (ai >= N) { play(); return; } next(); timer = setTimeout(tick, secs * 1000); }
function play() {
  if (timer) { clearTimeout(timer); timer = null; $('bplay').textContent = 'Play'; $('bplay').classList.remove('on'); return; }
  $('bplay').textContent = 'Pause'; $('bplay').classList.add('on');
  timer = setTimeout(tick, 0);
}
function setFocus(v) { focusOn = v; $('bfocus').classList.toggle('on', v); applyVis(); }
function setWalls(v) { wallsOn = v; wallMesh.visible = v; $('bwalls').classList.toggle('on', v); }
$('bnext').onclick = () => practice ? redo() : next(); $('bprev').onclick = () => practice ? undo() : prev(); $('bplay').onclick = play;
$('bfocus').onclick = () => setFocus(!focusOn); $('bwalls').onclick = () => setWalls(!wallsOn); $('bcam').onclick = () => eyeView ? setEye(false) : resetCam();
if (hasEye) { $('beye').style.display = ''; $('beye').onclick = () => setEye(!eyeView); }
setFocus(focusOn); setWalls(wallsOn);
addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT') return;
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if (practice && !(e.ctrlKey || e.metaKey || e.altKey)) {
    if (k === 'ArrowRight' || k === 'd') redo();
    else if (k === 'ArrowLeft' || k === 'a') undo();
    else if (k === 'k') check(false);
    else if (k === 'h') check(true);
    else if (k === 'u') backToRoute();
    else if (k === 'r') restart();
    else if (k === 'm') exportMoves();
    else if (k === 'p') setPractice(false);
    else if (k === 'f') setFocus(!focusOn);
    else if (k === 'w') setWalls(!wallsOn);
    else if (k === 'c') resetCam();
    else return;
    e.preventDefault(); return;
  }
  if (practice) {     // Ctrl+Z / Ctrl+Y
    if (e.ctrlKey && k === 'z') undo(); else if (e.ctrlKey && k === 'y') redo(); else return;
    e.preventDefault(); return;
  }
  if (e.key === 'ArrowRight' || e.key === 'd') { e.shiftKey ? nextStep() : next(); }
  else if (e.key === 'ArrowLeft' || e.key === 'a') { e.shiftKey ? prevStep() : prev(); }
  else if (e.key === ' ') play();
  else if (e.key === 'Home') jump(0);
  else if (e.key === 'End') jump(N);
  else if (e.key === 'f' || e.key === 'F') setFocus(!focusOn);
  else if (e.key === 'w' || e.key === 'W') setWalls(!wallsOn);
  else if (e.key === 'c' || e.key === 'C') { eyeView ? setEye(false) : resetCam(); }
  else if ((e.key === 'e' || e.key === 'E') && hasEye) setEye(!eyeView);
  else if (e.key === 'p' || e.key === 'P') { if (eyeView) setEye(false); setPractice(true); }
  else return;
  e.preventDefault();
});

// hover: what is this block?
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(), tip = $('tip');
renderer.domElement.addEventListener('mousemove', e => {
  const r = renderer.domElement.getBoundingClientRect();
  mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const hit = ray.intersectObjects(pickables.filter(m => m.visible && (m.material.opacity > 0.1)), false)[0];
  if (!hit) { tip.style.display = 'none'; return; }
  const u = hit.object.userData;
  tip.textContent = u.fixed ? u.fixed : D.names[u.k] + ' - ' + D.pal[u.v].n;
  tip.style.display = 'block'; tip.style.left = (e.clientX + 14) + 'px'; tip.style.top = (e.clientY + 10) + 'px';
});
renderer.domElement.addEventListener('mouseleave', () => tip.style.display = 'none');

// ---------------------------------------------------------------- game rules (the same as cw.py)
const NBR = D.nb, NC = D.cells.length, WATER = 100, POWDER = 64, RED_C = 13, CY = D.cells.map(c => c[1]);
const Z1 = new Uint32Array(NC * 128), Z2 = new Uint32Array(NC * 128);
{ let s = 0x9e3779b9; const r = () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return s >>> 0; };
  for (let i = 0; i < Z1.length; i++) { Z1[i] = r(); Z2[i] = r(); } }
let H1 = 0, H2 = 0;                                  // hash of the state being changed by put()
const hkey = () => (H1 >>> 0) * 2097152 + (H2 >>> 11);
function rehash(st) { H1 = 0; H2 = 0; for (let k = 0; k < NC; k++) if (st[k]) { H1 ^= Z1[k * 128 + st[k]]; H2 ^= Z2[k * 128 + st[k]]; } return hkey(); }
function put(st, k, v) {
  const o = st[k]; if (o === v) return;
  if (o) { H1 ^= Z1[k * 128 + o]; H2 ^= Z2[k * 128 + o]; }
  if (v) { H1 ^= Z1[k * 128 + v]; H2 ^= Z2[k * 128 + v]; }
  st[k] = v;
}
function set(st, k, v, undo) { if (st[k] !== v) { undo.push(k, st[k]); put(st, k, v); } }
function revert(st, undo, mark) { for (let i = undo.length - 2; i >= mark; i -= 2) put(st, undo[i], undo[i + 1]); undo.length = mark; }
function moving(st, x) {             // chains that slide toward x when x is clicked: [[cells from x outward], dir]
  const v = st[x], out = [];
  if (!(v & 1) || v >= POWDER) return out;
  const glass = v - 1;
  for (let d = 0; d < 6; d++) {
    const path = [x]; let p = NBR[x][d];
    while (p >= 0 && st[p] === glass) { path.push(p); p = NBR[p][d]; }
    if (p >= 0 && st[p] === v) { path.push(p); const t = NBR[x][d ^ 1]; if (t >= 0 && st[t] === 0) out.push([path, d ^ 1]); }
  }
  return out;
}
function settle(st, undo, quick) {   // concrete powder falls; into water it becomes concrete
  // quick (Alt+click): only the lowest powder of a falling stack falls; the rest waits for the next click
  const pw = [], left = new Set();
  for (let k = 0; k < NC; k++) if (st[k] >= POWDER && st[k] < WATER) pw.push(k);
  pw.sort((a, b) => CY[a] - CY[b]);
  for (const k of pw) {
    let b = NBR[k][3];
    if (b < 0 || (st[b] !== 0 && st[b] !== WATER)) continue;
    if (quick && left.has(b)) continue;
    let v = st[k], p = k; set(st, k, 0, undo); left.add(k);
    for (;;) {
      b = NBR[p][3];
      if (b >= 0 && st[b] === 0) { p = b; continue; }
      if (b >= 0 && st[b] === WATER) { p = b; v = ((v - POWDER) / 2 + 1) * 2 + 1; }
      break;
    }
    set(st, p, v, undo);
  }
}
function act(st, a, x, undo, mv) {   // do click/bamboo a on x in place (changes logged in undo); false if nothing happens
  if (a === 'b') { const v = st[x]; if (!v || (v & 1) || v >= POWDER) return false; set(st, x, v | 1, undo); return true; }
  mv = mv || moving(st, x);
  if (!mv.length) return false;
  const w = new Map();
  for (const [p, d] of mv) for (const q of p) {
    const t = NBR[q][d], old = w.get(t);
    if (old !== undefined && old !== st[q]) {
      if (D.collide === 'refuse') return false;
      if (!(old & 1) && (st[q] & 1)) continue;      // glass already moving in beats concrete
    }
    w.set(t, st[q]);
  }
  const ch = new Map();
  for (const [p] of mv) for (const q of p) ch.set(q, 0);
  for (const [t, v] of w) ch.set(t, v);
  for (const [k, v] of ch) set(st, k, v, undo);
  if (D.powder) settle(st, undo, a === 'q');
  return true;
}
const won = st => D.lamps.length ? D.lamps.every(g => g.some(t => st[t] === RED_C)) : D.targets.some(t => st[t] === RED_C);

// the solution route: every position along it, looked up by hash
const route = [Uint8Array.from(D.init)];
for (const a of D.actions) { const s = Uint8Array.from(route[route.length - 1]); for (const [k, , n] of a.df) s[k] = n; route.push(s); }
const onRoute = new Map(); route.forEach((s, i) => onRoute.set(rehash(s), i));     // later index wins
const routeBamboo = [...new Set(D.actions.filter(a => a.a === 'b').map(a => a.x))];

// Search from st for the fewest clicks back onto the route (or to a win).  Iterative deepening with a
// transposition table; stops at maxNodes / maxMs.  -> {path, ri, win, depth searched}
function rejoin(start, bambooLeft, maxNodes = 400000, maxMs = 1800) {
  const st = Uint8Array.from(start), undo = [], path = [], tt = new Map(), t0 = performance.now();
  let nodes = 0, best = null, depth = 0;
  const STOP = {};
  function dfs(rem, bl) {
    const key = hkey();
    if (path.length) {
      const ri = onRoute.get(key), w = won(st);
      if (ri !== undefined || w) {
        const r = w ? N + 1 : ri;
        if (!best || r > best.r) best = {path: path.slice(), ri: w ? N : ri, win: w, r};
        return;
      }
    }
    if (!rem) return;
    const seen = tt.get(key);
    if (seen !== undefined && seen >= rem) return;
    tt.set(key, rem);
    if (++nodes > maxNodes || ((nodes & 2047) === 0 && performance.now() - t0 > maxMs)) throw STOP;
    for (let x = 0; x < NC; x++) {
      const v = st[x];
      if (!(v & 1) || v >= POWDER) continue;
      const mark = undo.length;
      if (!act(st, 'c', x, undo)) continue;
      path.push(['c', x]); dfs(rem - 1, bl); path.pop(); revert(st, undo, mark);
    }
    if (bl > 0) for (const x of routeBamboo) {
      const mark = undo.length;
      if (!act(st, 'b', x, undo)) continue;
      path.push(['b', x]); dfs(rem - 1, bl - 1); path.pop(); revert(st, undo, mark);
    }
  }
  for (let L = 1; L <= 30; L++) {
    tt.clear(); rehash(st);
    try { dfs(L, bambooLeft); } catch (e) { if (e !== STOP) throw e; break; }
    depth = L;
    if (best) break;
  }
  return {best, depth, nodes, ms: performance.now() - t0};
}

// ---------------------------------------------------------------- practice sandbox
// Play freely with the real rules.  Check (K) says whether you are still on the solution route, a few
// clicks off it, or lost; Hint (H) shows the next click back toward it.  Undo / redo at will.
let practice = false, hist = [], pos = 0, pT0 = 0, pDone = null, pChecks = 0, pHint = null, pMarks = [], pFrom = 0;
const BEST = 'cwSandbox:' + D.title;
const fx = new THREE.Group(); scene.add(fx);
const fmt = ms => { const t = Math.floor(ms / 1000); return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0'); };
const cnt = (n, w) => n + ' ' + w + (n === 1 ? '' : 's');
const clickNo = i => 'click ' + (i + 1) + ' of ' + N;
function bestText() {
  const b = JSON.parse(localStorage.getItem(BEST) || 'null');
  return b ? 'Best full run: ' + fmt(b.t) + ' (' + cnt(b.m, 'move') + ', ' + cnt(b.c, 'check') + ')  ·  ' + cnt(b.n, 'win')
           : 'No full runs yet - solve it from the start to record one.';
}
$('phelp').textContent = 'Click any block as you would in-game' + (D.bamboo ? ', Shift+click = bamboo' : '') +
  '. Back/Next (or arrows, Ctrl+Z) = undo/redo. ' + (N ? 'K = check, H = hint, U = undo back to the route, ' : '') + 'R = restart, M = copy your moves (to paste to Claude).' + (D.powder ? ' Alt+click = quick click: powder stacked on falling powder waits for your next click, like clicking back fast in-game.' : '') + (N ? ' Click a step in the list to start from there.' : '');
function say(t, cls = '') { $('pmsg').textContent = t; $('pmsg').className = cls; }
function lastOn() { for (let j = pos; j >= 0; j--) if (hist[j].ri >= 0) return j; return -1; }
function pBegin(i) {           // start the sandbox at route position i
  if (anim) finishAnim();
  state.set(route[i]); pFrom = i;
  hist = [{st: Uint8Array.from(route[i]), ri: i, b: D.actions.slice(0, i).filter(a => a.a === 'b').length, mv: 0}]; pos = 0;
  pT0 = 0; pDone = null; pChecks = 0; pHint = null; pMarks = []; say('');
  sync(); refresh();
}
function setPractice(v) {
  if (timer) play();
  if (anim) finishAnim();
  if (v === practice || (!v && !N)) return;      // no stored solution: the page is practice only
  practice = v; document.body.classList.toggle('practice', v); $('bprac').classList.toggle('on', v);
  $('bprev').innerHTML = v ? '&#8630; Undo' : '&#9664; Back'; $('bnext').innerHTML = v ? 'Redo &#8631;' : 'Next &#9654;';
  if (v) return pBegin(ai >= N ? 0 : ai);
  const j = lastOn(); ai = j >= 0 ? hist[j].ri : pFrom;     // back to the walkthrough where you left the route
  state.set(route[ai]); sync(); refresh();
}
function restart() { pBegin(pFrom); $('pout').style.display = 'none'; }
// M: your moves so far as plan text (the format cw.py reads), shown in a box and copied to the clipboard
function exportMoves() {
  const mv = hist.slice(1, pos + 1);
  const lines = ['# ' + D.title + ' - ' + cnt(mv.length, 'move') + (pFrom ? ' (started after ' + pFrom + ' solution actions)' : '') +
                 (won(state) ? ', solved' : ', not solved yet') + (pT0 ? ', ' + statText().split('  ')[0] : '')];
  for (const h of mv) lines.push(h.a + ' ' + D.raw[h.x] + '   # ' + D.names[h.x] + (h.a === 'q' ? ' (quick)' : ''));
  const txt = lines.join('\n') + '\n', box = $('pout');
  box.value = txt; box.style.display = 'block'; box.focus(); box.select();
  const ok = () => say('Copied ' + cnt(mv.length, 'move') + ' - paste them to Claude.', 'ok');
  if (navigator.clipboard) navigator.clipboard.writeText(txt).then(ok, () => say('Press Ctrl+C to copy the box below.', 'dim'));
  else { try { document.execCommand('copy'); ok(); } catch (e) { say('Press Ctrl+C to copy the box below.', 'dim'); } }
}
function show(j) { pos = j; state.set(hist[pos].st); pHint = null; pMarks = []; say(''); sync(); refresh(); }
function undo() { if (anim) finishAnim(); if (pos > 0) show(pos - 1); }
function redo() { if (anim) finishAnim(); if (pos < hist.length - 1) show(pos + 1); }
function backToRoute() { const j = lastOn(); if (j >= 0 && j < pos) { show(j); say('Back on the route (' + hist[j].ri + ' of ' + N + ' solution clicks done).', 'ok'); } }
function move(a, x) {
  if (anim) finishAnim();
  if (pDone) return;
  const h = hist[pos];
  if (a === 'b' && h.b >= D.bamboo) { flash(x, 0x888888); return say('No bamboo left (' + D.bamboo + ' in this level).', 'bad'); }
  const st = Uint8Array.from(state), mv = a !== 'b' ? moving(st, x) : [];
  if (!act(st, a, x, [], mv)) { flash(x, 0x888888); return say(a === 'b' ? 'Bamboo only works on glass.' : 'Nothing moves.', 'dim'); }
  if (!pT0) pT0 = performance.now();
  hist.length = pos + 1;
  const ri = onRoute.get(rehash(st));
  hist.push({st, ri: ri === undefined ? -1 : ri, b: h.b + (a === 'b'), mv: h.mv + 1, a, x}); pos++;
  pHint = null; pMarks = []; say('');
  slide(mv, () => {
    state.set(st); sync();
    if (won(st) && !pDone) finish();
    refresh();
  });
}
function finish() {
  pDone = {t: performance.now() - pT0};
  const moves = hist[pos].mv;
  let msg = 'Solved in ' + fmt(pDone.t) + ' - ' + cnt(moves, 'move') + ', ' + cnt(pChecks, 'check') + '.';
  if (pFrom === 0) {
    const b = JSON.parse(localStorage.getItem(BEST) || 'null');
    const better = !b || pDone.t < b.t;
    localStorage.setItem(BEST, JSON.stringify(better ? {t: pDone.t, m: moves, c: pChecks, n: (b ? b.n : 0) + 1} : {...b, n: b.n + 1}));
    if (better) msg += '  New best!';
  } else msg += '  (started at ' + clickNo(pFrom) + ', not a full run)';
  say(msg + '  R = again.', 'ok');
}
// K: where am I?   H: the same, plus the next click to make
function check(hint) {
  if (anim) finishAnim();
  const h = hist[pos];
  pChecks++; pHint = null; pMarks = [];
  if (won(state)) { say('Solved!', 'ok'); return refresh(); }
  if (!N) { say('No solution stored for this level yet, so there is nothing to check against.', 'dim'); return refresh(); }
  if (h.ri >= 0) {
    say('✔ On the solution route (' + h.ri + ' of ' + N + ' solution clicks done).', 'ok');
    if (hint) pHint = D.actions[h.ri];
    return refresh();
  }
  if (!h.chk) {
    say('Checking...', 'dim'); refresh();
    return setTimeout(() => { h.chk = rejoin(h.st, D.bamboo - h.b); if (hist[pos] === h) report(h, hint); }, 30);
  }
  report(h, hint);
}
function report(h, hint) {
  const r = h.chk, b = r.best;
  if (b) {
    const d = b.path.length, j = lastOn(), left = j >= 0 ? hist[j].ri : -1;
    say(b.win ? '✔ Off the solution route, but you can win from here in ' + cnt(d, 'click') + '.'
              : '✔ Close: ' + cnt(d, 'click') + ' get' + (d === 1 ? 's' : '') + ' you back onto the route, '
                + (b.ri < left ? 'but behind where you left it (' + b.ri + ' solution clicks done instead of ' + left + ').'
                   : b.ri > left ? 'ahead of where you left it (' + b.ri + ' of ' + N + ' solution clicks done).'
                   : 'where you left it.') + (hint ? '' : '  H shows how.'), b.ri < left ? '' : 'ok');
    if (hint) { const [a, x] = b.path[0]; pHint = {a, x, mv: a === 'c' ? moving(state, x) : []}; }
  } else {
    // closest route position by number of differing cells; outline the differences
    let bi = 0, bd = 1e9;
    route.forEach((s, i) => { let d = 0; for (let k = 0; k < NC; k++) if (s[k] !== state[k]) d++; if (d <= bd) { bd = d; bi = i; } });
    for (let k = 0; k < NC; k++) if (route[bi][k] !== state[k]) pMarks.push(k);
    const j = lastOn();
    say('✘ Off the route - no way back onto it within ' + cnt(r.depth, 'click') + '.' +
        (j >= 0 ? '  You left it ' + cnt(pos - j, 'move') + ' ago (U = undo to there).' : '') +
        '  Pink: ' + cnt(pMarks.length, 'cell') + ' different from the closest point on the route (' + bi + ' of ' + N + ' solution clicks done).', 'bad');
  }
  refresh();
}
function practiceView() {
  const h = hist[pos], j = lastOn(), ri = j >= 0 ? hist[j].ri : pFrom;
  $('barin').style.width = (N ? 100 * ri / N : 0) + '%';
  $('part').textContent = 'Practice sandbox';
  $('stepno').textContent = pDone ? 'Solved' : won(state) ? 'Solved' : 'Practice - play it your way';
  $('pstat').textContent = statText();
  $('pbest').textContent = bestText();
  $('bret').style.display = N && j >= 0 && j < pos && h.ri < 0 ? 'inline-block' : 'none';
  if (pHint) {
    $('next').style.display = ''; $('next').className = pHint.a === 'b' ? 'b' : '';
    $('next').textContent = (pHint.a === 'b' ? 'Bamboo ' : 'Click ') + D.names[pHint.x] + ' (' + D.pal[state[pHint.x]].n + ')';
  } else $('next').style.display = 'none';
  markRows(h.ri >= 0 && h.ri < N ? stepOf[h.ri] : -1, false);
  showNext();
}
function statText() {
  const h = hist[pos], t = pDone ? pDone.t : pT0 ? performance.now() - pT0 : 0;
  return fmt(t) + '  ·  ' + cnt(h.mv, 'move') + (D.bamboo && D.bamboo < 999 ? '  ·  bamboo ' + h.b + '/' + D.bamboo : '') +
         '  ·  ' + cnt(pChecks, 'check');
}
function flash(k, color) {
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.16, 1.16, 1.16)),
                                   new THREE.LineBasicMaterial({color, transparent: true, depthTest: false}));
  const box = new THREE.Mesh(new THREE.BoxGeometry(1.08, 1.08, 1.08), new THREE.MeshBasicMaterial({color, transparent: true, opacity: 0.35, depthTest: false}));
  e.add(box); e.position.set(...D.cells[k]); e.renderOrder = 1001; e.userData.t0 = performance.now(); fx.add(e);
}
function pick(e) {
  const r = renderer.domElement.getBoundingClientRect();
  mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mouse, camera); scene.updateMatrixWorld();     // blocks made since the last frame
  // the ray goes through see-through blocks (glass, water) up to the first solid one
  const seen = [];
  for (const h of ray.intersectObjects(pickables.filter(m => m.visible && m.material.opacity > 0.1), false)) {
    if (seen.length && seen[seen.length - 1] === h.object) continue;
    seen.push(h.object); if (h.object.userData.fixed || h.object.material.opacity === 1) break;
  }
  const hits = seen.filter(o => !o.userData.fixed);
  if (!hits.length) return;
  if (e.shiftKey) { const g = hits.find(o => D.pal[o.userData.v].k === 'glass'); move('b', (g || hits[0]).userData.k); }
  else move(e.altKey && D.powder ? 'q' : 'c', hits[hits.length - 1].userData.k);
}
let down = null;
renderer.domElement.addEventListener('pointerdown', e => { down = e.button === 0 ? [e.clientX, e.clientY] : null; });
renderer.domElement.addEventListener('pointerup', e => {
  if (!practice || !down || e.button !== 0) return;
  const moved = Math.hypot(e.clientX - down[0], e.clientY - down[1]); down = null;
  if (moved < 6) pick(e);
});
$('bprac').onclick = () => setPractice(!practice); $('bhint').onclick = () => check(true); $('bchk').onclick = () => check(false);
$('brst').onclick = restart; $('bret').onclick = backToRoute; $('bexp').onclick = exportMoves;

// ---------------------------------------------------------------- loop
sync(); if (N) refresh(); else setPractice(true);    // no stored solution: open straight into practice
const h0 = parseInt(location.hash.slice(1)); if (h0 > 0) jump(h0);     // page.html#12 opens after 12 actions
addEventListener('hashchange', () => { const h = parseInt(location.hash.slice(1)); if (h >= 0 && !practice) jump(h); });
renderer.setAnimationLoop(now => {
  if (anim) {
    const t = Math.min(1, (now - anim.t0) / ANIM), e = t * t * (3 - 2 * t);
    for (const [m, dv] of anim.movers) { const c = D.cells[m.userData.k]; m.position.set(c[0] + dv[0]*e, c[1] + dv[1]*e, c[2] + dv[2]*e); }
    if (t >= 1) finishAnim();
  }
  const pulse = 0.22 + 0.16 * Math.sin(now / 180);
  for (const g of glow) g.material.opacity = pulse;
  for (const f of [...fx.children]) { const t = (now - f.userData.t0) / 700; if (t >= 1) fx.remove(f); else { f.material.opacity = 1 - t; f.children[0].material.opacity = 0.35 * (1 - t); } }
  if (practice && pT0 && !pDone) { const txt = statText(); if ($('pstat').textContent !== txt) $('pstat').textContent = txt; }
  controls.update(); renderer.render(scene, camera);
});
</script>
<script>setTimeout(() => { if (!document.querySelector('#view canvas')) document.getElementById('err').style.display = 'block'; }, 4000);</script>
</body></html>
"""

if __name__ == '__main__':
    main(sys.argv[1:])
