# Stand plate v1 (the aluminium plate for the shop teacher)

**Provisional part (Phase 3, D-025).** A flat 6061 aluminium plate, 60 × 50 mm, that screws onto the end of the forearm and sits on a camera tripod or light stand. It is the first part the school's shop teacher machines. Everything here is ready to hand over except three things that need a real measurement (see "What is not verified").

| Tripod side (the face that sits on the tripod) | End-cap side (the face that sits on the forearm) | With the 4 M4 screws in (heads sit just below the face) |
|---|---|---|
| ![tripod side](renders/plate_iso_tripod_side.png) | ![end-cap side](renders/plate_iso_endcap_side.png) | ![with screws](renders/plate_with_screws_tripod_side.png) |

The drawing for the shop teacher is `export/stand_plate_drawing.pdf` (A4, scale 2:1; the same drawing as a picture: `export/stand_plate_drawing.png`).

## In plain terms
The plate is a rectangle of aluminium with five holes. Four holes take M4 screws that hold it to the printed end of the forearm. The fifth, in the middle, has a 1/4"-20 thread, which is the standard camera-tripod thread, so the whole arm can stand on any camera tripod or light stand. The four screw holes are "countersunk" on the tripod side: each has a cone-shaped dish so the screw head sits just below the surface and the tripod side stays perfectly flat. The shop teacher cuts the plate from a bar or sheet of aluminium; there are no pockets and no tricky shapes, only an outline and holes cut from one side.

## What to hand the shop teacher
1. **The drawing:** `export/stand_plate_drawing.pdf`, printed (on paper, A4, scale 2:1) and as a file.
2. **The model:** `export/stand_plate.step` (a 3D file every CAM program reads; the team's Fusion copy is the same shape).
3. **The outline and holes as a flat file:** `export/stand_plate.dxf` (millimetres, drawn from the tripod face, datum corner at 0, 0; one layer per kind of hole), in case the teacher's software prefers a 2D file.
4. **Questions to ask the teacher** (study 11 §5.3): which file type they want, how much lead time they need, whether the team may help deburr and tap by hand.
5. **Before cutting:** caliper the aluminium and write the real thickness on the drawing (Q13). Also ask which taps and drills the shop has (a 1/4"-20 tap and a #7 drill).

## The bought parts
- **4 × M4 flat-head (countersunk) hex-socket screws, 12 mm long** (ISO 10642, stainless or steel). Buy at least 10 so there are spares. *Why 12 mm:* the plate is 6.35 mm thick and the screw's head sits 0.22 mm below the face, so 12 mm leaves 5.87 mm of screw going into the end cap's insert. An M4 insert is usually 5.7 mm long, so the screw uses all of it (1.4 times the screw's diameter, a good grip). **This length assumes** a 5.7 mm M4 heat-set insert with its top flush with the end cap's face; the final length is fixed when the end cap is designed. If the plate turns out to be 6 mm thick, the same screw still works (5.8 mm into the insert); if it is 8 mm thick, use 14 mm.
- **A 1/4"-20 UNC tap** (taper or plug, with a handle) and a **#7 drill (5.1 mm)**, if the school does not have them. The tap set already on the parts list covers it.
- *Optional:* a "3/8-inch female to 1/4-inch male" adapter screw (a few dollars) if the tripod we end up with has a 3/8"-16 stud (see the 3/8"-16 decision below).
- **On the end cap's side** (not part of this plate): 4 × M4 heat-set inserts on the 30 mm square.

## How it is used
- **First, hand pointing up (`STAND_POSE_FIRST`):** the forearm stands upright on the tripod head with the hand at the top. The plate carries the arm's weight straight down: about 7.8 N (0.8 kg) of push along the forearm. This is the easy case and the one the team designs and tests first.
- **Later, a tripod tilt head with the forearm horizontal:** now the plate also carries a twisting load of about 2.8 N·m (the arm's own weight 1.23 N·m plus a 0.5 kg bottle 1.55 N·m; study 10 §9). Over the 30 mm bolt square, that puts about 47 N on each upper M4 insert. The plate itself sees only about 9 MPa in bending (an estimate, see the report), against about 240 MPa yield: the plate is not the weak link, the printed end cap's inserts are.
- **Mounting:** the 4 M4 screws go in from the tripod side, through the plate, into the inserts in the end cap. The tripod head's own screw then threads into the middle hole from the tripod side.

## Choices and reasons
| Choice | Why |
|---|---|
| **A plain rectangle, 60 × 50 mm, R4 corners** (not shaped like the forearm's end) | The forearm's end face is 78.2 × 66.5 mm (outer, `FOREARM_STATIONS` at y −230), so the plate covers about 77 % of the width and 75 % of the thickness and never overhangs it: the worst gap from the plate's corner to the shell's inner outline is 4.5 mm, and 7.0 mm to the outer one. A rectangle is one straight cut in bar stock, has no tight curves, and the shape does not make the plate any stronger. The R4 corners (convex, so any radius machines fine) keep a sharp aluminium point off the hand and off the shell's inner corner. The plate is the right size: every bolt hole's centre is at least 10 mm from the plate's edge (2.2 × the hole diameter), and the plate is small enough to sit inside the forearm's end. |
| **6.35 mm (1/4 in) thick** | The common US plate size (`AL_STOCK_T[2]`); DEFAULT until the school's plate is calipered. Gives 5 turns of the 1/4"-20 thread through the whole plate (3.8 in the full-diameter part between the chamfers). |
| **M4 clearance Ø4.5** | The standard "medium" clearance for M4 (ISO 273). The 0.25 mm of play each side absorbs a small error in the printed end cap's insert positions. |
| **Countersink 90°, Ø9.4 at the face, 2.45 deep** | An M4 flat-head screw (ISO 10642, head Ø8.96 at most) sits 0.22 mm *below* the tripod face; a smaller head (DIN 7991-like, about Ø8.0) sits 0.70 below. The face stays flat. Ø9.4 is the head plus 0.44 of clearance; 3.9 mm of straight hole remains below the dish. |
| **1/4"-20 UNC through the centre, tap drill #7 = 5.105** | The camera-tripod thread. It is through the full thickness, with a 90° chamfer (Ø6.6) at both ends to protect the first thread. |
| **No 3/8"-16 hole** | It *would* fit: put 15 mm off-centre (45, 25 from the datum corner) the walls are 9.9 mm to the edge, 5.5 mm to a countersink and 6.9 mm to the 1/4"-20 hole, all well over the 1.5 mm limit. We left it out because (1) it would sit off the arm's own line, so the arm would hang from a point that isn't under it; (2) it gives only 4 turns of thread in this plate (the 1/4"-20 gets 5); (3) the shop teacher's first job should need one tap, not two; (4) a bought 3/8" female to 1/4" male adapter screw puts a 3/8" tripod stud on the 1/4"-20 hole; (5) we have not chosen a tripod yet (Q14), and study 10 only said "and/or". If the tripod has only a 3/8"-16 stud and no adapter, add the hole then (tap drill 5/16 in = 7.94 mm). |
| **0.3 × 45° edge break all round** | Sharp aluminium edges cut hands and can dent the end cap. The shop teacher does it by hand or with a chamfer tool when deburring (it is a note on the drawing; the DXF shows the plain outline). |
| **No inside corners** | The outline is a rectangle with convex corners and every hole is round, so the cutter radius (`CNC_MIN_INSIDE_R` = 1.6) never limits it. Rule 19f is met by being plain. |

## Sizes (all from `params/odin_params.py`, block "stand plate, Phase 3")
| What | Value |
|---|---|
| Plate | 60 × 50 × 6.35 mm, 6061-T6, R4 corners, mass 49.0 g (51.4 g before the holes) |
| Datum corner | the lower-left corner of the tripod face in the top view (the origin of the STEP and DXF) |
| M4 holes | Ø4.5 through, at (15, 10), (45, 10), (15, 40), (45, 40): a 30 × 30 square (`STAND_BOLT_SQUARE`) centred on the plate |
| Countersinks | 90°, Ø9.4 at the tripod face, 2.45 deep, on the M4 holes only |
| Tapped hole | 1/4"-20 UNC through, at (30, 25); tap drill Ø5.105 (#7); 90° chamfer Ø6.6 × 0.75 deep on both faces |
| Edge break | 0.3 × 45° on all edges (both faces, and the M4 holes on the end-cap face) |

The model's coordinates: x along the 60 mm side, y along the 50 mm side, z out of the tripod face (the plate fills z = −6.35 to 0). The plate is the same turned 180° or flipped left to right, so it needs no orientation mark; its 60 mm side lies across the forearm's width.

## Checks (`export/plate_report.txt`; every one passes)
| Check | Result |
|---|---|
| Valid solid, 60.000 × 50.000 × 6.350 | yes |
| Bolt square read back from the model | 30.000 × 30.000 = `STAND_BOLT_SQUARE`, centred on the plate |
| Walls (rule 19f, 1.5 mm; widest hole, edge break taken off) | smallest wall 5.00 mm (countersink rim to the plate's edge); rim to rim 20.60; rim to the tapped hole's chamfer 13.21; M4 hole to the edge on the end-cap face 7.45 |
| Inside corners | none (rule 19f met) |
| Heads flush or below the tripod face | 0.22 mm below for a max-size head (Ø8.96), 0.70 for a Ø8.0 head; screw-to-plate overlap 0.000 mm³ for both |
| Thread depth = thickness | tap-drill hole plus both chamfers span exactly 6.350 mm, open all the way through; 5.00 turns through the whole plate, 3.82 turns in the full-diameter part |
| Fit to the end face (study 10 §9) | plate corners are 4.51 mm inside the shell's inner outline (7.01 to the outer one); 9.10 mm spare each side across, 8.25 up and down |
| Mass | 49.0 g (6061, 2.70 g/cm³). It stays on the stand: not counted in the device's ~800 g |
| DXF read back | outline 0 to 60 × 0 to 50 with four R4 arcs; holes and countersinks at the same centres as the model |

## How the drawing was made
The build123d MCP's own instructions point to **draftwright** for drawings, but draftwright is not installed inside the MCP's sandbox (it raised "No module named draftwright"). Run on its own (`uv run --with draftwright`), draftwright 0.6 makes an automatic drawing from the STEP: it picked out the same features as we designed (4 × Ø4.5 through with a 90° Ø9.4 countersink, Ø5.105 through with C0.748 chamfers on both sides, 4 × R4, 16 × C0.3 edge breaks), which is a good independent check of the model. But its dimensions are hole spacings (30, 30, 25), not positions from one datum corner, and it cannot write the tap callout, the stock note or the notes the shop teacher needs. So the shipped drawing was made with **matplotlib** in `stand_plate_drawing.py`: it imports the model script and `params/`, so its numbers cannot drift from the model. Every hole position is an *ordinate dimension* (a number from the datum corner along a thin line). There is a top view, two section views, a hole table, six notes and the title block.

## Files
| File | What |
|---|---|
| `stand_plate_v1.py` | the build123d script: builds the plate, runs the checks, writes the STEP, DXF and report (`uv run --no-project --python 3.12 --with build123d python cad/stand_plate_v1/stand_plate_v1.py`). Importing it builds nothing |
| `stand_plate_drawing.py` | the drawing (`... --with build123d --with matplotlib python cad/stand_plate_v1/stand_plate_drawing.py`) |
| `export/stand_plate.step` | 3D model, for CAM and for Fusion (the main session uploads it) |
| `export/stand_plate.dxf` | flat outline and holes: layers OUTLINE, HOLE_M4_THRU, CSK_TRIPOD_FACE_D9.4, HOLE_TAP_DRILL_5.105, TAP_CHAMFER_D6.6, DATUM, NOTES |
| `export/stand_plate_drawing.pdf` / `.png` | the dimensioned drawing |
| `export/plate_report.txt` | every check, with numbers |
| `renders/` | three pictures used above |

If the stock is not 6.35 mm: set `AL_STOCK_T` / `STAND_PLATE_T` in `params/odin_params.py`, re-run both scripts, and re-send the new drawing. Plate thinner than about 4.5 mm would leave too little straight hole under the countersink; tell us first.

## What is not verified
- **Stock thickness (Q13).** 6.35 mm is the nominal 1/4 in size (DEFAULT). Caliper the school's plate. Also the alloy (6061-T6 assumed) and whether the shop has a 1/4"-20 tap and a #7 drill.
- **The end cap's insert positions.** The four inserts must be on the 30 mm square, centred in the end face (`STAND_BOLT_SQUARE`), with a top flush with the face and at least 5.7 mm long. The end cap is not designed yet. Its centre must stay clear to at least 6 mm deep (or hold the 1/4"-20 fallback insert there), so a tripod screw longer than the 6.35 mm plate has somewhere to go.
- **The countersink against the real screws.** 9.4 mm is sized from the ISO 10642 maximum head (Ø8.96, 2.48 tall). Cheap screws vary. Test-fit one: its head must not stand above the tripod face (note 3 on the drawing). The countersink can be deepened by up to 0.2 mm if one does.
- **The strength numbers** (about 9 MPa plate bending; the thread holding thousands of newtons) are estimates, not tests.
- **The tripod.** Which tripod or stand we use is still open (Q14); a 3/8"-16 stud would need the adapter described above.

## Terms
- **6061-T6:** a common, easy-to-machine aluminium alloy, heat-treated to "T6" (strong). The school's real alloy is still to check.
- **2.5D part:** a part made only from cuts straight down from one side (an outline and holes): no undercuts, no curved surfaces. The easiest kind of CNC (computer-controlled machine) job.
- **CAM:** the program that turns the model into the machine's cutter paths. The shop teacher does this step.
- **Countersink:** a cone-shaped dish round the top of a hole so a flat-head screw sits level with, or below, the surface.
- **Clearance hole:** a hole a little larger than the screw, so the screw slides through.
- **Tap, tap drill, tapped hole:** a tap is a hard threaded tool that cuts a thread inside a hole; the tap drill is the right-size hole to drill first (for 1/4"-20, a #7 drill, 5.105 mm); the result is a tapped hole.
- **1/4"-20 UNC:** the standard camera-tripod screw: 1/4 inch across, 20 turns per inch (1.27 mm per turn).
- **Datum corner and ordinate dimensions:** one corner is called zero, and every hole's position is given as a number from that corner along each direction.
- **Edge break / deburr:** taking the sharp edge off with a small 45° bevel (0.3 mm) or a file, and removing the thin ridge ("burr") a cutter leaves.
- **Heat-set insert:** a small brass thread pushed into a printed hole with a hot soldering iron; the end cap carries four of these (M4) for the plate's screws.
- **Flat-head (countersunk) screw:** a screw with a cone-shaped head that sits in a countersink.
- **STEP, DXF:** file types: STEP is a 3D model any CAD or CAM reads; DXF is a flat 2D drawing file.
