"""Builds the Skullerful viewer: one page per level, the index (split by section), and the Solutions
section of Skullerful.md, all from <Section>/levels/*.txt.

Usage (from the repo root):  py Skullerful/viewer.py
Then open Skullerful/index.html in a browser (works offline, no downloads).
The map has three sections, listed in SECTIONS below; each has a folder holding its level pages
(<Section>/LevelN.html) and its level files (<Section>/levels/LevelN.txt).

Each level page has two modes:
  Answer (A)   the saved solution, placed one skull at a time (Right/Left, Space = play).
  Practice (P) place skulls yourself; every rule is checked as you go and broken rules are marked.
               Click an empty square = place the selected colour (1-9 picks a colour), click a skull =
               turn it clockwise (Shift = anticlockwise), right-click = pick it up, arrow keys over a
               skull = face that way. U/Ctrl+Z undo, Ctrl+Y redo, R reset, H hint (toward the saved
               answer), C copy the board as text (paste it to Claude). The board is kept between visits.
Hover any skull, magnet or number to see what it looks at and whether its rule holds.
"""
import glob
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solver  # noqa: E402

MD = os.path.join(HERE, "Skullerful.md")

# (folder, name, number of levels in game, note shown on the index)
SECTIONS = [
    ("Bee_Canyon", "Bee Canyon", 16, "Pure puzzle. All 16 levels solved in game (2026-12-21)."),
    ("Ant_Hill", "Ant Hill", 16, "Pure puzzle. All 16 levels solved in game (2026-12-21)."),
    ("Caterpillar", "Caterpillar", 39, "Mainly puzzles, plus searching the map (Claude can only help with the puzzles)."),
]

MAIN_RULES = [
    "Place every skull you're given.",
    "Every skull meets its colour's rule.",
    "Two skulls of the same colour can't face the same direction.",
    "Magnet: in each of the 4 directions, the first skull must face the magnet.",
    "Number: exactly that many skulls face it (from any distance, straight ahead of them).",
    "Adhesive (purple, from Caterpillar island 2): every square around a group of touching adhesive heads "
    "counts as next to every other square around that group.",
]
FACING_NOTE = ("A skull faces every square straight ahead of it, to the edge of the board: all skulls on "
               "that line count, not just the first. Magnets and numbers don't block the line. "
               "Nothing blocks it: not walls, not decorations (confirmed on Bee Canyon level 15).")
STATUS = {"solved": "solved in game", "unconfirmed": "not yet confirmed in game"}


def level_key(path):
    m = re.search(r"(\d+)", os.path.basename(path))
    return (int(m.group(1)) if m else 0, path)


def given_text(given):
    return ", ".join("%d %s" % (n, solver.COLOURS[l][0]) for l, n in given.items())


def colour_table():
    return {l: {"name": name, "hex": hx, "kind": kind, "n": n, "text": solver.rule_text(l)}
            for l, (name, hx, kind, n) in solver.COLOURS.items()}


def page_file(lv):
    return os.path.splitext(os.path.basename(lv["path"]))[0] + ".html"


def write_level(lv, prev, nxt, sec):
    sol = sorted([r, c, col, d] for (r, c), (col, d) in (lv["solution"] or {}).items())
    data = {
        "name": lv["name"], "section": sec[1], "file": sec[0] + "/" + page_file(lv), "status": lv["status"] if sol else "unsolved",
        "board": lv["board"], "given": lv["given"], "solution": sol,
        "notes": lv["notes"], "colours": colour_table(), "wallsBlock": solver.WALLS_BLOCK_SIGHT,
        "adj": {"%d,%d" % k: sorted(v) for k, v in solver.adjacency(lv["board"]).items()},
        "glue": [{"heads": [list(q) for q in g], "touch": [list(q) for q in t]}
                 for g, t in solver.adhesive_groups(lv["board"])],
        "rules": MAIN_RULES, "facing": FACING_NOTE,
        "prev": page_file(prev) if prev else None, "next": page_file(nxt) if nxt else None,
        "prevName": prev["name"] if prev else "", "nextName": nxt["name"] if nxt else "",
    }
    text = PAGE.replace("__TITLE__", html.escape("%s · %s" % (lv["name"], sec[1]))).replace(
        "__DATA__", json.dumps(data).replace("</", "<\\/"))
    with open(os.path.join(HERE, sec[0], page_file(lv)), "w", encoding="utf-8") as f:
        f.write(text)


ARROWS = {"^": "\u25b2", ">": "\u25b6", "v": "\u25bc", "<": "\u25c0"}


def text_on(hx):
    """Dark or white text, whichever reads better on this background colour."""
    r, g, b = (int(hx[i:i + 2], 16) for i in (1, 3, 5))
    return "#16181d" if 0.299 * r + 0.587 * g + 0.114 * b > 150 else "#fff"


def mini_board(lv):
    """The little board on the index card, with the saved answer drawn on it (a coloured square per
    skull, an arrow for the way it faces), so the answers can be learnt at a glance."""
    sol = lv["solution"] or {}
    width = len(lv["board"][0])
    size = max(18, min(28, 236 // width - 3))
    cells = []
    for r, row in enumerate(lv["board"]):
        for c, ch in enumerate(row):
            if (r, c) in sol:
                col, d = sol[(r, c)]
                hx = solver.COLOURS[col][1]
                cells.append('<i class="s" style="background:%s;color:%s" title="%s, facing %s">%s</i>'
                             % (hx, text_on(hx), solver.COLOURS[col][0], {"^": "up", ">": "right", "v": "down", "<": "left"}[d], ARROWS[d]))
                continue
            cls = "a" if solver.is_adhesive(ch) else {"#": "w", "x": "x", "M": "m", ".": "e"}.get(ch, "n")
            n = solver.number_of(ch)
            inner = "M" if solver.is_magnet(ch) else ("" if n is None else str(n))
            cells.append('<i class="%s">%s</i>' % (cls, inner))
    return '<div class="mini" style="grid-template-columns:repeat(%d,%dpx);--sz:%dpx">%s</div>' % (
        width, size, size, "".join(cells))


def write_index(sections):
    parts = []
    for (folder, name, count, note), levels in sections:
        solved = sum(1 for lv in levels if lv["solution"] and lv["status"] == "solved")
        parts.append('<section><div class="shead"><h2 class="sec">%s</h2><span class="count">%d of %d solved</span></div>'
                     '<p class="snote">%s</p>' % (html.escape(name), solved, count, html.escape(note)))
        parts.append('<div class="grid">%s</div></section>' % "".join(cards(folder, levels))
                     if levels else '<p class="empty">Not started yet.</p></section>')
    colours = "".join('<li><span class="dot" style="background:%s"></span> <b>%s</b>: %s.</li>'
                      % (hx, name.capitalize(), solver.rule_text(l))
                      for l, (name, hx, _, _) in solver.COLOURS.items())
    rules = "".join("<li>%s</li>" % html.escape(r) for r in MAIN_RULES)
    text = (INDEX.replace("__SECTIONS__", "".join(parts)).replace("__COLOURS__", colours)
            .replace("__RULES__", rules).replace("__FACING__", html.escape(FACING_NOTE)))
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(text)


def cards(folder, levels):
    out = []
    for lv in levels:
        st = lv["status"] if lv["solution"] else "unsolved"
        label = STATUS.get(st, "no answer yet")
        dots = " ".join('<span class="chip"><span class="dot" style="background:%s"></span>%d %s</span>'
                        % (solver.COLOURS[l][1], n, solver.COLOURS[l][0]) for l, n in lv["given"].items())
        notes = "".join("<p>%s</p>" % html.escape(n) for n in lv["notes"])
        page = folder + "/" + page_file(lv)
        links = ('<a href="%s">Answer</a> <a href="%s#practice">Practice</a>' % (page, page)
                 if lv["solution"] else '<a href="%s#practice">Practice</a>' % page)
        out.append('<div class="card"><div class="top"><h2>%s</h2><span class="badge %s">%s</span></div>'
                     '%s<div class="given">%s</div>%s<div class="links">%s</div></div>'
                     % (html.escape(lv["name"]), st, label, mini_board(lv), dots, notes, links))
    return out


def write_md(sections):
    """Rewrite the Solutions section of Skullerful.md (everything from '## Solutions' on)."""
    out = ["## Solutions", "",
           "Generated from `<Section>/levels/*.txt` by `viewer.py`: edit the level files, not this section.", ""]
    for (folder, name, count, note), levels in sections:
        out += ["### %s" % name, "", note + (" No levels yet." if not levels else ""), ""]
        out += md_levels(levels)
    text = open(MD, encoding="utf-8").read()
    i = text.index("## Solutions")
    with open(MD, "w", encoding="utf-8") as f:
        f.write(text[:i] + "\n".join(out))


def md_levels(levels):
    out = []
    for lv in levels:
        st = lv["status"] if lv["solution"] else "unsolved"
        out += ["#### %s (%s)" % (lv["name"], STATUS.get(st, "no answer yet")), "```"]
        out += solver.board_text(lv["board"])
        out += ["Given: " + given_text(lv["given"]), "```"]
        out += [n for n in lv["notes"]]
        if lv["solution"]:
            out += ["```", solver.show(lv["board"], lv["solution"]), "```"]
        out.append("")
    return out


def main():
    sections = []
    for sec in SECTIONS:
        paths = sorted(glob.glob(os.path.join(HERE, sec[0], "levels", "*.txt")), key=level_key)
        sections.append((sec, [solver.load(p) for p in paths]))
    total = 0
    for sec, levels in sections:
        check(levels)
        for i, lv in enumerate(levels):
            write_level(lv, levels[i - 1] if i else None, levels[i + 1] if i + 1 < len(levels) else None, sec)
        total += len(levels)
    write_index(sections)
    write_md(sections)
    print("wrote %d level page(s) in the section folders, index.html, and the solutions in Skullerful.md" % total)


def check(levels):
    for lv in levels:
        if lv["solution"] and not solver.valid(lv["board"], lv["solution"]):
            sys.exit("%s: the saved solution breaks a rule (check with solver.py --check)" % lv["path"])
        if lv["solution"] and sorted(c for c, _ in lv["solution"].values()) != sorted(
                c for c, n in lv["given"].items() for _ in range(n)):
            sys.exit("%s: the saved solution doesn't use exactly the given skulls" % lv["path"])


INDEX = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Skullerful viewer</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;background:#15171c;color:#e8e8e8;font:14px/1.5 system-ui,"Segoe UI",sans-serif}
main{max-width:1000px;margin:0 auto;padding:28px 24px 40px}
h1{margin:0 0 4px;font-size:26px}
.sub{color:#99a;margin:0 0 22px}
a{color:#8fb3ff;text-decoration:none}a:hover{text-decoration:underline}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px}
.card{background:#1c1f26;border:1px solid #2f333d;border-radius:10px;padding:14px 16px}
.top{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}
h2{margin:0;font-size:17px}
.badge{font-size:11px;padding:1px 8px;border-radius:9px}
.badge.solved{background:#1f4d2b;color:#9fd6a0}.badge.unconfirmed{background:#4d3f1f;color:#ffd98a}.badge.unsolved{background:#4d1f1f;color:#ffb0b0}
.mini{display:grid;gap:3px;margin-bottom:10px}
.mini i{width:var(--sz);height:var(--sz);border-radius:4px;font:700 calc(var(--sz)*0.5)/var(--sz) system-ui;text-align:center;font-style:normal}
.mini .s{font-size:calc(var(--sz)*0.55);box-shadow:inset 0 0 0 1px #0004}
.mini .e{background:#2a2f3a}.mini .w{background:repeating-linear-gradient(45deg,#0c0d10 0 4px,#1a1c22 4px 8px)}
.mini .x{background:#16181d}.mini .a{background:#6a2d8f}.mini .m{background:#2a2f3a;color:#e04848}.mini .n{background:#2b2a22;color:#ffd86b}
.given{display:flex;gap:6px;flex-wrap:wrap;font-size:12.5px;color:#aab}
.chip{display:inline-flex;align-items:center;gap:5px;padding:1px 8px 1px 4px;border-radius:12px;background:#262b36}
.dot{width:12px;height:12px;border-radius:3px;display:inline-block;vertical-align:-1px}
.card p{color:#99a;font-size:12.5px;margin:8px 0 0}
.links{margin-top:10px;display:flex;gap:14px;font-weight:600}
section{margin-bottom:34px}
.shead{display:flex;align-items:baseline;gap:14px;border-bottom:1px solid #2f333d;padding-bottom:6px;margin-bottom:6px}
h2.sec{font-size:21px;margin:0}.count{color:#99a;font-size:13px}
.snote{color:#99a;margin:0 0 14px;font-size:13px}.empty{color:#6c7180;font-style:italic}
.rules{margin-top:30px;background:#1c1f26;border:1px solid #2f333d;border-radius:10px;padding:14px 20px;color:#ccd}
.rules h3{margin:6px 0;font-size:13px;color:#8fb3ff;text-transform:uppercase;letter-spacing:.04em}
.rules ul{list-style:none;padding-left:0}.rules li{margin:3px 0}
.rules p{color:#99a;font-size:13px}
</style></head><body><main>
<h1>Skullerful</h1>
<p class="sub">Every level of the Skullerful puzzle map with its answer and a practice board, by section. Built by <code>Skullerful/viewer.py</code> from each section's <code>levels/</code> folder.</p>
__SECTIONS__
<div class="rules">
<h3>Main rules</h3><ol>__RULES__</ol>
<h3>Skull colours</h3><ul>__COLOURS__</ul>
<p>__FACING__</p>
</div>
</main></body></html>
"""

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>__TITLE__ · Skullerful</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
html,body{margin:0;height:100%;overflow:hidden;background:#15171c;color:#e8e8e8;font:14px/1.45 system-ui,"Segoe UI",sans-serif}
#side{position:absolute;left:0;top:0;bottom:0;width:380px;display:flex;flex-direction:column;background:#1c1f26;border-right:1px solid #2f333d}
#view{position:absolute;left:380px;right:0;top:0;bottom:0;display:flex;align-items:center;justify-content:center}
#head{padding:10px 16px 10px;border-bottom:1px solid #2f333d}
#nav{display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:6px;gap:8px}
a{color:#8fb3ff;text-decoration:none}a:hover{text-decoration:underline}
h1{font-size:19px;margin:0}
.badge{display:inline-block;font-size:11px;padding:1px 7px;border-radius:9px;margin-left:8px;vertical-align:3px;font-weight:600}
.badge.solved{background:#1f4d2b;color:#9fd6a0}.badge.unconfirmed{background:#4d3f1f;color:#ffd98a}.badge.unsolved{background:#4d1f1f;color:#ffb0b0}
#given{margin-top:6px;display:flex;gap:6px;flex-wrap:wrap;font-size:12.5px;color:#aab}
.chip{display:inline-flex;align-items:center;gap:5px;padding:2px 8px 2px 4px;border-radius:12px;background:#262b36}
.dot{width:12px;height:12px;border-radius:3px;display:inline-block;flex:none}
#notes{margin-top:6px;color:#99a;font-size:12.5px}
#modes{display:flex;gap:6px;padding:10px 16px;border-bottom:1px solid #2f333d;background:#1f232c}
button{background:#2e3442;color:#eee;border:1px solid #454c5c;border-radius:4px;padding:5px 10px;cursor:pointer;font:inherit;font-size:13px}
button:hover{background:#3a4254}button.on{background:#3d5a8c;border-color:#5b7fc0}button:disabled{opacity:.4;cursor:default}
.panel{padding:10px 16px;border-bottom:1px solid #2f333d}
.row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
h3{margin:0 0 6px;font-size:11.5px;color:#8fb3ff;text-transform:uppercase;letter-spacing:.04em}
#steptext{font-weight:600;margin-bottom:8px;min-height:20px}
#list{max-height:190px;overflow:auto;margin-top:8px}
.st{padding:3px 8px;cursor:pointer;font-size:12.5px;color:#ccd;border-radius:3px;display:flex;gap:8px;align-items:center}
.st:hover{background:#262b36}.st.cur{background:#34405a;color:#fff}.st.later{color:#6c7180}
#tray{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}
#tray button{display:flex;align-items:center;gap:6px}
#tray .n{font-variant-numeric:tabular-nums;color:#aab}
#pmsg{min-height:18px;margin-top:8px;font-size:12.5px}
.ok{color:#9fd6a0}.bad{color:#ffb0b0}.dim{color:#99a}
#checks{flex:1;overflow:auto}
.pr{padding:3px 6px;border-radius:3px;font-size:12.5px}
.pr.bad{color:#ffb0b0}.pr.todo{color:#ffd98a}.pr.good{color:#9fd6a0}.pr:hover{background:#262b36}
details{font-size:12.5px;color:#bbc}summary{cursor:pointer;color:#8fb3ff;font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.04em}
details ol,details ul{margin:6px 0;padding-left:20px}details li{margin:2px 0}details p{color:#99a;margin:6px 0}
#keys{padding:8px 16px 10px;font-size:11.5px;color:#889;border-top:1px solid #2f333d}
#copyout{display:none;width:100%;box-sizing:border-box;height:96px;margin-top:8px;background:#0d0f13;color:#cfe;border:1px solid #445;font:12px monospace}
#board{display:grid;gap:4px;padding:12px;background:#0f1115;border-radius:12px;box-shadow:0 6px 30px #0008}
.lab{color:#5d6370;font-size:12px;display:flex;align-items:center;justify-content:center}
.cell{position:relative;border-radius:7px;display:flex;align-items:center;justify-content:center;user-select:none}
.cell.e{background:#2a2f3a;box-shadow:inset 0 0 0 1px #3a4150}
.practice .cell.e{cursor:pointer}.practice .cell.e:hover{background:#323846}
.cell.w{background:repeating-linear-gradient(45deg,#0c0d10 0 6px,#17191e 6px 12px)}
.cell.x{background:radial-gradient(#2a2f3a 1.5px,transparent 2px) 0 0/12px 12px,#16181d;box-shadow:inset 0 0 0 1px #262a33}
.cell.a{background:radial-gradient(circle at 40% 35%,#c58bf0,#7b34a8 55%,#4a1d6a);box-shadow:inset 0 0 0 1px #9b59c9}
.cell.m{background:#262a33;box-shadow:inset 0 0 0 1px #3a4150}
.cell.n{background:#2b2a22;box-shadow:inset 0 0 0 1px #5a5236}
.num{font-weight:800;color:#ffd86b}
.tint{position:absolute;inset:0;border-radius:7px;pointer-events:none}
.cell.badc::after,.cell.hl::after,.cell.cur::after{content:"";position:absolute;inset:-3px;border-radius:9px;pointer-events:none}
.cell.badc::after{border:3px solid #ff5a5a}
.cell.cur::after{border:3px solid #fff04a;box-shadow:0 0 14px #fff04a88}
.cell.hl::after{border:3px solid #ffffff;box-shadow:0 0 12px #fff8}
.cell.flash::after{content:"";position:absolute;inset:-3px;border-radius:9px;border:3px solid #4cff6a;box-shadow:0 0 16px #4cff6a;pointer-events:none}
.sk{width:86%;height:86%;transition:transform .15s;pointer-events:none}
.mg{width:70%;height:70%;pointer-events:none}
#banner{position:absolute;top:16px;left:50%;transform:translateX(-50%);padding:8px 18px;border-radius:8px;font-weight:700;display:none;white-space:nowrap}
#banner.ok{display:block;background:#1f4d2b;color:#c9f5cb;border:1px solid #3f8a52}
#banner.bad{display:block;background:#5a1f1f;color:#ffd0d0;border:1px solid #a14444}
#tip{position:fixed;pointer-events:none;background:#000e;padding:4px 8px;border-radius:4px;font-size:12.5px;display:none;z-index:5;max-width:320px}
</style></head>
<body>
<div id="side">
  <div id="head">
    <div id="nav"><span id="prev"></span><a href="../index.html">All levels</a><span id="next"></span></div>
    <h1><span id="title"></span><span id="badge" class="badge"></span></h1>
    <div id="given"></div>
    <div id="notes"></div>
  </div>
  <div id="modes"><button id="bA">Answer (A)</button><button id="bP">Practice (P)</button></div>
  <div class="panel" id="ansp">
    <div id="steptext"></div>
    <div class="row"><button id="bFirst">&#x23EE;</button><button id="bPrev">&#9664; Prev</button><button id="bPlay">Play</button><button id="bNext">Next &#9654;</button><button id="bLast">&#x23ED;</button></div>
    <div id="list"></div>
  </div>
  <div class="panel" id="pracp">
    <div id="tray"></div>
    <div class="row"><button id="bUndo">Undo</button><button id="bRedo">Redo</button><button id="bReset">Reset</button><button id="bHint">Hint</button><button id="bCopy">Copy board</button></div>
    <div id="pmsg" class="dim"></div>
    <textarea id="copyout" readonly></textarea>
  </div>
  <div class="panel" id="checks"><h3>Checks</h3><div id="plist"></div></div>
  <div class="panel"><details id="rules"><summary>Rules</summary><div id="rulesin"></div></details></div>
  <div id="keys"></div>
</div>
<div id="view"><div id="banner"></div><div id="board"></div></div>
<div id="tip"></div>
<script>
const LV=__DATA__;
const NUM=ch=>{const m=/^A?([0-9])$/.exec(ch);return m?+m[1]:null;},ADH=ch=>ch[0]==='A',MAG=ch=>ch==='M'||ch==='AM';
const B=LV.board,H=B.length,W=B[0].length,COL=LV.colours,GIVEN=LV.given,SOL=LV.solution;
const DIRS={'^':[-1,0],'>':[0,1],'v':[1,0],'<':[0,-1]},OPP={'^':'v','v':'^','<':'>','>':'<'},ORDER=['^','>','v','<'];
const WORD={'^':'up','>':'right','v':'down','<':'left'},SIDE={'^':'above it','v':'below it','<':'to its left','>':'to its right'};
const key=(r,c)=>r+','+c,unkey=k=>k.split(',').map(Number),where=(r,c)=>`row ${r+1}, col ${c+1}`;
const cname=l=>COL[l].name,an=l=>(/^[aeiou]/.test(cname(l))?'an ':'a ')+cname(l),Cap=s=>s[0].toUpperCase()+s.slice(1),$=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch]));

// ---------- rules (same as solver.py) ----------
function ray(r,c,d){const o=[],[dr,dc]=DIRS[d];r+=dr;c+=dc;while(r>=0&&r<H&&c>=0&&c<W){if(B[r][c]==='#'&&LV.wallsBlock)break;o.push([r,c]);r+=dr;c+=dc;}return o;}
function nbrs(r,c){return LV.adj[key(r,c)]||[];}  // sides, plus squares linked by adhesive heads
function colourCells(r,c,s){const k=COL[s.c].kind;if(k==='faces')return ray(r,c,s.d);if(k==='next')return nbrs(r,c);return null;}
function colourCount(r,c,s,S){const cs=colourCells(r,c,s);return cs===null?null:cs.filter(([a,b])=>S.has(key(a,b))).length;}
function colourProblem(r,c,s,S){
  const C=COL[s.c],n=colourCount(r,c,s,S);
  if(n===null)return `${Cap(C.name)}: rule kind "${C.kind}" is not in the viewer yet (add it to colourCells in viewer.py)`;
  if(n===C.n)return null;
  return `${Cap(C.name)} at ${where(r,c)} ${C.kind==='faces'?'faces':'is next to'} ${n} skull${n===1?'':'s'} (needs exactly ${C.n})`;
}
function remaining(S){const left={...GIVEN};for(const s of S.values())left[s.c]=(left[s.c]||0)-1;return left;}
function analyse(S){
  const probs=[],bad=new Set();
  for(const [k,s] of S){const [r,c]=unkey(k),t=colourProblem(r,c,s,S);if(t){probs.push({t,cells:[k],cls:'bad'});bad.add(k);}}
  const g={};for(const [k,s] of S)(g[s.c+s.d]=g[s.c+s.d]||[]).push(k);
  for(const ks of Object.values(g))if(ks.length>1){const s=S.get(ks[0]);
    probs.push({t:`${ks.length} ${cname(s.c)} skulls face ${WORD[s.d]} (${ks.map(k=>where(...unkey(k))).join(' and ')}): one colour can't face the same way twice`,cells:ks,cls:'bad'});ks.forEach(k=>bad.add(k));}
  for(let r=0;r<H;r++)for(let c=0;c<W;c++){const ch=B[r][c];
    if(MAG(ch)){for(const d of ORDER)for(const [a,b] of ray(r,c,d)){const s=S.get(key(a,b));if(!s)continue;
        if(s.d!==OPP[d]){probs.push({t:`Magnet at ${where(r,c)}: the first skull ${SIDE[d]} (${cname(s.c)} at ${where(a,b)}) faces ${WORD[s.d]}; it must face ${WORD[OPP[d]]}, into the magnet`,cells:[key(r,c),key(a,b)],cls:'bad'});bad.add(key(r,c));bad.add(key(a,b));}
        break;}}
    else if(NUM(ch)!==null){const n=NUM(ch),f=[];for(const d of ORDER)for(const [a,b] of ray(r,c,d)){const s=S.get(key(a,b));if(s&&s.d===OPP[d])f.push(key(a,b));}
      if(f.length!==n){probs.push({t:`Number ${n} at ${where(r,c)} is faced by ${f.length} skull${f.length===1?'':'s'} (needs exactly ${n})`,cells:[key(r,c),...f],cls:'bad'});bad.add(key(r,c));}}
  }
  const todo=Object.entries(remaining(S)).filter(([l,n])=>n>0);
  if(todo.length)probs.push({t:'Still to place: '+todo.map(([l,n])=>`${n} ${cname(l)}`).join(', '),cells:[],cls:'todo'});
  return {probs,bad,solved:!probs.length};
}

// ---------- drawing ----------
function skullSVG(l,d){const h=COL[l].hex;return `<svg class="sk" viewBox="0 0 100 100" style="transform:rotate(${ORDER.indexOf(d)*90}deg)">`+
  `<path d="M50 1 L63 14 L37 14 Z" fill="${h}" stroke="#0009" stroke-width="2"/>`+
  `<rect x="13" y="14" width="74" height="74" rx="15" fill="${h}" stroke="#0009" stroke-width="3"/>`+
  `<rect x="24" y="28" width="20" height="17" rx="5" fill="#16161a"/><rect x="56" y="28" width="20" height="17" rx="5" fill="#16161a"/>`+
  `<path d="M50 50 L44 60 L56 60 Z" fill="#16161a"/><path d="M30 70 H70 M38 66 V75 M50 66 V75 M62 66 V75" stroke="#0006" stroke-width="4" fill="none"/></svg>`;}
const MAGNET=`<svg class="mg" viewBox="0 0 100 100"><path d="M26 14 V52 A24 24 0 0 0 74 52 V14" fill="none" stroke="#d63a3a" stroke-width="18"/><path d="M26 14 V30 M74 14 V30" stroke="#d9dde3" stroke-width="18"/></svg>`;

let mode='answer',step=SOL.length,S=new Map(),sel=Object.keys(GIVEN)[0],undo=[],redo=[],hover=null,hl=null,playT=null,flashK=null,sz=80;
const cellEl={};
function build(){
  const vw=$('view');sz=Math.max(40,Math.min(120,Math.floor((vw.clientWidth-120)/W),Math.floor((vw.clientHeight-140)/H)));
  const bd=$('board');bd.innerHTML='';bd.style.gridTemplateColumns=`20px repeat(${W},${sz}px)`;bd.style.gridTemplateRows=`20px repeat(${H},${sz}px)`;
  bd.appendChild(document.createElement('div'));
  for(let c=0;c<W;c++){const e=document.createElement('div');e.className='lab';e.textContent=c+1;bd.appendChild(e);}
  for(let r=0;r<H;r++){const e=document.createElement('div');e.className='lab';e.textContent=r+1;bd.appendChild(e);
    for(let c=0;c<W;c++){const el=document.createElement('div'),ch=B[r][c],k=key(r,c);
      el.className='cell '+(ch==='.'?'e':ch==='#'?'w':ch==='x'?'x':ch==='M'?'m':ADH(ch)?'a':'n');el.style.fontSize=(sz*0.5)+'px';
      el.onmouseenter=ev=>{hover=k;render();tip(ev);};el.onmousemove=tip;el.onmouseleave=()=>{if(hover===k){hover=null;render();}$('tip').style.display='none';};
      el.onclick=ev=>cellClick(r,c,ev);el.oncontextmenu=ev=>{ev.preventDefault();pickUp(k);};
      cellEl[k]=el;bd.appendChild(el);}}
}
function current(){if(mode==='answer'){const m=new Map();SOL.slice(0,step).forEach(([r,c,l,d])=>m.set(key(r,c),{c:l,d}));return m;}return S;}
function hoverInfo(M){
  if(!hover)return {tint:{},text:''};
  const [r,c]=unkey(hover),ch=B[r][c],s=M.get(hover),tint={};
  if(s){const C=COL[s.c],cs=colourCells(r,c,s)||[];cs.forEach(([a,b])=>tint[key(a,b)]=C.hex+'55');
    const n=colourCount(r,c,s,M),ok=n===C.n;
    return {tint,text:`<b>${Cap(C.name)}</b>, facing ${WORD[s.d]}<br>${C.kind==='faces'?'Faces':'Next to'} ${n} skull${n===1?'':'s'}, needs exactly ${C.n} <span class="${ok?'ok':'bad'}">${ok?'✓':'✗'}</span>`+(mode==='practice'?'<br><span class="dim">click = turn, right-click = pick up, arrows = face</span>':'')};}
  if(MAG(ch)){let lines=[];if(ADH(ch))glueTint(r,c,tint);for(const d of ORDER){let first=null;for(const [a,b] of ray(r,c,d)){tint[key(a,b)]='#d63a3a33';const t=M.get(key(a,b));if(t&&!first){first=[a,b,t];}}
      if(first){const ok=first[2].d===OPP[d];lines.push(`${Cap(SIDE[d])}: ${cname(first[2].c)} faces ${WORD[first[2].d]} <span class="${ok?'ok':'bad'}">${ok?'✓':'✗ must face '+WORD[OPP[d]]}</span>`);tint[key(first[0],first[1])]='#d63a3a77';}}
    return {tint,text:`<b>${ADH(ch)?'Adhesive magnet':'Magnet'}</b>: the first skull in each direction must face it.`+(ADH(ch)?' Also adhesive: the squares around its group (purple) all count as next to each other.':'')+(lines.length?'<br>'+lines.join('<br>'):'<br><span class="dim">No skulls in line yet</span>')};}
  if(NUM(ch)!==null){const n=NUM(ch);let f=0;if(ADH(ch))glueTint(r,c,tint);for(const d of ORDER)for(const [a,b] of ray(r,c,d)){tint[key(a,b)]='#ffd86b22';const t=M.get(key(a,b));if(t&&t.d===OPP[d]){f++;tint[key(a,b)]='#ffd86b77';}}
    return {tint,text:`<b>${ADH(ch)?'Adhesive head with number':'Number'} ${n}</b>: faced by ${f}, needs exactly ${n} <span class="${f==n?'ok':'bad'}">${f==n?'✓':'✗'}</span>`+(ADH(ch)?'<br>Also <b>adhesive</b>: the squares around its group (purple) all count as next to each other.':'')};}
  if(ch==='.'&&mode==='practice'){const left=remaining(S)[sel]||0;return {tint,text:left>0?`Click to place ${an(sel).replace(cname(sel),'<b>'+cname(sel)+'</b>')} skull`:`No ${cname(sel)} skulls left`};}
  if(ch==='#')return {tint,text:'Wall'};
  if(ch==='x')return {tint,text:'Flat floor: no skull can go here, but skulls see across it'};
  if(ADH(ch)){glueTint(r,c,tint);
    return {tint,text:'<b>Adhesive</b>: every square around this group of adhesive heads counts as next to every other one (tinted).'};}
  return {tint,text:''};
}
function glueTint(r,c,tint){const g=LV.glue.find(g=>g.heads.some(([a,b])=>a===r&&b===c));if(g){g.touch.forEach(([a,b])=>{if(!tint[key(a,b)])tint[key(a,b)]='#b06be055';});g.heads.forEach(([a,b])=>tint[key(a,b)]='#ffffff22');}}
function render(){
  const M=current(),A=analyse(M),full=mode==='practice'||step===SOL.length,hi=hoverInfo(M);
  document.body.classList.toggle('practice',mode==='practice');
  for(let r=0;r<H;r++)for(let c=0;c<W;c++){const k=key(r,c),el=cellEl[k],ch=B[r][c],s=M.get(k);
    let inner=MAG(ch)?MAGNET:NUM(ch)!==null?`<span class="num">${NUM(ch)}</span>`:'';
    if(s)inner=skullSVG(s.c,s.d);
    if(hi.tint[k])inner+=`<div class="tint" style="background:${hi.tint[k]}"></div>`;
    el.innerHTML=inner;
    el.classList.toggle('badc',full&&A.bad.has(k)&&!(hl&&hl.includes(k)));
    el.classList.toggle('hl',!!(hl&&hl.includes(k)));
    el.classList.toggle('cur',mode==='answer'&&step>0&&!hl&&key(SOL[step-1][0],SOL[step-1][1])===k);
    el.classList.toggle('flash',flashK===k);}
  $('tip').innerHTML=hi.text;if(!hi.text)$('tip').style.display='none';
  // checks
  const pl=$('plist');
  if(mode==='answer'&&step<SOL.length)pl.innerHTML=`<div class="pr dim">Checks run once all ${SOL.length} skulls are placed (step ${step} of ${SOL.length}).</div>`;
  else if(!SOL.length&&mode==='answer')pl.innerHTML='<div class="pr dim">No saved answer for this level yet.</div>';
  else pl.innerHTML=A.solved?'<div class="pr good">✓ Every skull placed and every rule met.</div>':A.probs.map((p,i)=>`<div class="pr ${p.cls}" data-i="${i}">${p.cls==='bad'?'✗ ':'• '}${esc(p.t)}</div>`).join('');
  pl.querySelectorAll('.pr[data-i]').forEach(e=>{const p=A.probs[+e.dataset.i];e.onmouseenter=()=>{hl=p.cells.length?p.cells:null;render();};e.onmouseleave=()=>{hl=null;render();};});
  // banner
  const bn=$('banner');bn.className='';
  if(mode==='practice'&&A.solved){bn.className='ok';bn.textContent='Solved! Every rule is met.';}
  if(mode==='answer'&&SOL.length&&step===SOL.length&&!A.solved){bn.className='bad';bn.textContent='The viewer\'s rules disagree with the saved answer: check viewer.py against solver.py';}
  // side
  $('bA').classList.toggle('on',mode==='answer');$('bP').classList.toggle('on',mode==='practice');
  $('ansp').style.display=mode==='answer'?'':'none';$('pracp').style.display=mode==='practice'?'':'none';
  if(mode==='answer'){
    $('steptext').innerHTML=!SOL.length?'No saved answer yet.':step===0?`Empty board. Press → to place the first of ${SOL.length} skulls.`:
      (()=>{const [r,c,l,d]=SOL[step-1];return `Skull ${step} of ${SOL.length}: <span style="color:${COL[l].hex}">${cname(l)}</span> at ${where(r,c)}, facing ${WORD[d]}`+(step===SOL.length?'<br><span class="ok" style="font-weight:400">All skulls placed.</span>':'');})();
    $('list').querySelectorAll('.st').forEach((e,i)=>{e.classList.toggle('cur',i===step-1);e.classList.toggle('later',i>=step);});
    $('bPlay').textContent=playT?'Pause':'Play';
  } else {
    const left=remaining(S);
    $('tray').innerHTML=Object.keys(GIVEN).map((l,i)=>`<button data-l="${l}" class="${l===sel?'on':''}"><span class="dot" style="background:${COL[l].hex}"></span>${i+1}. ${Cap(cname(l))} <span class="n">${left[l]}/${GIVEN[l]}</span></button>`).join('');
    $('tray').querySelectorAll('button').forEach(b=>b.onclick=()=>{sel=b.dataset.l;render();});
    $('bUndo').disabled=!undo.length;$('bRedo').disabled=!redo.length;
  }
}
function tip(ev){const t=$('tip');if(!t.innerHTML){t.style.display='none';return;}t.style.display='block';t.style.left=(ev.clientX+14)+'px';t.style.top=(ev.clientY+14)+'px';}
function msg(t,cls){$('pmsg').className=cls||'';$('pmsg').innerHTML=t;}

// ---------- practice ----------
const STORE='skullerful:'+LV.file+':'+LV.board.map(r=>r.join(' ')).join('/');
function ser(m){return JSON.stringify([...m]);}
function change(f){undo.push(ser(S));redo=[];f();flashK=null;save();render();}
function save(){try{localStorage.setItem(STORE,ser(S));}catch(e){}}
function load(){try{const t=localStorage.getItem(STORE);if(t)S=new Map(JSON.parse(t));}catch(e){}}
function cellClick(r,c,ev){
  if(mode!=='practice')return;const k=key(r,c),s=S.get(k);
  if(s){const i=ORDER.indexOf(s.d)+(ev.shiftKey?3:1);change(()=>S.set(k,{c:s.c,d:ORDER[i%4]}));msg('','dim');return;}
  if(B[r][c]!=='.')return;
  const left=remaining(S);
  if(!(left[sel]>0)){const other=Object.keys(GIVEN).find(l=>left[l]>0);
    if(!other){msg('Every skull is on the board. Right-click one to pick it up.','dim');return;}sel=other;}
  change(()=>S.set(k,{c:sel,d:'^'}));
  const l2=remaining(S);if(!(l2[sel]>0)){const o=Object.keys(GIVEN).find(l=>l2[l]>0);if(o)sel=o;render();}
  msg('','dim');
}
function pickUp(k){if(mode!=='practice'||!S.has(k))return;change(()=>S.delete(k));}
function hint(){
  if(!SOL.length){msg('No saved answer for this level yet.','dim');return;}
  const want=new Map(SOL.map(([r,c,l,d])=>[key(r,c),{c:l,d}]));let t=null,k0=null;
  for(const [k,s] of S){const w=want.get(k);if(!w||w.c!==s.c){k0=k;t=`Pick up the ${cname(s.c)} at ${where(...unkey(k))}: in the saved answer ${w?'that square has '+an(w.c):'that square is empty'}.`;break;}}
  if(!t)for(const [k,s] of S){const w=want.get(k);if(w.d!==s.d){k0=k;t=`Turn the ${cname(s.c)} at ${where(...unkey(k))} to face ${WORD[w.d]}.`;break;}}
  if(!t)for(const [k,w] of want)if(!S.has(k)){k0=k;t=`Place ${an(w.c)} at ${where(...unkey(k))}, facing ${WORD[w.d]}.`;break;}
  if(!t){msg('Your board matches the saved answer.','ok');return;}
  flashK=k0;msg('Hint: '+t+' <span class="dim">(Other answers can work too.)</span>','');render();
}
function copyBoard(){
  const t=B.map((row,r)=>[...row].map((ch,c)=>{const s=S.get(key(r,c));return s?s.c+s.d:ch.padEnd(2);}).join(' ').trimEnd()).join('\n');
  const o=$('copyout');o.style.display='block';o.value=LV.section+' '+LV.name+'\n'+t;o.select();
  (navigator.clipboard?navigator.clipboard.writeText(o.value):Promise.reject()).then(()=>msg('Board copied as text.','ok'),()=>{try{document.execCommand('copy');msg('Board copied as text.','ok');}catch(e){msg('Copy the text below.','dim');}});
}

// ---------- answer ----------
function go(n){step=Math.max(0,Math.min(SOL.length,n));if(location.hash!=='#practice')history.replaceState(null,'','#'+step);render();}
function play(){if(playT){clearInterval(playT);playT=null;render();return;}if(step>=SOL.length)step=0;
  playT=setInterval(()=>{if(step>=SOL.length){clearInterval(playT);playT=null;render();return;}go(step+1);},800);render();}
function setMode(m){if(m==='answer'&&!SOL.length)return;mode=m;hl=null;flashK=null;if(playT){clearInterval(playT);playT=null;}
  history.replaceState(null,'',m==='practice'?'#practice':'#'+step);render();}

// ---------- setup ----------
$('title').textContent=LV.section+' · '+LV.name;
const bdg=$('badge');bdg.className='badge '+LV.status;bdg.textContent={solved:'solved in game',unconfirmed:'not yet confirmed',unsolved:'no answer yet'}[LV.status]||LV.status;
$('prev').innerHTML=LV.prev?`<a href="${LV.prev}">&larr; ${esc(LV.prevName)}</a>`:'';
$('next').innerHTML=LV.next?`<a href="${LV.next}">${esc(LV.nextName)} &rarr;</a>`:'';
$('given').innerHTML=Object.entries(GIVEN).map(([l,n])=>`<span class="chip"><span class="dot" style="background:${COL[l].hex}"></span>${n} ${cname(l)}</span>`).join('');
$('notes').innerHTML=LV.notes.map(esc).join('<br>');
$('list').innerHTML=SOL.map(([r,c,l,d],i)=>`<div class="st"><span class="dot" style="background:${COL[l].hex}"></span>${i+1}. ${Cap(cname(l))}, ${where(r,c)}, facing ${WORD[d]}</div>`).join('');
$('list').querySelectorAll('.st').forEach((e,i)=>e.onclick=()=>go(i+1));
const used=new Set(Object.keys(GIVEN)),hasM=B.some(r=>r.some(MAG)),hasN=B.some(r=>r.some(ch=>NUM(ch)!==null));
$('rulesin').innerHTML='<ol>'+LV.rules.map(t=>`<li>${esc(t)}</li>`).join('')+'</ol><ul>'+
  Object.entries(COL).filter(([l])=>used.has(l)).map(([l,C])=>`<li><span class="dot" style="background:${C.hex}"></span> <b>${Cap(C.name)}</b>: ${esc(C.text)}.</li>`).join('')+
  '</ul><p>'+esc(LV.facing)+'</p>';
function keysText(){$('keys').innerHTML=mode==='answer'?'<b>Answer:</b> → / ← next / previous skull · Home / End · Space play · P practice · hover a piece to see its lines':
  '<b>Practice:</b> click empty = place · click skull = turn (Shift = back) · right-click = pick up · arrows over a skull = face · 1-9 colour · U undo · Ctrl+Y redo · R reset · H hint · C copy · A answer';}
$('bA').onclick=()=>{setMode('answer');keysText();};$('bP').onclick=()=>{setMode('practice');keysText();};
$('bFirst').onclick=()=>go(0);$('bPrev').onclick=()=>go(step-1);$('bNext').onclick=()=>go(step+1);$('bLast').onclick=()=>go(SOL.length);$('bPlay').onclick=play;
$('bUndo').onclick=()=>{if(!undo.length)return;redo.push(ser(S));S=new Map(JSON.parse(undo.pop()));save();render();};
$('bRedo').onclick=()=>{if(!redo.length)return;undo.push(ser(S));S=new Map(JSON.parse(redo.pop()));save();render();};
$('bReset').onclick=()=>{if(S.size)change(()=>S.clear());msg('Board cleared (Undo brings it back).','dim');};
$('bHint').onclick=hint;$('bCopy').onclick=copyBoard;
if(!SOL.length){$('bA').disabled=true;}
document.addEventListener('keydown',ev=>{
  if(ev.target.tagName==='TEXTAREA')return;const k=ev.key,ctrl=ev.ctrlKey||ev.metaKey;
  if(!ctrl&&(k==='a'||k==='A')){setMode('answer');keysText();return;}
  if(!ctrl&&(k==='p'||k==='P')){setMode('practice');keysText();return;}
  if(mode==='answer'){
    if(k==='ArrowRight'){go(step+1);ev.preventDefault();}else if(k==='ArrowLeft'){go(step-1);ev.preventDefault();}
    else if(k==='Home')go(0);else if(k==='End')go(SOL.length);else if(k===' '){play();ev.preventDefault();}
    return;}
  const dirKey={ArrowUp:'^',ArrowRight:'>',ArrowDown:'v',ArrowLeft:'<'}[k];
  if(dirKey&&hover&&S.has(hover)){const s=S.get(hover);if(s.d!==dirKey)change(()=>S.set(hover,{c:s.c,d:dirKey}));ev.preventDefault();return;}
  if((k==='Delete'||k==='Backspace')&&hover){pickUp(hover);ev.preventDefault();return;}
  if(/^[1-9]$/.test(k)&&!ctrl){const l=Object.keys(GIVEN)[+k-1];if(l){sel=l;render();}return;}
  if((ctrl&&(k==='z'||k==='Z')&&!ev.shiftKey)||(!ctrl&&(k==='u'||k==='U'))){$('bUndo').onclick();ev.preventDefault();return;}
  if(ctrl&&(k==='y'||k==='Y'||((k==='z'||k==='Z')&&ev.shiftKey))){$('bRedo').onclick();ev.preventDefault();return;}
  if(!ctrl&&(k==='r'||k==='R')){$('bReset').onclick();return;}
  if(!ctrl&&(k==='h'||k==='H')){hint();return;}
  if(!ctrl&&(k==='c'||k==='C')){copyBoard();return;}
});
load();
const h=location.hash.slice(1);
if(h==='practice'||!SOL.length)mode='practice';else if(/^\d+$/.test(h))step=Math.min(+h,SOL.length);
build();keysText();render();
window.addEventListener('resize',()=>{build();render();});
</script>
</body></html>
"""

if __name__ == "__main__":
    main()
