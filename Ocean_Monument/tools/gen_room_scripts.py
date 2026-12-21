"""Generates the repetitive Ocean Puzzle scripts: Room3_Altar/ (10), Room4_Instrument/ (10 + Start)
and Doors/ (4). Edit the templates here, then run: py tools/gen_room_scripts.py
(test server copies, in the Ocean_Monument folders) and py tools/gen_room_scripts.py main
(main map copies, in MainMap/, using the MAIN settings near the end of the settings block).
WARNING: overwrites those files. Any hand edits (e.g. door corners) must be copied into
the templates/settings here first, or redone after regenerating."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LETTERS = "ABCDEFGHIJ"

TEAM_CHECK = """# --- Team check: drop teammates who are offline or on another team ---
@define String me = player.getUniqueId()
@define String stay = me
@define String leftNames = ""
@define Boolean dropped = false
@define Player p = player
@if team != ""
@for String id in team_members.split(",")
@if id != me
@var p = Player(id)
@if p == null
@var dropped = true
@if leftNames != ""
@var leftNames = leftNames + ", "
@fi
@var leftNames = leftNames + "a teammate"
@elseif team[p] != team || !p.isOnline()
@var dropped = true
@if leftNames != ""
@var leftNames = leftNames + ", "
@fi
@var leftNames = leftNames + p.getName()
@else
@var stay = stay + "," + id
@fi
@fi
@done
@if dropped
@if stay == me
@var team = ""
@var team_members = ""
@player &7&o[Note] You and {{leftNames}} are no longer on the same team. You are now playing solo.
@else
@define String newId = team + "~" + "{{system::currentTimeMillis() / 1000L}}"
@for String id in stay.split(",")
@var p = Player(id)
@if p != null
@var team[p] = newId
@var team_members[p] = stay
@var p.sendMessage("\u00a77\u00a7o[Note] {{leftNames}} is no longer on your team (went offline or joined another team).")
@fi
@done
@fi
@fi
@fi
# --- End team check ---
"""

ALTAR = """# ==============================================================
# OCEAN PUZZLE - ROOM 3 ALTAR SIGN @N@ of 10 (script 9 of 12)
# ==============================================================
# Script type : interact
# Bind to     : [FILL IN: x y z of altar head @N@ in Room 3]
#               This head must wear the SAME skin as Symbol @N@
#               (design letter @L@) in Rooms 2 and 4.
# Map/area    : [FILL IN: map name / room]
# Import      : /s i i <paste URL>, then click altar head @N@
#
# What it does:
#   Room 3's answer. Ten symbol heads sit on an altar inside
#   Room 3, one per symbol. Players click them in order of the
#   symbols' values (from the Room 3 grids), lowest first:
#   Symbols 7, 9, 4, 6, 10, 5, 1, 2, 8, 3.
#   Every click plays the same confirmation sound and shows a
#   count (n/10). Nothing says whether a click was right; the
#   order is only checked after the 10th click.
#   - More than 15 seconds between clicks: the offering is
#     cleared and the player is told to begin again.
#   - Clicking a head already used in this offering: cleared,
#     with a message, so the player can begin again.
#   - Wrong order: no hearts lost, the Oracle says it's wrong
#     (not where), and the altar waits 30 seconds per player.
#   - Right order: the player and their online teammates are
#     marked as having solved Room 3 (solved3), which lets the
#     Room 4 door open for them. Teammates who are offline or
#     on another team are dropped from the team first.
#   Left-clicking a head also counts as a click.
#
# Requires: puzzle1 namespace (see Submit script header),
#   including:
#   /variable define puzzle1 relative Boolean solved3 = false
#   /variable define puzzle1 relative String altar_seq = ""
#   /variable define puzzle1 relative Long altar_last_at = 0L
#   /variable define puzzle1 relative Long altar_ready_at = 0L
#
# Map coordinates used inside this script: none
#
# Related scripts: Altar signs 1-10 (identical except for the
#   symbol number on the line below), Doors (8), Reset (4),
#   Team Conduit (6). Design: Ocean_Puzzle_Room3_Grids.md
# ==============================================================
@using puzzle1
@define Int symbol = @N@
@define String order = "7,9,4,6,10,5,1,2,8,3"
@if solved3
@player &3Oracle: &bThe signs already rest in their true order... The way onward knows you.
@return
@fi
@define Long now = system::currentTimeMillis()
@if altar_ready_at > now
@define Long seconds = (altar_ready_at - now + 999L) / 1000L
@player &3Oracle: &bThe altar still trembles from your last offering... Wait {{seconds}} seconds.
@return
@fi
# --- Too slow since the last click: start over ---
@if altar_seq != "" && now - altar_last_at > 15000L
@var altar_seq = ""
@player &3Oracle: &bThe signs have forgotten your unfinished offering... It begins anew.
@fi
# --- Same head twice: start over ---
@define Boolean repeat = false
@if altar_seq != ""
@for String s in altar_seq.split(",")
@if s == String(symbol)
@var repeat = true
@fi
@done
@fi
@if repeat
@var altar_seq = ""
@player &3Oracle: &bEach sign may be offered but once... Your offering is undone. Begin again.
@return
@fi
@if altar_seq == ""
@var altar_seq = String(symbol)
@else
@var altar_seq = altar_seq + "," + String(symbol)
@fi
@var altar_last_at = now
@define Int count = altar_seq.split(",").length()
@bypass /playsound minecraft:block.amethyst_block.chime record {{player.getName()}} ~ ~ ~ 1 1
@if count < 10
@player &f&oThe sign stirs beneath your touch. &7({{count}}/10)
# --- Wait 15s; if no newer click came, the offering lapses ---
@delay 15s
@if altar_seq != "" && altar_last_at == now
@var altar_seq = ""
@if player.isOnline()
@player &3Oracle: &bThe signs fall silent, your offering unfinished... Begin again.
@fi
@fi
@return
@fi
# --- 10th click: check the order ---
@define String offered = altar_seq
@var altar_seq = ""
@if offered != order
@var altar_ready_at = now + 30000L
@player &3Oracle: &bThe signs stir... and fall still. This is not their true order.
@return
@fi
@TEAM@@var solved3 = true
@player &3Oracle: &bThe signs settle into their true order... The way onward knows you now.
@if team == ""
@return
@fi
@for String id in stay.split(",")
@if id != me
@var p = Player(id)
@if p != null
@var solved3[p] = true
@var p.sendMessage("\u00a73Oracle: \u00a7b{{player.getName()}} has set the signs in their true order... the way onward knows you all.")
@fi
@fi
@done
"""


# ---------------- Settings ----------------
# Seconds from clicking the Start object to the 10th note.
INST_SECONDS = 15
# Seconds the parkour course stays up after a correct melody.
PARKOUR_SECONDS = 30
# Parkour course: single blocks, set to their block to show and air to hide.
# Each entry is "x y z" (uses PARKOUR_MATERIAL) or "x y z block" (its own block).
# Test server course (13 sea lanterns inside Room 4). The real course may be
# more detailed; if so, switch to /clone from a hidden copy.
PARKOUR_BLOCKS = [
    "-1824 75 1571", "-1826 76 1571", "-1829 77 1571", "-1832 78 1571",
    "-1835 79 1571", "-1838 80 1571", "-1838 81 1568", "-1838 82 1565",
    "-1838 83 1562", "-1838 84 1559", "-1836 85 1558", "-1833 86 1558",
    "-1830 87 1558",
]
PARKOUR_MATERIAL = "minecraft:sea_lantern"
# Ceiling hatch opened with the course and closed with it (main map only)
PARKOUR_HATCH_OPEN = ""
PARKOUR_HATCH_CLOSE = ""
# What the Oracle says on a correct melody (test: the course is in Room 4)
SUCCESS_LINES = ("@player &3Oracle: &bThe ancient instrument sings, and the deep sings with it...\n"
                 "@player &3Oracle: &bA path falls into being, like raindrops upon still water... Make haste, before it fades.\n")
TEAM_SUCCESS = "has awakened the ancient instrument... a path falls into being like raindrops. Make haste!"
# Seconds a player must wait between clicks on any door head.
DOOR_COOLDOWN = 5
# ---- MAIN MAP settings (py tools/gen_room_scripts.py main -> MainMap/) ----
# Empty values make the scripts say "coordinates haven't been set yet".
MAIN = {
    "INST_SECONDS": 15,
    "PARKOUR_SECONDS": 20,  # hand-timed by the user, 2026-12-14
    # Room 4 post-puzzle parkour, in jump order (2026-11-25).
    "PARKOUR_BLOCKS": [
        "11443 161 10994 minecraft:light_blue_stained_glass_pane",
        "11445 162 10994 minecraft:cyan_stained_glass_pane",
        "11446 163 10992 minecraft:blue_stained_glass_pane",
        "11447 164 10990 minecraft:cyan_stained_glass_pane",
        "11445 165 10988 minecraft:light_blue_stained_glass_pane",
        "11442 165 10988 minecraft:blue_stained_glass_pane",
        "11441 166 10990 minecraft:light_blue_stained_glass_pane",
        "11441 167 10992 minecraft:cyan_stained_glass_pane",
        "11443 168 10993 minecraft:blue_stained_glass_pane",
        "11445 169 10992 minecraft:light_blue_stained_glass_pane",
        "11445 170 10990 minecraft:cyan_stained_glass_pane",
    ],
    "PARKOUR_MATERIAL": "minecraft:sea_lantern",
    # 2026-12-20: the ceiling above the course (the elders' room floor)
    # opens with the course and closes with it: air while open, then
    # waxed oxidized cut copper with a sea lantern block in the middle.
    # Anyone still in the hatch at closing didn't make it: they're sent
    # back down to stand at 11445 161 10992 (feet; 2026-12-21, user), and
    # told they were close.
    # 2026-12-21 (user-approved lines): the course is in the hall before
    # Room 4, so the Oracle sends players back out of the room.
    "SUCCESS_LINES": ("@player &3Oracle: &bThe ancient instrument sings, and the deep sings with it...\n"
                      "@player &3Oracle: &bNot here, seeker. Return to the hall you crossed to reach me: there, a path falls into being like raindrops upon still water.\n"
                      "@player &3Oracle: &bMake haste, before it fades.\n"),
    "TEAM_SUCCESS": "has awakened the ancient instrument... in the hall before it, a path falls into being like raindrops. Make haste!",
    "PARKOUR_HATCH_OPEN": (
        "# Open the ceiling hatch into the elders' resting place (before the panes)\n"
        "@bypass /fill 11441 170 10988 11446 171 10993 minecraft:air\n"),
    "PARKOUR_HATCH_CLOSE": (
        "# Close the hatch: anyone still inside it didn't make it out; send them back down\n"
        "@define Double hx = 0.0D\n@define Double hy = 0.0D\n@define Double hz = 0.0D\n"
        "@for Player q in Region(11440, 168, 10987, 11447, 172, 10994, block.getWorld()).getPlayersInside()\n"
        "@var hx = q.getX()\n@var hy = q.getY()\n@var hz = q.getZ()\n"
        "@if hx > 11440.7D && hx < 11447.3D && hy > 168.2D && hy < 172.0D && hz > 10987.7D && hz < 10994.3D\n"
        "@bypass /tp {{q.getName()}} 11445.5 161 10992.5\n"
        "@var q.sendMessage(\"§3Oracle: §bThe path fades beneath you, seeker... you were so close to the top. Sing the melody once more, and climb again.\")\n"
        "@fi\n@done\n"
        "@bypass /fill 11441 170 10988 11446 171 10993 minecraft:waxed_oxidized_cut_copper\n"
        "@bypass /fill 11443 170 10990 11444 171 10991 minecraft:sea_lantern\n"),
    # Room 3 and 4 doors (2026-11-25): two regions each, separated by ;
    "DOOR_CORNERS": {"3": "11429 161 10990 11429 160 10991;11431 161 10991 11431 160 10990",
                     "4": "11457 162 10990 11457 160 10991;11454 162 10990 11454 160 10991"},
    "DOOR_MATERIAL": {"3": "minecraft:prismarine_wall", "4": "minecraft:prismarine_wall"},
    # Doorway box the door must be empty in before it closes: both halves
    # plus the space between them (user, 2026-12-12: gap floors
    # 11430 159 10988-10993 and 11455-11456 159 10989-10992).
    "DOOR_SPAN": {"3": "11429, 160, 10988, 11431, 161, 10993",
                  "4": "11454, 160, 10989, 11457, 162, 10992"},
    # Door head coordinates, by script name ("" = not known yet).
    "DOOR_HEADS": {"Room3_Outside": "11432 161 10989", "Room3_Inside": "11428 161 10992",
                   "Room4_Outside": "11453 161 10992", "Room4_Inside": "11458 161 10989"},
    "DOOR_COOLDOWN": 5,
    # Room 3 altar heads, by symbol number 1-10 (2026-11-27).
    "ALTAR_HEADS": ["11421 168 10996", "11420 169 10996", "11420 168 10996", "11419 168 10996",
                    "11417 168 10996", "11419 169 10996", "11417 169 10996", "11418 169 10996",
                    "11418 168 10996", "11421 169 10996"],
    # Room 4 PLAY and TUNE buttons, by symbol 1-10 (2026-12-07; the user's
    # "B" buttons play, "A" buttons tune).
    "INSTRUMENT_PLAY": ["11475 162 10990", "11475 162 10994", "11475 162 10986", "11474 161 10991",
                        "11474 161 10989", "11474 161 10995", "11474 161 10987", "11475 162 10992",
                        "11475 162 10988", "11474 161 10993"],
    "INSTRUMENT_TUNE": ["11476 162 10990", "11476 162 10994", "11476 162 10986", "11475 161 10991",
                        "11475 161 10989", "11475 161 10995", "11475 161 10987", "11476 162 10992",
                        "11476 162 10988", "11475 161 10993"],
    "INSTRUMENT_START": "11477 163 10985",
}
# Doors: corners "x1 y1 z1 x2 y2 z2" and block, per door (3 = Room 3, 4 = Room 4).
# A door made of several regions lists each one, separated by ;
# Test server values; the real, more detailed doors will replace these.
DOOR_CORNERS = {"3": "-1846 77 1553 -1841 75 1553", "4": "-1839 76 1558 -1839 74 1560"}
DOOR_MATERIAL = {"3": "minecraft:prismarine_wall", "4": "minecraft:prismarine_wall"}
DOOR_HEADS = {}
DOOR_SPAN = {}  # empty: the bounding box of the door's regions
ALTAR_HEADS = []
# Room 4 buttons ("x y z", by symbol 1-10; empty = not known yet)
INSTRUMENT_PLAY = []
INSTRUMENT_TUNE = []
INSTRUMENT_START = ""
# -------------------------------------------

DOOR = """# ==============================================================
# OCEAN PUZZLE - DOOR: @TITLE@ (script 8 of 12)
# ==============================================================
# Script type : interact
# Bind to     : @HEAD@
# Map/area    : [FILL IN: map name / room]
# Import      : /s i i <paste URL>, then click the head or button
#
# What it does:
#   Opens the Room @D@ door (fills it with air) for 5 seconds,
#   then seals it again. @WHO@
#   If someone clicks while it is already open, it stays open
#   until 5 seconds after the LAST click.
#   It never closes on anyone: when it is due to close, it first
#   waits (checking every second, up to 5 minutes) until nobody
#   is in the doorway, including the space between the two halves
#   of a double door (the "span" setting below), so nobody is
#   trapped between them. Each player can click
#   a door head (any of them) only once every @DC@ seconds,
#   whether or not the door opens for them; extra clicks do
#   nothing.
#
# Settings: the 4 door scripts are identical except for the
#   lines under "Settings for this copy" below. Each door has an
#   outside head and an inside head that both control it, so
#   both Room @D@ copies must use the same door coordinates.
#
# Requires: puzzle1 namespace (see Submit script header),
#   including:
#   /variable define puzzle1 relative Boolean solved3 = false
#   /variable define puzzle1 relative Long door_ready_at = 0L
#   /variable define puzzle1 Long door3_close_at = 0L
#   /variable define puzzle1 Long door4_close_at = 0L
#   (the door variables are NOT relative: shared by all)
#
# Map coordinates used inside this script:
#   Room @D@ door: the "corners" setting below ([FILL IN] if empty)
#
# Related scripts: the other Doors (8), Altar signs (9),
#   Instrument (10), Submit (1)
# ==============================================================
@using puzzle1
# --- Settings for this copy ---
# need: 0 = anyone, 1 = solved Room 1, 2 = solved Rooms 1 and 3
@define Int need = @NEED@
# door: 3 = Room 3 door, 4 = Room 4 door
@define Int door = @D@
# corners: "x1 y1 z1 x2 y2 z2" of the door blocks (several
#   regions are separated by ;)
@define String corners = "@CORNERS@"
# material: the block the door is made of
@define String material = "@MATERIAL@"
# span: the box covering the whole doorway (every door region and
#   any gap between them): x1 y1 z1 x2 y2 z2
@define Int[] span = Int[@SPAN@]
# --- End settings ---
@if corners == ""
@player &7&o[Note] This door's coordinates haven't been set yet.
@return
@fi
# --- Per-player cooldown on all door heads (stops spam, allowed or not) ---
@define Long now = system::currentTimeMillis()
@if door_ready_at > now
@return
@fi
@var door_ready_at = now + @DCMS@L
@if need >= 1 && !solved
@player &3Oracle: &bThe seal does not yet know your song...
@return
@fi
@if need >= 2 && !solved3
@player &3Oracle: &bThe seal waits for the signs to be set in their true order...
@return
@fi
@define Long closeAt = now + 5000L
@if door == 3
@var door3_close_at = closeAt
@else
@var door4_close_at = closeAt
@fi
@for String c in corners.split(";")
@bypass /fill {{c}} air
@done
@bypass /playsound minecraft:block.conduit.activate record {{player.getName()}} ~ ~ ~ 1 1
@player &f&oThe seal parts before you... but not for long.
@delay 5s
@define Long last = door3_close_at
@if door == 4
@var last = door4_close_at
@fi
@if last > closeAt
@return
@fi
# --- Never close on anyone: wait until the doorway is empty ---
@define Boolean blocked = true
@for Int i in list::range(0, 300)
@if blocked
@var blocked = false
@for Player p in Region(span[0], span[1], span[2], span[3], span[4], span[5], block.getWorld()).getPlayersInside()
@var blocked = true
@done
@if blocked
@delay 1s
@fi
@fi
@done
@var last = door3_close_at
@if door == 4
@var last = door4_close_at
@fi
@if last <= closeAt
@for String c in corners.split(";")
@bypass /fill {{c}} {{material}}
@done
@fi
"""

DOORS = [
    ("Room3_Outside", "3", "1", "outside the Room 3 entrance", "Opens only for players who solved Room 1 (solved)."),
    ("Room3_Inside", "3", "0", "inside Room 3, next to its entrance", "Opens for anyone, so nobody gets stuck inside."),
    ("Room4_Outside", "4", "2", "outside the Room 4 entrance", "Opens only for players who solved Room 1 AND Room 3\n#   (solved and solved3)."),
    ("Room4_Inside", "4", "0", "inside Room 4, next to its entrance", "Opens for anyone, so nobody gets stuck inside."),
]

ORDINALS = 'String["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th", "13th", "14th", "15th", "16th", "17th", "18th", "19th", "20th", "21st", "22nd", "23rd", "24th", "25th"]'

START = """# ==============================================================
# OCEAN PUZZLE - ROOM 4 INSTRUMENT: START (script 10 of 12)
# ==============================================================
# Script type : interact
# Bind to     : [FILL IN: x y z of the Start object in Room 4
#               (a head, button or similar, near the instrument)]
# Map/area    : [FILL IN: map name / room]
# Import      : /s i i <paste URL>, then click the Start object
#
# What it does:
#   Starts a performance of the Room 4 melody. After clicking it,
#   the player has @SECS@ seconds to press all 10 voices' PLAY
#   buttons in order (see the Instrument voice scripts). Until it
#   is clicked, the voices are free to play and tune.
#   Clicking it again restarts the performance.
#   Only players who solved Rooms 1 and 3 can start it.
#
# Requires: puzzle1 namespace (see Submit script header),
#   including:
#   /variable define puzzle1 relative String inst_seq = ""
#   /variable define puzzle1 relative Long inst_started_at = 0L
#   /variable define puzzle1 relative Int inst_wrong = 0
#
# Map coordinates used inside this script: none
#
# Related scripts: Instrument voices 1-10 (10), Doors (8),
#   Finish (11)
# ==============================================================
@using puzzle1
@if !solved || !solved3 || answer == ""
@player &3Oracle: &bThe instrument does not yet know your song...
@return
@fi
@define Long now = system::currentTimeMillis()
@var inst_seq = ""
@var inst_wrong = 0
@var inst_started_at = now
@bypass /playsound minecraft:block.conduit.activate record {{player.getName()}} ~ ~ ~ 1 1
@player &3Oracle: &bThe instrument awakens, seeker... its voices await your hand.
@delay @SECS@s
@if inst_started_at == now
@var inst_started_at = 0L
@var inst_seq = ""
@if player.isOnline()
@player &3Oracle: &bThe melody fades beneath the tide... too slow, seeker.
@fi
@fi
"""

INSTRUMENT = """# ==============================================================
# OCEAN PUZZLE - ROOM 4 INSTRUMENT VOICE @N@ of 10 (script 10 of 12)
# ==============================================================
# Script type : interact
# Bind to     : @PLAYAT@
#               This button must be marked with the SAME skin as
#               Symbol @N@ (design letter @L@) in Rooms 2 and 3 (a head
#               next to it), and paired with Voice @N@'s TUNE button.
# Map/area    : [FILL IN: map name / room]
# Import      : /s i i <paste URL>, then click the button
#
# What it does:
#   The ancient instrument (buttons, no note blocks; 2026-12-07).
#   Each of the 10 voices has a PLAY button (this script) and a TUNE
#   button (Instrument Tune @N@). Every player has their OWN tuning
#   (stored in inst_tune), so nobody can retune anyone else's voices,
#   and the chimes are heard only by the clicking player.
#   Players tune each voice to its symbol's note (the note that
#   symbol plays in Room 2), click the Start object, then press the
#   PLAY buttons in order of the symbols' Room 3 values, lowest first:
#   Symbols 7, 9, 4, 6, 10, 5, 1, 2, 8, 3,
#   within @SECS@ seconds of clicking Start.
#   - Every press plays this voice's chime at the player's tuning
#     (a voice never tuned is at its 1st position, like a fresh
#     note block) and says "The voice sings at its Nth position."
#     Before Start is clicked, the buttons are free
#     to play.
#   - Tuning (the TUNE button) breaks a performance in progress.
#   - Nothing is said about the order until all 10 voices have
#     been played (so it can't be found by trial and error);
#     then a wrong order gets one message, never which voice.
#   - Hitting the same voice twice breaks the performance.
#   - Too slow: the Start script says the melody faded.
#   - All 10 in order and in time, but some voices mistuned: the
#     Oracle says how many (never which). No hearts are lost.
#   - All 10 in order, in time and in tune: the parkour course
#     appears for @PSECS@ seconds, and the player and online
#     teammates are marked as having played it (solved4, which
#     Finish checks). Then the course disappears again.
#     Failing the parkour means playing the melody again.
#     (Main map: the ceiling above the course, 11441 170 10988 to
#     11446 171 10993, opens with it and closes with it, refilled with
#     waxed oxidized cut copper and a sea lantern block at 11443-11444
#     170-171 10990-10991; anyone still inside didn't make it and is
#     sent back down to stand at 11445 161 10992.)
#     While the course rises, the procession is played back, one voice
#     every 0.5s, to the player and online teammates (each at their own
#     position; colour-mode players hear nothing). A coloured note also
#     rises from each voice's PLAY button in turn, for everyone.
#     Completing it leads to the Finish script (11), which
#     clears all progress and the team.
#   Only players who solved Rooms 1 and 3 can perform.
#
# Settings: the parkour blocks are the lines under "Settings"
#   below (identical in all 10 files).
#
# Requires: puzzle1 namespace (see Submit script header),
#   including:
#   /variable define puzzle1 relative String inst_seq = ""
#   /variable define puzzle1 relative Long inst_started_at = 0L
#   /variable define puzzle1 relative Int inst_wrong = 0
#   /variable define puzzle1 relative String inst_tune = ""
#   /variable define puzzle1 relative Boolean visual_mode = false
#   (visual_mode: colour mode for deaf players, set at the Hearing
#   block; shows the pitch as coloured note particles instead of sound)
#   /variable define puzzle1 relative Boolean solved4 = false
#   /variable define puzzle1 Long parkour_close_at = 0L
#   (parkour_close_at is NOT relative: shared by all)
#
# Map coordinates used inside this script:
#   Parkour course: the "course" setting below
#
# Related scripts: Instrument voices 1-10 (identical except for
#   the symbol number below), Instrument Tune 1-10, Instrument
#   Start (10), Finish (11), Reset (4), Symbols (7), Altar signs (9)
# ==============================================================
@using puzzle1
@define Int symbol = @N@
@define String order = "7,9,4,6,10,5,1,2,8,3"
# --- Settings ---
# course: "x y z block" of each parkour block, separated by ;
@define String course = "@COURSE@"
# --- End settings ---
# --- Play this voice at the player's own tuning ---
@define String[] pitches = @PITCHES@
@define String[] tune = @UNTUNED@
@if inst_tune != ""
@var tune = inst_tune.split(",")
@fi
@define String[] ordinals = @ORDINALS@
@define String mine = tune[symbol - 1]
@if visual_mode
@define String[] colors = @COLORS@
# Shown 1 block out from the clicked block, toward the player
@define Double cx = Double("{{block.getX()}}") + 0.5D
@define Double cy = Double("{{block.getY()}}") + 0.2D
@define Double cz = Double("{{block.getZ()}}") + 0.5D
@define Double cdx = player.getX() - cx
@define Double cdz = player.getZ() - cz
@define Double cax = cdx
@if cax < 0.0D
@var cax = 0.0D - cax
@fi
@define Double caz = cdz
@if caz < 0.0D
@var caz = 0.0D - caz
@fi
@if cax >= caz
@if cdx > 0.0D
@var cx = cx + 1.0D
@else
@var cx = cx - 1.0D
@fi
@else
@if cdz > 0.0D
@var cz = cz + 1.0D
@else
@var cz = cz - 1.0D
@fi
@fi
@bypass /particle minecraft:note {{cx}} {{cy + 0.0D}} {{cz}} {{colors[Int(mine)]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.3D}} {{cz}} {{colors[Int(mine)]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.6D}} {{cz}} {{colors[Int(mine)]}} 0 0 1 0 force {{player.getName()}}
@else
@bypass /playsound minecraft:block.note_block.chime record {{player.getName()}} ~ ~ ~ 1 {{pitches[Int(mine)]}}
@fi
@player &f&oThe voice sings at its {{ordinals[Int(mine)]}} position.
# --- Only counts during a performance ---
@if inst_started_at == 0L || !solved || !solved3 || answer == ""
@return
@fi
@define Long now = system::currentTimeMillis()
@if now - inst_started_at > @MS@L
@var inst_started_at = 0L
@var inst_seq = ""
@return
@fi
@define Int played = 0
@if inst_seq != ""
@var played = inst_seq.split(",").length()
# The same voice twice ends the performance (this says nothing about the order)
@define Boolean twice = false
@for String s in inst_seq.split(",")
@if s == String(symbol)
@var twice = true
@fi
@done
@if twice
@var inst_started_at = 0L
@var inst_seq = ""
@player &3Oracle: &bOne voice sang twice, and the melody breaks... each voice sings but once.
@return
@fi
@fi
@define String[] notes = answer.split(",")
@if mine != notes[symbol - 1]
@var inst_wrong = inst_wrong + 1
@fi
@if played == 0
@var inst_seq = String(symbol)
@else
@var inst_seq = inst_seq + "," + String(symbol)
@fi
@if played + 1 < 10
@return
@fi
# --- 10th voice, in time: only now judge the order, then the tuning ---
@define String sung = inst_seq
@var inst_started_at = 0L
@var inst_seq = ""
@if sung != order
@player &3Oracle: &bThe melody falters... the voices strayed from their procession.
@return
@fi
@if inst_wrong > 0
@if inst_wrong == 1
@player &3Oracle: &bThe procession was true... yet one voice sang false.
@else
@player &3Oracle: &bThe procession was true... yet {{inst_wrong}} voices sang false.
@fi
@return
@fi
@SUCCESS@# --- Mark the melody as played (Finish checks this), for online teammates too ---
@var solved4 = true
@define String listeners = player.getUniqueId()
@if team != ""
@define String me = player.getUniqueId()
@define Player p = player
@for String id in team_members.split(",")
@if id != me
@var p = Player(id)
@if p != null
@if team[p] == team && p.isOnline()
@var solved4[p] = true
@var listeners = listeners + "," + id
@var p.sendMessage("§3Oracle: §b{{player.getName()}} @TEAMSUCCESS@")
@fi
@fi
@fi
@done
@fi
# --- Raise the course; sink it @PSECS@s after the LAST correct melody ---
@define Long closeAt = now + @PMS@L
@if course == ""
@player &7&o[Note] The parkour course's coordinates haven't been set yet.
@return
@fi
@var parkour_close_at = closeAt
@HATCH_OPEN@@for String c in course.split(";")
@bypass /setblock {{c}}
@done
# --- Play the procession back: one voice every 0.5s (10 ticks), to the
# player and online teammates, each at their own position (colour mode:
# no sound). A coloured note rises from each PLAY button, for everyone.
@define String buttons = "@BUTTONS@"
@define String[] spots = buttons.split(";")
@define String[] hues = @COLORS@
@define String[] bxyz = String[]
@define Int v = 0
@define Int pitch = 0
@define Player r = player
@for String s in order.split(",")
@var v = Int(s) - 1
@var pitch = Int(notes[v])
@if buttons != ""
@var bxyz = spots[v].split(" ")
@fi
@for String id in listeners.split(",")
@var r = Player(id)
@if r != null
@if r.isOnline()
@if !visual_mode[r]
@bypass /playsound minecraft:block.note_block.chime record {{r.getName()}} {{r.getX()}} {{r.getY()}} {{r.getZ()}} 1 {{pitches[pitch]}}
@fi
@if buttons != ""
@bypass /particle minecraft:note {{bxyz[0]}}.5 {{bxyz[1]}}.4 {{bxyz[2]}}.5 {{hues[pitch]}} 0 0 1 0 force {{r.getName()}}
@bypass /particle minecraft:note {{bxyz[0]}}.5 {{bxyz[1]}}.8 {{bxyz[2]}}.5 {{hues[pitch]}} 0 0 1 0 force {{r.getName()}}
@fi
@fi
@fi
@done
@delay 10
@done
# (the procession took 100 ticks of the @PSECS@ seconds)
@delay @PREST@
@if parkour_close_at <= closeAt
@define String[] xyz = course.split(";")
@for String c in course.split(";")
@var xyz = c.split(" ")
@bypass /setblock {{xyz[0]}} {{xyz[1]}} {{xyz[2]}} air
@done
@HATCH_CLOSE@@fi
"""

TUNE = """# ==============================================================
# OCEAN PUZZLE - ROOM 4 INSTRUMENT TUNE @N@ of 10 (script 10 of 12)
# ==============================================================
# Script type : interact
# Bind to     : @TUNEAT@
#               The TUNE button of Voice @N@ (Symbol @N@, design letter
#               @L@), next to that voice's PLAY button.
# Map/area    : [FILL IN: map name / room]
# Import      : /s i i <paste URL>, then click the button
#
# What it does:
#   Raises Voice @N@ one step for the clicking player only, like
#   right-clicking a note block: 1st position up to 25th, then back
#   to 1st. Plays the new pitch and says "The note shifts to its
#   Nth position." Each player's tuning is their own (inst_tune:
#   10 positions 0-24, comma-joined; empty = all at 1st position),
#   so nobody can retune anyone else's voices.
#   Tuning in the middle of a performance breaks it.
#
# Requires: puzzle1 namespace (see Submit script header),
#   including:
#   /variable define puzzle1 relative String inst_tune = ""
#   /variable define puzzle1 relative Boolean visual_mode = false
#   (visual_mode: colour mode for deaf players, set at the Hearing
#   block; shows the pitch as coloured note particles instead of sound)
#   (also reads inst_started_at, inst_seq)
#
# Map coordinates used inside this script: none
#
# Related scripts: Instrument voices 1-10 (the PLAY buttons),
#   Instrument Tune 1-10 (identical except for the symbol number),
#   Instrument Start (10)
# ==============================================================
@using puzzle1
@define Int symbol = @N@
@define String[] pitches = @PITCHES@
@define String[] ordinals = @ORDINALS@
@define String[] tune = @UNTUNED@
@if inst_tune != ""
@var tune = inst_tune.split(",")
@fi
@define Int pos = Int(tune[symbol - 1]) + 1
@if pos > 24
@var pos = 0
@fi
@define String joined = ""
@for Int i in list::range(0, 10)
@if i > 0
@var joined = joined + ","
@fi
@if i == symbol - 1
@var joined = joined + String(pos)
@else
@var joined = joined + tune[i]
@fi
@done
@var inst_tune = joined
@if visual_mode
@define String[] colors = @COLORS@
# Shown 1 block out from the clicked block, toward the player
@define Double cx = Double("{{block.getX()}}") + 0.5D
@define Double cy = Double("{{block.getY()}}") + 0.2D
@define Double cz = Double("{{block.getZ()}}") + 0.5D
@define Double cdx = player.getX() - cx
@define Double cdz = player.getZ() - cz
@define Double cax = cdx
@if cax < 0.0D
@var cax = 0.0D - cax
@fi
@define Double caz = cdz
@if caz < 0.0D
@var caz = 0.0D - caz
@fi
@if cax >= caz
@if cdx > 0.0D
@var cx = cx + 1.0D
@else
@var cx = cx - 1.0D
@fi
@else
@if cdz > 0.0D
@var cz = cz + 1.0D
@else
@var cz = cz - 1.0D
@fi
@fi
@bypass /particle minecraft:note {{cx}} {{cy + 0.0D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.3D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.6D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@else
@bypass /playsound minecraft:block.note_block.chime record {{player.getName()}} ~ ~ ~ 1 {{pitches[pos]}}
@fi
@player &f&oThe note shifts to its {{ordinals[pos]}} position.
@if inst_started_at != 0L
@var inst_started_at = 0L
@var inst_seq = ""
@player &3Oracle: &bA voice shifts mid-song, and the melody breaks...
@fi
"""

R1_PLAY = """# ==============================================================
# OCEAN PUZZLE - ROOM 1 VOICE @N@ PLAY (script 5 of 12)
# ==============================================================
# Script type : interact
# Bind to     : @PLAYAT@
#               (Room 1 PLAY button @N@ of 10, counting left to right;
#               Symbol @N@, design letter @L@)
# Map/area    : [FILL IN: map name / room]
# Import      : /s i i <paste URL>, then click the button
#
# What it does:
#   Room 1 uses buttons instead of note blocks (2026-12-14: players
#   in adventure mode can't hit note blocks). Each of the 10 voices
#   has a TUNE button (on top) and a PLAY button (this script, below).
#   Pressing PLAY plays Voice @N@ at the clicking player's own tuning,
#   heard only by them, and says "The voice sings at its Nth
#   position." Every player has their OWN tuning (r1_tune), so
#   nobody can retune anyone else's voices. Submit checks r1_tune.
#
# Requires: puzzle1 namespace (see Submit script header),
#   including:
#   /variable define puzzle1 relative String r1_tune = ""
#   /variable define puzzle1 relative Boolean visual_mode = false
#   (visual_mode: colour mode for deaf players, set at the Hearing
#   block; shows the pitch as coloured note particles instead of sound)
#
# Map coordinates used inside this script: none
#
# Related scripts: Room 1 Play 1-10 (identical except for the
#   voice number below), Room 1 Tune 1-10, Submit (1)
# ==============================================================
@using puzzle1
@define Int symbol = @N@
@define String[] pitches = @PITCHES@
@define String[] ordinals = @ORDINALS@
@define String[] tune = @UNTUNED@
@if r1_tune != ""
@var tune = r1_tune.split(",")
@fi
@define Int pos = Int(tune[symbol - 1])
@if visual_mode
@define String[] colors = @COLORS@
# Shown 1 block out from the clicked block, toward the player
@define Double cx = Double("{{block.getX()}}") + 0.5D
@define Double cy = Double("{{block.getY()}}") + 0.2D
@define Double cz = Double("{{block.getZ()}}") + 0.5D
@define Double cdx = player.getX() - cx
@define Double cdz = player.getZ() - cz
@define Double cax = cdx
@if cax < 0.0D
@var cax = 0.0D - cax
@fi
@define Double caz = cdz
@if caz < 0.0D
@var caz = 0.0D - caz
@fi
@if cax >= caz
@if cdx > 0.0D
@var cx = cx + 1.0D
@else
@var cx = cx - 1.0D
@fi
@else
@if cdz > 0.0D
@var cz = cz + 1.0D
@else
@var cz = cz - 1.0D
@fi
@fi
@bypass /particle minecraft:note {{cx}} {{cy + 0.0D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.3D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.6D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@else
@bypass /playsound minecraft:block.note_block.chime record {{player.getName()}} ~ ~ ~ 1 {{pitches[pos]}}
@fi
@player &f&oThe voice sings at its {{ordinals[pos]}} position.
"""

R1_TUNE = """# ==============================================================
# OCEAN PUZZLE - ROOM 1 VOICE @N@ TUNE (script 5 of 12)
# ==============================================================
# Script type : interact
# Bind to     : @TUNEAT@
#               (Room 1 TUNE button @N@ of 10, counting left to right,
#               above PLAY button @N@; Symbol @N@, design letter @L@)
# Map/area    : [FILL IN: map name / room]
# Import      : /s i i <paste URL>, then click the button
#
# What it does:
#   Raises Voice @N@ one step for the clicking player only, like
#   right-clicking a note block: 1st position up to 25th, then back
#   to 1st. Plays the new pitch and says "The note shifts to its
#   Nth position." Each player's tuning is their own (r1_tune:
#   10 positions 0-24, comma-joined; empty = all at 1st position).
#   Submit checks it against the player's answer.
#
# Requires: puzzle1 namespace (see Submit script header),
#   including:
#   /variable define puzzle1 relative String r1_tune = ""
#   /variable define puzzle1 relative Boolean visual_mode = false
#   (visual_mode: colour mode for deaf players, set at the Hearing
#   block; shows the pitch as coloured note particles instead of sound)
#
# Map coordinates used inside this script: none
#
# Related scripts: Room 1 Tune 1-10 (identical except for the
#   voice number below), Room 1 Play 1-10, Submit (1)
# ==============================================================
@using puzzle1
@define Int symbol = @N@
@define String[] pitches = @PITCHES@
@define String[] ordinals = @ORDINALS@
@define String[] tune = @UNTUNED@
@if r1_tune != ""
@var tune = r1_tune.split(",")
@fi
@define Int pos = Int(tune[symbol - 1]) + 1
@if pos > 24
@var pos = 0
@fi
@define String joined = ""
@for Int i in list::range(0, 10)
@if i > 0
@var joined = joined + ","
@fi
@if i == symbol - 1
@var joined = joined + String(pos)
@else
@var joined = joined + tune[i]
@fi
@done
@var r1_tune = joined
@if visual_mode
@define String[] colors = @COLORS@
# Shown 1 block out from the clicked block, toward the player
@define Double cx = Double("{{block.getX()}}") + 0.5D
@define Double cy = Double("{{block.getY()}}") + 0.2D
@define Double cz = Double("{{block.getZ()}}") + 0.5D
@define Double cdx = player.getX() - cx
@define Double cdz = player.getZ() - cz
@define Double cax = cdx
@if cax < 0.0D
@var cax = 0.0D - cax
@fi
@define Double caz = cdz
@if caz < 0.0D
@var caz = 0.0D - caz
@fi
@if cax >= caz
@if cdx > 0.0D
@var cx = cx + 1.0D
@else
@var cx = cx - 1.0D
@fi
@else
@if cdz > 0.0D
@var cz = cz + 1.0D
@else
@var cz = cz - 1.0D
@fi
@fi
@bypass /particle minecraft:note {{cx}} {{cy + 0.0D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.3D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@bypass /particle minecraft:note {{cx}} {{cy + 0.6D}} {{cz}} {{colors[pos]}} 0 0 1 0 force {{player.getName()}}
@else
@bypass /playsound minecraft:block.note_block.chime record {{player.getName()}} ~ ~ ~ 1 {{pitches[pos]}}
@fi
@player &f&oThe note shifts to its {{ordinals[pos]}} position.
"""

PITCHES = ('String["0.5", "0.529732", "0.561231", "0.594604", "0.629961", "0.667420", "0.707107", '
           '"0.749154", "0.793701", "0.840896", "0.890899", "0.943874", "1.0", "1.059463", "1.122462", '
           '"1.189207", "1.259921", "1.334840", "1.414214", "1.498307", "1.587401", "1.681793", '
           '"1.781797", "1.887749", "2.0"]')
COLORS = 'String["0.000000", "0.041667", "0.083333", "0.125000", "0.166667", "0.208333", "0.250000", "0.291667", "0.333333", "0.375000", "0.416667", "0.458333", "0.500000", "0.541667", "0.583333", "0.625000", "0.666667", "0.708333", "0.750000", "0.791667", "0.833333", "0.875000", "0.916667", "0.958333", "1.000000"]'   # note particle colour per position (note / 24)
UNTUNED = 'String["0", "0", "0", "0", "0", "0", "0", "0", "0", "0"]'

import sys
OUT = ROOT
if len(sys.argv) > 1 and sys.argv[1] == "main":
    OUT = os.path.join(ROOT, "MainMap")
    INST_SECONDS = MAIN["INST_SECONDS"]
    PARKOUR_SECONDS = MAIN["PARKOUR_SECONDS"]
    PARKOUR_BLOCKS = MAIN["PARKOUR_BLOCKS"]
    PARKOUR_MATERIAL = MAIN["PARKOUR_MATERIAL"]
    PARKOUR_HATCH_OPEN = MAIN["PARKOUR_HATCH_OPEN"]
    PARKOUR_HATCH_CLOSE = MAIN["PARKOUR_HATCH_CLOSE"]
    SUCCESS_LINES = MAIN["SUCCESS_LINES"]
    TEAM_SUCCESS = MAIN["TEAM_SUCCESS"]
    DOOR_CORNERS = MAIN["DOOR_CORNERS"]
    DOOR_MATERIAL = MAIN["DOOR_MATERIAL"]
    DOOR_SPAN = MAIN["DOOR_SPAN"]
    DOOR_COOLDOWN = MAIN["DOOR_COOLDOWN"]
    DOOR_HEADS = MAIN["DOOR_HEADS"]
    ALTAR_HEADS = MAIN["ALTAR_HEADS"]
    INSTRUMENT_PLAY = MAIN["INSTRUMENT_PLAY"]
    INSTRUMENT_TUNE = MAIN["INSTRUMENT_TUNE"]
    INSTRUMENT_START = MAIN["INSTRUMENT_START"]

def write(folder, name, text):
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    with open(os.path.join(OUT, folder, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

def fill_inst(t):
    return (t.replace("@ORDINALS@", ORDINALS).replace("@SECS@", str(INST_SECONDS))
            .replace("@MS@", str(INST_SECONDS * 1000)).replace("@PSECS@", str(PARKOUR_SECONDS))
            .replace("@HATCH_OPEN@", PARKOUR_HATCH_OPEN).replace("@HATCH_CLOSE@", PARKOUR_HATCH_CLOSE).replace("@PITCHES@", PITCHES).replace("@UNTUNED@", UNTUNED).replace("@COLORS@", COLORS)
            .replace("@SUCCESS@", SUCCESS_LINES).replace("@TEAMSUCCESS@", TEAM_SUCCESS)
            .replace("@BUTTONS@", ";".join(INSTRUMENT_PLAY)).replace("@PREST@", str(PARKOUR_SECONDS * 20 - 100))
            .replace("@PMS@", str(PARKOUR_SECONDS * 1000)).replace("@COURSE@", ";".join(
                b if len(b.split()) == 4 else b + " " + PARKOUR_MATERIAL for b in PARKOUR_BLOCKS)))

for n in range(1, 11):
    t = ALTAR
    if ALTAR_HEADS:
        t = t.replace("[FILL IN: x y z of altar head @N@ in Room 3]",
                      f"{ALTAR_HEADS[n - 1]} (altar head @N@ in Room 3)")
    t = t.replace("@TEAM@", TEAM_CHECK).replace("@N@", str(n)).replace("@L@", LETTERS[n - 1])
    write("Room3_Altar", f"Ocean_Puzzle_Altar_{n:02d}.msc", t)
    play_at = (f"{INSTRUMENT_PLAY[n - 1]} (Voice @N@ PLAY button in Room 4)" if INSTRUMENT_PLAY
               else "[FILL IN: x y z of the Room 4 PLAY button for Symbol @N@]")
    tune_at = (f"{INSTRUMENT_TUNE[n - 1]} (Voice @N@ TUNE button in Room 4)" if INSTRUMENT_TUNE
               else "[FILL IN: x y z of the Room 4 TUNE button for Symbol @N@]")
    t = fill_inst(INSTRUMENT).replace("@PLAYAT@", play_at).replace("@N@", str(n)).replace("@L@", LETTERS[n - 1])
    write("Room4_Instrument", f"Ocean_Puzzle_Instrument_{n:02d}.msc", t)
    t = fill_inst(TUNE).replace("@TUNEAT@", tune_at).replace("@N@", str(n)).replace("@L@", LETTERS[n - 1])
    write("Room4_Instrument", f"Ocean_Puzzle_Instrument_Tune_{n:02d}.msc", t)
# Room 1 buttons (main map only; the test server still has note blocks)
if OUT != ROOT:
    for n in range(1, 11):
        z = 10967 + n
        t = (fill_inst(R1_PLAY).replace("@PLAYAT@", f"11476 162 {z}")
             .replace("@N@", str(n)).replace("@L@", LETTERS[n - 1]))
        write("Room1_Buttons", f"Ocean_Puzzle_Room1_Play_{n:02d}.msc", t)
        t = (fill_inst(R1_TUNE).replace("@TUNEAT@", f"11476 163 {z}")
             .replace("@N@", str(n)).replace("@L@", LETTERS[n - 1]))
        write("Room1_Buttons", f"Ocean_Puzzle_Room1_Tune_{n:02d}.msc", t)
t = fill_inst(START)
if INSTRUMENT_START:
    t = t.replace("[FILL IN: x y z of the Start object in Room 4\n#               (a head, button or similar, near the instrument)]",
                  f"{INSTRUMENT_START} (the Start button in Room 4)")
write("Room4_Instrument", "Ocean_Puzzle_Instrument_Start.msc", t)
def span_of(corners):
    """Bounding box of all door regions (covers the gap of a double door)."""
    n = [list(map(int, c.split())) for c in corners.split(";") if c.strip()]
    if not n:
        return "0, 0, 0, 0, 0, 0"
    xs = [v for r in n for v in (r[0], r[3])]
    ys = [v for r in n for v in (r[1], r[4])]
    zs = [v for r in n for v in (r[2], r[5])]
    return ", ".join(str(v) for v in (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)))


for name, d, need, where, who in DOORS:
    t = (DOOR.replace("@TITLE@", name.replace("_", " ").upper()).replace("@D@", d)
         .replace("@HEAD@", f"{DOOR_HEADS[name]} ({where}; a head or button)" if DOOR_HEADS.get(name)
                  else f"[FILL IN: x y z of the head {where}]")
         .replace("@NEED@", need).replace("@WHERE@", where).replace("@WHO@", who)
         .replace("@CORNERS@", DOOR_CORNERS[d]).replace("@SPAN@", DOOR_SPAN.get(d) or span_of(DOOR_CORNERS[d])).replace("@MATERIAL@", DOOR_MATERIAL[d])
         .replace("@DCMS@", str(DOOR_COOLDOWN * 1000)).replace("@DC@", str(DOOR_COOLDOWN)))
    write("Doors", f"Ocean_Puzzle_Door_{name}.msc", t)
print("done")
