# Thumb v1: the real thumb base and thumb

**Provisional (Phase 3).** The printable thumb: the thumb base that bolts into the palm (the *thenar module*, two halves), the *carrier* the thumb hangs on (two printed pieces), a free *pulley* on the thumb's knuckle pin, and the thumb's two links. It turns study 12's envelopes (`cad/palm_layout_v0`) into real parts. The real palm frame round them, with the cradle the module lies in and the screws that hold it, is `cad/palm_frame_v1`.

## Progress log (for resuming)
- 2026-11-24: all parts built and checked (`export/thumb_report.txt`); palm_layout_v0 reads the new params and passes; renders done.
- 2026-11-25: the module's mount was designed with the real frame (`cad/palm_frame_v1`): one ear per half, 2 × M3 × 10 screws with washers into M3 inserts in the frame (params "palm frame, Phase 3"). The module has the two ears and their screw holes; join screw 0 sits at t −15.0 (its driver line clears ear b); the Hall wire groove's cut is kept inside R 12.5 (it would notch ear a's root). The thumb-against-frame checks live in palm_frame_v1 (all pass); this script keeps its own motion checks. The renders that show the module (`module_halves_open`, `frame_opposed`, `frame_lateral_key`, `print_poses`) are drawn from the current exports, with the ears and palm_frame_v1's frame.
- **Next:** print the module and test the mount: fit it in the frame, lift it out along its removal path with the hand assembled, and check the click-stops and the ears under a 20 N sideways knock (palm_frame_v1 README, "What is unverified").

| Knuckle cut through the tendon plane | Carrier, hub side | Carrier, fork side | Module halves, inside faces |
|---|---|---|---|
| ![section](renders/knuckle_section_tendon_plane.png) | ![hub](renders/carrier_hub_side.png) | ![fork](renders/carrier_fork_side.png) | ![halves](renders/module_halves_open.png) |

| In the palm frame, opposed | In the palm frame, lateral (key) | Print poses |
|---|---|---|
| ![opp](renders/frame_opposed.png) | ![lat](renders/frame_lateral_key.png) | ![print](renders/print_poses.png) |

## In plain terms
The thumb swings between two positions (lateral, beside the index, and opposed, facing the fingers) on a short axle, and bends at two joints (the knuckle and the tip joint). One tendon bends both joints.

- The **thenar module** is the thumb's base. It is printed as two halves that close round the swinging part like a clam shell. Each half has a small flat tab (an **ear**) beside it. Two M3 screws go through the ears into the palm frame, so the module is held in its cradle and can still be lifted out sideways, toward the thumb side, without taking the hand apart. Inside it, the tendon runs over a small ball bearing (idler 1) onto the swing axis.
- The **carrier** turns in the module on a short shaft (the *spigot*). A partial ring on the spigot (the *collar*) sits in a groove inside the module so the carrier can't pull out. A small block on the carrier's back face (the *stop tab*) runs in a curved groove in the module's face: the groove's printed end stops the thumb at lateral, and an adjustable screw stops it at opposed. A spring-loaded ball (the *ball plunger*) clicks into a notch at each position and holds the thumb there. A magnet and a sensor tell the electronics which position the thumb is in.
- At the knuckle the tendon winds round a free **pulley** on the knuckle pin, so it always pulls 7.5 mm from the pin (the same lever as a finger), and it doesn't rub on plastic as the tip joint moves.
- **Elastic cords** on the back of the thumb straighten each joint again; a tiny screw sets where the tip joint rests.

## Terms
- **MCP / IP:** the thumb's knuckle joint / its tip joint. **Lateral / opposed:** the thumb's two swing positions.
- **Swing axis, t, psi:** the axis the carrier turns on; *t* is the distance along it from the pivot point (negative = into the palm); *psi* is the angle round it (0 = toward the palm face, 90 = toward the thumb side), measured at the opposed position.
- **Ear / mount screw:** the tab on each module half, and the M3 × 10 socket-head screw (with a washer) that passes through it into a heat-set insert in the frame. **Removal direction:** the way the module lifts out of the frame, along psi 102° (out of the thumb edge of the palm, tilted slightly toward the wrist and the back of the hand).
- **Split plane:** the plane the module is cut along into its two halves (it holds the swing axis and the tendon's path to idler 1). Each half prints lying on it.
- **Spigot / socket / collar:** the carrier's shaft, the hole in the module it turns in, and the partial ring on the shaft that is trapped in a groove so the carrier can't come out.
- **Stop tab / arc groove:** the block on the carrier's back face and the curved slot in the module's face it moves in; the slot's two ends are the hard stops.
- **Set screw:** a headless screw turned with a hex key; its tip is a stop face. A **lock nut** on it stops it turning by itself.
- **Ball plunger:** a threaded tube with a spring-loaded ball at its tip; the ball clicks into a V-shaped notch.
- **Hall switch (A3144):** a small sensor that switches on when a magnet is close.
- **G0, bell mouth:** where the tendon leaves the swing axis; a printed trumpet shape there, with the PTFE liner's end spread onto it, gives the tendon a smooth curve to turn on.
- **Heel stop:** the back of a link's tongue that rests against its fork's slot wall, so the joint can't bend backwards more than ≈ 2°.
- **Teardrop hole:** a round hole with a pointed top so it prints without supports.

## Parts and how to print them
All PETG on the X1E, 0.4 nozzle, 0.2 layers, 4 walls, 40 % gyroid, no supports, except the pulley (PC). STLs are in `export/` in their print pose (`*_print.stl`); the `*.step` files are in the hand frame (opposed, knuckle and tip straight).

| Part | Print pose | Notes |
|---|---|---|
| `thenar_module_a`, `thenar_module_b` | each lying on its split face | Every bore is an open half-groove. Each half has one ear with a Ø3.4 screw hole (the ears print on the split face without support). Drill the Ø3 axle hole and the Ø2 peg hole round; tap the plunger hole M4 (3.3 drill) from the rear |
| `carrier` | on its flat back face (the glued joint), knuckle up | Drill the Ø3 pin hole through both lugs to 3.0 (press fit) |
| `carrier_spigot` | standing on its flange's joint face, spigot up | The stop tab, magnet pocket, partial collar and notches all face up |
| `thumb_pulley` | flat | **PC**: its bore takes up to ≈ 9 MPa at the 40 N burst (PETG creeps above 5). Drill the bore to 3.2 |
| `thumb_proximal`, `thumb_distal` | on their backs, as finger_v2 | Drill the pin holes as finger_v2 (3.2 running in the tongues, 3.0 pressed in the lugs) |

## Bought parts (per thumb)
| Part | Size | Where |
|---|---|---|
| 683ZZ ball bearing | 3 × 7 × 3 | idler 1 (already on the parts list) |
| Steel dowels | Ø3 × 8 (idler axle), Ø3 × 18 or 15.2 (MCP pin), Ø3 × 16 (IP pin, as finger_v2's PIP pin: the proximal's IP lugs are 15.2 mm across, measured in `export/thumb_proximal.step`, so the pin stands 0.4 mm proud each side), Ø2 × 3.5 × 2 (flange pegs), Ø2 × 5 (module peg), Ø2 × 12 (lock pin) | Ø2 dowels: the coupler stock |
| M4 ball plunger, heavy | M4 × 0.7, ≈ 10 long, 2.5 ball, 12–22 N (e.g. TE-Co 69322) | **new purchase** |
| M3 cup-point set screw + M3 nut | M3 × 12 | opposed stop, **new purchase** |
| M2 cup-point set screw | M2 × 3 (M2 × 4 also fits) | IP rest stop, **new purchase** |
| M2 countersunk screws | 3 × M2 × 6 (cord clamps: MCP and IP clamps on the proximal, IP clamp on the distal), 2 × M2 × 12 (joining the module halves) | |
| M3 socket-head cap screws + M3 washers | 2 × M3 × 10 (module into the frame, one through each ear) | the inserts they screw into are in the frame |
| A3144 Hall switch | TO-92UA | opposed-stop sensor |
| N35 disc magnet | Ø3 × 2, axial | in the carrier |
| 1 × 2 PTFE tube | ≈ 8 mm (spigot liner, end flared onto the bell) + 3 mm (proximal liner) | |
| Elastic cord | 1.0 (MCP), 2 strands (IP) | as finger_v2 |

## Assembly order
1. **Links:** fit the proximal's tongue (two cheeks) and the **pulley between the cheeks** into the carrier's fork; press the Ø3 MCP pin through both lugs, the cheeks and the pulley. Fit the distal on the proximal with its pin. Each pin goes in from outside the lugs at this step.
2. **Tendon:** push the 1 × 2 liner into the spigot's bore and flare its end onto the bell mouth (warm cone or 4 slits). Thread the tendon from the tip anchor, through the proximal's channel, round the pulley's groove, through the carrier's slot and down the spigot's liner.
3. **Carrier pieces:** glue the spigot piece onto the carrier's back face with the two Ø2 × 3.5 pegs (epoxy). Before gluing the magnet, hold it to the A3144 wired up: the switch turns on only when a south pole faces its printed (marked) face. Glue the magnet into its pocket with that face out, and check again that it switches at the opposed stop once the module is closed. The tendon already runs through both pieces.
4. **Module:** press the Ø3 × 8 axle and the bearing into half A (long end in A); press the Ø2 × 5 peg into half A. Screw the ball plunger into half A's rear hole until its ball stands 0.2 mm into the collar groove. Fit the A3144 into its pocket in half A's face (leads out through the slot). Lay the carrier's collar in half A's groove (the collar only fits in the groove's arc; any swing angle between the stops), lead the tendon over the bearing and out of the rear channel, and close half B. Fit the 2 × M2 × 12 joining screws from half B.
5. **Into the frame** (`cad/palm_frame_v1`): lay the module into its cradle from the thumb side, with the tendon through the frame's free-tendon hole and the Hall wires into the frame's Hall channel. Fit the two M3 × 10 screws with washers through the ears into the frame's inserts, snug (not tight: PETG under a screw head relaxes; re-check after a week). To take the module out again, see "Thumb service" in `cad/palm_frame_v1/README.md`.
6. **Opposed stop:** turn the M3 set screw in from the module's palm-radial face until the thumb sits at the opposed angle, then lock it with its nut.
7. **IP rest stop, cords, lock pin:** fit the cords (MCP cord: knot in the carrier's cone at the hub's back, then its own M2 clamp on the proximal; IP cord: proximal IP clamp to distal clamp), then set the IP rest stop. For the first build push the Ø2 lock pin in from the thumb side.

## How to set things
- **Opposed stop:** about 4.9° per turn of the M3 set screw (measured in CAD: ±0.24 mm of tip = ±2.35°). Swing the thumb to opposed, turn the screw until the thumb sits where the thumb rig said, lock the nut.
- **IP rest stop:** about 1.8° per turn of the M2 set screw; 1/4 turn ≈ 0.5°. Screw backed off: the printed heel stops the tip joint at ≈ −1.8° (bent backwards); flush: −1.2°; 1.2 mm in: +4.3° bent. Study 12 wants ≈ 0.5° bent at the pinch: start ≈ 0.5 mm in.
- **Plunger:** screw it in from the module's rear until the ball stands ≈ 0.2 mm out of the groove's back wall (it then sinks 0.9 mm into each notch's V), before the module goes into the frame. More preload = stronger click. Holding torque at the stop: ≈ 63 N·mm at 12 N, ≈ 115 N·mm at 22 N (frictionless; ≈ 94–173 with μ 0.2), against ≥ 51 needed.

## Main sizes (mm)
- Module boss R 11.5 from t −25 to −5.5 (study 12 had R 10), flat trim beside the index tunnel (`THUMB_MODULE_TRIM`).
- Ears (`THENAR_EAR`, `THENAR_MOUNT_SCREWS`, params "palm frame, Phase 3"): lug radius 3.5 round the Ø3.4 screw hole, 4.0 thick under the head, 0.4 gap to the frame floor. Ear a (half A) at t −29 on the palm side; ear b (half B) at t −9 on the back-of-hand side; screw axis along psi 115° (51° from each half's print-up direction).
- Carrier hub R 8 (unchanged), t −5.45 to +7.5, no wider than the fork (15.2). Spigot Ø8 in a Ø8.3 socket (0.15 a side), t −11.85 to −5.45. Partial collar R 6.5 (158°, 45° cone toward the hub), axial play 0.15 (0.05 at the hub face + 0.10 at the cone).
- Stop tab 2.5 wide at r 7, 2.55 tall; arc groove r 5.75–7.7, 2.6 deep, from psi 86 to 236. M3 set screw tangent at r 7, psi 86, 1.55 below the face. Lateral stop face printed.
- Plunger at psi 99.25, r 5.25; notches at hub angles 102.25 and −27.55, 90° V, 0.9 deep.
- A3144 pocket 4.2 × 3.2 × 1.65 at psi 9.5 (inner edge r 5.75); magnet Ø3 × 2 at r 6.4, open to the hub's rim.
- Pulley: width 2.4, rim R 8.2, 90° V groove with its tendon line at R 7.5, bore Ø3.2. Proximal cheeks 2.0 wide each side of a 2.8 slot.
- MCP cord at x +2.7 (thumb fork frame) lying on the cheek's back (arm 6.0 straight); M2 clamps: MCP at y 10.6 (x 2.7), IP at y 15.55 (centre). Distal IP clamp 7.0 past the IP pin.

## Checks (2026-11-24, `export/thumb_report.txt`)
See the report for every number. Summary:
1. **Validity:** every part a single valid solid.
2. **Motion:** at lateral and at opposed −2 / 0 / +2°, MCP −2…60° (10° grid), IP 0…80° (20° grid): **0 mm³** between links, pulley, carrier pieces and module. Open thumb swung stop to stop in 27 steps: **0 mm³**. Against palm_frame_v1's frame (with the ears) and the index block: **0 mm³** (checked in palm_frame_v1, `export/frame_report.txt`).
3. **Grip poses:** pinch and tripod: no contacts. Key: the thumb's tip touches the index's first link (0.2 mm³), the same contact as with thumb_rig_v0's links (the grip itself), so not new.
4. **Stops:** opposed stop at 0.0° with the screw at its middle setting, ±2.35° over ±0.24 mm; lateral stop 0.1° past its angle; MCP heel stop 2.5° past straight; IP rest stop −1.8° to > +4°, ≈ 1.8°/turn; plunger notches 3° / 1.5° past each stop; magnet 0.2 mm from the sensor's face at opposed, 12 mm away at lateral.
5. **Tendon:** turn at G0 36.9°, pulley wrap 111° (straight) to 51° (60°), arm 7.50 mm at both stops and MCP 0 / 30 / 60. A Ø0.5 rod along every free span (frame → idler 1, along the axis, G0 → pulley, pulley → channel): clear of every part. Travel 7.9 / 17.7 mm (unchanged from study 12).
6. **Cords:** MCP cord arm 6.0 mm straight, 7.1 mm at 60°; ≥ 1.0 mm from the pulley and ≥ 2.1 mm from the tendon over MCP −2…60°; free length 19.9 mm. IP cord 16.1 mm free, arm ≈ 7.0 mm.
7. **Walls:** ≥ 1.6 mm everywhere except the items listed under "Unverified and below the rules".
8. **Stress:** cheeks on the pin 3.3 MPa at the burst (0.8 holding); pulley bore 9.2 MPa burst (2.3 holding) → PC; carrier lugs 4.4 MPa; collar 0.4–0.7 MPa against 22 N; spigot bending 5.5 MPa (5 N at the tip, across layers); idler axle 2.4 MPa; stop tab 2.2 MPa at 100 N·mm.
9. **Printability** (augura, each part in its print pose): carrier, spigot piece, pulley and links support-free (the links as finger_v2: lane floors bridge 1.4–2.8 mm, the pin teardrops' flat caps bridge 0.8 mm). Module halves: small leftovers listed below.
10. **Palm frame:** with the ears, `cad/palm_frame_v1` passes every check: the module in its seat 0 mm³, a 25 mm removal path 0 mm³, tool lines clear, thumb sweeps 0 mm³, walls and rule 30 (one accepted exception, listed there). `cad/palm_layout_v0` (the layout model, without ears) also still passes with the R 11.5 boss and flat trim.
11. `thumb_kinematics.py --check`: **+0.010 PASS**.
12. **Mass:** ≈ 17.3 g printed with the ears (study 12: ≈ 17 g).

## Unverified and below the rules
- **Walls next to the flat trim** (module): arc groove 0.90 mm, collar groove 0.94, idler pocket 1.19. A single flat cut can't follow the curved index tunnel; the best plane leaves ≈ 0.9 mm here (study 12's curved trim left 1.83 but printed a 40° overhang). These walls carry no load (the bearing load goes into the axle).
- **Carrier pegs:** 1.2–1.5 mm to the fork slot, pulley slit and tendon slot (the carrier is small round the joint); the cord tunnel's start is 1.86 from the pulley slit after a shared opening.
- **Module halves print leftovers:** the stop screw's U-slot side walls (≈ 13 mm² at 22°, 0.3 mm tall), the Hall lead slot and the first 4.6 mm of the wire groove (≈ 11 mm² at 36°), a few faces ≤ 3 mm² at 30–35°, and the half-bores print as arches (the Ø8.3 socket is the largest).
- **Coupon-dependent holes** (DEFAULT until the coupon, T1): M2/M3 pilots, the Ø8.3 socket fit, the 0.15 collar play, the Ø3.2 pulley bore.
- **M4 threads in PETG:** tapped M4 in a 3.3 hole (no coupon row; Q13 asks about taps). Fallback: a 3.5 pilot thread-formed by the plunger.
- **A3144 and magnet sizes and the Hall element's position in its package** (assumed at the centre; the magnet sits 0.95 mm off the pocket centre): caliper both.
- **Plunger force and ball reach** (12–22 N, 0.8 mm: seller data).
- **Bell flare method** (heat or cone flare, or 4 slits) for the 1 × 2 liner.
- **The glued carrier joint** (carrier + spigot piece, epoxy + 2 × Ø2 pegs). It is printed as two pieces because a one-piece carrier would need supports under the spigot. Epoxy grips PETG only moderately, so the two steel pegs carry the sideways load. Scuff both faces before gluing. Check that the joint stays tight after the first grip tests; if it creeps, the fix is a screw through the flange.
- **M3 set screw threads in a U-slot** (the hole is open to the face, the hub covers it): ≈ 230° of thread holds it.

## Not done / to decide
- **Module-to-frame mount:** done in `cad/palm_frame_v1` (ears, screws, inserts, removal path, tool access; its README and report). Still to test on real prints: the inserts' grip, the ears under a knock, and the module's way out.
- **Sensor wires:** the A3144's leads leave through a slot at the module's rim and a groove along its side (a closed tunnel to the rear face would need a rib to R 12.35, because the collar groove fills the middle). The frame's Hall channel takes them on from the rear face (palm_frame_v1 README, "Wires"). A service loop for the thumb pad's sensor wires can go round the hub's outside behind the knuckle: the frame's hub clearance is 3.5 mm wider on the open side for it (`HUB_SERVICE_LOOP`). The real sensor's tail size is unknown, so that room is a reservation.

## Files
| File | What |
|---|---|
| `thumb_v1.py` | The script. Run: `uv run --no-project --python 3.12 --with build123d python cad/thumb_v1/thumb_v1.py` (≈ 2 min; `--quick` skips the motion grids). Imports params, finger_v2, palm_layout_v0, thumb_rig_v0, tendon_routes; importing it builds nothing. `Thumb()` builds every part; `Thumb().at(dphi, c, d)` poses the moving parts. |
| `export/*.step` | Each part in the hand frame (opposed, MCP/IP 0); `assembly_open_opposed`, `assembly_pinch`, `assembly_key_lateral`. |
| `export/*_print.stl`, `*_print.step` | Each part in its print pose. |
| `export/thumb_report.txt` | Every check. |
| `renders/` | The pictures above. |
