# Palm frame v1: the real palm frame

**Provisional (Phase 3).** The printable palm: the main **frame** that bolts to the forearm and holds the four knuckle blocks and the thumb base, the cradle ("seat") the thumb base sits in and the two screws that hold it, the tunnels and wire channels, and a variant of the index knuckle block. Every check was run with the real parts (finger_v2, knuckle_block_v1, thumb_v1) and passes, apart from the exceptions listed below. It has not been printed yet.

| Frame, palm side | Frame, back of the hand | Frame, thumb side | Frame in its print pose |
|---|---|---|---|
| ![palm](renders/frame_palm_side.png) | ![back](renders/frame_back.png) | ![thumb side](renders/frame_thumb_side.png) | ![print](renders/frame_print_pose.png) |

| Thumb base in its seat, with the two mount screws | Thumb base 18 mm along its way out | Hand, open, thumb opposed | Hand, pinch |
|---|---|---|---|
| ![seat](renders/module_in_seat_screws.png) | ![out](renders/module_18mm_out.png) | ![open](renders/hand_open_opposed.png) | ![pinch](renders/hand_pinch.png) |

| Index knuckle block (palm side) |
|---|
| ![index block](renders/index_block_palm_side.png) |

(The two mount screws in the seat picture are drawn for the picture only; they are not part of the exported files. The thumb-base picture shows the thumb opposed.)

## Progress log (for resuming)
- **Job L1 (2026-11-28), done:**
  - **Wrist-face chamfer:** a 0.4 mm × 45° chamfer round the wrist face's outer edge (`EF_CHAMFER` in `params/`, shared with the forearm collar), so the squashed first layers of the standing print don't stand proud at the joint. It is built as an exact cut (`wrist_face_chamfer()`), before any hole, so no hole, tunnel or the harness slot is touched (the nearest, the wrist inserts, keep about 3.6 mm to it). The collar's chamfer was rebuilt the same way: OCC's own chamfer had come out 0.09–0.53 mm deep round the outline on both parts. The two outlines now meet within 0.020 mm at the joint line (the wrist end's check 2).
  - **The "thin wall 0.03 mm" flag is located:** it is not a wall (see "Accepted exceptions" 5).
  - Full re-run: every check unchanged; frame 123.67 cm³ (−0.015), still 69.6 g. Renders unchanged (the chamfer is too small to see).
- **Done (2026-11-25):**
  - Frame, index block variant and every check built and run in full (≈ 4.5 min): `export/frame_report.txt`. Exports: `frame.step`, `frame_print.stl`, `knuckle_block_index.step`, `knuckle_block_index_print.stl`, the two whole-hand assemblies and `hand_parts.json`.
  - The index block's second screw (an M2 on the thumb side) is built and its holding check passes (worst case M3 77 N, M2 46 N).
  - Mass: frame 69.6 g; printed palm 115 g; the whole hand 219 g and the whole device 802 g (≤ 1000 g target).
- **Next:**
  1. Print the coupon rows for the screw pilots (row F) and heat-set inserts (row G) first: every hole size here is a default until then.
  2. Print the frame standing and one index block on its back; check the insert holes, the dowel holes, the sheath tunnels (does a 2 × 4 mm sheath slide in by hand?) and the Hall channel (does a pull wire go through?).
  3. Fit the thumb base, take it out and put it back along its removal path with the hand assembled.
  4. If a hole size changes, change it in `params/` and re-run the script; the full run rewrites the exports and the report.
- **Open numbers:** the unverified list at the end.

## In plain terms
The palm is one big printed piece, the **frame**. At the wrist end it is the same size as the forearm (62.5 × 43.3 mm) and it tapers to a 26 mm thick palm, like a real hand. It does five jobs:

1. It bolts to the forearm with four M3 screws and two dowels.
2. Each of the four fingers hangs on its own small **knuckle block**, and each block is screwed onto a ledge ("shelf") at the front of the frame.
3. The thumb's base (the **thenar module**) lies in a cradle on the thumb side. Two screws hold it, and it can be lifted out sideways without taking the hand apart.
4. Five curved tunnels guide the five tendon tubes (sheaths) from the wrist to the four knuckle blocks and to the thumb.
5. A wire channel (the **gallery**) carries the sensor wires from a slot at the wrist to each knuckle block and to the thumb base.

The frame prints **standing on its wrist face**, so it needs no support material. Plastic parts and tunnels were checked on the computer for wall thickness, for fingers and thumb touching the palm in any pose, and for print overhangs.

## Terms
- **Frame:** the main palm piece described above. **Wrist face:** its flat end that meets the forearm.
- **Knuckle block:** the small printed piece that carries one finger's knuckle hinge (see `cad/knuckle_block_v1/README.md`). **Shelf:** the ledge under each block's back, where the block's screws go in.
- **Thenar module:** the thumb's base, printed in two halves that close round the swinging thumb part (see `cad/thumb_v1/README.md`). **Seat** or **cradle:** the shaped cut-out in the frame that it lies in.
- **Ear:** a small flat tab on the outside of each half of the module. A mount screw goes through it.
- **Heat-set insert:** a small brass sleeve with a thread inside. It is pushed into a printed hole with a hot soldering iron and melts into it, so the plastic gets a strong metal thread.
- **Self-tapping screw / pilot hole:** a screw that cuts its own thread into a plain printed hole (the pilot) a little narrower than the screw.
- **Counterbore:** a wider, shallow part of a hole that lets a screw head sit below the surface.
- **Sheath / tunnel:** the 2 × 4 mm PTFE tube the tendon slides in, and the curved hole in the frame it sits in. The sheath's two ends rest against stops, so the tube takes the push and the tendon the pull (like a bicycle brake cable).
- **Gallery:** the frame's channel for wires. A **port** is the gallery's end at a knuckle block. The **Hall channel** is the thin branch that takes the thumb's magnetic-sensor (A3144 Hall switch) wires.
- **Tether:** the thumb's tendon and wires. When the module is lifted out, they still connect it to the rest of the hand.
- **Free tendon:** the 12 mm of bare tendon between the end of the thumb's sheath (in the frame) and the first small pulley in the module.
- **Hub clearance:** the 0.6 mm gap the frame leaves round the swinging part of the thumb so that it never rubs. **Service loop:** spare wire length, kept as a loop, for the thumb pad's sensor wires.
- **Teardrop hole:** a round hole with a pointed top (45°), so it prints lying horizontal without support.
- **Elephant foot:** the first printed layers squash outward a little, so a part's bottom edge stands proud. A small chamfer on that edge takes it up.
- **Rule 30 (design rule):** every tunnel and channel keeps a wall of at least 1.6 mm (`MIN_WALL`) of plastic round it.
- **psi:** an angle round the thumb's swing axis (0 = toward the palm face, 90 = toward the thumb side).
- **PETG, X1E:** the plastic and the printer (Bambu X1E) used for all structural parts.

## What it connects to
- **Knuckle blocks (4):** each block sits on its shelf from the palm side. The middle, ring and little blocks take two M3 screws into two inserts in the block. The **index block takes one M3 and one M2** (see "The index block" below), because the thumb's swing space cuts away its thumb-side insert.
- **Thenar module:** lies in the seat, held by 2 × M3 × 10 socket-head screws with washers through its two ears into two M3 inserts in the frame (see "The mount").
- **Forearm (wrist face):** 4 × M3 screws from the forearm's service bay into 4 inserts in the wrist face, two Ø3 dowels (`WRIST_DOWELS`) and a harness slot for the 12-wire flat cable (`WRIST_HARNESS_SLOT`). Positions are in `params/odin_params.py`. The face's outer edge has a 0.4 mm × 45° chamfer against the elephant foot (`EF_CHAMFER`); the collar has the same one, so the joint shows a small even V-groove.
- **Sheaths:** 5 tunnels run from the wrist face to the four block sockets and to a stop face in the frame for the thumb. Their routes come from `research/calcs/tendon_routes.py`.

## The mount
- The module lies in a cradle that wraps its little-finger side. It lifts out **sideways, out of the thumb edge of the palm, tilted slightly toward the wrist and the back of the hand** (`THENAR_REMOVAL_PSI` 102°, hand direction (−0.94, −0.27, +0.19)).
- **One ear on each half.** Ear a (half A) is on the palm side, behind the module's rear face; its insert sits in a small pad on the frame's tapered thumb face. Ear b (half B) is on the back-of-hand side near the module's face. The two screws sit about 36 mm apart, diagonally, so the cradle and screws together stop the module rocking in any direction.
- **Screws:** M3 × 10 socket-head, heads out on the thumb side, with a Ø7 M3 washer under each head. They pull the module along psi −65°, into the middle of the cradle.
- **The seat has no sloped roof.** The layout model had a 45° roof over the module's round part so that the seat would print. In the real frame the swing axis is 33.5° from the print's vertical, so the seat's wall is already 56.5° from horizontal and needs none. The roof's empty space is exactly where ear b's insert must go. **Don't add the roof back.**
- **Strength (hand calculations, E):** a 20 N knock at the thumb tip rocks the module about the cradle's rear edge, which puts at most 106 N on one screw. An M3 screw takes about 3000 N, an insert about 400–1000 N (estimate), so the margin is at least 3.8. Ear bending ≤ 22 MPa as a short peak (PETG ≈ 45 MPa along its layers). The tendon's 40 N burst pushes the module into the frame's rear wall at 0.18 MPa.
- **Do not tighten hard.** PETG under a screw head relaxes. Snug is enough (washer plus ≤ 147 N preload keeps the head's pressure under 5 MPa). Re-check after a week.

## The index block
The thumb swings through the space beside the index knuckle block and takes about 29 mm³ out of it. That cut opens the block's thumb-side insert hole, so the index block has **no insert on the thumb side** (the hole is filled in) and the frame's index shelf has no screw hole there.

- **Screw 1: M3 at its remaining insert** (block coordinates (+6, −23)), as on the other blocks.
- **Screw 2: an M2 × 6 socket-head screw** at block (−4.5, −18.0) (`INDEX_BLOCK_SCREW2`, PROVISIONAL), from the palm face through a Ø2.4 hole and a Ø4.2 × 2.2 counterbore in the shelf, self-tapping into a Ø1.6 pilot 6 mm deep in the block.
- The block also rests on the shelf's top, against the frame's front step and against the shelf's notch step, so the two screws mostly hold it down and the faces take the sideways loads.
- Holding check (rigid-block statics, no friction counted), index finger straight and bent 45/45; knocks of 20 N toward the thumb and toward the middle finger, a 15 N push on the pad toward the back of the hand, and the 40 N tendon burst: **worst case 77 N on the M3 (limit 100) and 46 N on the M2 (limit 60)**, a 20 N knock toward the thumb on the bent finger. Every loaded face is at least 18 mm wide.
- The other three blocks are `knuckle_block_v1` unchanged.

## Wires
- **Gallery:** a Ø4 teardrop channel from the wrist harness slot along the little-finger side to a hub, then to each block's wire port. Each port branch narrows to Ø3 over its last 3 mm (a 45° neck) so its wall stays at least 1.6 mm from the outside; the block's own port is Ø2.5, so a wire still passes.
- **Hall channel:** a Ø2.5 teardrop channel from the module's wire groove at its rear face, back past ear a's pad, over the free tendon and the index tunnel, into the gallery's thumb end. Thread the wires with a pull wire from the harness slot. Only its first leg opens into the seat, on purpose.
- **Service loop room:** the hub clearance is 3.5 mm wider on the thumb's open side (`HUB_SERVICE_LOOP`), so a loop of the thumb pad's wires can lie round the hub. It is a reservation: the real sensor's tail size is not known yet.
- **Free tendon:** the hole where the free tendon leaves the frame has a 0.5 mm × 45° chamfer so a bent tendon doesn't catch a sharp edge when the module is out for service.

## How to print
**Frame**, on the X1E: PETG, 0.4 nozzle, 0.2 mm layers, 4 walls, about 15 % infill (the mass calculation assumes a factor of 0.45 of solid, an estimate). **Standing on its wrist face** (the STL `export/frame_print.stl` is already in that pose: the print is 77.0 mm tall with a 77.7 × 43.1 mm footprint; what touches the bed is the 62.5 × 43.3 wrist face less its 0.4 mm chamfer). **No supports.** It fits the X1E's 256 mm cube.
- **The 0.4 mm chamfer round the bed edge is deliberate** (elephant foot). Leave the slicer's elephant-foot compensation as the coupon was printed. If a ridge still shows, scrape it off so the frame sits flush on the collar.
- **Heat-set inserts (6 in the frame):** 4 at the wrist face and 2 for the thenar mount. The 4 wrist holes (Ø4.0 × 5.5, default until coupon row G) stand vertical in the print, so they print round. The 2 mount holes lie horizontal, so they are flat-topped teardrops. Press the inserts in flush.
- **Dowel holes:** two Ø3.0 × 7 mm holes in the wrist face (vertical, so round). Drill or ream them to 3.0 mm if the print is tight (the dowels are a press fit; coupon).
- **Sheath tunnels** are Ø4.4 (a 4.0 mm sheath plus 0.4 mm). Check a sheath slides in by hand. If it binds, run a 4.5 mm drill through (unverified).
- **Nothing else needs drilling or tapping.** The shelf holes are clearance holes; the M2 pilot is cut by the screw itself.

**Index knuckle block variant** (`export/knuckle_block_index_print.stl`): **on its back**, as the plain block: PETG, same settings, no supports. Press one M3 insert into its single insert hole. Don't drill the M2 pilot: the screw cuts its own thread. Drill the dowel's teardrop hole round to 3.0 (as the other blocks).

**Other blocks:** print `cad/knuckle_block_v1` three times (middle, ring, little) with two inserts each.

## Bought parts (per hand, for the frame and mounts)
| Part | Number | Notes |
|---|---|---|
| M3 × 5 heat-set inserts | 6 in the frame (4 wrist + 2 thumb mount), 7 in the blocks (2 each in the middle, ring and little, 1 in the index) | already on the parts list; spares |
| M3 × 10 socket-head screws | 2 | thumb mount (heads on the thumb side) |
| M3 flat washers (Ø7) | 2 | under those heads |
| M2 × 6 socket-head screw | 1 | the index block's second screw |
| M3 screws for the blocks | 7 | socket-head; **length not final**: through the shelf (1.7 mm of it under the counterbore) into a 5 mm insert, so M3 × 6 gives about 4.3 mm of thread in the insert (calculated, E; M3 × 8 would reach the hole's bottom) |
| M3 screws for the wrist | 4 | from the forearm side |
| Ø3 dowels | 2 | wrist, `WRIST_DOWELS` |

## Assembly order
1. **Inserts.** Press the 4 wrist inserts and the 2 thumb-mount inserts into the frame (soldering iron at the insert maker's PETG temperature), and the block inserts into each block.
2. **Blocks.** Put each finger on its block (pin through the fork, as in `cad/finger_v2/README.md`). Lay each block on its shelf from the palm side and screw it down: 2 × M3 for the middle, ring and little blocks; the index block takes 1 × M3 and the M2 × 6.
3. **Sheaths and wires.** Slide each sheath in from the wrist face until it stops (on the block socket's floor, or the thumb's stop face). Thread the wire loom from the harness slot into the gallery and each block's port. Thread the thumb pad's wires and the Hall switch's wires.
4. **Thenar module.** Assemble the module, carrier and thumb as in `cad/thumb_v1/README.md` (steps 1–4). Lay the module into its cradle from the thumb side, with its tendon through the free-tendon hole and its lead wires into the Hall channel. Fit the two M3 × 10 screws with washers, snug. Set the opposed stop and the lock pin as in the thumb README.
5. **Wrist.** Offer the hand to the forearm: dowels first, then the 4 × M3 screws from the service bay, with the harness through its slot. Re-hook the tendons to their couplers in the forearm bay.

## Thumb service (taking the module out with the hand assembled)
1. In the forearm bay, unpin the thumb tendon's coupler so the tendon goes slack.
2. Undo the two M3 screws with a 2.5 mm hex key from the thumb side. Both are in reach with the hand assembled (checked in CAD).
3. Lift the module out sideways, tilted slightly toward the wrist and the back of the hand, 25 mm or more. The thumb tendon and the Hall wires stay attached (the tether). The tendon just bends out of its hole in the frame.
4. To put it back, reverse. Check that the tendon didn't kink on the hole's chamfer.

The opposed stop's set screw (1.5 mm hex key), its lock nut (5.5 mm driver) and the lock pin stay reachable with the module in place.

**Full separation:** to take the module off the hand completely you must cut and re-crimp the tendon's loop where it joins the coupler (the tendon's end is crimped, D-032), and unplug or unsolder the Hall wires. Plan a re-crimp whenever the thumb base itself needs repair.

## Checks (CAD, 2026-11-25; every number is in `export/frame_report.txt`)
| Check | Result |
|---|---|
| Frame | one valid solid; 77.7 × 77.0 × 43.1 mm (the 43.3 wrist face less its chamfer); fits the X1E standing |
| Index block variant | one valid solid; 10 520 mm³ (29.1 mm³ less than the plain block); smallest wall from any block feature to the thumb's cut 3.17 mm |
| Fingers (finger_v2 on knuckle_block_v1; index on its variant) | 0–90° at both joints (15° steps) against own block, neighbouring blocks, frame and module: **0.000 mm³**; fist at 90/85 clear (the fingers touch the palm face first at 90/88) |
| Thumb (thumb_v1's real parts) | both stops (opposed ±2°), knuckle −2…60°, tip joint 0…80°: **0.000 mm³**; swung stop to stop in 27 steps: 0.000 mm³; pinch and tripod: no contact; key grip: the known 0.2 mm³ tip-on-index contact (the grip itself) |
| Module in the seat | both halves vs frame: **0.000 mm³** |
| Removal path | module + carrier + thumb (open, opposed), 25 mm along psi 102° in 0.5 mm steps, against the frame and the index and middle blocks: **0.000 mm³** |
| Tool lines | both mount screws (head and a 2.5 mm key plus hand), stop screw key, stop nut driver, lock pin: all clear at both thumb stops |
| Insert walls (≥ 1.6) | thumb mount a: outside 2.10, tunnels 4.13, seat 2.09; b: outside 2.26, tunnels 8.11, gallery 2.36, seat 1.80 |
| Rule 30 | every tunnel and gallery branch + 1.6 mm against the seat, ear pockets, inserts, shelf holes and the thumb's clearance cut: 0.00 mm³, except the accepted index tunnel exception below |
| Wall to the outside | sheath tunnels: 0.0 mm³ of wall zone outside; gallery: trunk 1.71, index 2.00, middle 1.88, ring 1.95, little 2.00, thumb 2.15, Hall 2.40; port ends (last 3 mm): 2.74, 1.91, 1.94, 1.77 |
| Wall between channels | smallest 2.02 mm (index sheath to thumb sheath) |
| Index block holding | worst M3 77 N (limit 100), M2 46 N (limit 60); all loaded faces ≥ 18 mm wide |
| Mount loads (hand calculation, E) | ≤ 106 N per screw at a 20 N tip knock; insert pull-out margin ≥ 3.8; ear bending ≤ 22 MPa; head pressure 5 MPa up to 147 N preload; module rear wall 0.18 MPa at 40 N |
| Thumb sheath stop face | 4.24 MPa at 40 N (limit 5.0) |
| Wrist screws (study 12 §7) | 15 N per upper screw (18 N with the hand's own weight); insert margin ≥ 22 |
| Printability (`analyze_printability`) | frame standing (2026-11-28): 21 findings, none needing support: the 15 listed under exceptions 5 and 2, plus 6 at the wrist face's chamfer (exception 7). Its "thin wall 0.03 mm" is a sampling artefact (exception 5); scanning the faces near it finds no wall under 2.0 mm. Index block on its back: the plain block's 16.3 mm² flat ceiling and 0.075 mm step plus tiny slivers |
| Mass | frame 69.6 g; four blocks 36.9 g; module, carrier and spigot 8.6 g; printed palm **115 g** (study 12: 116 g); the hand's printed parts 166 g |
| Thumb geometry (`thumb_kinematics.py --check`) | +0.010 PASS |

Whole-hand mass from `research/calcs/phase2_checks.py`: **hand ≈ 219 g, whole device ≈ 802 g** (target ≤ 1000 g), centre of mass 69 mm in front of the wrist for the hand alone.

## Accepted exceptions
1. **Index sheath tunnel, wall to the thumb's hub clearance: 1.05 mm** at its thinnest (1.58 mm³ of the 1.6 mm wall zone, a patch about 1.0 × 3.1 × 3.3 mm, near (−32.4, 53.4, −5.2)). Only the 0.6 mm clearance round the thumb's hub makes it thin (the hub itself would leave 1.65 mm). The wall is on the outside of the sheath's bend, where a sheath puts almost no sideways load: the tendon pulls inward and the sheath pushes outward, and the two cancel.
2. **Thumb sheath stop face: a flat face 42° from horizontal** (13.7 mm²), 3° short of the 45° print rule. The sheath's square end needs a face square to it; any cone or chamfer would face down more steeply. Stress 4.24 MPa at 40 N against the 5 MPa limit. Printed in 0.2 mm layers it is a 0.22 mm step per layer.
3. **Index block's second screw (M2): head counterbore 0.85 mm from the thumb's clearance cut** (the guide was 1.0) and 1.10 mm from the shelf's front edge. The cut already includes its 0.6 mm clearance, so the thumb's real parts are 1.45 mm away. No other position met both limits.
4. **thumb_v1's own thin walls** (module bores to the flat trim 0.90, 0.94 and 1.19 mm; carrier pegs 1.2–1.5 mm), documented in `cad/thumb_v1/README.md`; none of them carries load.
5. **Frame print leftovers**, each small: the insert teardrop caps (4.7 + 4.8 mm² at 9.1° from horizontal, 1 mm bridges) and their screw-tail caps (1.3 + 1.3 mm²); seat remnants 0.9 + 0.4 mm² at 33.5°; the 3–4 mm bridges at tunnel and gallery joints; and the **"thin wall 0.03 mm" flag** (the layout model shows it too). That flag is not a wall: augura tests each face from its middle point, and for the harness slot's back-of-hand wall (z 17.75, y 0–8) that point (0, 4.0, 17.75) falls in the opening the gallery's Ø4 trunk cuts through the 3.5 mm slot's wall (x −0.5 … +1, y 3–4). So it measures 0.03 mm of air from there up to the trunk's surface. The slot's palm-side wall gives a 0.10 the same way. Scanning points that really lie on those two walls gives 2.02 and 5.56 mm. Where the trunk breaks through, the edge is obtuse (close to flat), so there is no thin lip. The next smaller readings are not walls either. The 0.075 is a sharp edge (32–50°, 6.8 mm long) where the seat opens through the palm's rounded thumb-side corner at about (−35, 39, −12.5); it carries nothing, and the slicer rounds it off. The others are sample points next to edges. **Index block:** sliver faces of 0.01–0.2 mm² where the thumb's cut grazes the underside (the slicer drops them).
6. **Key grip:** the thumb's tip touches the index's first link by 0.2 mm³ (the grip itself; the same contact appears with the earlier thumb rig's links).
7. **Elephant-foot chamfer overhang warnings** (6 faces at the bed edge): the 0.4 mm chamfer faces 39.4° from horizontal on the two wide sides (they flare 12.3° outward going up), 43.7° at the four corners and 53° on the palm and back faces. Deliberate, two layers tall, as on the collar.

## What is unverified
- **Every hole size is a default** (`SCREW_PILOT`, `SCREW_CLEAR`, `INSERT_HOLE`, `CSK_HEAD_D`) until the print-tolerance coupon rows F and G are measured. If the insert hole must be bigger than 4.0 mm, the wall between a block's insert and its side face (exactly 1.6 mm) drops below the rule.
- **A heat-set insert in a horizontal teardrop hole.** The insert melts into the round part and the pointed cap is only a 1 mm bridge. Check that the six inserts grip (a pull test with a screw and a spring scale).
- **Insert pull-out (400–1000 N) and the module screw loads** are estimates from the literature and hand calculations. The holding checks are rigid-block statics with no friction counted.
- **The M2 self-tapping in PETG** (about 150–300 N pull-out, an estimate until coupon row F) and the M2's shear: 47 MPa bearing on 2.6 mm² of the shelf hole at its worst (a short peak, 20 N knock toward the middle finger).
- **Fastener lengths** (M3 × 6 for the blocks, M3 × 10 for the mount, M2 × 6): lengths are calculated, not tried.
- **The Ø3 neck of the gallery's ports and the Hall channel's wire fit.** Three A3144 leads in Ø2.5 should be loose but have not been threaded. The A3144's leads and the thumb pad's service loop depend on the real sensor sizes (the pad's tail size is unknown).
- **The module's way out** is a CAD sweep, not a hand test. The tendon bending 65° over the hole's chamfer when the module is out has no load on it but has not been tried.
- **PETG screw-head relaxation** under the mount screws (re-tighten after a week).
- **Print behaviour of the leftovers above** until the slicer preview and the first print.
- **The chamfer size** (0.4 mm) is a default until the coupon's first layer is measured; change `EF_CHAMFER` in params and re-run this script and the wrist end's.

## Needs a decision
- **Thin lips beside the shelf screws' head counterbores** (found while pinning the 0.03 flag; the layout model has them too). Each Ø6 × 1.8 head counterbore sits 6 mm from its block's centre, so it leaves a **0.60 mm** wall to the shelf's side face. The shelves are 19.2 mm wide at a 19.5 mm pitch, so there is a 0.3 mm air gap between neighbouring shelves. This affects all 7 M3 counterbores. The little finger's outer one leaves **0.17 mm** to the frame's rounded palm corner, where it nearly breaks through. The lips carry no load: the head bears on the counterbore's floor. Options:
  1. Accept them. The slicer prints 0.6 mm as one thin line and drops the 0.17 mm skin, so that counterbore opens a little at the corner.
  2. Open each lip: run the counterbore out through the shelf's side as a U-slot. No thin wall is left, and the head still sits on the full floor.
  3. Shrink the counterbore to Ø5.8: the lip becomes 0.7 mm, still under the rule, and the head clearance becomes 0.15 mm a side.

  Recommendation: 1, or 2 if the first print shows ragged lips.
- **Mass** uses estimated infill factors (E).

## Files
| File | What |
|---|---|
| `palm_frame_v1.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/palm_frame_v1/palm_frame_v1.py [--quick]` (full run ≈ 4.5 min; `--quick` uses 1 mm removal steps and skips the thumb grids and the assemblies; `--b1` runs the build, exports, wire/printing checks, the holding check, insert walls and rule 30, ≈ 100 s; `--hold` the build and the holding check only, ≈ 65 s; `--poses` also writes the other grip-pose assemblies, which are not kept in git). Importing it builds nothing. It imports `thumb_v1` and `palm_layout_v0` (the layout model, for the shared frame shape) and reads every shared size from `params/odin_params.py`. |
| `export/frame.step`, `frame_print.stl` | The frame in the hand frame / standing on its wrist face. |
| `export/knuckle_block_index.step`, `knuckle_block_index_print.stl` | The index knuckle block variant, in the block's frame / on its back. |
| `export/assembly_open_opp.step`, `assembly_pinch.step` | The whole hand (frame, 4 blocks, thenar module halves, carrier, spigot, pulley, thumb and finger links, sheaths; no screws), open with the thumb opposed and in the pinch pose. ≈ 7.7 MB each. |
| `export/hand_parts.json` | Volume, centre, material and infill of every printed hand part (the real ones), read by `research/calcs/phase2_checks.py`. |
| `export/frame_report.txt` | Every check. |
| `renders/` | The pictures above: `frame_palm_side`, `frame_back`, `frame_thumb_side`, `frame_print_pose`, `module_in_seat_screws`, `module_18mm_out`, `hand_open_opposed`, `hand_pinch`, `index_block_palm_side`. |
