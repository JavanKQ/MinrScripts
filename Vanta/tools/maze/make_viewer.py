"""Interactive 3D viewer for a v2 cave maze pick (the Hollow and its veins).

Run:  py make_viewer.py hollow-10        (writes out/v2-hollow-10/viewer.html)

The generator is deterministic per seed, so this rebuilds the pick with vanta_maze2 and
writes one self-contained HTML page (the maze data is inside it). Open it in a browser:
orbit with the mouse, step through the route, click a vein or region to see what it is.
three.js is loaded from a CDN, so the page needs internet.
vanta_maze2.py also writes this page for every new pick.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import vanta_maze2 as m2  # noqa: E402

LURE = {1: "lit, inviting", 0: "plain", -1: "hidden, low"}
ROLE = {"entrance": "entrance", "correct": "correct exit", "wrong": "wrong exit", "side": "side opening"}


def r1(x):
    return round(float(x), 1)


def cell_point(v, c):
    """Where a player stands in cell c: middle of its floor (world-relative plan coords)."""
    b = v.geo.cell_box(c)
    return [r1(v.x + (b[0] + b[3] + 1) / 2), r1(v.y + b[1] + 0.5), r1(v.z + (b[2] + b[5] + 1) / 2)]


def air_boxes(v):
    """Every air box of a vein as [x0, y0, z0, x1, y1, z1, kind, level] (inclusive, plan coords).
    kind: 0 cell, 1 opening, 2 shaft (climb both ways), 3 drop (one way down), 4 mouth."""
    geo, st = v.geo, v.st
    ox, oy, oz = round(v.x), round(v.y), round(v.z)
    out = []

    def add(b, kind, lvl):
        out.append([b[0] + ox, b[1] + oy, b[2] + oz, b[3] + ox, b[4] + oy, b[5] + oz, kind, lvl])

    for c in sorted(st.cells):
        add(geo.cell_box(c), 0, c[2])
    for (a, b), e in sorted(st.edges.items()):
        if a[2] == b[2]:
            add(geo.opening_box(a, b, e["lure"]), 1, a[2])
        else:
            upper = a if a[2] < b[2] else b
            lower = b if upper == a else a
            add(geo.shaft_box(upper, lower), 3 if e["kind"] == "drop" else 2, upper[2])
    for l, x0, z0, x1, z1 in st.chambers:
        a, b = geo.cell_box((x0, z0, l)), geo.cell_box((x1, z1, l))
        add((a[0], a[1], a[2], b[3], b[4], b[5]), 0, l)
    for m in v.mouths:
        c, d = m["cell"], m["dir"]
        add(geo.opening_box(c, (c[0] + d[0], c[1] + d[1], c[2]), 0), 4, c[2])
    return out


def stretch_data(S):
    G, veins, macro = S["G"], S["veins"], S["macro"]
    regions = macro["regions"]
    met = S["metrics"]
    lures = S["lures"]
    vby = {v.id: v for v in veins}
    route, times = S["route"], S["times"]
    on_route = set(route)
    floor = [r["floor"] for r in regions]

    def ground(node):
        x, z = G.pos[node]
        return [r1(x), floor[G.region_of[node]] + 0.5, r1(z)]

    # Route polyline: one or more points per route node, each with its time (s).
    pts, ptime, node_at = [], [], []
    for i, n in enumerate(route):
        node_at.append(len(pts))
        if n[0] == "cell":
            new = [cell_point(vby[n[1]], n[2])]
        elif n[0] == "mouth":
            v = vby[n[1]]
            mx, mz, my = v.mouth_world(n[2])
            inner = [r1(mx), my + 0.5, r1(mz)]
            new = [ground(n), inner] if route[i - 1][0] != "cell" else [inner, ground(n)]
        else:
            new = [ground(n)]
        for p in new:
            pts.append(p)
            ptime.append(round(times[i], 1))

    def vein_label(v):
        return f"V{v.id} ({v.style}{', ' + ', '.join(v.tags) if v.tags else ''})"

    # Steps of the walkthrough.
    steps = []
    r0 = G.region_of[("start",)]
    steps.append({"title": f"Start in {regions[r0]['name']}",
                  "text": f"The entrance region. The collapse's reset trigger (✦) is here too. "
                          f"Correct route: {times[-1] / 60:.1f} min at sprint-jump speed.",
                  "focus": ["region", r0], "a": 0, "b": 0})
    i = 0
    k = 0
    while i < len(route) - 1:
        n, nxt = route[i], route[i + 1]
        if n[0] == "mouth" and nxt[0] == "cell":
            k += 1
            v = vby[n[1]]
            j = i + 1
            while route[j][0] == "cell":
                j += 1
            ex = route[j]  # the exit mouth
            m_in, m_out = v.mouths[n[2]], v.mouths[ex[2]]
            cells = [c[2] for c in route[i + 1:j]]
            changes = sum(1 for a, b in zip(cells, cells[1:]) if a[2] != b[2])
            others = []
            for kk, mm in enumerate(v.mouths):
                if kk in (n[2], ex[2]):
                    continue
                rr = regions[mm["region"]]
                others.append(f"x{kk} → {rr['name']} ({ROLE.get(mm['role'], mm['role'])}, "
                              f"{'one-way drop' if mm['one_way'] else 'two-way'}, rank {rr['rank']})")
            text = (f"In {regions[m_in['region']]['name']}, take the {LURE[lures.mouth[(v.id, n[2])]]} mouth into "
                    f"<b>{vein_label(v)}</b>. Inside: {len(cells)} cells, {changes} level changes "
                    f"(numbered on the gold line). Leave by exit x{ex[2]} into "
                    f"<b>{regions[m_out['region']]['name']}</b> "
                    f"({'a one-way drop' if m_out['one_way'] else 'two-way'}).")
            if others:
                text += "<br>Its other exits: " + "; ".join(others) + "."
            if "collapse" in v.tags:
                text += (f"<br><b>The collapse vein.</b> From the trigger it takes {met['collapse_from_trigger_min']:.1f} min "
                         f"to get through it knowing the way; the clock is {math.ceil(met['collapse_clock_min'] * 2) / 2:.1f} min.")
            steps.append({"title": f"{k}. V{v.id}", "text": text, "focus": ["vein", v.id],
                          "a": node_at[i - 1] if route[i - 1][0] == "hub" else node_at[i],
                          "b": node_at[j + 1] if j + 1 < len(route) else node_at[j]})
            i = j
            continue
        if n[0] == "ledge" and nxt[0] == "ledge":
            a, b = G.region_of[n], G.region_of[nxt]
            steps.append({"title": f"Ledge {regions[a]['name']} → {regions[b]['name']}",
                          "text": f"Drop off the ledge from {regions[a]['name']} into {regions[b]['name']} (one way).",
                          "focus": ["region", b], "a": node_at[i - 1], "b": node_at[i + 2]})
        i += 1
    rK = G.region_of[("finish",)]
    steps.append({"title": f"Finish in {regions[rK]['name']}",
                  "text": f"The end of the stretch after {times[-1] / 60:.1f} min.",
                  "focus": ["region", rK], "a": len(pts) - 1, "b": len(pts) - 1})

    # Level changes along the route inside veins, numbered per vein (as on the SVG maps).
    marks = []
    i = 0
    while i < len(route):
        if route[i][0] != "cell":
            i += 1
            continue
        vid = route[i][1]
        j = i
        while j < len(route) and route[j][0] == "cell" and route[j][1] == vid:
            j += 1
        seq = [route[t][2] for t in range(i, j)]
        num = 0
        t = 1
        while t < len(seq):
            if seq[t][2] != seq[t - 1][2]:
                down = seq[t][2] > seq[t - 1][2]
                s = t
                while t + 1 < len(seq) and seq[t + 1][2] != seq[t][2] and (seq[t + 1][2] > seq[t][2]) == down:
                    t += 1
                num += 1
                a, b = cell_point(vby[vid], seq[s - 1]), cell_point(vby[vid], seq[t])
                marks.append({"vein": vid, "n": num, "down": down, "levels": t - s + 1,
                              "p": [(a[0] + b[0]) / 2, max(a[1], b[1]) + 2, (a[2] + b[2]) / 2]})
            t += 1
        i = j

    vdata = []
    for v in veins:
        mouths = []
        for k, m in enumerate(v.mouths):
            mx, mz, my = v.mouth_world(k)
            edge = G.pos[("mouth", v.id, k)]
            rr = regions[m["region"]]
            mouths.append({"k": k, "p": [r1(mx), my + 0.5, r1(mz)], "edge": [r1(edge[0]), rr["floor"] + 0.5, r1(edge[1])],
                           "region": m["region"], "role": m["role"], "one_way": m["one_way"],
                           "lookalike": m.get("lookalike", False), "lure": LURE[lures.mouth[(v.id, k)]],
                           "used": ("mouth", v.id, k) in on_route})
        vdata.append({"id": v.id, "style": v.style, "tags": v.tags, "route": v.route_index,
                      "box": [round(v.x), round(v.y), round(v.z), *v.size],
                      "levels": v.geo.levels, "air": air_boxes(v), "mouths": mouths,
                      "cells": len(v.st.cells)})

    special = {"start": ground(("start",)), "finish": ground(("finish",)), "trigger": ground(("trigger",))}
    ledges = []
    for i, (a, b) in enumerate(macro["ledges"]):
        ledges.append({"a": a, "b": b, "top": ground(("ledge", i, "top")), "land": ground(("ledge", i, "land"))})
    chute = None
    if macro["chute"]:
        a, b = macro["chute"]
        chute = {"a": a, "b": b, "top": ground(("chute", "top")), "land": ground(("chute", "land"))}
    order = {r: i for i, r in enumerate(macro["route"])}
    return {
        "num": S["num"], "plan": macro["plan"],
        "regions": [{"i": j, "name": r["name"], "x": r1(r["x"]), "z": r1(r["z"]), "r": r1(r["r"]),
                     "floor": r["floor"], "rank": r["rank"], "route": order.get(j), "side": r["side"]}
                    for j, r in enumerate(regions)],
        "K": len(macro["route"]) - 1,
        "veins": vdata, "special": special, "ledges": ledges, "chute": chute,
        "viewpoint": met["viewpoint"], "start_region": r0, "finish_region": rK,
        "path": pts, "ptime": ptime, "steps": steps, "marks": marks,
        "metrics": {k: met[k] for k in ("route_min", "mapper_h", "explorer_h", "big_cost_median_min",
                                         "big_cost_max_min", "collapse_vein", "collapse_enter_frac",
                                         "collapse_exit_frac", "collapse_clock_min", "plan")},
    }


def write_viewer(res, path):
    data = {"seed": res["seed"], "hollow_height": res["cfg"]["hollow_height"],
            "stretches": {k: stretch_data(res[k]) for k in ("1", "2")}}
    blob = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    html = (HERE / "viewer_template.html").read_text(encoding="utf-8")
    html = html.replace("__SEED__", res["seed"]).replace("__DATA__", blob)
    path.write_text(html, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Write viewer.html for a v2 maze pick.")
    ap.add_argument("seed", help="The pick's seed, e.g. hollow-10.")
    ap.add_argument("--config", type=Path, default=HERE / "config_v2.json")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    args = ap.parse_args()
    cfg = m2.DEFAULTS
    if args.config.exists():
        cfg = m2.merge(m2.DEFAULTS, json.loads(args.config.read_text(encoding="utf-8")))
    res = {"seed": args.seed, "cfg": cfg, "1": m2.generate_stretch(1, cfg, args.seed),
           "2": m2.generate_stretch(2, cfg, args.seed)}
    outdir = args.out / f"v2-{args.seed}"
    saved = outdir / "layout.json"
    if saved.exists():
        old = json.loads(saved.read_text(encoding="utf-8"))
        for k in ("1", "2"):
            a, b = old["stretches"][k]["metrics"]["route_min"], res[k]["metrics"]["route_min"]
            if abs(a - b) > 1e-6:
                raise SystemExit(f"Stretch {k} rebuilt differently from {saved} ({a} vs {b} min); "
                                 "was the config changed since this pick was made?")
    outdir.mkdir(parents=True, exist_ok=True)
    write_viewer(res, outdir / "viewer.html")
    print(f"Wrote {outdir / 'viewer.html'}")


if __name__ == "__main__":
    main()
