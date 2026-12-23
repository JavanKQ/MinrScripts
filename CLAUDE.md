# MinrScripts

MSC 2.0 scripts for maps on zero.minr.org (Minecraft). See [References.md](References.md) for doc links. What the user's WorldEdit rank can do (125,000-block edits, max side 200, only in theta/epsilon, gravity blocks off in WE regions, no schematics, no pressure plates) is in [WorldEdit_Greenie.md](WorldEdit_Greenie.md).

## Layout (2026-12-14)

**One folder per map.** Each map's folder has its own `CLAUDE.md` with that map's design, status and coordinates; paths in a map's `CLAUDE.md` are relative to its folder.

| Folder | Map | Status |
|---|---|---|
| [Chainweaver/](Chainweaver/) | Someone else's chain-sliding puzzle map the user *played*: 3D viewer with practice mode per level, rules, speedrun times, and a small engine kept for designing our own chain puzzles | All levels beaten; speedrunning (PB 17:25). Moved in with history and cleaned up (2026-12-21). See `Chainweaver/CLAUDE.md`. |
| [Ocean_Monument/](Ocean_Monument/) | Ocean temple puzzle (namespace `puzzle1`) | On the main map, in playtesting prep. **Reference material:** its scripts are tested on the server, so check them for working patterns before writing something new (see "Proven patterns" below). Don't change it while working on another map. |
| [Perspective/](Perspective/) | "Perspective": someone else's puzzle map the user is *playing*: six coloured rooms on the faces of a cube | Started 2026-12-22. Pink room (8012), blue room (7809), flower garden (13-button route) and yellow room (bluepurpurbluewet) solved; red and orange left. See `Perspective/CLAUDE.md`. |
| [Skullerful/](Skullerful/) | Someone else's puzzle map the user is *playing*: rules, a solver, and every level's answer + practice board | Three sections: **Bee Canyon** and **Ant Hill** (16/16 each, solved 2026-12-21), **Caterpillar** (39) all puzzles solved (2026-12-22); only the artifact search is left. Open `Skullerful/index.html`. See `Skullerful/CLAUDE.md`. |
| [Vanta/](Vanta/) | "Vanta" (was "Black"): parkour + maze + puzzle in one map, each harder than black (namespace `vanta`) | Design stage (started 2026-12-14). Nothing built or scripted yet; a maze generator exists in `Vanta/tools/maze/`. |

New maps get a new folder next to it (e.g. `Sky_Tower/`), with its own `CLAUDE.md`, test copies, `MainMap/` copies and tools as needed. Use a new namespace per map so variables never collide.

## Working rules (all maps)

- **The Board's standards come first:** maps go through the Board, which judges aesthetics, gameplay quality and polish. A map that is only frustratingly hard gets sent back; very high quality (looks, detail, scripting) is what gets a hard map accepted. The Board's guide is summarized in [Board_Guidelines.md](Board_Guidelines.md); check designs against it.
- **The docs are the authority:** https://msc-documentation.readthedocs.io/en/latest/. If the VS Code MSC extension (lightwood13.msc) disagrees, trust the docs. The extension's type list is out of date; for example, it flags `Block.getBlockDataValue` as unknown, but that method works. Namespace variables also show as "not defined" (and `&&` next to them as an operator error) because the extension can't see server-side namespaces.
- **Testing:** the user tests on the Minr **test server**, which has a single world. Don't hardcode world names; use `block.getWorld()` when a world string is required.
- **Admins import scripts on the main map**, not the user. Every script needs the standard `#` header block (see any `Ocean_Monument/Ocean_Puzzle_*.msc`): title with (n of N), script type, `Bind to: [FILL IN]`, `Map/area`, import command, what it does, placement notes, setup commands, coordinates used inside the script, and related scripts. Hand-off should need as little back-and-forth with admins as possible.
- **Import:** `/s i i <paste URL>` (interact) or `/script import walk <paste URL>`, then click the block. Pastes go on paste.minr.org. With coordinates (admins): `/s i <i|w> x y z <world> <paste URL>`.
- **Wrong binding:** `/script remove <type>` (e.g. `/script remove walk`), then click the block, removes a script; `/script undo` undoes the last script command. Pressure plates: bind the walk script to the block UNDER the plate (binding the plate itself only fires once the player's feet are above the plate's block). Function scripts can't be triggered from the world; `ground` scripts exist too.
- **Teleport destinations:** when the user gives a block to send players to, they mean *stand on* that block: teleport to `x+0.5 y+1 z+0.5` (user correction 2026-11-27; a test teleport to `y` itself put them in the ground).
- **Admin import scripts remove themselves** (user, 2026-12-21, after seeing another builder do it): a one-click import script ends with `@command /script remove interact {{block.getX()}} {{block.getY()}} {{block.getZ()}} {{block.getWorld()}}`, and its header says so (with the manual `/script remove interact` as a fallback), so admins don't have to remove it by hand. Ocean's `build_import.py` does this.
- **Checkpoints on Minr** (user, 2026-12-22): a player's last checkpoint is kept globally. Leaving the map for spawn and coming back puts them at their last checkpoint, with all their variables intact. Joining ANOTHER map sends them back to the start the next time. So scripts must stay consistent both for a player resuming at a checkpoint and for one restarting from the map's start.
- **Importing onto a block replaces its script** (admins, 2026-12-20): no `/script remove` needed first, only to take a script away for good.
- **Area scripts** (admins, 2026-12-20): a region that fires a script when a player enters it. The admins prefer ONE area script over many walk binds (they turned the Ocean elders' 64 walk binds into one). Use them for big walk areas; the script must not rely on `block` (there's no clicked block). Area scripts are set up by the admins; keep them in each map's import tool (Ocean: `AREA_SCRIPTS` in `build_import.py`) so updates don't rebind walk scripts on top.
- **Building rules (staff, 2026-12-20; to be pinned on the forums):** all maps are built on Zero. No `.schem` imports, nothing from singleplayer or other servers, and **no scripts that build** ("Don't attempt to circumvent the restrictions on importing builds by using scripts"). Importing from Test needs an admin's OK BEFORE any work starts, only for rare, exceptional reasons. Scripts for gameplay are fine.
- **Walk scripts** fire when the player's feet enter the space *above* the bound block, and only on that one block: a line or area needs a bind per block (same paste). They can be bound to air: place a temporary block, import, click it, then break it.
- **Interact scripts also fire on left-click (hit)**, not only right-click; MSC can't tell them apart.
- **Coordinates from the user:** "x,y,z by x,y,z" means one spot covering that line or area, not several spots.
- **Git:** commit straight to `main` (each map lives in its own folder, so maps don't collide). Commit and push after each batch of changes.
- **Colors in `sendMessage`:** `p.sendMessage(...)` (messages to *other* players) does NOT convert `&` color codes; teammates saw plain white text. Use `§` codes there (`§3Name: §b...`, `§7§o[Note]`). `@player` lines do convert `&` codes, so keep `&` there.
- **Dialogue pacing:** multi-line dialogue uses `@delay 4s` between lines (the user found 3s too fast). Out-of-character notes are grey `&7&o[Note] ...`. Player thoughts are `&e<name>: &f&o<text>`.

## MSC syntax confirmed working on the server

`Block[...]` list literals, `Block(x, y, z, world)`, `block.getBlockDataValue("note")` (returns the note as a String, 0-24), `block.getWorld()`, `block.getX/Y/Z()` (Int; confirmed 2026-12-20), `Double("{{block.getX()}}") + 0.5D` (String to Double), Double maths and comparisons (`0.0D - x`, `x < 0.0D`), `@bypass /particle minecraft:note x y z <note/24> 0 0 1 0 force <player>` (a note particle in that pitch's note-block colour; count 0, speed 1), `list::range(a, b)`, `list[i]`, `String[...]` literals, `list.shuffle()`, `String.split(",")`, `String.contains(...)`, `Int("5")` / `String(5)`, `String == String`, `@for ... @done`, `@if/@elseif/@else/@fi`, `@using`, relative namespace variables (and `var[p]` for another player's), `player.setHealth(...)` (including `0.0D` to kill), `@bypass /fill ...`, `@bypass /setblock ...`, `@bypass /playsound ... record {{player.getName()}} ~ ~ ~ vol pitch` (heard only by that player), `@bypass /particle ... force <player>`, `@prompt`, `String.matches`, `Player(uuid)`, `p.isOnline()`, `p.sendMessage` (with `§` colors), `system::currentTimeMillis()` (Long), `@delay 4s` / `@delay 1` (ticks; `@delay 1t` was rejected), `#` comments. `@bypass /tp {{player.getName()}} x y z yaw pitch`. `Region(x1, y1, z1, x2, y2, z2, world).getPlayersInside()` on a temporary box, `@for Player p in ...`, `p.getX/Y/Z()` (Double). `"{{...}}"` inside a String turns a Long into text (e.g. seconds for an ID). **Target selectors (`@a[...]`, `@p`) do NOT work in `@bypass` commands** (2026-11-30: "Expected double" / "Invalid name or UUID"); use player names via `{{p.getName()}}`.

## Proven patterns (in Ocean_Monument/)

Look here first when something is tricky; these all run on the server.

| Need | Example |
|---|---|
| Per-player cooldown (Long millis) | `door_ready_at` in `Ocean_Monument/MainMap/Doors/*.msc`, `submit_ready_at` in `Ocean_Puzzle_Noteblocks.msc` |
| Shared door/gate that closes N s after the LAST use | global `door3_close_at` in the door scripts; `reset_gate_close_at` in `MainMap/Ocean_Puzzle_Reset.msc` |
| Once-per-player dialogue | `story_seen` tags in `MainMap/Story/*.msc` |
| Timed challenge with a fail message | `escape_started_at` + `@delay 56s` check in `MainMap/Escape/Escape_Head.msc` |
| Typed answer from the player | `@prompt` in `Ocean_Puzzle_TeamConduit.msc` and `Ocean_Puzzle_Forget.msc` |
| Teams / acting on other players | team check in `Ocean_Puzzle_Noteblocks.msc` (`Player(uuid)`, `var[p]`, `p.sendMessage`) |
| Detecting tuning vs hitting a note block | before/after `@delay 1` in `Ocean_Puzzle_NoteTune.msc` |
| Chime at a chosen pitch | pitch table in `Room2_Symbols/*.msc`; random pentatonic in `MainMap/Maze/Maze_Chime.msc` |
| Teleport anyone out of blocks before refilling | `Region(...).getPlayersInside()` in `MainMap/Ocean_Puzzle_Exit.msc` |
| Show/hide a parkour course | `/setblock` loop in `Room4_Instrument/Ocean_Puzzle_Instrument_01.msc` |
| Many near-identical scripts | generator `Ocean_Monument/tools/gen_room_scripts.py` |
| One-click admin import + update imports | `Ocean_Monument/tools/build_import.py` (uploads to paste.minr.org, caches links) |

## Switching machines

The user works on more than one machine. The `CLAUDE.md` files are the full record: Claude's memory isn't synced between machines, so anything worth keeping goes in them. On a new machine, run `git pull` first. On Windows, Python is run as `py`; elsewhere it may be `python3`. Don't edit files by round-tripping them through Windows PowerShell (`Get-Content` then `WriteAllText`): it reads UTF-8 as Windows-1252 and garbles symbols such as arrows (happened 2026-12-16). Use the editor tool or Python.
