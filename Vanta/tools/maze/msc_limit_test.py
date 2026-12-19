"""How big can one MSC build script be? Writes test scripts of growing length, uploads them to
paste.minr.org and prints the links (one line each, to import on the TEST server).

Run:  py msc_limit_test.py          (writes out/msc_limit_test/*.msc and uploads them)
      py msc_limit_test.py --dry    (only writes the files)

Each test is an interact script of N lines like a real build script: `@bypass /fill` commands,
a short pause every 500 commands (as a real build would, so the server doesn't lag), and a chat
line every 1,000 so you can see how far it got. Every command fills the same small spot 6 blocks
above the player (~ coordinates), alternating glass colours, and the last line clears it again,
so nothing is left behind. Stand still while it runs.

Found 2026-12-19: paste.minr.org takes at most about 400 KB per paste (378 KB ok, 407 KB
rejected with 400 Bad Request), so about 6,000 build commands per script.

What to note for each size:
  1. Did the import work? (an error at import = the paste or the script is too big)
  2. Did it reach "done"? (if it stops at "1,000 / 2,000 ..." = a limit while running)
  3. How long did it take? (to plan the real build)
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PASTE = "https://paste.minr.org"
SIZES = [1_000, 5_000, 5_937]   # paste.minr.org rejects uploads over about 400 KB (400 Bad Request)
GLASS = ["minecraft:light_blue_stained_glass", "minecraft:cyan_stained_glass", "minecraft:blue_stained_glass"]


def script(n: int) -> str:
    out = [
        "# ==============================================================",
        f"# VANTA - MSC SIZE TEST: {n:,} commands (TEST SERVER ONLY)",
        "# ==============================================================",
        "# Script type : interact",
        "# Bind to     : any spare block on the test server",
        "# Import      : /s i i <paste URL>, then click the block",
        "#",
        "# What it does:",
        "#   Runs the given number of /fill commands, like a real build script,",
        "#   all on the same 3x3x3 spot 6 blocks above the player, then clears",
        "#   it. Chat shows progress every 1,000 commands and 'done' at the end.",
        "#   Stand still while it runs. Made by Vanta/tools/maze/msc_limit_test.py.",
        "# ==============================================================",
        f"@player &7[Size test] Starting {n:,} commands...",
        "@define Long t0 = system::currentTimeMillis()",
    ]
    for i in range(1, n + 1):
        out.append(f"@bypass /fill ~-1 ~5 ~-1 ~1 ~7 ~1 {GLASS[i % 3]}")
        if i % 1000 == 0 and i < n:
            out.append(f"@player &7[Size test] {i:,} of {n:,}")
        if i % 500 == 0 and i < n:
            out.append("@delay 1")
    out += [
        "@bypass /fill ~-1 ~5 ~-1 ~1 ~7 ~1 minecraft:air",
        "@define Long secs = (system::currentTimeMillis() - t0) / 1000L",
        f"@player &a[Size test] done: {n:,} commands in {{{{secs}}}} seconds.",
    ]
    return "\n".join(out) + "\n"


def upload(text: str) -> str:
    req = urllib.request.Request(f"{PASTE}/documents", data=text.encode("utf-8"),
                                 headers={"Content-Type": "text/plain", "User-Agent": "msc-import-builder"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            import json
            return f"{PASTE}/{json.loads(r.read())['key']}"
    except Exception as e:  # e.g. 413 = too big for the paste site
        return f"UPLOAD FAILED ({e})"


def main():
    dry = "--dry" in sys.argv
    outdir = HERE / "out" / "msc_limit_test"
    outdir.mkdir(parents=True, exist_ok=True)
    for n in SIZES:
        text = script(n)
        path = outdir / f"size_test_{n}.msc"
        path.write_text(text, encoding="utf-8", newline="\n")
        kb = len(text.encode("utf-8")) / 1024
        link = "(not uploaded)" if dry else upload(text)
        print(f"{n:>6,} commands  {kb:8.0f} KB  {link}")


if __name__ == "__main__":
    main()
