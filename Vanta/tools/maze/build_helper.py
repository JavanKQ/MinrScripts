"""Paste the WorldEdit build plan into Minecraft without leaving the game.

Each press of F8 puts the NEXT command of the plan on the clipboard. In game: T, Ctrl+V, Enter.
You still send every command yourself; this only saves copying them out of the file.

Run (Windows, in a console you can leave open behind the game):
    py build_helper.py tight-7 1                 stretch 1, carries on where you stopped last time
    py build_helper.py tight-7 1 --at 120        go to edit 120 of the checklist (stretchN.txt numbers)
    py build_helper.py tight-7 1 --two-corner    one `//pos x,y,z x,y,z` instead of //pos1 + //pos2
                                                 (only once you've checked in game that it works)

Keys (work while Minecraft has focus):
    F8  next command        F7  back one        F6  the same command again
A short beep means "copied"; a rising double beep means a new section starts (its notes are printed
here; the full notes are in stretchN.txt). Progress is saved after every press, so you can close the
window, or stop for the day, and carry on later. To quit, close this window.

Make the plan first: `py build_plan.py tight-7`.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_plan  # noqa: E402

KEYS = {"next": 0x77, "back": 0x76, "again": 0x75}  # F8, F7, F6 (virtual-key codes)


def load(seed, num, two_corner):
    d = json.loads((HERE / "out" / f"v2-{seed}" / "build" / f"stretch{num}.json").read_text(encoding="utf-8"))
    shift = d["shift"]
    steps = []  # (edit number, section, command, section title if a section starts here, notes just before it)
    k = 0
    sec, notes, fresh = "", [], False
    for it in d["items"]:
        if it.get("header"):
            sec, notes, fresh = it["sec"], [], True
        elif "note" in it:
            notes.append(build_plan.note_text(it, shift))
        else:
            cmds = build_plan.commands(it, shift, two_corner)
            if not cmds:
                continue
            k += 1
            for c in cmds:
                steps.append((k, sec, c, sec if fresh else None, notes))
                fresh, notes = False, []
    return steps, k


class Clipboard:
    """The Windows clipboard through ctypes (no installs needed)."""

    def __init__(self):
        import ctypes
        from ctypes import wintypes as wt
        self.ct = ctypes
        self.u = ctypes.WinDLL("user32", use_last_error=True)
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k.GlobalAlloc.argtypes = [wt.UINT, ctypes.c_size_t]
        self.k.GlobalAlloc.restype = wt.HGLOBAL
        self.k.GlobalLock.argtypes = [wt.HGLOBAL]
        self.k.GlobalLock.restype = ctypes.c_void_p
        self.k.GlobalUnlock.argtypes = [wt.HGLOBAL]
        self.u.OpenClipboard.argtypes = [wt.HWND]
        self.u.SetClipboardData.argtypes = [wt.UINT, wt.HANDLE]
        self.u.SetClipboardData.restype = wt.HANDLE

    def set(self, text):
        data = (text + "\0").encode("utf-16-le")
        h = self.k.GlobalAlloc(0x0002, len(data))  # GMEM_MOVEABLE
        p = self.k.GlobalLock(h)
        self.ct.memmove(p, data, len(data))
        self.k.GlobalUnlock(h)
        for _ in range(20):
            if self.u.OpenClipboard(None):
                break
            time.sleep(0.02)
        else:
            raise OSError("the clipboard is busy")
        try:
            self.u.EmptyClipboard()
            self.u.SetClipboardData(13, h)  # CF_UNICODETEXT; the clipboard owns h now
        finally:
            self.u.CloseClipboard()


def main():
    ap = argparse.ArgumentParser(description="Hotkeys that copy the next WorldEdit command of the build plan.")
    ap.add_argument("seed")
    ap.add_argument("stretch", type=int, choices=(1, 2))
    ap.add_argument("--at", type=int, help="Go to this edit number (as numbered in stretchN.txt).")
    ap.add_argument("--two-corner", action="store_true", help="Use //pos x,y,z x,y,z (test it in game first).")
    args = ap.parse_args()
    sys.stdout.reconfigure(line_buffering=True)
    if sys.platform != "win32":
        raise SystemExit("The hotkeys need Windows. Elsewhere, copy the commands from out/v2-<seed>/build/stretchN.txt.")
    import ctypes
    import winsound
    from ctypes import wintypes as wt

    steps, n_edits = load(args.seed, args.stretch, args.two_corner)
    prog_path = HERE / "out" / f"v2-{args.seed}" / "build" / f"progress{args.stretch}.json"
    pos = 0  # index of the next command to copy
    if args.at:
        pos = next((i for i, s in enumerate(steps) if s[0] == args.at), 0)
    elif prog_path.exists():
        pos = json.loads(prog_path.read_text(encoding="utf-8")).get("next", 0)
    clip = Clipboard()
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    for i, (name, vk) in enumerate(KEYS.items(), start=1):
        if not user32.RegisterHotKey(None, i, 0x4000, vk):  # MOD_NOREPEAT
            raise SystemExit(f"Couldn't take the key for '{name}' (another program has it).")
    names = {i: name for i, name in enumerate(KEYS, start=1)}
    print(f"Stretch {args.stretch}: {n_edits:,} edits, {len(steps):,} commands. "
          f"Next: edit {steps[min(pos, len(steps) - 1)][0]} (command {pos + 1}).")
    print("F8 next, F7 back, F6 again. In game: T, Ctrl+V, Enter. Close this window to stop.\n")
    last = None

    def copy(i):
        k, sec, cmd, title, notes = steps[i]
        if title:
            print(f"\n=== {title} ===")
        for t in notes:
            print(f"  > {t}")
        if title:
            winsound.Beep(880, 70)
            winsound.Beep(1320, 90)
        else:
            winsound.Beep(1320, 40)
        clip.set(cmd)
        print(f"[{k}/{n_edits}] {cmd}")

    msg = wt.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
        if msg.message != 0x0312:  # WM_HOTKEY
            continue
        what = names.get(msg.wParam)
        if what == "next":
            if pos >= len(steps):
                winsound.Beep(440, 300)
                print("That was the last command of this stretch.")
                continue
            copy(pos)
            last = pos
            pos += 1
        elif what == "back":
            if pos <= 1:
                winsound.Beep(440, 150)
                continue
            pos -= 1
            last = pos - 1
            print("(back one)")
            copy(last)
        elif what == "again" and last is not None:
            copy(last)
        prog_path.write_text(json.dumps({"next": pos}), encoding="utf-8")


if __name__ == "__main__":
    main()
