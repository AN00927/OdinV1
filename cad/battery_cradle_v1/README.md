# Battery cradle v1 (two 18650 cells, forearm)

**Provisional part (Phase 3, D-026).** A printed PETG tray that holds the two loose 18650 battery cells side by side in the dorsal (back-of-hand) half of the forearm, behind the firewall and under the battery hatch. It holds four small metal contacts (two spring, two button) that carry the pack's current, and it keeps the cells from touching anything else. It has not been printed yet, and the contacts are not bought yet, so every contact size below is a typical value (DEFAULT) to be replaced by a caliper reading.

| Cradle with cells and contacts | Top view | Rear half from inside, with the contact windows |
|---|---|---|
| ![iso](renders/cradle_iso_cells.png) | ![top](renders/cradle_top.png) | ![end view](renders/cradle_end_view_contacts.png) |

| Section through cell 2's axis, front end (button contact) | Section, rear end (spring contact) | Print pose (bottom on the bed) |
|---|---|---|
| ![front section](renders/cradle_section_front.png) | ![rear section](renders/cradle_section_rear.png) | ![print pose](renders/cradle_print_pose.png) |

(In the two section pictures the viewer's own colours are used: pale blue is the cradle, pink the contact plate and its button or spring, green the cell. The plate is the thin strip in its slot; the lip with the round window is the wall in front of it.)

## Progress log (for resuming)
- **Done (2026-11-25):**
  - Cradle built and every check run: `export/cradle_report.txt` (sections 1 to 9). One valid solid, 78.0 × 42.8 mm body (57.6 mm with the two mounting tabs), 20.6 mm tall, 23.5 cm³.
  - Cells (length 64.8, 65.0, 65.2) and contacts overlap the cradle by 0 mm³. Cradle to forearm shell 1.86 mm (target 1.5). Walls all at least 1.6 mm.
  - Printability (augura): **no supports needed**; two warnings, both about the cosmetic polarity marks (see "Checks").
  - New shared values are in `params/odin_params.py`, block "battery cradle, Phase 3".
- **Fixed (2026-12-08):** cell 1's polarity arrow had no raised head. The head was pushed down into the wall instead of up, because the triangle's direction depended on which way the arrow pointed. Both arrows now have their head (+0.67 mm³), pointing to each cell's + end as "Polarity" says. Found while rebuilding the cradle in Fusion (`study/real_history/`).
- **Next:**
  1. Order the contacts (4 plate contacts: 2 spring, 2 button) and **caliper them**: plate width, height, thickness, solder tab; spring free height, pressed height, coil diameter; button height. Put the numbers in `params/` (`CONTACT_PLATE`, `CONTACT_SPRING`, `CONTACT_BUTTON`) and re-run the script. If a plate is wider than 14.0 or thicker than 0.5, or a spring wider than 10.6, the slots and windows must grow.
  2. Print one cradle. Check that a spare plate drops into each slot with finger pressure, that the cells drop in, and that a spring contact works at the force the calculation expects (feel it, then measure the contact's voltage drop at 4.5 A in test T10).
  3. The future palmar tray must carry two M3 insert bosses under the tabs (positions below) and leave room for the wires under the cradle.
- **Open numbers:** the list "What is not verified" at the end.

## In plain terms
Think of a two-cell battery holder from a torch, but printed to fit exactly in the forearm. The two cells lie side by side along the forearm. At each end of each cell a small metal plate with a spring (or a small button) presses on the cell's end, so current flows. The cells simply drop in from above and lift out again with a ribbon, with no tools. The pack is wired as two cells in a row (in "series"): cell 1 has its **+** at the rear, cell 2 has its **−** at the rear, so the pack's two main wires both leave from the rear, close to the battery protection board. At the front end the two cells' touching contacts are joined by one short wire; a thin extra wire from the middle of that joint goes back to the protection board so it can watch each cell separately.

Safety is built into the shape. Every metal plate sits in a slot **behind a 1.6 mm wall with a round window**, so a dropped screwdriver cannot touch it. A solid rib separates the two cells. The + and − marks are moulded into the plastic where you can see them while a cell goes in. There is a small pocket where a temperature sensor touches one cell.

The cradle prints standing on its bottom with no support material. Two small tabs with M3 screw holes fix it to the forearm's floor.

## Terms
- **18650 cell:** the rechargeable lithium cell the size of a fat AA, 18.5 mm across and about 65 mm long (`CELL_18650`). The **+ end** has a small raised button (the **nipple**, about 9 mm across and 0.8 mm tall); the **− end** is flat.
- **Spring contact / button contact:** the two kinds of metal contact bought for a battery holder. A spring contact is a coil spring on a flat metal plate; a button contact is a small dome on a flat plate. We press the spring on each cell's − end and the button on its + end. Each has a flat **solder tab** to attach a wire.
- **Series:** cells joined + to − so their voltages add (2 × 3.7 V = 7.4 V).
- **BMS (battery management system):** the small protection board behind the cradle. It cuts power on over-current, over-discharge and so on. **Middle tap:** a thin wire to the point between the two cells, so the BMS can measure each cell.
- **NTC thermistor:** a tiny temperature sensor (a 3 mm bead on two wires) whose resistance falls as it warms.
- **Bore:** the trough each cell lies in. **Rib:** the wall between the two bores. **Lip:** the wall in front of a plate. **Window:** the round hole through the lip that the spring or button passes through. **Slot:** the thin slit a plate slides into. **Slit:** the slightly wider channel below the slot that the plate's tab and its wire pass down through.
- **Teardrop hole:** a round hole with a pointed 45° top, so it prints lying sideways without support (design rule 18a).
- **Elephant-foot chamfer:** a small 0.4 mm bevel round the bottom edge so the first printed layer's squash doesn't make the part wider.
- **PETG, X1E:** the plastic and the printer (Bambu X1E) used for forearm parts (D-025).
- **augura:** the print-checking program (run through `analyze_printability`).
- **Heat-set insert:** a small brass thread pushed into a printed hole with a hot soldering iron. (The future tray carries these under the cradle's tabs.)

## Where everything is
All positions are in the hand frame: +X toward the little finger, +Y toward the fingertips, +Z toward the back of the hand. The forearm runs from y = 0 (wrist) to y = −230. In the forearm the cradle runs from y = −102 (front, toward the wrist) to y = −180 (rear, toward the BMS and the elbow). This is the place study 10 gave it.

| Cell | Side | + end | − end | Rear contact (wire out) | Front contact |
|---|---|---|---|---|---|
| Cell 1 | thumb side, x = −10.3 | rear | front | **button** → **B+** (pack plus) | **spring**, joined to cell 2's front button |
| Cell 2 | little-finger side, x = +10.3 | front | rear | **spring** → **B−** (pack minus) | **button**, joined to cell 1's front spring |

- Cell axes are 14.93 mm above the wrist plane (`CRADLE_AXIS_Z`): the height that leaves 1.5 mm of foam between the cell tops and the hatch under the forearm's shortest cross-section. The cradle's underside is at z = 3.23 (`CRADLE_BOTTOM_Z`), 1.23 mm above the tray's top (z = 2).
- Plate to plate along the cells: 71.2 mm (`CONTACT_FACE_TO_FACE`). The longest cell (65.2) plus the 1.5 mm button leaves the spring 4.5 mm high; the shortest (64.8) leaves 4.9. With the assumed spring (8.0 mm free, 3.0 mm solid, 1.5 N/mm) that is 4.6 to 5.2 N of force and 1.5 mm of margin before it is solid.
- Rib between the bores 1.6 mm (`CELL_PITCH` 20.6; the layout model used 20.5 and a 1.5 mm rib).

## Sizes
| What | Value | Where from |
|---|---|---|
| Body | 42.8 wide × 78.0 long × 20.6 tall (23.83 above the wrist plane at the top of the marks) | `CRADLE_Y`, `CELL_PITCH`, `CELL_BORE_D` |
| Tabs | 2 × (7.4 × 10 × 3.0 mm), M3 clear hole Ø3.4, at (+25.5, −115.0) and (−25.5, −167.0) | `CRADLE_SCREWS`, `SCREW_CLEAR["M3"]` |
| Bores | Ø19.0 (cell 18.5 + 0.25 each side); outer walls rise 4.0 above the axis, rib and end walls 8.5 | `CELL_BORE_D` |
| End walls | 5.2 thick = back wall 1.6 + wire slit 2.0 + lip 1.6 | `CRADLE_END_WALL` |
| Plate slot | 14.4 wide × 0.6 thick (plate 14 × 0.4 + clearance), open at the top | `CONTACT_PLATE` |
| Window | Ø10.6 teardrop through the lip | local (spring Ø9, nipple Ø9) |
| Wire slit | 4.4 wide × 2.0 thick, through the floor | tab 3.5 wide |
| Pull-ribbon groove | 5.0 wide × 0.6 deep, under each cell | `CELL_RIBBON_GROOVE` |
| Mounting | 2 × M3 × 8 socket screw + M3 washer, into 5.5 mm deep inserts in tray bosses | `CRADLE_SCREW` |

## How to print
- **PETG on the X1E** (D-025; the cradle is far from the motors). **Standing on its bottom, as exported** (`export/cradle_print.stl`): the wire grooves are on the bed face, the plate slots are open at the top and the teardrop windows point up.
- 0.12 to 0.2 mm layers, 4 perimeters (the walls are 1.6 mm), 20 to 25 % infill, **no supports, no brim needed**. Leave the slicer's hole compensation at 0 (rule 16a). The first layers bridge the wire grooves (2.0 to 2.6 mm wide): that is fine.
- After printing: scrape any elephant-foot ridge off the bottom edge; drop a spare plate (or a 14 × 14 × 0.4 shim) into each slot: it should go down with light finger pressure. If it is tight, run a 0.5 mm blade down the slot. Run a Ø3.4 drill through the tab holes only if they came out small.

## Bought parts
- 4 × plate contacts rated at least 5 A: **2 spring (− end), 2 button (+ end)**, nickel-plated, with solder tabs. Buy at least 6 so there are spares (the parts list has this as "18650 cradle contacts"; this design uses four contact parts plus a link wire, not three).
- Silicone wire: red and black for B+ and B−, **24 AWG, or a thin-wall 22 AWG not thicker than 1.4 mm across** (it must fit behind the 0.4 mm tab in the 2.0 mm slit); the same kind of wire for the series link. A thin wire (26 to 28 AWG) for the middle tap. A 10 k NTC thermistor bead (3 mm) with its leads.
- 2 × ribbon, 5 mm wide, about 150 mm long, for pulling cells out. Kapton tape, a little hot-melt glue or cyanoacrylate, heat-shrink tube.
- 2 × M3 × 8 socket-head screws and 2 × M3 washers (7 × 0.5). The two M3 inserts belong to the tray.
- **Measure first:** plate size and thickness, tab size, spring free height and pressed height, spring coil diameter, button height and diameter. Then edit `CONTACT_PLATE`, `CONTACT_SPRING`, `CONTACT_BUTTON` in `params/` and re-run the script; the report's section 3 says whether the spring still works over the cells' 64.8 to 65.2 mm length range. The slots, windows and the 71.2 mm plate spacing are the only places that depend on those numbers.

## How to fit and wire the contacts
Do the soldering **before** the plates go into the cradle. PETG softens at about 80 °C, and a soldering iron would melt the slot.
1. **Prepare each plate:** solder its wire to the plate's solder tab, on the face that will point *away* from the cell, so the wire lies behind the tab. Keep the solder blob flat (under 1 mm).
2. **Rear plates (the pack's two main wires):**
   - Cell 1's **rear** contact is a **button**: wire it with the **red** wire = **B+**. It leaves under the cradle in the left rear notch (x = −10.3).
   - Cell 2's **rear** contact is a **spring**: wire it with the **black** wire = **B−**. It leaves in the right rear notch (x = +10.3).
   - Both wires need about 80 mm of free length behind the cradle to reach the BMS.
3. **Front plates and the middle tap:**
   - Cell 1's **front** contact is a **spring** and cell 2's **front** contact is a **button**.
   - Join them with **one continuous wire** of about 30 mm: solder one end to each plate's tab. This wire carries the pack's full current.
   - Bare a 3 mm spot in the middle of that wire and solder the thin **middle-tap** wire to it (the tap wire goes to the BMS's middle terminal). Cover the joint with a little Kapton tape or hot-melt.
4. **Fit the plates:** thread the tabs and wires down through the slits from above, then lower each plate into its slot with the **spring or button facing the cell**, until it stands on the slot floor. A spring or button on a plate faces the window.
5. **Lay the wires in the underside grooves** (turn the cradle over):
   - The front link wire lies in the cross groove under the front end wall; the middle-tap wire leaves from its middle and runs along the centre groove (x = 0) to the rear face.
   - The thermistor wires run in the narrow groove at x = +4.4.
   - B+ and B− leave through their rear notches.
   - Hold the wires with a dab of hot-melt or a strip of Kapton tape across each groove. All wires must lie flush: the tray is only 1.2 mm below the cradle.
6. **Thermistor:** put the bead in the pocket on the cell-2 side (about 4 mm from the rib, a little forward of the cell's middle). It should stand about 0.5 mm proud so it touches the cell. Secure it with a drop of thermal epoxy or a small piece of Kapton tape. Its two leads go down the hole at the back of the pocket and out along the narrow groove.
7. **Glue the plates:** a small dab of hot-melt or cyanoacrylate in each slot's top corners stops a plate sliding up out of its slot. Keep glue off the spring.

## Polarity
- **Raised + and − marks** on top of each end wall, over the cell they belong to. **Raised arrows** on top of each outer wall point toward that cell's **+** end. **Large + and − marks** are engraved on the front and rear faces.
- Cell 1 (thumb side): **+ to the rear**. Cell 2 (little-finger side): **+ to the front**. So looking down from the back of the hand, the two cells point opposite ways.
- A cell put in backwards still fits the shape, so the firmware refuses to run below 6.0 V as a second check (study 10 §8).

## Cells in and out
1. Lay a ribbon in each ribbon groove with its ends hanging out past the cell.
2. **In:** hold the cell with its + (nipple) end toward the "+" mark. Push the cell toward its spring end by about 1 mm (the spring gives 1.5 mm before it is solid), lower it into the bore, and let go. The spring pushes the + end's nipple into its window. Fold the ribbon ends over the top of the cell (they are 0.2 mm thick, and the hatch foam presses on them).
3. **Out:** push the cell toward its spring end with a finger, lift the ribbon, and lift the cell out. The cell lifts straight up; there is nothing to unscrew. The cradle itself comes out only when the rear cover is off and the two screws are undone (to reach the boards underneath).
4. Charge the cells outside the hand as a matched pair (D-026).

## Checks (numbers in `export/cradle_report.txt`)
- **One valid solid**, volume 23 530 mm³; bounding box 57.6 × 78.0 × 20.6 mm (with tabs); fits the X1E.
- **Cells and contacts against the cradle:** 0.0000 mm³ for cell lengths 64.8, 65.0 and 65.2 and for the plates, springs and buttons.
- **Walls:** the rib, the outer walls, the lips, the back walls and the floor under the ribbon groove are 1.6 mm; the mounting tab is 3.0 mm thick and 1.6 mm round its hole. The closest gaps between cut features are 1.6 mm (slit to window, slot to bore, ribbon groove to slit) and 1.6 to 1.8 mm round the thermistor pocket. The polarity marks are cosmetic.
- **Fit in the forearm** (layout design shell, hatch, firewall, covers, end cap): cradle to shell **1.86 mm** (target 1.5), 0 mm³ overlap. Cells to shell 1.73 mm (the layout said 1.75). Cradle to the layout's power group 2.0 mm, to the boards 8.9 mm. Front face 2.0 mm from the firewall.
- **Printability (augura, in the print pose): no overhang needs support.** Six flat bridges of 1.6 mm span (info only). Everything wider has a 45° roof: the teardrop windows, the slits, the front link groove, the middle-tap groove and the thermistor groove. Two warnings: "smallest vertical feature 0.4 mm" (the foot chamfer and the 0.4 mm high marks) and "wall as thin as 0.40 mm" (it comes from the polarity marks' arrow tips and engraved edges; without the marks there is no thin-wall finding). Neither is structural.
- **Mass:** 23.5 cm³ of PETG = 29.4 g solid, **26.5 g at the layout model's counting** (fill 0.9), about 17.6 g at fill 0.6. The layout model's tray was 16.4 g. This is **about 10 g heavier** because of the 5.2 mm end walls, the contact slits and the ribbon grooves. It is ≈ 1 % of the 802 g device; options if it matters: bevel the two bottom side corners at 45° (about −4 g, but the tabs need a flat root there), or a smaller rib/wall height.
- **Contact force and retention at 3 g (hand calculation, estimate):** a cell weighs 46 g, so 3 g is 1.35 N. With the assumed spring the contact force is 4.6 to 5.2 N, so a 3 g jolt along the cell leaves at least 3.9 N, and the spring cannot bottom out (it compresses 0.9 mm further, to 3.6 mm against a solid height of 3.0). The hatch foam presses a cell down with about 6 N against 1.35 N of lift. The plates are ±7 mm tall, so a cell that lifts or shifts 1 mm keeps both contacts. Contact resistance is expected to be 5 to 20 mΩ per joint, about 0.1 to 0.4 V at 4.5 A over four joints (to be measured in T10).

## What is not verified
- **Every contact size is a typical value (DEFAULT):** plate 14 × 14 × 0.4, tab 3.5 × 4, spring 8.0 free / 3.0 solid / 1.5 N/mm / Ø9, button 8 × 1.5. The slot, window, slit and spring-travel numbers all follow from them. **Caliper the bought parts first.** The tab shape is the largest unknown: a plate with the tab at its side or back needs the tab folded or the slit changed.
- **Wire fit:** the 24 AWG (or thin 22 AWG) wire behind the tab in the 2.0 mm slit is a tight fit; try it on the first print. A thicker wire would need a 2.4 mm slit, which costs 0.8 mm of spring travel.
- **Print fits:** the 0.2 mm plate-slot clearance, the Ø3.4 tab holes and the teardrop windows are defaults until the clearance coupon is printed (rules 16, 16a). The tabs, slots and windows have not been printed.
- **The spring force and the 3 g numbers** depend on the assumed spring rate and the foam (about 5 kPa). Measure the force of the real spring at 3.1 to 3.5 mm of compression.
- **Cell tolerances:** cells are assumed 18.5 mm across and 64.8 to 65.2 mm long (flat top). A protected cell (a circuit board on top) is longer and will not fit; buy unprotected flat-top cells only.
- **Thermistor pocket:** the bead's actual size and whether 0.5 mm of protrusion presses enough on the cell (not tested).
- **The future tray:** the two M3 insert bosses (top at z = 3.23 under the tabs) and the room under the cradle for wires are decisions for the tray job. Nothing about the cradle's fit to the hatch screws or the rear cover has been drawn yet.
- **The BMS** wiring order (which terminal is B-mid) is the BMS board's own documentation.

## Files
- `battery_cradle_v1.py`: run `uv run --no-project --python 3.12 --with build123d python cad/battery_cradle_v1/battery_cradle_v1.py` (about 15 s). Importing it builds nothing. It builds the cradle, runs the checks, prints and writes `export/cradle_report.txt`, and writes the exports. `--print-step` also writes `export/cradle_print.step` (only needed for the printability check in the build123d session). It uses `td_rod()` from `cad/coupler_v1/coupler_v1.py` for the teardrop windows and reads every shared size from `params/`.
- `export/cradle.step` (hand frame, at the forearm position), `export/cradle_print.stl` (print pose), `export/cells.step`, `export/contacts.step`, `export/assembly_with_cells.step` (cradle + cells at their longest + contacts, in colour), `export/cradle_report.txt`.
- `renders/`: `cradle_iso_cells.png`, `cradle_top.png`, `cradle_end_view_contacts.png`, `cradle_section_front.png`, `cradle_section_rear.png`, `cradle_print_pose.png`.
