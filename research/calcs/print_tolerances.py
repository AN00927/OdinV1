"""Print tolerances: turn Ahaan's measured test piece (research/PLTWTolerances.xlsx) into fit offsets for the hand.

Run from the repo root:   python -I research/calcs/print_tolerances.py
Other options:
    --inventory      list every print-fit value in the hand (grouped by feature type), with the offset applied if the KEY is filled in
    --table          print the inventory as Markdown tables (research/print-fit-inventory.md is built from this)
    --key-json FILE  read the KEY from a JSON file instead of the KEY table below (for trying it out; see TRY IT at the bottom)
    --xlsx FILE      read another spreadsheet (default: research/PLTWTolerances.xlsx)
Stdlib only (the .xlsx is read with zipfile + ElementTree). Writes no files.

WHAT IT DOES
  1. Reads the spreadsheet and sorts every cell: a number, a number with * or **, a pair like "1.6x1.42",
     "UNMEASURABLE", a typo it has repaired (and says so), or a text label.
  2. Reads the KEY below: for each spreadsheet column, which coupon row it is (cad/coupon), the designed sizes
     (mm), the unit the sheet was measured in, and the print orientation. Holes the caliper couldn't reach are
     left out (CALIPER_MIN_MM).
  3. With the KEY filled in, for each feature kind it prints the measured-minus-designed offset (mean, spread,
     and a straight-line fit against size with its leftover scatter), flags starred and unmeasurable cells, and
     lists every inventory value that the offset would change, with the old value and a suggested value.
  4. With a column's KEY entry empty it says what is missing and exits cleanly (exit code 0).

SIGN RULE
  offset = measured - designed, in mm. A hole that prints small has a negative offset; an outside feature that
  prints big has a positive one. Suggested CAD value = old value - offset, so the PRINTED size comes out at the
  old (intended) value. The offsets are PLA numbers (the sheet says PLA, 100 % infill); the hand is planned in
  PETG and PC, so every suggestion is a starting point for the PETG/PC coupon, not a replacement for it
  (research/print-fit-inventory.md, "From PLA to PETG and PC").
"""

import json
import math
import os
import re
import statistics
import sys
import zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "params"))
import odin_params as P  # noqa: E402

XLSX_DEFAULT = os.path.join(REPO, "research", "PLTWTolerances.xlsx")

# =====================================================================================================
# KEY: the sheet is Ahaan's PLA print of the coupon (cad/coupon), measured with calipers (2026-12-07).
# =====================================================================================================
# How the sheet maps onto the coupon (worked out from the coupon script; Ahaan confirmed it is the coupon):
#   * Spreadsheet column A..I = coupon row A..I. Each column lists that row's six sizes read RIGHT TO LEFT
#     (largest first). Row I proves it: its left-to-right order is 2.2, 2.4, 3.2, 3.4, 4.2, 1.2, so read
#     backwards the "unmeasurable" cell I1 lands on the 1.2 mm hole and the sizes then fall 4.2 > 3.4 > ... .
#   * Unit: the numbers are tenths of an inch ("0.1in": x 2.54 = mm). H8 "longways 3.15" is the 8.0 mm slot
#     length (0.315 in = 8.001 mm), and the large holes land within 0.1 mm of their CAD size on that scale.
#   * Holes under CALIPER_MIN_MM are left out: Ahaan could not get the caliper jaws into the small ones, the
#     readings drop 0.3-0.7 mm, and same-size holes in different rows disagree by up to 0.3 mm (2.4 mm: row A
#     -0.27, row F -0.44), which is the gauge, not the printer. Those fits need the pin / drill-bit
#     go/no-go test in cad/coupon/README.md instead.
#   * Column C (N20 D-shaft holes) is left out: it isn't known whether the round or the flat side was measured,
#     and they are all under 3.5 mm anyway. Test it with the motor shaft when the motors arrive.
#   * Column H: H1 is the label "shortways"; H2..H6 are five slot widths for six slots. Assumed to be
#     4.6, 4.4, 4.3, 4.2, 4.1 with the 4.0 slot not recorded (UNVERIFIED: the 4.1 reading, 3.94, is the odd one).
#   * Column I pairs "a x b": which number is the width and which the height is not recorded. Only the 4.2 hole
#     is above the caliper limit.
#   * The stars (A5, A6, E2, E3) are all on holes below the caliper limit, so their meaning doesn't matter here.
# Fields: kind (vhole / hhole / peg / slot / zdim), unit ("in", "0.1in" or "mm"), orient (text), designed (one
# per sheet row 1..6, in mm, None = label or no size; [a, b] for pair cells), skip (a reason to leave the whole column out).
CALIPER_MIN_MM = 3.5             # holes designed smaller than this were not measurable with the caliper jaws
_FLAT = "coupon plate flat on the bed, holes straight up (PLA, 100 % infill)"
KEY = {
    "A": dict(kind="vhole", unit="0.1in", orient=_FLAT, designed=[2.4, 2.3, 2.2, 2.1, 2.0, 1.9]),
    "B": dict(kind="vhole", unit="0.1in", orient=_FLAT, designed=[3.4, 3.3, 3.2, 3.1, 3.0, 2.9]),
    "C": dict(kind="vhole", unit="0.1in", orient=_FLAT, designed=[None] * 6,
              skip="D-shaft holes: not known which side was measured; test with the N20 shaft"),
    "D": dict(kind="vhole", unit="0.1in", orient=_FLAT, designed=[4.4, 4.3, 4.2, 4.1, 4.0, 3.9]),
    "E": dict(kind="vhole", unit="0.1in", orient=_FLAT, designed=[2.0, 1.6, 1.4, 1.2, 1.0, 0.8]),
    "F": dict(kind="vhole", unit="0.1in", orient=_FLAT, designed=[3.4, 2.7, 2.5, 2.4, 1.8, 1.6]),
    "G": dict(kind="vhole", unit="0.1in", orient=_FLAT, designed=[4.5, 4.2, 4.0, 3.8, 3.5, 3.2]),
    "H": dict(kind="slot", unit="0.1in", orient="4 mm deep slots in the plate top, width across", designed=[None, 4.6, 4.4, 4.3, 4.2, 4.1]),
    "I": dict(kind="hhole", unit="0.1in", orient="round holes through the back block, axis along the bed (no teardrop)",
              designed=[1.2, [4.2, 4.2], [3.4, 3.4], [3.2, 3.2], [2.4, 2.4], [2.2, 2.2]]),
}
# H8 (3.15, under "longways") is the slot length: 8.0 mm in the CAD.
KEY_EXTRA = {
    "H8": dict(kind="slot", unit="0.1in", orient="slot length along the bed", designed=8.0),
}
STAR_MEANING = {"*": "not stated (only on holes below the caliper limit)", "**": "not stated (same)"}
STAR_POLICY = "exclude"
# H9 "for all, plus or minus like 0.02 at most": in the sheet's unit, so +/-0.05 mm.
STATED_UNCERTAINTY = dict(value=0.02, unit="0.1in")

KINDS = ("vhole", "hhole", "peg", "slot", "zdim")
KIND_TEXT = {
    "vhole": "vertical hole (axis up)", "hhole": "horizontal hole (axis along the bed)",
    "peg": "peg / outside feature in the bed plane", "slot": "slot / inside gap in the bed plane",
    "zdim": "size set by the layers (up direction)",
}
IN = 25.4

# =====================================================================================================
# INVENTORY of print-sensitive values in the hand. Values are read from params/ where they live there, so
# this list follows the parameter file; script-local numbers are marked "script". Each row:
#   id, name, disp (text), size (mm, the number an offset is evaluated at), ftype, fit, tag, used, pose,
#   drilled, coupon, risk (H/M/L: would a typical 0.1-0.2 mm error break the function?), if over, if under
# pair = (id of the female row, id of the male row, design clearance per side) for printed-to-printed fits.
# =====================================================================================================
CH = P.TENDON_D + P.TENDON_HOLE_EXTRA + 0.3                   # tendon channel, finger_v2
LINER_D = P.PTFE_SMALL_OD + P.CLEAR_TUBE_PRESS                # 2.05
SOCKET_D = P.PTFE_LARGE_OD + P.CLEAR_TUBE_PRESS               # 4.05
TONGUE_W = P.FINGER_W_BASE - 2 * P.KNUCKLE_LUG_T - 2 * P.LUG_SIDE_GAP   # 6.8
FORK_SLOT_W = TONGUE_W + 2 * P.LUG_SIDE_GAP                   # 7.2
PIN_RUN = P.PIN_D + P.CLEAR_PIN_RUNNING                       # 3.2
PIN_PRESS = P.PIN_D + P.CLEAR_PIN_PRESS                       # 3.0
CORD_W = P.RETURN_CORD_D + 0.4
CORD_W_PIP = 2 * max(P.RETURN_CORD_D_OPTIONS) + 0.4
CORD_DEPTH = P.RETURN_CORD_D + 0.2
INS_D, INS_L = P.INSERT_HOLE["M3"]
CPL = P.COUPLER_PULL
MAG_D, MAG_L = P.THUMB_MAGNET
HALL = P.THUMB_HALL
SPIGOT_SOCKET = P.THUMB_SPIGOT_D + P.THUMB_SPIGOT_CLEAR       # 8.3
PULLEY_SLOT_W = P.THUMB_PULLEY["w"] + 0.4
PULLEY_SLOT_D = 2 * (P.THUMB_PULLEY["r_rim"] + 0.3)           # 17.0 (round slot in the tongue)
COLLAR_GROOVE_D = 2 * (P.THUMB_COLLAR_R + 0.2)                # 13.4
CELL_SLOT_T, CELL_SLOT_W = P.CONTACT_PLATE["t"] + 0.2, P.CONTACT_PLATE["w"] + 0.4
TAG_DEF, TAG_PROV, TAG_SCR = "DEFAULT", "PROVISIONAL", "script (untagged)"

INVENTORY = []


def row(id, name, disp, size, ftype, fit, tag, used, pose, drilled, coupon, risk, over, under, pair=None):
    assert ftype in KINDS and risk in "HML"
    INVENTORY.append(dict(id=id, name=name, disp=disp, size=size, ftype=ftype, fit=fit, tag=tag, used=used, pose=pose,
                          drilled=drilled, coupon=coupon, risk=risk, over=over, under=under, pair=pair))


# ---------------------------------------------------------------- vertical holes
row("V01", "Wrist insert hole, M3 x 5 insert (4 per hand)", f"{INS_D} dia x 6.0 deep", INS_D, "vhole", "insert melt-in", TAG_DEF + " (INSERT_HOLE; depth 6.0 script)",
    "palm_frame_v1 frame, wrist face", "blind, mouth on the bed (elephant-foot side)", "no", "row G (3.2-4.5; 4.0 is one of the six)", "H",
    "insert spins or pulls out: the hand's 4 wrist screws lose their grip", "insert won't seat, cracks the wall; the bed-side mouth is already pinched by elephant foot")
row("V02", "Knuckle-block insert hole, M3 x 5 insert (7 per hand)", f"{INS_D} dia x {INS_L} deep", INS_D, "vhole", "insert melt-in", TAG_DEF + " (INSERT_HOLE)",
    "knuckle_block_v1 (3 blocks x 2), index block variant (x 1), rig block", "blind, mouth up (palm face up when the block lies on its back)", "no", "row G (4.0)", "H",
    "block comes loose under the cord load", "insert can't be pressed in")
row("V03", "Cord-clamp pilot, M2 self-tapping screw", f"{P.SCREW_PILOT['M2']} dia", P.SCREW_PILOT["M2"], "vhole", "thread-forming", TAG_DEF + " (SCREW_PILOT M2)",
    "finger_v2 x4 fingers (2 each), thumb_v1 (3)", "blind, mouth on the bed (back face)", "no (the screw cuts its own thread)", "row F (1.6, 1.8)", "H",
    "thread strips, the cord clamp slips", "screw won't start or splits the 1.6 mm wall")
row("V04", "Index-block second screw pilot, M2", f"{P.SCREW_PILOT['M2']} dia x 6 deep", P.SCREW_PILOT["M2"], "vhole", "thread-forming", TAG_DEF + " (SCREW_PILOT M2)",
    "palm_frame_v1 index block variant", "blind, mouth up (from the notch face)", "no", "row F (1.6, 1.8)", "H",
    "block's only backup screw pulls out (needs 46 N in a 20 N knock, U24)", "screw won't start or splits the wall")
row("V05", "Cord-anchor pilot, M3 self-tapping", f"{P.SCREW_PILOT['M3']} dia", P.SCREW_PILOT["M3"], "vhole", "thread-forming", TAG_DEF + " (SCREW_PILOT M3)",
    "knuckle_block_v1 (1 per block)", "blind, mouth on the bed (back face)", "no", "row F (2.5, 2.7)", "M",
    "anchor loosens: the MCP return cord goes slack", "screw hard to drive, wall cracks")
row("V06", "Wrist screw clearance hole (M3)", f"{P.SCREW_CLEAR['M3']} dia x 4", P.SCREW_CLEAR["M3"], "vhole", "clearance", TAG_DEF + " (SCREW_CLEAR M3)",
    "forearm_wrist_v1 collar bulkhead", "through, vertical", "drill 3.4 if tight", "row F (3.4)", "L",
    "screws wander slightly (the dowels locate)", "screw rubs (3.0 shank in 3.2)")
row("V07", "Wrist dowel hole in the hand frame (press)", f"{PIN_PRESS} dia x 6.5 deep", PIN_PRESS, "vhole", "press", TAG_DEF + " (CLEAR_PIN_PRESS 0.0)",
    "palm_frame_v1 frame, 2 holes", "blind, mouth on the bed", "ream to 3.0 if tight", "row B (3.0)", "M",
    "dowel loose: the joint's shear rests on the 4 screws", "dowel won't go in (ream)")
row("V08", "Wrist dowel hole in the collar (running)", f"{PIN_RUN} dia x 5", PIN_RUN, "vhole", "running", TAG_DEF + " (CLEAR_PIN_RUNNING 0.2)",
    "forearm_wrist_v1 collar, 2 holes", "through, vertical", "ream 3.2 if tight", "row B (3.2)", "L",
    "joint plays a little before the screws are tight", "dowels bind, the hand can't be pressed on")
row("V09", "Bulkhead tendon hole (crimped loop must pass)", f"{P.BULKHEAD_TENDON_HOLE_D} dia x 5", P.BULKHEAD_TENDON_HOLE_D, "vhole", "clearance (a loop passes)", TAG_PROV + " (BULKHEAD_TENDON_HOLE_D)",
    "forearm_wrist_v1 collar, 5 holes; stage1_rig bulkhead", "through, vertical, mouth chamfered 0.4", "run a 2.2-2.4 drill if a loop binds", "row A (2.2)", "M",
    "sheath's bearing ring shrinks a little (still 4.6 MPa class)", "crimped loop can't pass: the hand can't be taken off")
row("V10", "Frame sheath tunnel (a 4.0 mm sheath slides in)", f"{P.SHEATH_TUNNEL_D} dia, curved", P.SHEATH_TUNNEL_D, "vhole", "clearance (passage)", TAG_PROV + " (SHEATH_TUNNEL_D)",
    "palm_frame_v1 frame, 5 tunnels", "starts at the bed, leans 13-43 deg from vertical in arcs R25", "run a 4.5 drill if it binds (unverified)", "row D (4.2, 4.3, 4.4: straight vertical only)", "M",
    "sheath rattles (it stops on the floor anyway)", "sheath binds in the curve and can't be pushed home")
row("V11", "Thumb pulley bore (running, PC part)", f"{PIN_RUN} dia x 2.4", PIN_RUN, "vhole", "running", TAG_DEF + " (CLEAR_PIN_RUNNING 0.2)",
    "thumb_v1 thumb_pulley (PC, flat)", "through, vertical", "drill 3.2 (README)", "row B (3.2) in PETG only; PC needs its own", "M",
    "pulley wobbles, the 7.5 mm tendon arm wanders", "bore too tight: pulley drags (drill fixes)")
row("V12", "Magnet pocket (3 x 2 disc, glued)", f"{MAG_D + 0.1:.1f} dia x {MAG_L + 0.06:.2f} deep", MAG_D + 0.1, "vhole", "pocket (glued)", TAG_DEF + " (THUMB_MAGNET)",
    "thumb_v1 carrier_spigot hub face", "blind, mouth in the hub face", "no", "row B (3.1)", "M",
    "magnet loose (glue fills it); sits further from the A3144", "magnet won't enter; if it sits proud the A3144 switches at the wrong angle")
row("V13", "Idler axle hole (3 mm dowel clamped between the halves)", f"{P.PIN_D} dia, 2.3 + 5.5", P.PIN_D, "vhole", "snug / press", TAG_PROV + " (THUMB_IDLER_AXLE)",
    "thumb_v1 thenar_module a and b", "blind, split-plane normal = vertical", "drill 3.0 (README)", "row B (3.0)", "M",
    "axle loose, the 683ZZ walks", "axle won't enter (drill)")
row("V14", "683ZZ idler pocket", f"{P.BEARING_683['D'] + 0.8:.1f} dia x {P.BEARING_683['B'] + 0.6:.1f}", P.BEARING_683["D"] + 0.8, "vhole", "clearance", TAG_SCR,
    "thumb_v1 thenar_module a and b", "vertical, 45 deg cone roof", "no", "no (coupon tops out at 4.5)", "L",
    "bearing rattles in the pocket (the axle holds it)", "0.4 radial margin is enough for a 0.1-0.2 error")
row("V15", "Module join screw pilot, M2", f"{P.SCREW_PILOT['M2']} dia x 4.5", P.SCREW_PILOT["M2"], "vhole", "thread-forming", TAG_DEF + " (SCREW_PILOT M2)",
    "thumb_v1 thenar_module_a (2)", "blind, vertical", "no", "row F (1.6, 1.8)", "M",
    "halves can open under the thumb's load", "screw won't start")
row("V16", "Ø2 peg holes (module peg, flange pegs)", f"{P.PIN_SMALL_D} dia", P.PIN_SMALL_D, "vhole", "snug / press", TAG_PROV + " (PIN_SMALL_D)",
    "thumb_v1 thenar_module (1), carrier + carrier_spigot flange (2)", "blind or through, vertical", "drill 2.0 round (README)", "row A (2.0)", "M",
    "peg loose: the glued carrier joint loses its alignment", "peg won't enter (drill)")
row("V17", "Cradle mounting tab hole (M3 clearance)", f"{P.SCREW_CLEAR['M3']} dia x 3", P.SCREW_CLEAR["M3"], "vhole", "clearance", TAG_DEF + " (SCREW_CLEAR M3)",
    "battery_cradle_v1 (2)", "through, vertical", "no", "row F (3.4)", "L", "slack in the mount", "screw rubs")
row("V18", "Distal tendon anchor hole", f"{CH:.2f} dia", CH, "vhole", "passage", TAG_SCR,
    "finger_v2 distal (1 per finger), thumb distal", "through, mouth on the bed", "no", "row E (1.2, 1.4)", "L",
    "none (a knot sits in the cone pocket)", "0.47 braid still passes at 1.0")
row("V19", "Tab ring hole (fingernail / paper clip)", f"{CPL['tab_hole_d']} dia", CPL["tab_hole_d"], "vhole", "clearance", TAG_PROV + " (COUPLER_PULL tab_hole_d)",
    "coupler_v2 tab (PC, flat) x4", "through, vertical", "no", "no", "L", "none", "ring still fits a paper clip down to 4.0")
row("V20", "Spool D-bore on the N20 shaft (PC, drive_v0)", f"3.0 D, flat 2.5, minus 0.05", 2.95, "vhole", "press", TAG_DEF + " (N20; offset -0.05 script)",
    "drive_v0 spool_A / spool_B (bench fixtures; the real drives repeat it)", "through, vertical (spool prints upright)", "no", "row C (after the motors arrive; PETG only, PC needs its own)", "H",
    "spool slips on the shaft under 40 N pull", "spool can't be pressed on, or cracks")
# ---------------------------------------------------------------- horizontal holes (teardrops)
row("H01", "MCP pin hole in a tongue (running)", f"{PIN_RUN} dia teardrop", PIN_RUN, "hhole", "running", TAG_DEF + " (CLEAR_PIN_RUNNING 0.2)",
    "finger_v2 proximal MCP, distal PIP, thumb proximal MCP + distal PIP", "axis across the finger = horizontal, finger on its back", "drill round to 3.2", "row I (3.2 round, not teardrop) and row B (vertical)", "M",
    "joint plays (loose knuckle, pad wanders)", "pin binds: finger stiff (drill fixes)")
row("H02", "PIP / knuckle pin hole in fork lugs (press)", f"{PIN_PRESS} dia teardrop", PIN_PRESS, "hhole", "press", TAG_DEF + " (CLEAR_PIN_PRESS 0.0)",
    "finger_v2 proximal PIP lugs, knuckle_block_v1 lugs, carrier lugs, thumb links", "horizontal teardrop", "drill round to 3.0", "row I has no 3.0 (2.2, 2.4, 3.2, 3.4, 4.2, 1.2); row B vertical", "M",
    "pin walks out of the lug", "pin won't enter (drill fixes); drilling a 4 mm lug off-centre")
row("H03", "Tendon channel (0.47 braid)", f"{CH:.2f} dia teardrop", CH, "hhole", "passage", TAG_DEF + " (TENDON_HOLE_EXTRA 0.6)",
    "finger_v2 proximal + distal, knuckle_block_v1, thumb links", "horizontal teardrop along the finger", "no", "row I (1.2 round), row E (vertical 1.2, 1.4)", "L",
    "none", "a small hole closes much faster than a big one (1 mm printed 0.5 in one report): the channel must stay open")
row("H04", "PTFE joint-liner counterbore (2.0 mm tube, 3 mm long)", f"{LINER_D} dia teardrop", LINER_D, "hhole", "tube press", TAG_DEF + " (CLEAR_TUBE_PRESS 0.05)",
    "finger_v2 (3 per finger), knuckle_block_v1 (1), thumb, rig comb post", "horizontal teardrop, coaxial with the channel", "drill 2.05 if tight", "row A (2.0, 2.1), row I (2.2 round)", "H",
    "liner falls out, the tendon runs on bare plastic (rule 11)", "liner can't be pressed in; a 3 mm stub is hard to ream")
row("H05", "Sheath socket in the knuckle block (4.0 mm sheath, 10 deep)", f"{SOCKET_D} dia teardrop", SOCKET_D, "hhole", "tube press", TAG_DEF + " (CLEAR_TUBE_PRESS 0.05)",
    "knuckle_block_v1 x4, drive_v0 sheath socket", "horizontal teardrop, along Y", "run a 4.1 drill", "row D (4.0, 4.1), row I (4.2 round)", "M",
    "sheath loose in its socket (it stops on the floor)", "sheath won't go in")
row("H06", "Coupler pin hole, near wall (snug, tab side)", f"{CPL['near_hole']} dia teardrop in a 1.3 wall", CPL["near_hole"], "hhole", "snug", TAG_DEF + " (COUPLER_PULL near_hole)",
    "coupler_v2 x4 tabbed couplers", "axis horizontal, coupler standing on its bottom", "drill 2.0", "row A (2.0, 2.1); row I lacks 2.0", "H",
    "pin falls out when the tendons are slack: the finger lets go", "pin can't be pushed in; thin wall splits")
row("H07", "Coupler pin hole, far wall (running)", f"{CPL['far_hole']} dia teardrop in a 1.3 wall", CPL["far_hole"], "hhole", "running", TAG_DEF + " (COUPLER_PULL far_hole)",
    "coupler_v2 x4 tabbed couplers", "horizontal teardrop", "drill 2.2", "row A (2.2), row I (2.2 round)", "M",
    "none (loose is fine)", "pin sticks: pull force goes above the 4-36 N estimate (U29)")
row("H08", "Index coupler: both walls (plain flush pin, key pushes it)", f"{CPL['plain_hole']} dia teardrop", CPL["plain_hole"], "hhole", "snug / press", TAG_DEF + " (COUPLER_PULL plain_hole)",
    "coupler_v2 index coupler (x1)", "horizontal teardrop", "drill 2.0 both", "row A (2.0)", "H",
    "pin shifts by itself under slack", "key can't push it out (1.5 mm key, U31)")
row("H09", "Coupler tab pin bore (blind, pin pressed and glued)", f"{CPL['tab_hole']} dia x 2.0", CPL["tab_hole"], "hhole", "press + glue", TAG_DEF + " (COUPLER_PULL tab_hole)",
    "coupler_v2 tab (PC, flat) x4", "horizontal teardrop in the tab's plane", "drill 2.0", "row A (2.0)", "M",
    "pin pulls out of the tab (the release breaks)", "pin won't enter")
row("H10", "Thenar mount insert hole (M3 x 5, plus 3.4 tail)", f"{INS_D} dia x {INS_L}, then 3.4 x 1.5", INS_D, "hhole", "insert melt-in", TAG_DEF + " (INSERT_HOLE)",
    "palm_frame_v1 frame, 2 holes (U23)", "horizontal teardrop (insert in a flat-capped teardrop)", "no", "row G is vertical only", "H",
    "insert loose or crooked; the thumb base's 2 mount screws pull out", "insert tilts or cracks the wall")
row("H11", "Lid and joint insert hole (M3, in lid tabs; tray tongues later)", f"{INS_D} dia x {INS_L}", INS_D, "hhole", "insert melt-in", TAG_DEF + " (INSERT_HOLE)",
    "forearm_wrist_v1 lid tabs (2); future tray tongues (4) (U23, U28)", "horizontal teardrop along X", "no", "row G is vertical only", "H",
    "lid screws lose grip", "insert doesn't seat")
row("H12", "Countersunk M3 screw holes (lid 2, joint 4)", f"{P.SCREW_CLEAR['M3']} dia + 90 deg cone", P.SCREW_CLEAR["M3"], "hhole", "clearance + countersink", TAG_DEF + " (SCREW_CLEAR M3, CSK_HEAD_D)",
    "forearm_wrist_v1 lid and collar side walls", "horizontal teardrop + cone, through 2.5 mm padded to 3.5", "run a 3.4 drill if tight", "row F (3.4), row I (3.4 round)", "M",
    "screw head stands low or the hole is oval", "head can't be seated flush")
row("H13", "Thumb opposed stop: M3 set-screw pilot", f"{P.SCREW_PILOT['M3']} dia", P.SCREW_PILOT["M3"], "hhole", "thread-forming", TAG_DEF + " (SCREW_PILOT M3)",
    "thumb_v1 thenar_module_a", "horizontal teardrop in half A's print (tangent to R7 at psi 86)", "no", "row F (2.5, 2.7) vertical", "H",
    "screw loose: the opposed angle drifts (U13 margin is +0.010)", "screw won't turn in, or tears the wall")
row("H14", "Thumb IP rest stop: M2 set-screw pilot", f"{P.SCREW_PILOT['M2']} dia", P.SCREW_PILOT["M2"], "hhole", "thread-forming", TAG_DEF + " (SCREW_PILOT M2)",
    "thumb_v1 thumb_proximal", "inclined, from the back face", "no", "row F (1.6, 1.8)", "M",
    "rest angle drifts", "screw won't start")
row("H15", "M4 ball-plunger tap hole (tapped M4 in PETG)", f"{P.THUMB_PLUNGER['tap_drill']} dia", P.THUMB_PLUNGER["tap_drill"], "hhole", "tapped thread", TAG_DEF + " (THUMB_PLUNGER tap_drill)",
    "thumb_v1 thenar_module (1, from the rear)", "horizontal teardrop, tapped after printing (U21)", "tapped M4", "no M4 row; row F stops at M3", "H",
    "thin thread: the plunger's 12-22 N spring pushes it out, click-stop force falls", "tap jams or splits the boss")
row("H16", "Thumb lock pin hole (2 mm dowel, slip)", f"{P.THUMB_LOCK_PIN[0] + 0.1:.1f} dia", P.THUMB_LOCK_PIN[0] + 0.1, "hhole", "slip", TAG_SCR,
    "thumb_v1 thenar_module_a", "horizontal, radial", "drill 2.1", "row A (2.1)", "L", "pin rattles (it is only a first-build lock)", "pin sticks (drill)")
row("H17", "Mode-switch and LED holes in the lid", "4.0 (switch), 3.1 (LED)", 3.1, "hhole", "clearance", TAG_SCR,
    "forearm_wrist_v1 lid", "teardrop through the lid roof (lid on its front edge)", "no", "row A/B (3.1)", "L", "LED/switch loose", "LED won't seat")
row("H18", "Battery-cradle contact windows (spring / button)", "10.6 dia teardrops", 10.6, "hhole", "clearance", TAG_SCR,
    "battery_cradle_v1 end lips (2 per end)", "horizontal teardrop, cradle on its bottom", "no", "no", "L", "none", "spring or button rubs; the lip is 1.6 mm")
row("H19", "M2 pilots, switch board and connector arms (4)", f"{P.SCREW_PILOT['M2']} dia", P.SCREW_PILOT["M2"], "hhole", "thread-forming", TAG_DEF + " (SCREW_PILOT M2)",
    "forearm_wrist_v1 lid rails (2, along Z) and connector arms (2, along Y)", "rails: horizontal in the lid's print; arms: vertical in the collar's", "no", "row F (1.6, 1.8)", "M",
    "boards loose", "screw splits the 1.6 wall round it")
row("H20", "Bearing pillar pocket for a 683ZZ (drive_v0)", f"{P.BEARING_683['D'] + P.CLEAR_TUBE_PRESS / 2:.3f} dia x 3", P.BEARING_683["D"] + P.CLEAR_TUBE_PRESS / 2, "hhole", "press", TAG_DEF + " (CLEAR_TUBE_PRESS)",
    "drive_v0 block (bench)", "horizontal, along the motor axis (the drive_v0 README calls its small holes horizontal)", "no", "no (coupon tops out at 4.5)", "M",
    "bearing spins in the pocket", "bearing won't press in")
# ---------------------------------------------------------------- slots, pockets, inside gaps (bed plane)
row("S01", "Finger fork slot (tongue 6.8 sits in it)", f"{FORK_SLOT_W:.1f} wide, gap 0.2 per side", FORK_SLOT_W, "slot", "running (printed to printed)", TAG_DEF + " (LUG_SIDE_GAP 0.2)",
    "finger_v2 proximal PIP fork; knuckle_block_v1 fork; thumb links (10 forks in all: 2 per finger and 2 on the thumb)", "vertical walls, finger on its back", "no (can't be drilled)", "row H slot 4.0-4.6 with a 4.0 tab (size 4, not 7)", "H",
    "knuckle wobbles side to side", "walls grow into the 0.2 gap: the joint binds or won't close",
    pair=("S01", "P01", 0.2))
row("S02", "Pulley slot in the thumb tongue (pulley 2.4 wide, 0.2 per side)", f"{PULLEY_SLOT_W:.1f} wide", PULLEY_SLOT_W, "slot", "running (printed to printed)", TAG_SCR,
    "thumb_v1 thumb_proximal (the pulley prints flat, so its 2.4 is layer-set)", "vertical walls, link on its back", "no", "row H (partly)", "M",
    "pulley slides sideways, the cord lane shifts", "pulley rubs both cheeks: the thumb's MCP drags",
    pair=("S02", "Z04", 0.2))
row("S03", "Heel gap (hyperextension stop)", f"{0.15} gap", 0.15, "slot", "gap sets an angle (about 2 deg)", TAG_SCR,
    "finger_v2 all joints (heel face to the fork's slot wall), knuckle_block_v1", "gap along the finger = horizontal, finger on its back", "no", "no (smallest coupon slot is 4.0)", "M",
    "stop engages late: the joint hyperextends more", "gap closes: the joint can't reach straight, or the heel jams")
row("S04", "Return-cord lane, MCP (1.0 cord) and PIP (two strands)", f"{CORD_W:.1f} and {CORD_W_PIP:.1f} wide x {CORD_DEPTH:.1f} deep", CORD_W, "slot", "passage", TAG_SCR,
    "finger_v2, knuckle_block_v1, thumb links", "recess on the back face, which lies on the bed; ceiling is a bridge", "no", "no", "L",
    "cord wanders in the lane", "cord pinched in the lane; lane floor bridges 1.4-2.8 mm")
row("S05", "Coupler loop slot (two 0.47 loops side by side)", f"1.4 wide", 1.4, "slot", "passage", TAG_SCR,
    "coupler_v2 body x5, coupler_v1", "slot open on top, coupler standing", "no", "no", "L", "none", "loops pinch at under 1.0")
row("S06", "Battery contact-plate slot (0.4 plate)", f"{CELL_SLOT_T:.1f} x {CELL_SLOT_W:.1f}", CELL_SLOT_T, "slot", "snug slide", TAG_DEF + " (CONTACT_PLATE)",
    "battery_cradle_v1 (4 slots)", "thin slot in a vertical wall, cradle on its bottom", "no", "row H is 4.0+ only", "H",
    "plate loose in its slot (spring pushes it)", "slot closes to under 0.4: plates can't be inserted")
row("S07", "Battery cell trough (18.5 mm cell, 0.25 per side)", f"{P.CELL_BORE_D} wide", P.CELL_BORE_D, "slot", "clearance", TAG_DEF + " (CELL_BORE_D)",
    "battery_cradle_v1 (2 troughs)", "open-top half-pipe, cradle on its bottom", "no", "no (coupon tops out at 4.6)", "M",
    "cell rattles", "cells hard to drop in or out; the 1.6 rib between them is fixed")
row("S08", "Battery wire slit and ribbon groove", "2.0 x 4.4 slit; 5.0 x 0.6 groove", 2.0, "slot", "passage", TAG_SCR + " (CELL_RIBBON_GROOVE PROVISIONAL)",
    "battery_cradle_v1", "slits in end walls; grooves on the bed side", "no", "no", "L", "none", "wire or ribbon pinched")
row("S09", "Hall-sensor pocket (A3144, TO-92UA 4.0 x 3.0 x 1.5)", f"{HALL['w'] + 0.2:.1f} x {HALL['h'] + 0.2:.1f} x {HALL['t'] + 0.15:.2f}", HALL["w"] + 0.2, "slot", "pocket (glued)", TAG_DEF + " (THUMB_HALL)",
    "thumb_v1 thenar_module_a (face)", "open to the module face", "no", "no", "M",
    "sensor loose (glue)", "sensor won't enter; if it sits proud the click-stop gap changes")
row("S10", "Thumb stop groove in the module face (tab 5.85-7.6 sits in 5.75-7.7)", "1.95 wide, 0.1 per side", 1.95, "slot", "running (printed to printed)", TAG_SCR,
    "thumb_v1 thenar_module (groove) and carrier_spigot (tab)", "arc groove in the face, 2.6 deep", "no", "row H (partly)", "H",
    "stop angle gets sloppy: the opposed angle (±0.5° pass) moves", "tab jams in the groove: the carrier won't turn",
    pair=("S10", "P04", 0.1))
row("S11", "Collar groove in the module (collar R6.5 inside R6.7)", f"{COLLAR_GROOVE_D:.1f} dia, 0.2 per side", COLLAR_GROOVE_D, "slot", "running (printed to printed)", TAG_SCR,
    "thumb_v1 thenar_module (groove), carrier_spigot (collar)", "half-groove in each half, axis horizontal", "no", "no (coupon sizes tops out at 4.6)", "H",
    "carrier rattles along the axis", "collar binds: the thumb won't swing",
    pair=("S11", "P03", 0.2))
row("S12", "Harness opening (plug 25.9 x 4.5)", "27.5 x 6.0", 6.0, "slot", "clearance", TAG_PROV + " (WRIST_HARNESS_OPENING)",
    "forearm_wrist_v1 bulkhead", "rectangular through, vertical", "file if tight", "no", "L", "none", "plug can't pass (0.75 per side margin)")
row("S13", "Lid pad to collar tab gap and tray tongue gap", "0.15", 0.15, "slot", "running (printed to printed)", TAG_SCR + " (TRAY_TONGUE gap PROVISIONAL)",
    "forearm_wrist_v1 lid, collar; future tray tongues", "vertical walls", "no", "no", "M",
    "lid slightly loose (screws hold it)", "gap closes: the lid won't seat")
row("S14", "Fingertip pad pocket (7.6 sensor, 0.3 per side)", f"{P.FSR_POCKET_D} dia x {P.FSR_POCKET_DEPTH}", P.FSR_POCKET_D, "slot", "pocket", "DERIVED (FSR_POCKET_D: pad + 0.6)",
    "finger_v2 distal, thumb distal", "shallow pocket in the tip's palm face", "no", "no", "L", "none", "sensor won't drop in")
row("S15", "Shelf head counterbore (M3 head 5.5, wall 0.60 left)", "6.0 dia x 1.8", 6.0, "slot", "clearance (thin wall)", TAG_SCR,
    "palm_frame_v1 frame shelves (7)", "horizontal in the standing frame", "no", "no", "M",
    "0.60 wall becomes thinner or breaks out", "a 0.6 mm wall is only 1.5 extrusion lines wide")
# ---------------------------------------------------------------- pegs and outside features (bed plane)
row("P01", "Finger tongue width", f"{TONGUE_W:.1f} wide", TONGUE_W, "peg", "running (printed to printed)", TAG_DEF + " (LUG_SIDE_GAP 0.2)",
    "finger_v2 (MCP and PIP tongues), thumb links", "outside walls, finger on its back", "no", "row H (tab 4.0)", "H",
    "tongue binds in the fork (see S01)", "tongue loose: the knuckle wobbles (see S01)")
row("P02", "Fork lug thickness", f"{P.KNUCKLE_LUG_T} each", P.KNUCKLE_LUG_T, "peg", "structural", TAG_PROV + " (KNUCKLE_LUG_T)",
    "finger_v2, knuckle_block_v1", "outside walls", "no", "row H (4.0 tab)", "L", "none (the pin bears 2 x 4)", "lug under 3.5 raises the pin's bearing stress")
row("P03", "Carrier collar (R6.5, trapped in the module's groove)", f"{2 * P.THUMB_COLLAR_R:.1f} dia", 2 * P.THUMB_COLLAR_R, "peg", "running (printed to printed)", TAG_PROV + " (THUMB_COLLAR_R)",
    "thumb_v1 carrier_spigot (standing, spigot up)", "outside cylinder, axis vertical", "no", "no", "H",
    "collar binds in its groove (see S11)", "carrier rattles (see S11)")
row("P04", "Stop tab (5.85-7.6 radius)", "1.75 wide", 1.75, "peg", "running (printed to printed)", TAG_SCR,
    "thumb_v1 carrier_spigot", "arc tab, axis vertical", "no", "row H (partly)", "H",
    "tab jams in the groove (see S10)", "tab loose: the stop angle gets sloppy (see S10)")
row("P05", "Carrier spigot (turns in the module's socket)", f"{P.THUMB_SPIGOT_D} dia", P.THUMB_SPIGOT_D, "peg", "running (printed to printed)", TAG_PROV + " (THUMB_SPIGOT_D)",
    "thumb_v1 carrier_spigot", "outside cylinder, axis vertical", "no", "no", "H",
    "spigot binds in its socket: the thumb won't swing between stops (see S16)", "spigot loose: the carrier wobbles (see S16)")
row("S16", "Module socket for the spigot (8.0 spigot, 0.15 per side)", f"{SPIGOT_SOCKET:.1f} dia", SPIGOT_SOCKET, "slot", "running (printed to printed)", TAG_DEF + " (THUMB_SPIGOT_CLEAR 0.3)",
    "thumb_v1 thenar_module a and b (half-bores)", "half-bore in each half, axis horizontal", "no", "no", "H",
    "socket loose: the carrier wobbles (see P05)", "socket tight: the spigot binds (see P05)",
    pair=("S16", "P05", P.THUMB_SPIGOT_CLEAR / 2))
row("P06", "Knuckle block width (19.2 at a 19.5 pitch)", f"{P.BLOCK_W} wide", P.BLOCK_W, "peg", "gap to neighbour 0.3", TAG_PROV + " (BLOCK_W)",
    "knuckle_block_v1 x4 side by side on the frame", "outside walls, block on its back", "file the edge", "row H (partly)", "M",
    "blocks touch: the fingers don't sit at pitch", "gap to the neighbour widens")
row("P07", "Coupler body 4.0 x 5.0 (neighbours >= 0.68 mm apart)", f"{P.COUPLER_W} x {P.COUPLER_L}", P.COUPLER_W, "peg", "clearance", TAG_PROV + " (COUPLER_W)",
    "coupler_v2 x5 in the wrist bay", "outside walls, standing", "no", "row H (4.0 tab)", "L",
    "neighbours come closer than the 0.68 mm that bay_check found", "none")
row("P08", "Wrist-face outline of frame and collar (62.5 x 43.3)", "62.5 x 43.3, chamfer 0.4", P.WRIST_OUTER_W, "peg", "edge-to-edge match", TAG_DEF + " (EF_CHAMFER 0.4)",
    "palm_frame_v1 frame and forearm_wrist_v1 collar, both printed standing on that face", "outline at the bed: elephant foot", "scrape the ridge", "coupon's first-layer squash (H tabs)", "M",
    "a small ridge on one side of the joint", "a step between the two faces")
# ---------------------------------------------------------------- layer-set sizes
row("Z01", "Collar axial play in its groove", f"{P.THUMB_COLLAR_PLAY} total", P.THUMB_COLLAR_PLAY, "zdim", "running (printed to printed)", TAG_PROV + " (THUMB_COLLAR_PLAY)",
    "thumb_v1 carrier_spigot / thenar_module", "along the thumb's swing axis (vertical in the spigot piece's print)", "no", "row H tab_z", "H",
    "carrier shakes along its axis", "collar binds; the plunger's notches stop working")
row("Z02", "Coupler floor-to-pin gap (two strands, 0.13 clear)", f"{0.13}", 0.13, "zdim", "clearance", TAG_SCR,
    "coupler_v2 body", "up direction (coupler stands on its bottom)", "no", "row H tab_z", "L", "none", "strands pinch under the pin")
row("Z03", "Hall pocket depth and magnet pocket depth", "1.65 and 2.06", 1.65, "zdim", "pocket", TAG_SCR,
    "thumb_v1", "depth along the module's axis", "no", "no", "L", "sensor/magnet sits deep (gap to the magnet grows)", "sensor/magnet stands proud")
row("Z04", "Thumb pulley width (flat print: layer-set)", f"{P.THUMB_PULLEY['w']} thick", P.THUMB_PULLEY["w"], "zdim", "running (printed to printed)", TAG_PROV + " (THUMB_PULLEY)",
    "thumb_v1 thumb_pulley (PC)", "flat, thickness = layers", "no", "row H tab_z (flat tab)", "M",
    "pulley rubs both cheeks of its slot (see S02)", "pulley slides sideways (see S02)")


# =====================================================================================================
# spreadsheet reader (stdlib)
# =====================================================================================================
def read_xlsx(path):
    """Return {cell_ref: value} for the first sheet; numbers as float, text as str."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
                shared.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    cells = {}
    for c in sheet.iter("{%s}c" % ns["m"]):
        ref, t = c.get("r"), c.get("t")
        v = c.find("m:v", ns)
        if t == "inlineStr":
            val = "".join(x.text or "" for x in c.iter("{%s}t" % ns["m"]))
        elif v is None or v.text is None:
            continue
        elif t == "s":
            val = shared[int(v.text)]
        elif t in ("str", "b", "e"):
            val = v.text
        else:
            val = float(v.text)
        cells[ref] = val
    return cells


NUM = r"(\d+(?:\.\d+)?)"


def parse_cell(raw):
    """Sort one cell. Returns dict(kind, value, stars, note, raw). kind: num | pair | unmeasurable | label."""
    out = dict(raw=raw, kind="label", value=None, stars="", note="")
    if isinstance(raw, float):
        out.update(kind="num", value=raw)
        return out
    s = str(raw).strip()
    m = re.fullmatch(NUM + r"\s*(\*+)?", s)
    if m:
        out.update(kind="num", value=float(m.group(1)), stars=m.group(2) or "")
        return out
    m = re.fullmatch(r"(\d+)\.\.(\d+)", s)
    if m:
        out.update(kind="num", value=float(m.group(1) + "." + m.group(2)),
                   note=f"typo '{s}' read as {m.group(1)}.{m.group(2)} (please confirm)")
        return out
    m = re.fullmatch(NUM + r"\s*\((.*)\)", s)
    if m:
        out.update(kind="num", value=float(m.group(1)), note=f"cell text: ({m.group(2)})")
        return out
    m = re.fullmatch(NUM + r"\s*[xX]\s*" + NUM + r"\s*(\*+)?", s)
    if m:
        out.update(kind="pair", value=(float(m.group(1)), float(m.group(2))), stars=m.group(3) or "")
        return out
    if "unmeasur" in s.lower():
        out.update(kind="unmeasurable")
        return out
    return out


# =====================================================================================================
# statistics
# =====================================================================================================
def fit_line(xs, ys):
    """Least-squares y = a + b x. Returns (a, b, residual_sd, r2) or None."""
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx < 1e-12:
        return None
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    ssr = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    sst = sum((y - my) ** 2 for y in ys)
    return a, b, math.sqrt(ssr / (n - 2)), (1 - ssr / sst) if sst > 1e-12 else float("nan")


def unit_factor(u):
    if u is None:
        return None
    u = str(u).lower()
    if u in ("in", "inch", "inches"):
        return IN
    if u == "mm":
        return 1.0
    if u == "0.1in":
        return IN / 10.0
    raise SystemExit(f"KEY unit must be 'in', '0.1in' or 'mm', got {u!r}")


def build_records(cells, key, extra, star_policy):
    """Turn the sheet + KEY into measurement records (all in mm). Returns (records, excluded, missing)."""
    recs, excl, missing = [], [], []
    for col, spec in key.items():
        kind, unit, designed = spec.get("kind"), spec.get("unit"), spec.get("designed") or []
        if spec.get("skip"):
            excl.append((f"column {col}", spec["skip"]))
            continue
        need = []
        if kind is None:
            need.append("kind")
        if unit is None:
            need.append("unit")
        if not any(d is not None for d in designed):
            need.append("designed sizes")
        if need:
            missing.append((col, need))
            continue
        if kind not in KINDS:
            raise SystemExit(f"KEY[{col}] kind {kind!r} is not one of {KINDS}")
        f = unit_factor(unit)
        for i in range(6):
            ref = f"{col}{i + 1}"
            if ref not in cells:
                continue
            pc, d = parse_cell(cells[ref]), (designed[i] if i < len(designed) else None)
            tag = dict(ref=ref, col=col, kind=kind, orient=spec.get("orient"), note=pc["note"], stars=pc["stars"])
            if pc["kind"] == "unmeasurable":
                excl.append((ref, "unmeasurable" + (f", designed {d} mm" if d is not None else "")))
                continue
            if pc["kind"] == "label" or d is None:
                if pc["kind"] != "label":
                    excl.append((ref, "no designed size in KEY"))
                continue
            if kind in ("vhole", "hhole") and max(d if isinstance(d, (list, tuple)) else [d]) < CALIPER_MIN_MM:
                excl.append((ref, f"designed {d} mm, under the {CALIPER_MIN_MM} mm caliper limit (jaws don't fit); needs the pin / drill-bit test"))
                continue
            comps = [(pc["value"], d)] if pc["kind"] == "num" else list(zip(pc["value"], d))
            for j, (m, dd) in enumerate(comps):
                if dd is None:
                    excl.append((ref, "no designed size in KEY"))
                    continue
                r = dict(tag, axis=("" if pc["kind"] == "num" else "ab"[j]), designed=dd, measured=m * f)
                r["offset"] = r["measured"] - r["designed"]
                if pc["stars"] and star_policy == "exclude":
                    excl.append((ref, f"starred ({pc['stars']}), meaning unknown; offset would be {r['offset']:+.3f} mm"))
                    r["starred_excluded"] = True
                    continue
                recs.append(r)
    for ref, spec in extra.items():
        if spec.get("kind") is None or spec.get("unit") is None or spec.get("designed") is None or ref not in cells:
            if ref in cells:
                missing.append((ref, ["kind/unit/designed"]))
            continue
        pc = parse_cell(cells[ref])
        f = unit_factor(spec["unit"])
        if pc["kind"] == "num":
            r = dict(ref=ref, col=ref, kind=spec["kind"], orient=spec.get("orient"), note=pc["note"], stars=pc["stars"], axis="",
                     designed=spec["designed"], measured=pc["value"] * f)
            r["offset"] = r["measured"] - r["designed"]
            recs.append(r)
    return recs, excl, missing


def stats(recs):
    offs = [r["offset"] for r in recs]
    xs = [r["designed"] for r in recs]
    n = len(offs)
    out = dict(n=n, mean=statistics.fmean(offs), sd=(statistics.stdev(offs) if n > 1 else float("nan")),
               lo=min(offs), hi=max(offs), dmin=min(xs), dmax=max(xs),
               rel=statistics.fmean([r["offset"] / r["designed"] for r in recs]), fit=fit_line(xs, offs))
    return out


def offset_at(st, size):
    """Offset to apply at a given size: the straight-line fit if there is one with a real size spread, else the mean."""
    fit = st["fit"]
    spread = st["dmax"] - st["dmin"]
    if fit is not None and st["n"] >= 4 and spread > 0.5 and fit[3] >= 0.5:      # a trend only if it explains the scatter
        a, b, _, _ = fit
        return a + b * size, "fit"
    return st["mean"], "mean"


def report(recs, excl, missing, cells):
    by_kind = {}
    for r in recs:
        by_kind.setdefault(r["kind"], []).append(r)
    stat_by_kind = {}
    print("\n== OFFSETS (measured minus designed, mm; negative = printed smaller than designed) ==")
    for kind in KINDS:
        rs = by_kind.get(kind)
        if not rs:
            continue
        st = stats(rs)
        stat_by_kind[kind] = st
        print(f"\n  {kind}: {KIND_TEXT[kind]} ({st['n']} measurements, columns {sorted({r['col'] for r in rs})}, designed {st['dmin']:.2f} to {st['dmax']:.2f} mm)")
        print(f"    mean {st['mean']:+.3f}  spread (sd) {st['sd']:.3f}  range {st['lo']:+.3f} to {st['hi']:+.3f}   mean relative {100 * st['rel']:+.1f} %")
        if st["fit"]:
            a, b, sd, r2 = st["fit"]
            print(f"    trend with size: offset = {a:+.3f} + {b:+.4f} x size   leftover scatter {sd:.3f} mm   R2 {r2:.2f}")
            if st["n"] < 4 or st["dmax"] - st["dmin"] <= 0.5 or r2 < 0.5:
                print("    (too few points, too narrow a size range or too weak a trend (R2 < 0.5): the mean is used below)")
        else:
            print("    trend with size: not enough points for a straight-line fit (needs 3 sizes)")
        for r in rs:
            flag = f"   [{r['note']}]" if r["note"] else ""
            ax = f".{r['axis']}" if r["axis"] else ""
            print(f"      {r['ref']}{ax:3s} designed {r['designed']:7.3f}  measured {r['measured']:7.3f}  offset {r['offset']:+.3f}{flag}")
    if excl:
        print("\n== CELLS LEFT OUT ==")
        for ref, why in excl:
            print(f"  {ref}: {why}")
    unc = STATED_UNCERTAINTY
    print("\n== MEASUREMENT UNCERTAINTY (H9: 'for all, plus or minus like 0.02 at most') ==")
    if unc["unit"]:
        mm = unc["value"] * unit_factor(unc["unit"])
        print(f"  +/-{unc['value']} {unc['unit']} = +/-{mm:.3f} mm. Offsets smaller than that are not resolved by this data.")
    else:
        print(f"  unit not stated: +/-{unc['value']} in = +/-{unc['value'] * IN:.2f} mm, or +/-{unc['value']} mm. If it is inches, the data cannot resolve the 0.1-0.2 mm offsets this job is after.")
    return stat_by_kind


def apply_to_inventory(stat_by_kind):
    print("\n== INVENTORY VALUES THE OFFSETS WOULD CHANGE ==")
    print("  suggested CAD value = old value - offset (so the printed size comes out at the old value). PLA numbers: starting points for PETG/PC only.\n")
    ids = {r["id"]: r for r in INVENTORY}
    shown = 0
    for kind in KINDS:
        st = stat_by_kind.get(kind)
        rows = [r for r in INVENTORY if r["ftype"] == kind]
        if not st:
            print(f"  {kind}: no measured offset for this feature type yet ({len(rows)} inventory values wait on it)")
            continue
        warn = f"  CAUTION: scatter {st['sd']:.2f} mm is as large as the offsets being corrected" if st["sd"] > max(0.1, abs(st["mean"])) else ""
        print(f"  {kind} ({len(rows)} values):{warn}")
        if kind == "hhole":
            print("    NOTE: the coupon's sideways holes (row I) are ROUND, and only the 4.2 one was measurable: one direction -0.14,")
            print("    the other -0.59 (the unsupported top sags). The finger, coupler and liner holes are TEARDROPS, which this does not")
            print("    measure; the offsets below are not to be applied to them. Round sideways holes (H10, H11 insert holes) do sag like this.")
        for r in rows:
            off, how = offset_at(st, r["size"])
            extrap = "" if st["dmin"] - 0.25 <= r["size"] <= st["dmax"] + 0.25 else f"  OUTSIDE the measured sizes ({st['dmin']:.1f}-{st['dmax']:.1f} mm): treat as a guess"
            drill = "" if r["drilled"].startswith("no") else f"  (fixable after printing: '{r['drilled']}'; so an undersize offset is only stock to remove, an oversize one is not fixable)"
            big = "  CHECK THE UNIT: an offset over 0.5 mm is far bigger than FDM prints give" if abs(off) > 0.5 else ""
            print(f"    {r['id']}  {r['name']}: old {r['size']:.3f}  offset {off:+.3f} ({how})  suggested {r['size'] - off:.3f}  risk {r['risk']}{extrap}{big}{drill}")
            shown += 1
    print("\n  Printed-to-printed fits: predicted clearance per side with the CURRENT CAD values")
    for r in INVENTORY:
        if not r["pair"]:
            continue
        fid, mid, design = r["pair"]
        if r["id"] != fid:
            continue
        f, m = ids[fid], ids[mid]
        sf, sm = stat_by_kind.get(f["ftype"]), stat_by_kind.get(m["ftype"])
        if not sf or not sm:
            print(f"    {fid} / {mid}: needs both {f['ftype']} and {m['ftype']} offsets")
            continue
        of, om = offset_at(sf, f["size"])[0], offset_at(sm, m["size"])[0]
        got = design + (of - om) / 2
        verdict = "BINDS (<= 0)" if got <= 0 else ("tight (< half the design gap)" if got < design / 2 else "ok")
        print(f"    {fid} {f['name'][:46]:46s} / {mid} {m['name'][:34]:34s}: design {design:.2f}  predicted {got:+.3f}  {verdict}")
    return shown


def print_inventory(stat_by_kind=None):
    print("\n== INVENTORY OF PRINT-SENSITIVE VALUES (by feature type) ==")
    for kind in KINDS:
        rows = [r for r in INVENTORY if r["ftype"] == kind]
        print(f"\n  {kind}: {KIND_TEXT[kind]}  ({len(rows)} values)")
        for r in rows:
            print(f"    {r['id']}  {r['name']}  [{r['disp']}]  {r['fit']}  risk {r['risk']}  coupon: {r['coupon']}")


def md_escape(s):
    return str(s).replace("|", "/")


def print_markdown():
    names = {"vhole": "Vertical holes (axis straight up in the print)", "hhole": "Horizontal holes (teardrops lying on their side)",
             "slot": "Slots, pockets and inside gaps (in the bed plane)", "peg": "Pegs and outside features (in the bed plane)",
             "zdim": "Sizes set by the layers (up direction)"}
    for kind in ("vhole", "hhole", "slot", "peg", "zdim"):
        rows = [r for r in INVENTORY if r["ftype"] == kind]
        print(f"### {names[kind]}: {len(rows)} values\n")
        print("| ID | Value (mm) | Used in | Fit, tag | Print pose | Drilled? | Coupon | Risk | If printed over size / under size |")
        print("|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            print(f"| {r['id']} | **{md_escape(r['name'])}**: {md_escape(r['disp'])} | {md_escape(r['used'])} | {md_escape(r['fit'])}; {md_escape(r['tag'])} | "
                  f"{md_escape(r['pose'])} | {md_escape(r['drilled'])} | {md_escape(r['coupon'])} | {r['risk']} | over: {md_escape(r['over'])}; under: {md_escape(r['under'])} |")
        print()


# How well the planned coupon (cad/coupon: rows A-G are vertical round holes, row H slots with 4.0 tabs, row I round
# horizontal holes) measures each value:
#   direct = a vertical round hole of about that size, inside the coupon's size range (1.2-4.5 mm);
#   proxy  = only a stand-in (another direction, a teardrop instead of a round hole, a different size, a thin slot);
#   none   = nothing on the coupon.
COVERAGE_DIRECT = {"V01", "V02", "V03", "V04", "V05", "V06", "V07", "V08", "V09", "V11", "V12", "V13", "V15", "V16",
                   "V17", "V18", "V20"}


def coverage(r):
    if r["id"] in COVERAGE_DIRECT:
        return "direct"
    return "none" if r["coupon"].startswith("no") else "proxy"


def counts():
    out = {}
    for r in INVENTORY:
        out.setdefault(r["ftype"], {"H": 0, "M": 0, "L": 0})
        out[r["ftype"]][r["risk"]] += 1
    return out


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    xlsx, key, extra, kj = XLSX_DEFAULT, KEY, KEY_EXTRA, None
    args = list(argv)
    if "--xlsx" in args:
        xlsx = args[args.index("--xlsx") + 1]
    if "--key-json" in args:
        kj = args[args.index("--key-json") + 1]
        with open(kj, encoding="utf-8") as fh:
            blob = json.load(fh)
        key, extra = blob["KEY"], blob.get("KEY_EXTRA", {})
    if "--table" in args:
        print_markdown()
        return 0
    cells = read_xlsx(xlsx)
    print(f"Print tolerances: {os.path.basename(xlsx)} ({len(cells)} filled cells)")
    if xlsx == XLSX_DEFAULT:
        print("(Ahaan: PLA, 100 % infill, measured in inches; A1 note: 'iNCHES, LIKE ALL OTHERS'. Treated as unverified until the KEY says otherwise.)")

    print("\n== WHAT IS IN THE SHEET ==")
    for col in "ABCDEFGHI":
        items = []
        for i in range(1, 10):
            ref = f"{col}{i}"
            if ref not in cells:
                continue
            pc = parse_cell(cells[ref])
            tag = {"num": "", "pair": " (pair)", "unmeasurable": " (UNMEASURABLE)", "label": " (text)"}[pc["kind"]]
            extra_note = (f" stars={pc['stars']}" if pc["stars"] else "") + (f" [{pc['note']}]" if pc["note"] else "")
            items.append(f"{ref}={pc['raw']!r}{tag}{extra_note}")
        print(f"  {col}: " + "; ".join(items))

    recs, excl, missing = build_records(cells, key, extra, STAR_POLICY)
    if missing:
        print("\n== KEY IS INCOMPLETE ==")
        for col, need in missing:
            print(f"  column {col}: missing {', '.join(need)}")
    if not recs:
        print("\nNo offsets can be computed: the KEY is empty (or has no usable column).")
        print("Fill in the KEY at the top of this script (or pass --key-json): for each column, what the feature is (vhole / hhole / peg / slot / zdim),")
        print("its designed sizes (one per row), the unit, and the print orientation. Also say what * and ** mean and the unit of 'plus or minus 0.02'.")
        print("The questions are listed at the top of research/print-fit-inventory.md.")
        c = counts()
        cov = {k: sum(1 for r in INVENTORY if coverage(r) == k) for k in ("direct", "proxy", "none")}
        print(f"\nCoupon coverage of the {len(INVENTORY)} inventory values: direct {cov['direct']}, "
              f"proxy only {cov['proxy']}, none {cov['none']}.")
        print("Inventory waiting on those offsets (research/print-fit-inventory.md): "
              + ", ".join(f"{k} {sum(v.values())} (high-risk {v['H']})" for k, v in c.items()) + f"; total {len(INVENTORY)}.")
        if "--inventory" in args:
            print_inventory()
        return 0
    stat_by_kind = report(recs, excl, missing, cells)
    apply_to_inventory(stat_by_kind)
    if "--inventory" in args:
        print_inventory(stat_by_kind)
    return 0


# TRY IT (not saved in the repo): put a made-up KEY in a JSON file outside the repo and run
#   python -I research/calcs/print_tolerances.py --key-json <file>.json
# with {"KEY": {"B": {"kind": "vhole", "unit": "mm", "orient": "flat", "designed": [..six numbers..]}}, "KEY_EXTRA": {}}

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
