# Forearm layout model v0

**A layout model, not printable parts. Provisional:** the motor sizes in `params/N20` are typical values (DEFAULT), not measured, and so are most bought-part sizes. It answers one question for study 10 (`research/trade-studies/10-forearm-packaging.md`): **does everything that lives in the forearm fit, with room to reach it, and what does it weigh?**

| Covers on | Covers off, from the elbow end | Side section (wrist on the left) |
|---|---|---|
| ![covers on](renders/layout_iso.png) | ![covers off](renders/layout_iso_open.png) | ![side](renders/section_side.png) |

## In plain terms
The script draws the forearm's outer shape and places a simple block for every part inside it: the five motor drives, the battery cells, the two circuit boards, buttons, sockets, tendon hardware and wiring. It then measures every gap between parts and between each part and the shell, adds up the weight, and finds the balance point. When the real motors and boards arrive and are measured, update their sizes and run it again; the report tells you at once whether anything stopped fitting.

## Terms
- **Envelope:** the outer shape the forearm must stay inside. "Human" = Ahaan's measured arm (thickness assumed where not measured); "design" = human + a 4 mm flare over the drive bay (`FOREARM_STATIONS` in `params/`).
- **Clearance:** the gap between two parts. "OVERLAP" in the report means two parts occupy the same space.
- **Cartridge:** the frame holding the five drives. A **drive** is the Stage 1 drive from `cad/drive_v0` (motor + spool + bearing).
- **Comb:** the cartridge's front plate, with a hole for each tendon.
- **Lane:** the 12 mm gap between the two layers of drives, where the rear drives' tendons pass the front ones.

## Run
`uv run --no-project --python 3.12 --with build123d python cad/forearm_layout_v0/forearm_layout_v0.py` (about 1 minute). It reads `params/` and imports `cad/drive_v0/drive_v0.py` (nothing there is changed), prints the report and writes:
- `export/layout_report.txt`: the full check (drive map, clearances to the shell in both envelopes, every pair of parts closer than 3 mm, tendon clearances and bends, cross-sections at eight stations, mass and centre of mass).
- `export/forearm_layout_v0_assembly.step`: everything, named and coloured by group (for Fusion).
- `export/<group>.step`: one file per group (shell parts, cartridge, motors, spools, tendons, battery, electronics, power, panel, interface, wiring, mount, stand), used for the renders.

Every shared dimension comes from `params/odin_params.py` (the forearm block, study 10 §13): envelope stations, zone positions, drive slots, the points where the tendons cross the wrist, cell and encoder sizes, and the material and density of each part. The script stops with an error if anything it works out for itself disagrees with `params/`: the end of the service bay (`WRIST_BAY_END` = bulkhead + `COUPLER_STACK` + `TENDON_TRAVEL` + `COUPLER_MARGIN`), the drive positions (`DRIVE_Y`) and the wrist crossing points (`WRIST_TENDON_XZ`). The constants left at the top of the script are details only this model uses (the 0.5 mm gap behind the bulkhead, board sizes, infill factors); **DEFAULT** marks bought-part sizes. Frame: the hand frame D-024 (+X little finger, +Y fingertips, +Z back of the hand); the forearm runs from y = 0 (wrist) to y = −230 (stand face).

## What's in it (layout B of study 10)
| y (mm) | Zone | Contents |
|---|---|---|
| 0 to −5 | wrist bulkhead | hand mount; five Ø2.2 tendon holes (`BULKHEAD_TENDON_HOLE_D`); each hand sheath stops on its front face (y = 0) |
| −5 to −47 | wrist service bay | 5 coupler travel envelopes (Ø4, y −5.5 to −43: 12 mm rigid stack + 25.5 mm travel; D-032), hand connector on the floor; mode switch + LED in the cover above |
| −47 to −96 | drive cartridge | 3 drives on top (index, ring, little), 2 underneath (thumb, middle), 15 mm apart, 12 mm lane between |
| −97 to −100 | firewall | |
| −102 to −214 | battery + electronics | 2 × 18650 on top under the hatch, in a printed cradle with contacts rated ≥ 5 A (D-026); power board and logic board underneath; BMS, fuse, soft power module behind the cells; power button, USB-C socket and cuff (EMG) socket at y −206 |
| −218 to −230 | end cap | 4 × M4 and two 1/4"-20 inserts; the aluminium stand plate bolts on beyond y −230 |

| Wrist bay, y −25 | Front drives, y −56.5 | Battery, y −140 |
|---|---|---|
| ![wrist](renders/section_wrist_bay.png) | ![drives](renders/section_drives.png) | ![battery](renders/section_battery.png) |

Sections look from the elbow toward the hand, with the back of the hand up and the thumb side on the left. Colours are the renderer's defaults per group. `renders/layout_top_open.png` shows the covers-off view from above (wrist at the top).

## Checks (run of 2026-11-24, after D-032; envelope and materials from `params/`)
- **Human-sized envelope: does not fit at the drive bay.** The cartridge touches the shell, the flat motor leads have no room, and the motor ends clear the wall by 0.5 mm. Everything else fits with ≥ 1.3 mm.
- **Design envelope (+4 mm width / +3 mm thickness at y = −45, fading to 0 at the wrist and at y = −115): everything fits.**
  - cartridge 2.06 mm and motor ends 2.5 mm from the shell; motor leads 1.55 mm;
  - power board 1.4 mm; cells 1.75 mm;
  - no part overlaps another;
  - the closest pairs are the motor leads to the cartridge (0.3 mm; they lie against it), then the ring/little coupler envelopes (1.57 mm apart) and the index/middle ones (2.0 mm);
  - **Wrist bay (D-032):** each coupler's envelope (Ø4 = `COUPLER_W`) runs from 0.5 mm behind the bulkhead's bay face (y −5.5) over 37.5 mm (`COUPLER_STACK` 12 = finger crimp 5 + body 5 + drive loop knot 2, plus `TENDON_TRAVEL` 25.5) to y −43.0, leaving 4.0 mm to the comb at y −47 (`COUPLER_MARGIN` 4.5 less the 0.5 mm gap). The bay has more than enough width: the nearest coupler to a side wall is about 10 mm away (y −20 section).
  - The coupler envelopes' closest approach to the shell is the 0.1–0.5 mm to the bulkhead's bay face. That is the coupler's fully open stop, by design (its end is tilted a few degrees because the tendons slope toward the comb). It is the rig's "open" mark.
  - Bulkhead tendon holes (Ø2.2): the thinnest web between two holes is 7.0 mm (ring to little), plenty for Ø2.2 holes.
- **Tendons:** every tendon clears every drive it passes. The tightest is the ring tendon under the index motor: 0.7 mm with the 3.0 mm spool, 1.0 mm with the 3.5 mm spool. The middle, ring and little tendons turn 13–17° at the comb (≈ 2–3 % friction loss at μ 0.1).
- **Mass** (materials from `P.MATERIAL`, D-025: shell, end cap, firewall and battery cradle in PETG at 1.25 g/cm³; drive cartridge in PC at 1.20 g/cm³):
  - forearm ≈ 583 g (printed parts 251, motors + spools 84, battery 98, electronics 70, the rest 81);
  - printed parts: palmar tray 87, front cover 37, rear cover 31, battery hatch 12, end cap 29, firewall 9, cartridge 30 (PC; 63 in aluminium), battery cradle 16;
  - centre of mass at y ≈ −120.5 mm;
  - with a 200 g hand: ≈ 783 g, balance point 159 mm in front of the stand face;
  - moment at the stand face, forearm horizontal: 1.23 N·m, plus 1.55 N·m while holding a 0.5 kg bottle.
- Printability is not checked. This is an envelope model; the real shell, cartridge and end cap get designed and checked in Phase 3.

## Still unverified
- Every motor size (T0), above all the encoder plug: 6 mm behind the motor is assumed. A backward-pointing plug could need 12 mm, which uses ≈ 6 mm more of the +10 mm allowance (study 10 §11).
- Board and module sizes (all estimates from listings); the 18650 cell size and contacts; coupler and crimp sizes (T0, and `cad/coupler_v1`).
- Forearm thickness halfway and near the elbow: **still to be measured by the team**. `params/` assumes 0.80 / 0.85 × the measured width; change `FOREARM_STATIONS` there and re-run.
- Not synced to Fusion yet (`tools/fusion_sync.py`), because it is a layout model rather than a part. Sync `export/forearm_layout_v0_assembly.step` if the team wants to view it there.

## Known limits
- Parts are simple boxes and cylinders. Fasteners, vents, bosses, comb hole liners and cable bends are not modelled. The bulkhead is drilled with the five tendon holes only (its hand-mount screws and the sheath-stop chamfers are not).
- The shell is lofted with straight segments between stations, so there are visible creases at y = −45 and −115. The real shell will be smooth.
- The wrist side of the hand interface (wrist plate, couplers on the hand side, palm fan-out) belongs to the palm task. This model only fixes where each tendon crosses the wrist plane (study 10 §4).
