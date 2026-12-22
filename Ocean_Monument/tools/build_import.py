"""Builds the one-click admin import script for the main map.

Staff import a whole map's scripts at once: they import one script on any
block and click it; it removes itself from the block when it's done. That script is a list of
    @command /s i <i|w> x y z Theta <paste URL>
lines, one per bind. This tool uploads each MainMap script to
paste.minr.org (once per unique content; links are cached in
tools/paste_cache.json so unchanged scripts keep their link), writes the
import script, uploads that too, and prints its link.

    py tools/build_import.py            # everything (+ setup),
                                        # including the testers' heads
    py tools/build_import.py room4      # Room 4 only (no setup)
    py tools/build_import.py update     # only the scripts in UPDATE (changed
                                        # since the admins' last import)
    add --dry-run to write the file without uploading anything
    add --check to re-check that every cached link still loads (one
    request each; paste.minr.org allows 500 per window, 2026-12-12)

Every cached link is checked first: paste.minr.org pastes can expire,
so any link that no longer loads is uploaded again (which also changes
the import script's own link).

Output: MainMap/Import/IMPORT_<part>.msc (kept in git so the links are
on record). Edit BINDS below when a bind changes, then re-run.
"""
import hashlib, json, os, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "MainMap")
CACHE = os.path.join(ROOT, "tools", "paste_cache.json")
WORLD = "Theta"
PASTE = "https://paste.minr.org"


def xs(x1, x2, y, z):
    return [(x, y, z) for x in range(x1, x2 + 1)]


def zs(x, y, z1, z2):
    return [(x, y, z) for z in range(z1, z2 + 1)]


def both(y, z):
    """The 2-wide tunnel/drop lines at x 11443 and 11444."""
    return [(11443, y, z), (11444, y, z)]


# Room 1 PLAY buttons, Symbol 1..10 (were the note blocks, same spots;
# buttons since 2026-12-14), and the TUNE buttons right above them
NOTE_BLOCKS = [(11476, 162, 10968 + i) for i in range(10)]
ROOM1_TUNE = [(11476, 163, 10968 + i) for i in range(10)]
# Room 2 symbol heads, Symbol 1..10
SYMBOL_HEADS = [(11424, 161, 10977), (11420, 168, 10972), (11417, 161, 10976), (11428, 166, 10967),
                (11411, 161, 10972), (11411, 168, 10972), (11411, 161, 10970), (11423, 168, 10967),
                (11426, 161, 10970), (11427, 161, 10976)]
# Room 3 altar heads, Symbol 1..10
ALTAR_HEADS = [(11421, 168, 10996), (11420, 169, 10996), (11420, 168, 10996), (11419, 168, 10996),
               (11417, 168, 10996), (11419, 169, 10996), (11417, 169, 10996), (11418, 169, 10996),
               (11418, 168, 10996), (11421, 169, 10996)]
# Room 4 instrument note blocks, Symbol 1..10 (not built yet)
# (buttons since 2026-12-07: INSTRUMENT_BLOCKS = the PLAY buttons,
#  INSTRUMENT_TUNE = the TUNE buttons, Symbol 1..10)
INSTRUMENT_BLOCKS = [(11475, 162, 10990), (11475, 162, 10994), (11475, 162, 10986), (11474, 161, 10991),
                     (11474, 161, 10989), (11474, 161, 10995), (11474, 161, 10987), (11475, 162, 10992),
                     (11475, 162, 10988), (11474, 161, 10993)]
INSTRUMENT_TUNE = [(11476, 162, 10990), (11476, 162, 10994), (11476, 162, 10986), (11475, 161, 10991),
                   (11475, 161, 10989), (11475, 161, 10995), (11475, 161, 10987), (11476, 162, 10992),
                   (11476, 162, 10988), (11475, 161, 10993)]
INSTRUMENT_START = (11477, 163, 10985)
INSTRUCTIONS_ROOM4 = (11464, 166, 10990)

# The two-part escape maze after Finish (2026-12-05)
ESCAPE = [
    ("Escape maze", "Escape/Escape_Head.msc", "i", [(11444, 168, 10955)]),
    ("Escape maze", "Escape/Escape_Echo_1.msc", "i", [(11410, 168, 10961)]),
    ("Escape maze", "Escape/Escape_Echo_2.msc", "i", [(11477, 168, 10959)]),
    ("Escape maze", "Escape/Escape_Bottle_Enter.msc", "w", [(11456, 236, 11104)]),
    ("Escape maze", "Escape/Escape_Bottle_Exit.msc", "w", [(11459, 236, 11104)]),
]

# Maze chimes (2026-12-07), 53 walk spots on the maze's three floors
MAZE_CHIMES = (zs(11431, 135, 10968, 10970) + xs(11372, 11374, 135, 10971) + zs(11371, 135, 11000, 11002)
               + xs(11400, 11402, 135, 10931) + xs(11476, 11478, 135, 10967)
               + xs(11472, 11474, 142, 10963) + zs(11379, 142, 11004, 11006) + xs(11368, 11370, 142, 11027)
               + zs(11391, 142, 10932, 10934)
               + zs(11407, 147, 10928, 10930) + zs(11479, 147, 10952, 10954) + zs(11439, 147, 10996, 10998)
               + xs(11452, 11454, 147, 10975) + xs(11484, 11486, 147, 11003) + zs(11447, 147, 10984, 10986)
               + xs(11440, 11441, 147, 10987) + zs(11442, 147, 10993, 10994) + zs(11446, 147, 10989, 10992))
MAZE_EXTRAS = [
    ("Maze extras", "Maze/Maze_Shrub.msc", "i", [(11461, 137, 11044)]),
    ("Maze extras", "Maze/Maze_Attic.msc", "w", xs(11480, 11482, 162, 10969)),
    ("Maze extras", "Maze/Maze_Chime.msc", "w", MAZE_CHIMES),
]

# (section, script path under MainMap, type "i"/"w", [coords])
BINDS = [
    ("Story", "Story/Story_Start_Bottle.msc", "w", both(240, 11077)),
    ("Story", "Story/Story_1_Start.msc", "w", both(240, 11070)),
    ("Story", "Story/Descent_SlowFall.msc", "w", both(239, 11068) + both(239, 11069)),
    ("Story", "Story/Story_2_Landing.msc", "w", both(137, 11068) + both(137, 11069)),
    ("Story", "Story/Story_3_Tunnel_Hum.msc", "w", both(137, 11065)),
    ("Story", "Story/Story_4_Tunnel_Chime.msc", "w",
     [c for z in (11058, 11051, 11044, 11037, 11030, 11023, 11016) for c in both(137, z)]),
    ("Story", "Story/Story_5_Tunnel_End.msc", "w", both(137, 11008)),
    ("Story", "Story/Story_6_Temple.msc", "w", xs(11441, 11446, 135, 11001)),
    ("Story", "Story/Story_7_Maze.msc", "w", zs(11455, 135, 10984, 10990)),
    ("Maze", "Maze/Maze_Teleport.msc", "w", [(11407, 162, 10964), (11405, 162, 11002)]),
] + MAZE_EXTRAS + [
    ("Entry", "Ocean_Puzzle_Reset.msc", "w", [(11443, 147, 10988), (11443, 147, 10989)]),
    ("Entry", "Maze/Maze_End.msc", "i", [(11443, 150, 10988)]),
    ("Entry", "Ocean_Puzzle_Entrance.msc", "w", xs(11441, 11446, 162, 10975)),
] + [
    ("Room 1", f"Room1_Buttons/Ocean_Puzzle_Room1_Play_{n:02d}.msc", "i", [NOTE_BLOCKS[n - 1]])
    for n in range(1, 11)
] + [
    ("Room 1", f"Room1_Buttons/Ocean_Puzzle_Room1_Tune_{n:02d}.msc", "i", [ROOM1_TUNE[n - 1]])
    for n in range(1, 11)
] + [
    ("Room 1", "Ocean_Puzzle_Noteblocks.msc", "i", [(11474, 163, 10978)]),
    ("Room 1", "Ocean_Puzzle_Stairway.msc", "i", [(11440, 161, 10975)]),
    ("Room 1", "Instructions/Ocean_Puzzle_Instructions_Room1.msc", "i", [(11459, 161, 10971)]),
    ("Room 1", "Ocean_Puzzle_TeamConduit.msc", "i", [(11460, 161, 10979)]),
    ("Room 1", "Ocean_Puzzle_Hearing.msc", "i", [(11460, 161, 10966)]),
    ("Room 1", "Ocean_Puzzle_Forget.msc", "i", [(11444, 161, 10999)]),
] + [
    ("Room 2", f"Room2_Symbols/Ocean_Puzzle_Symbol_{n:02d}.msc", "i", [SYMBOL_HEADS[n - 1]])
    for n in range(1, 11)
] + [
    ("Room 3", f"Room3_Altar/Ocean_Puzzle_Altar_{n:02d}.msc", "i", [ALTAR_HEADS[n - 1]])
    for n in range(1, 11)
] + [
    ("Room 3", "Instructions/Ocean_Puzzle_Instructions_Room3.msc", "i", [(11423, 161, 10990)]),
    ("Room 3", "Doors/Ocean_Puzzle_Door_Room3_Outside.msc", "i", [(11432, 161, 10989)]),
    ("Room 3", "Doors/Ocean_Puzzle_Door_Room3_Inside.msc", "i", [(11428, 161, 10992)]),
    ("Room 4 doors", "Doors/Ocean_Puzzle_Door_Room4_Outside.msc", "i", [(11453, 161, 10992)]),
    ("Room 4 doors", "Doors/Ocean_Puzzle_Door_Room4_Inside.msc", "i", [(11458, 161, 10989)]),
    ("Finish", "Story/Story_Elders_Rest.msc", "w",
     [(x, 171, z) for x in range(11440, 11448) for z in range(10987, 10995)]),
    ("Finish", "Ocean_Puzzle_Finish.msc", "w", [(11443, 167, 10964), (11444, 167, 10964)]),
] + ESCAPE

ROOM4 = [
    ("Room 4", f"Room4_Instrument/Ocean_Puzzle_Instrument_{n:02d}.msc", "i", [INSTRUMENT_BLOCKS[n - 1]])
    for n in range(1, 11) if len(INSTRUMENT_BLOCKS) == 10
] + [
    ("Room 4", f"Room4_Instrument/Ocean_Puzzle_Instrument_Tune_{n:02d}.msc", "i", [INSTRUMENT_TUNE[n - 1]])
    for n in range(1, 11) if len(INSTRUMENT_TUNE) == 10
] + [("Room 4", "Room4_Instrument/Ocean_Puzzle_Instrument_Broken.msc", "i",
       [(11475, 161, 10985), (11474, 161, 10985)])
] + ([("Room 4", "Room4_Instrument/Ocean_Puzzle_Instrument_Start.msc", "i", [INSTRUMENT_START])]
     if INSTRUMENT_START else []) + (
    [("Room 4", "Instructions/Ocean_Puzzle_Instructions_Room4.msc", "i", [INSTRUCTIONS_ROOM4])]
    if INSTRUCTIONS_ROOM4 else [])


TESTING = [
    ("Testing (testers only; remove before release)", f"Testing/{f}", "i", [xyz]) for f, xyz in [
        ("Test_Complete_Room1.msc", (11447, 167, 11001)),
        ("Test_Complete_Room3.msc", (11447, 167, 11002)),
        ("Test_Complete_Room4.msc", (11444, 167, 11003)),
        ("Test_Complete_All.msc", (11443, 167, 11003)),
        ("Test_Reset_All.msc", (11440, 167, 11002)),
    ]
]


# Update imports, for scripts changed after the admins already imported
# the full set. (section, path, type, coords, replace): replace=True
# removes the old script from each block first, so nothing is bound twice.
# Edit this list for each round of changes and run with "update".
# The update covers every MainMap script changed since UPDATE_SINCE (the
# commit of the last update the admins are KNOWN to have imported), plus
# every setup line added to ADMINS.md since then. Every bind is replaced
# (old script removed first; removing from a block with no script is
# harmless), so it's safe whichever of the in-between links were imported.
# 2026-12-12: the admins had not imported oqosawuwoq (timed escape),
# wowegolebi (Room 4) or later, so everything since the 2026-12-05
# inasajukow round (commit 5cdc621) goes in one update.
# 2026-12-16: the admins imported canemituku (commit 5d73311).
# 2026-12-20: the admins imported cucuqayaqu (commit fbcd84f). They said
# importing over a block replaces its script, so updates no longer remove first.
# 2026-12-21: the admins imported uyeqenunon (commit 4a1bb09), then
# tiwosuyofu (commit 98d308a; 7f894ca has the same scripts, only the import
# files and an ADMINS.md sentence changed).
UPDATE_SINCE = "7f894ca"


def _git(*args, input=None):
    import subprocess
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True,
                          input=input).stdout


def _old_main(rev):
    """Where MainMap lived in commit rev, from the repo root. The map moved
    from the repo root into Ocean_Monument/ on 2026-12-14, so older commits
    have it at MainMap/ and newer ones at Ocean_Monument/MainMap/."""
    import subprocess
    prefix = _git("rev-parse", "--show-prefix").strip()
    for p in (prefix + "MainMap/", "MainMap/"):
        if subprocess.run(["git", "cat-file", "-e", f"{rev}:{p}ADMINS.md"], cwd=ROOT,
                          capture_output=True).returncode == 0:
            return p
    sys.exit(f"Can't find MainMap/ADMINS.md in commit {rev}")


def _changed_since(rev):
    """MainMap scripts whose content differs from commit rev (compared by
    git blob hash, so the folder move doesn't make everything look new)."""
    old_main = _old_main(rev)
    old = {}
    for line in _git("ls-tree", "-r", "--full-tree", rev, "--", old_main).splitlines():
        meta, path = line.split("\t", 1)
        old[path[len(old_main):]] = meta.split()[2]
    files = [os.path.relpath(os.path.join(d, f), MAIN).replace(os.sep, "/")
             for d, _, fs in os.walk(MAIN) for f in fs]
    hashes = _git("hash-object", "--stdin-paths",
                  input="\n".join(os.path.join(MAIN, f) for f in files) + "\n").split()
    return {f for f, h in zip(files, hashes) if old.get(f) != h}


def _setup_since(rev):
    old = _git("show", f"{rev}:{_old_main(rev)}ADMINS.md").split("```")[1]
    old = {l.strip() for l in old.splitlines()}
    return [c for c in setup_commands() if c not in old]


# Binds to take away for good (script type, coords), emitted as removes
# at the top of the next update. Clear an entry once the admins have
# imported an update that contains it.
UPDATE_REMOVE = []

# Scripts the admins run as ONE area script (a region that fires when a
# player enters it) instead of many walk binds. Never emit walk binds for
# these; the import lists the paste link for the admins to re-import into
# their area script instead. (2026-12-20: the admins converted the 64
# elders' binds and recommended area scripts for big walk areas.)
AREA_SCRIPTS = {
    "Story/Story_Elders_Rest.msc": "area 11440 171 10987 to 11447 171 10994 (set up by the admins)",
}


def update_parts():
    changed = _changed_since(UPDATE_SINCE)
    binds = [(sec, path, typ, coords, False) for sec, path, typ, coords in BINDS + ROOM4 + TESTING
             if path in changed]
    return _setup_since(UPDATE_SINCE), binds


CHECK = "--check" in sys.argv


def alive(doc):
    try:
        req = urllib.request.Request(f"{PASTE}/raw/{doc}", headers={"User-Agent": "msc-import-builder"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return len(r.read()) > 0
    except urllib.error.HTTPError as e:
        # Only a missing paste counts as expired; anything else (e.g. 429
        # Too Many Requests) is not proof, so keep the cached link
        return e.code != 404
    except Exception:
        return True


def setup_commands():
    """The /namespace and /variable define lines from ADMINS.md's setup block."""
    text = open(os.path.join(MAIN, "ADMINS.md"), encoding="utf-8").read()
    block = text.split("```")[1]
    return [l.strip() for l in block.splitlines() if l.strip().startswith("/")]


def upload(text, cache, dry):
    key = hashlib.sha256(text.encode("utf-8")).hexdigest()
    # Checking every cached link costs one request each and paste.minr.org
    # allows only 500 per window (x-ratelimit-limit), so links are only
    # re-checked with --check (do that before handing links to admins).
    if key in cache and (dry or not CHECK or alive(cache[key])):
        return f"{PASTE}/{cache[key]}"
    if key in cache:
        print(f"Expired, uploading again: {cache[key]}")
        del cache[key]
    if dry:
        return f"{PASTE}/<not-uploaded>"
    req = urllib.request.Request(f"{PASTE}/documents", data=text.encode("utf-8"),
                                 headers={"Content-Type": "text/plain; charset=utf-8",
                                          "User-Agent": "msc-import-builder"})
    import time
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                doc = json.load(r)["key"]
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            print("Rate limited by paste.minr.org, waiting 30s...")
            time.sleep(30)
    cache[key] = doc
    return f"{PASTE}/{doc}"


def main():
    global WORLD, AREA_SCRIPTS
    args = sys.argv[1:]
    dry = "--dry-run" in args
    # --world NAME: the same binds for another world, e.g. the test server
    # (everyone has admin there). Area scripts don't exist there, so they
    # are bound as plain walk scripts; output goes to IMPORT_<PART>_TEST.msc.
    test = "--world" in args
    if test:
        WORLD = args[args.index("--world") + 1]
        AREA_SCRIPTS = {}
    part = "room4" if "room4" in args else "update" if "update" in args else "all"
    UPDATE_SETUP = []
    if part == "update":
        UPDATE_SETUP, binds = update_parts()
    else:
        binds = [b + (False,) for b in (ROOM4 if part == "room4" else BINDS + ROOM4 + TESTING)]
    if not binds:
        sys.exit("Nothing to import yet (Room 4 coordinates aren't set in this tool).")
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    n_binds = sum(len(c) for _, p, _, c, _ in binds if p not in AREA_SCRIPTS)
    title = {"room4": "Room 4 only", "update": "changed scripts only",
             "all": "everything"}[part]
    lines = [
        "# ==============================================================",
        f"# OCEAN PUZZLE - ADMIN IMPORT ({title}{', world ' + WORLD if test else ''})",
        "# ==============================================================",
        "# Import this on any spare block and click it once: /s i i <this",
        "#   paste's URL>, click a block, then click it again to run.",
        "#   It removes itself from the block when it's done (if it's still",
        "#   bound afterwards: /script remove interact, click the block).",
        f"# It binds {n_binds} scripts in world {WORLD}" + (" and runs the one-time setup" if part == "all" else " and defines the new variables" if part == "update" and UPDATE_SETUP else "") + ".",
        "# Generated by tools/build_import.py; see MainMap/ADMINS.md for details.",
        "# ==============================================================",
    ]
    if part == "all":
        lines.append("# --- One-time setup: namespace and variables ---")
        lines += [f"@command {c}" for c in setup_commands()]
    if part == "update" and UPDATE_SETUP:
        lines.append("# --- Setup: new variables ---")
        lines += [f"@command {c}" for c in UPDATE_SETUP]
    UPDATE_SETUP = []
    if part == "update" and UPDATE_REMOVE:
        lines.append("# --- Scripts taken away (blocks left with no script) ---")
        for typ, coords in UPDATE_REMOVE:
            for x, y, z in coords:
                lines.append(f"@command /script remove {typ} {x} {y} {z} {WORLD}")
    if part == "update":
        lines += ["# Importing onto a block replaces its old script (no remove needed).",
                  "# ==============================================================",]
    section = None
    for sec, path, typ, coords, replace in binds:
        if sec != section:
            lines.append(f"# --- {sec} ---")
            section = sec
        text = open(os.path.join(MAIN, path), encoding="utf-8").read()
        url = upload(text, cache, dry)
        lines.append(f"# {path}")
        if path in AREA_SCRIPTS:
            lines.append(f"# AREA SCRIPT: re-import into the {AREA_SCRIPTS[path]}:")
            lines.append(f"#   {url}")
            continue
        long_type = {"i": "interact", "w": "walk"}[typ]
        for x, y, z in coords:
            if replace:
                lines.append(f"@command /script remove {long_type} {x} {y} {z} {WORLD}")
            lines.append(f"@command /s i {typ} {x} {y} {z} {WORLD} {url}")
    # The import script takes itself off the block it was clicked on, so the
    # admins don't have to remove it by hand.
    lines += ["# ==============================================================",
              "# --- Done: this import script removes itself from its block ---",
              "@command /script remove interact {{block.getX()}} {{block.getY()}} {{block.getZ()}} {{block.getWorld()}}"]
    out = "\n".join(lines) + "\n"
    os.makedirs(os.path.join(MAIN, "Import"), exist_ok=True)
    out_path = os.path.join(MAIN, "Import", f"IMPORT_{part.upper()}{'_TEST' if test else ''}.msc")
    open(out_path, "w", encoding="utf-8", newline="\n").write(out)
    if not dry:
        json.dump(cache, open(CACHE, "w"), indent=1, sort_keys=True)
    url = upload(out, cache, dry)
    if not dry:
        json.dump(cache, open(CACHE, "w"), indent=1, sort_keys=True)
    print(f"{n_binds} binds -> {os.path.relpath(out_path, ROOT)}")
    print(f"Import script: {url}")


if __name__ == "__main__":
    main()
