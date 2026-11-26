# Document 1 physical audit: every Rev1 dimension, part and spec line

_Written 2026-11-26 for job J3 (brief `notes/briefs/2026-11-25_docs-firmware-plate.md`, section 4). It becomes the appendix of the new Document 1 (`docs/Odin_Pro_V1_CAD_Hardware_Design_Spec.docx`)._

**What this is.** A line-by-line check of the team's original hardware spec, `Inputs/Odin_Pro_V1_CAD_Hardware_Design_Spec_Rev1.docx` (plain-text copy: `reference/inputs-text/Odin_Pro_V1_CAD_Hardware_Design_Spec_Rev1.txt`). For each dimension, part choice and spec line it says whether the line was **kept**, **changed**, is still **unknown** or was **removed**, what the current value is, where that value lives, and why.

**Sources for the "current" column.** `params/odin_params.py` (each value carries a tag), `notes/DECISIONS.md` (D-001 to D-037), the trade studies in `research/trade-studies/` (index: `research/README.md`), the `cad/*/README.md` files, `notes/OPEN_QUESTIONS.md` (Q and U items), and, for electronics and control, `docs/build_document3.py` (the final pin map and constants) with `firmware/odin_hand/src/pins.h` and `config.h`.

## In plain terms
Rev1 was a good first guess, but it assumed parts that cost about $600 and a powered rotating wrist. Since then the team set a $200 to $350 budget (D-002), fixed the wrist (D-001), and moved the motors out of the hand and into the forearm (D-013, D-027). That changed most numbers. Where a row says **kept**, the number or idea survived. **Changed** means we chose something else, and the reason is one line. **Unknown** means the current number is only a starting guess until a named measurement or test is done (T0 is the arrival check of bought parts, T1 the print coupon, T2 to T13 the bench tests in study 09, Q and U numbers are open questions and unknowns). **Removed** means the part or line no longer exists in the design.

**How to read the tags.** Values in `params/` are tagged MEASURED (measured on a real person or part), DERIVED (calculated), PROVISIONAL (chosen, to be confirmed) or DEFAULT (a typical value until our own test replaces it). **A PROVISIONAL or DEFAULT value is not verified.** Almost every current value below is one of these until the coupon (T1), the arrival check (T0) and the Stage 1 bench tests have run. Nothing here has been tested on a real hand yet.

## Summary count
164 rows in all:

| Status | Rows | Meaning |
|---|---|---|
| kept | 21 | The number or idea survived |
| changed | 94 | A different value, part or method; the reason is in the row |
| unknown | 19 | The current value is only a starting guess until a named test or measurement, or no value was found |
| removed | 30 | The part or line no longer exists (mostly the powered wrist, D-001) |

By section (kept / changed / unknown / removed): A modes 4 / 5 / 1 / 2; B overview and envelope 5 / 21 / 2 / 8; C actuation 2 / 19 / 3 / 1; D components 3 / 11 / 6 / 5; E sub-assemblies 1 / 10 / 3 / 4; F power, safety, pins, mux 2 / 20 / 4 / 7; G mass 1 / 3 / 0 / 1; H tests 2 / 4 / 0 / 2; I flags and references 1 / 1 / 0 / 0.

**What stands out.** About 57 % of rows changed and 18 % were removed; only 13 % survived as they were. Almost all of the "changed" values are PROVISIONAL or DEFAULT, so they are decisions, not measurements. The biggest groups still waiting on a test are: the N20 motors' real size, speed, stall and gear strength (T0, T2, U9); grip force and holding (T3, T5, T7); EMG quality (T6); the printed fits (T1 coupon, U23, U28); and the bought connector, contact and pad sizes (U25 to U27).

Status words used in the tables: **kept**, **changed**, **unknown**, **removed**.

---

## A. The operating modes box (Rev1, top of the document)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| A1 | General Use: wrist rotation active | removed | No wrist rotation in V1 | D-001 | Saves a motor, a worm set, a bearing and a 30-wire twisting harness. |
| A2 | General: all five fingers close together in a power or tripod grasp | changed | All five follow muscle site A; the thumb's position (opposed or lateral) decides the shape | Study 07 (change list, "General mode grip"); Document 2 | A Hall switch now reads the thumb position, so the grasp can match it. |
| A3 | General: slower, steadier closing (lower voltage cap) | changed | Free-motion cap `VCAP_FREE_V` 6.0 V (may rise to 7.4 V if T5 says closing is too slow); force cap `VCAP_FORCE_V` 6.0 V. Starting values | `firmware/odin_hand/src/config.h`; Q11 | Generic N20 motors are slow, so speed is not cut further in General mode. Open: Q11. |
| A4 | General: 150 ms EMG smoothing | changed | `EMG_AVG_GENERAL_MS` 100 ms (starting value, T6 and T8) | `config.h`; study 07 | The sensor board's own envelope already adds about 44 ms, and total delay should stay near 100 to 125 ms. |
| A5 | General: higher grip-current ceiling | changed | `GRIP_I_GENERAL_A` 0.36 A (cap 0.40), `HOLD_I_GENERAL_A` 0.17 A (starting values, T2, T3, T7) | `config.h`; study 07 | Generic N20 motors stall near 0.67 A (listing figure), so the Pololu-based values were scaled down by about 0.45. |
| A6 | Fine: wrist locked by self-locking worm, zero holding current | removed | No wrist | D-001 | Fixed wrist. |
| A7 | Fine: the EMG sites that drove the wrist give a second finger channel (index and thumb apart, or one preset pinch) | unknown | Two muscle sensors only (flexor closes, extensor opens). An optional thumb channel exists in the code, off (`EMG_THUMB_CH_ENABLED` false); preset patterns Pinch, Tripod, Key, Point/type are chosen with the mode switch | D-016; study 05 section 1; study 07; U8 | Two sites win the decision matrix; whether a clean thumb-only site exists waits on U8 (first EMG session). |
| A8 | Fine: faster response, full 6 V drive | kept | `VCAP_FORCE_V` / `VCAP_FREE_V` 6.0 V | `config.h` | Same 6 V ceiling. |
| A9 | Fine: 50 ms smoothing | changed | `EMG_AVG_FINE_MS` 30 ms (starting value, T6 and T8) | `config.h`; study 07 | Same hardware-envelope reason as A4. |
| A10 | Fine: 1.35 x gain | kept | `EMG_GAIN_FINE` 1.35 (starting value, T8) | `config.h` | Still sound; tuned on the test subject. |
| A11 | Fine: low fingertip-force ceiling for keys and buttons | kept | `FORCE_LIMIT_FINE_N` 2 N, `GRIP_I_FINE_A` 0.18 A (starting values, T5, T8) | `config.h` | Same idea; the Fine force loop now closes on the fingertip pad force. |
| A12 | Design note: torque and speed ceilings fixed by each motor and gear ratio; the mode changes control, response and force limit | kept | Same | Study 07 | Still true. |

## B. Section 1: system overview, scope and envelope

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| B1 | Dual-mode, tendon-driven myoelectric hand for a unilateral transradial amputee | kept | Same; V1 is shown on a stand first, wearable later if time allows | D-005 | Same goal; scope set by the team. |
| B2 | Powered rotating wrist (pronation/supination) | removed | Fixed wrist: a bolted joint with 4 x M3 screws and 2 dowels | D-001; D-029; `cad/forearm_wrist_v1` | See A1. A rotation module can be added in a later version. |
| B3 | Mode switch: recessed tactile switch on the dorsal palm base | changed | Dorsal forearm just above the wrist, in the bay lid, LED beside it (`MODE_SWITCH_XY` -1, -28; `MODE_LED_XY` 6, -28; PROVISIONAL) | D-017 (Q5 answered); D-036; `params` | Keeps the switch and its wires out of the hand. |
| B4 | One actively flexed degree of freedom per finger, one single-acting tendon | changed | Two free joints (MCP and PIP) on Ø3 mm steel pins, DIP fixed at about 20 degrees (`FINGER_DIP_FIXED`), still one flexor tendon | D-014; study 03 | With three free joints the finger keeps curling; two make a fingertip contact statically determinate. |
| B5 | Elastic TPU flexures provide extension | changed | One elastic cord per joint, set with M2 clamp screws; start 2 x 1.0 mm cord at the PIP and 0.8 mm at the MCP (`RETURN_CORD_D`) | D-033 (Q17); study 13; `cad/finger_v2` | TPU flexure stiffness varies 7 times between brands and relaxes when held bent. Cord stiffness still to be measured (U18, U15). |
| B6 | Thumb: passive two-position rotation for opposition | kept | Same idea: lateral and opposed click-stops, set by the sound hand, with a Hall sensor | D-015; D-030; D-034 | Only option that gives key grip. Details changed, see D rows below. |
| B7 | Envelope keeps the common 1.50 in (38.1 mm) palm thickness | changed | `PALM_THICKNESS` 26.0 mm (PROVISIONAL, from measured 25.91) | `params` ("hand layout"); `REF_PALM_THICKNESS` (MEASURED) | The envelope now follows Ahaan's own hand, measured. |
| B8 | Tapering fingers | kept | `FINGER_W_BASE` 15.2 to `FINGER_W_TIP` 12.7 mm (PROVISIONAL) | `params` | Same shape idea, sized from the measured finger. |
| B9 | Thumb is a separate two-segment digit | kept | Two links (`THUMB_L_PROX` 24.69, `THUMB_L_DIST` 31.17 mm) | `params` ("thumb"); study 04a | Same. |
| B10 | Wrist is a pronation/supination unit | removed | Fixed wrist (collar plus bulkhead) | D-001; D-036 | See B2. |

### B-table: structural zones (Rev1 section 1 table)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| B11 | Palm chassis 95.0 x 38.1 x 108.0 mm | changed | Frame 62.5 x 43.3 mm at the wrist, tapering into a 77.7 x 26 mm palm; whole frame 77.7 x 77.0 x 43.3 mm. `PALM_WIDTH` 84.5, `MCP_Y` 91.8 (PROVISIONAL, from measured palm) | `params` ("palm and wrist interface"); D-029; `cad/palm_frame_v1` | Sized from the measured hand, and the wrist end matches the measured wrist (62.5 x 43.3). |
| B12 | Palm material: PETG or PA-CF print; avoid PLA for load-bearing parts | changed | PETG on the Bambu X1E (`MATERIAL`, PROVISIONAL). PA-CF dropped: the school's printers can't print carbon fibre. "Avoid PLA" kept (PLA only for fixtures) | D-025; study 11; Q2 | Matches the school's machines. |
| B13 | Final: carbon-fibre shell | removed | No cosmetic cover or CF shell in V1 | D-029 item 4 | Out of scope and equipment. |
| B14 | Palm holds a 4-motor carpal bank (index to pinky) | removed | Palm holds no motors: 5 sheath tunnels, 4 knuckle blocks, wire gallery. Drives live in the forearm | D-013; D-027; D-029 | Simple, light hand; heat away from the hand's printed parts; about 12 wires through the wrist. |
| B15 | Thumb motor in the thenar region along the thumb axis | changed | Thumb motor is the 5th drive in the forearm. The thenar module holds the pivot, idler, click-stops and Hall sensor | D-013; D-029; D-034 | As B14. |
| B16 | Bearing idlers turn each tendon 90 degrees (MR63ZZ, 3 x 6 x 2.5) | changed | No idlers for fingers (tendons run in PTFE sheaths). One 683ZZ idler (3 x 7 x 3 mm) on the thumb only, turning the tendon 44 degrees onto the swing axis | D-031; `BEARING_683` (DEFAULT) | Sheaths replace idlers; the thumb needs one to reach its axis. |
| B17 | Fingers x4, 16.0 mm base to 13.0 mm tip | changed | 15.2 mm base to 12.7 mm tip (PROVISIONAL); measured reference 15.24 and 12.7 | `params` `FINGER_W_*`, `REF_FINGER_*` (MEASURED) | Follows the measured finger. |
| B18 | Finger length 76.2 mm | changed | Reference length 76.2 (MEASURED). Modelled finger runs 25.4 + 21.6 + 21.6 = 68.6 mm from the MCP pin to the tip (PROVISIONAL), with the knuckle block adding 28 mm behind the pin | `params` `FINGER_L_*`, `BLOCK_BACK` | Joint-to-joint segments measured at 21.59 mm; the modelled length is counted from the pin axis. |
| B19 | Three phalanges per finger | changed | Three segments in the look, two free joints plus a fixed crease at about 20 degrees | D-014 | See B4. |
| B20 | PA-CF or PETG phalanges; metallic knuckle latch sockets | changed | PETG links, Ø3 steel dowel pins in printed knuckle blocks; a finger and its block swap as one unit with two M3 screws | D-029; `cad/finger_v2`; `cad/knuckle_block_v1` | Four forks in one part would make the middle and ring pins impossible to insert. |
| B21 | 2.0 mm palmar tendon conduit; entry/exit fillets at least 3 mm | changed | Tendon channel in each link with PTFE 1 x 2 mm liners at the joints; tendon hole = tendon dia + 0.6 mm (`TENDON_HOLE_EXTRA`, DEFAULT, coupon row E) | D-014; `PTFE_SMALL_*`; study 03 | Matches the real finger design. The 3 mm fillet figure itself: not found in the repo (see "not found" list). |
| B22 | Rear FSR tail slot in each finger | unknown | Pad pocket exists (Ø8.2 x 0.4 mm). No sensor wiring route in finger_v1 or finger_v2 yet | `params` `FSR_POCKET_*`; `cad/finger_v1/README.md` line 103 | The wire route along the finger is not designed; decided at the first hand build. |
| B23 | Tendon moment arms MCP 7.0, PIP 5.0, DIP 4.0 mm | changed | `R_MCP` 7.5, `R_PIP` 5.5 mm (DERIVED); no DIP arm, because the DIP is fixed | `params`; `research/calcs/finger_statics.py` | Statics calc: pinch stays in the friction cone, and the 15.2 mm depth still fits. |
| B24 | Thumb 18.0 mm base, two phalanges, about 60 mm long | changed | Width `THUMB_W` 15.2 (same section as fingers); links 24.69 + 31.17 mm from the MCP pin (PROVISIONAL, 04a) | `params`; study 04a; D-028 | Sized by the thumb kinematics check with the real fingertip shapes; it must be re-solved whenever the finger or palm changes. |
| B25 | Thumb rotation base with 2 spring-ball detents at 0 degrees (lateral) and about 65 degrees (opposed) | changed | Hard stops at both ends; opposed stop = M3 set screw (about 4.9 degrees per turn), M4 ball plunger (12 to 22 N) clicks into notches, A3144 Hall sensor, Ø2 lock pin for the first build. Swing between stops 125.3 degrees (`THUMB_DETENT_SWING`, DERIVED, measured about the tilted axis, so not directly the 65 degrees of Rev1). Opposed angle 38.06 degrees, adjustable | D-030; D-034; `params` "thumb"; U13, U16, U21 | A pinch pushes the thumb toward lateral, so only a strong click-stop holds opposition. Final angle comes from the thumb rig (U13); holding strength unproven (U16). |
| B26 | Thumb has its own N20 motor | kept | Generic N20 gearmotor, but placed in the forearm | D-012; D-013 | See B15. |
| B27 | Finger joints: 3 compliant TPU 95A flexures per finger, 2 on the thumb; 85A too soft | removed | Steel pin joints; TPU only for pads | D-014 | See B5. |
| B28 | Flexure starting geometry 1.4 x 9 x 7 mm [TUNE] | removed | none | D-014 | No flexures. |
| B29 | Preload: open pose keeps small tendon tension (no slack) | changed | Cord pre-tension set at the clamp screws; the thumb's IP rest stop is a tunable M2 set screw (about 1.8 degrees per turn) | D-033; D-034; U15, U18 | Same aim (no slack, no spool-flange jump). Values wait on the Stage 1 rig. |
| B30 | Grip and tip pads 1.5 to 2.0 mm, cast silicone Shore 20 to 30A | changed | TPU 95A printed on the X1E; silicone moulds on the Form 3 only if TPU grips poorly. Pad thickness: not found | D-025; study 11; `MATERIAL["pads"]` | School machines print TPU; silicone is the fallback. |
| B31 | Pads cover the FSR pockets | unknown | Not yet modelled | not found | Pads are not designed yet. |
| B32 | Wrist rotator Ø68 x 28 mm coaxial worm ring, 6806 bearing, Ø14 mm bore, stops at +-100 degrees | removed | none | D-001 | Fixed wrist. |
| B33 | Forearm bay 68 mm max OD x 125 mm tapered cuff, length set by the residual limb | changed | Forearm 230 mm long (`FOREARM_LENGTH`), outer sections 62.5 x 43.3 at the wrist, 70.1 x 51.8 at -45, 71.7 x 57.4 at -115, 78.2 x 66.5 at -230 (`FOREARM_STATIONS`, PROVISIONAL; the last two thicknesses assumed, Q14) | D-027; study 10; `params` | Five 59 mm drives need the length; it bolts to a stand at the elbow end (D-005), not to a residual limb. The mid and elbow thicknesses wait on Q14. |
| B34 | Forearm printed shell, slide-out tray | changed | Printed PETG: a collar (bulkhead plus bay floor and walls, built) and a lid (built), then a palmar tray, drive cover, rear cover, end cap (not designed yet, layout only) | D-036; `cad/forearm_wrist_v1`; `cad/forearm_layout_v0` | Build what can be built now; the rest waits on T0 motor measurements and Q14. |
| B35 | Bay holds 2 x 18650, BMS, charger, Teensy 4.1, drivers and mux | changed | Wrist service bay (couplers, hand connector), drive cartridge (5 drives), 2 x 18650 cradle under a hatch, boards beneath. No charger module (external charger, D-026) | D-027; D-026; D-037 | Layout B scored best and fits the five drives. |
| B36 | For long residual limbs the battery can move to the socket wall | removed | none | D-005 | V1 is a stand demo. |


## C. Section 2: actuation design basis

### C1. Finger actuator (Rev1 2.1)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| C1 | Pololu 298:1 Micro Metal Gearmotor HPCB 6 V with 12 CPR encoder (#5198) | changed | Generic 6 V N20 metal-gear motor with Hall encoder, one per digit. Buy two gearings (about 1:150 and about 1:250, 5 of each); Stage 1 picks one. The Pololu HPCB stays the upgrade for any digit that falls short | D-012; study 01; `docs/Odin_Pro_V1_Parts_List.xlsx` | Cheapest, smallest, most precedent; Pololu parts would have put the order near $600 (D-002). |
| C2 | Body 10 x 12 x 25 mm (+10 mm shaft), 9.5 g, 3 mm D-shaft | unknown | `N20` dict: body 12 x 10, gearbox 9, motor 15, encoder 8 mm behind the gearbox face, shaft Ø3 x 10 with a flat; about 15 g (all DEFAULT) | `params` `N20`; U9 | Listings vary between sellers: caliper and weigh every motor on arrival (T0). |
| C3 | About 110 rpm no-load, 1.5 A stall, 3.4 kg-cm stall torque at 6 V | unknown | 1:150 about 100 rpm, about 2.0 kg-cm; 1:250 about 60 rpm, about 3.2 kg-cm; stall current starting value 0.67 A (listing figures, plus or minus 30 %) | `config.h` (`STALL_CURRENT_A`, `DEF_STALL_TORQUE_KGCM`); study 01; U9 | Generic N20 figures are estimates until T2 measures each unit. |
| C4 | Why HPCB: long-life carbon brushes | changed | Generic brushes; brush wear is a stated risk, and the HPCB is the upgrade path | D-012 "Watch"; D-020 | Cost. |
| C5 | Torque per amp about 0.245 N-m/A; firmware turns current caps into torque caps | changed | Grip force comes from duty at stall: current = duty x battery voltage / winding resistance (`R_WINDING_OHM` 9, measured in T2). The pad force closes the Fine loop | D-018; study 06 section 2; U10 | The cheap DRV8833 boards have no current sense. About plus or minus 20 % as the winding warms; T5 decides the DRV8876 upgrade. |
| C6 | Gearbox protection: continuous at most about 25 % of stall (0.50 A), peaks at most about 50 % for 3 s, hardware trip about 1.0 A | changed | Gear torque limit 1.5 kg-cm (`GEAR_TORQUE_LIMIT_KGCM`); hold 0.17 A (`HOLD_I_GENERAL_A`, at most 25 % of stall); grip 0.36 A, cap 0.40 A, boost 2.5 s (`GRIP_BOOST_S`); stall found in 0.3 s. No per-motor hardware trip (the DRV8833 trips at 2 to 3.3 A) | `config.h`; D-012; study 06 section 2 | No published gear limit for generic N20s, so 1.5 kg-cm is an assumption (U9). A hardware trip comes only with the DRV8876 upgrade. |
| C7 | Over-voltage: firmware limits motor voltage to at most 6.0 V by duty = V_cmd / V_bat | kept | `VCAP_FREE_V` 6.0 V (ceiling 7.4), `VCAP_FORCE_V` 6.0 V | `config.h`; Q11 | Same rule. Whether to allow 7.4 V while closing is open (Q11, decided by T5). |
| C8 | Option: 150:1 index finger for typing | changed | 1:150 is the "Option A" gearing bought for every digit; 1:250 is Option B | D-012; study 01 | Both are bought; Stage 1 chooses. |
| C9 | Keep 298:1 as the baseline for common spares | removed | Spares are the other N20 gearing, 2 ESP32s, 7 DRV8833 for 5 motors | `research/calcs/bom.py` | Different motor. |

### C2. Tendon spool and speed (Rev1 2.2)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| C10 | Spool Ø8.0 mm core, effective radius about 4.3 mm | changed | Spool radius 3.0 mm (1:150) or 3.5 mm (1:250) at the tendon centreline (`SPOOL_R_OPTIONS`, PROVISIONAL) | `params`; `cad/drive_v0` | Smaller radius for the smaller N20; Stage 1 picks. |
| C11 | Ø14 mm flanges, non-magnetic | changed | Flanges Ø11 with a 45 degree cone, printed in PC, riding on a Ø3 stub axle in a 683ZZ bearing | `cad/drive_v0/README.md` | Prints upright without supports; the motor shaft carries no tendon load (design rule 13). |
| C12 | Full-flex tendon excursion about 22 mm [MEASURE] | changed | `TENDON_TRAVEL` 25.5 mm (DERIVED from the finger CAD; 20.4 mm with constant-radius guides); thumb 17.7 mm (D-031). Measured on the rig in T5 | `params`; D-031; `research/calcs/phase2_checks.py` | Real finger geometry. |
| C13 | About 0.8 spool turns, about 2,900 encoder counts | changed | About 0.003 mm of tendon per encoder count (7 pulses x 4 per motor turn x measured ratio). Counts are calibrated by homing | study 07 (Encoders row); `config.h` `COUNTS_PER_MOTOR_TURN` 28 | New motor and encoder. |
| C14 | No-load close time about 0.45 s | changed | Target about 0.7 to 1.0 s (about 0.92 s at 7.4 V, about 1.16 s at 6 V for option B); T5 pass: at most 1.0 s | D-012; D-021; study 09 | Generic N20 power is about 0.42 W against about 0.5 W needed. |
| C15 | Tendon 0.5 to 0.6 mm braided UHMWPE, at least 20 kg test | changed | PE8 braid, 0.47 mm, about 100 lb (`TENDON_D`, DEFAULT; caliper in T0) | `params`; `research/calcs/bom.py` | Thinner braid with a higher rating. |
| C16 | Anchor through a spool cross-hole with at least 3 wraps, not a knot alone | unknown | The drive end now ends in a knotted loop round the coupler pin (`DRIVE_LOOP_KNOT` 2 mm). How the tendon is anchored on the spool: not found | D-032; `cad/coupler_v1`; `cad/drive_v0` | UHMWPE knots slip, so crimp strength and wraps are tested on the rig (U19, T5). |
| C17 | Keep fillets at least 3 mm radius | changed | Every bend a tendon slides over gets a PTFE liner or a polished steel pin, never a bare printed edge (rule 11); spool radius at most 3.5 mm (rule 14). The "3 mm fillet" figure itself is not stated anywhere | `notes/DESIGN_RULES.md` rules 11 and 14 | Rule 11 does the same job (no sharp edge on the braid) in a form that fits the real joints. |

### C3. Grip capability and targets (Rev1 2.3)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| C18 | Continuous hold about 0.45 to 0.50 A, about 17 to 19 N tendon, about 1.7 to 1.9 N fingertip | changed | Hold 0.17 A at most. Calculated pinch 4.3 to 5.4 N, tripod 8.5 to 11 N, power about 52 to 54 N (calculations only, not measured) | `config.h`; `research/calcs/phase2_checks.py`; `notes/STATUS.md` | Different motor torque. Real numbers wait on T5 and T7. |
| C19 | Peak squeeze about 0.80 to 0.85 A for at most 3 s, about 37 to 40 N tendon | changed | Grip 0.36 A (cap 0.40 A) for at most 2.5 s, then steps down. Peak tendon pull 40 N (`TENDON_PULL_PEAK`), 30 N at the finger (`TENDON_PULL_FINGER`), both PROVISIONAL | `config.h`; `params` | Scaled to the N20; 40 N is 45 % of stall on option B. |
| C20 | Fine ceiling 0.40 A, about 1.4 N tip (FSR cap 2.0 N) | changed | `GRIP_I_FINE_A` 0.18 A; `FORCE_LIMIT_FINE_N` 2 N | `config.h` | Scaled to the N20; the 2 N cap is kept. |
| C21 | r_MCP 7 mm, L 70 mm to contact, proximal contact L 25 mm | changed | `R_MCP` 7.5 mm, `R_PIP` 5.5 mm | `params` | See B23. |
| C22 | Targets: pinch at least 3 N, tripod at least 8 N, power at least 25 N, 0.5 kg bottle, key press 0.5 to 1.5 N | kept | Same (stretch goal 45 N power) | D-021; study 09 (T5, T7) | Stated honestly as light-duty. Proof waits on T5 and T7. |
| C23 | bebionic reference 36 N tripod, 140 N power | changed | D-021 quotes Belter 2013: commercial power 62 to 77 N, tripod 11 to 78 N | D-021 | Different, checked source. |
| C24 | Holding test: back-drive, load cell at 0.8 A, brake, log 60 s, pass at most 20 % force loss | changed | T3: about 35 N hanging weight, power off (coast) then motor shorted (brake), 60 s; pass: creep at most 0.5 mm of tendon. Hold mode (`HOLD_MODE`, duty or brake) is undecided until T3 | study 09 T3; `config.h` `T3_CREEP_PASS_MM`; U3 | Measures slip in tendon millimetres, which is what the firmware sees. |
| C25 | If heat exceeds limits, swap fingers to right-angle N20 worm gearmotors [DECISION GATE] | changed | Not adopted. Fallbacks are brake hold, hold current, or the Pololu HPCB upgrade; worm drives were judged 2 to 3 times slower | D-012; study 01 | Worm options lose on speed at this size. |

## D. Section 3: master component and dimension table

Mass figures in the Rev1 table are not audited one by one; section G compares the totals.

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| D1 | Main MCU: Teensy 4.1 (IMXRT1062, 600 MHz), 61.0 x 17.8 mm | changed | ESP32-S3-DevKitC-1 clone, N8R2 or N8 (not N16R8): 240 MHz, 36 usable GPIO all used, BLE logging | D-018; study 06 section 1; Document 3 pin map | Cheaper, wireless logging; the N16R8 loses GPIO 35 to 37. |
| D2 | Teensy: 3.3 V logic, not 5 V tolerant | kept | ESP32-S3 is also 3.3 V logic; its ADC range ends near 2.9 V (`EMG_ADC_MAX_MV` 2800) | study 06 section 1; `config.h` | Same rule for the new chip. |
| D3 | Teensy: cut the VIN to VUSB link and fit a Schottky before USB with a battery installed | unknown | Whether the ESP32 dev board needs the same step: not found | not found | See the "not found" list; confirm on the real board before first power-up. |
| D4 | Finger actuators x5 (Pololu #5198), M1.6 tapped holes, 6-pin JST SH lead, encoder at 3.3 V | unknown | 5 generic N20 gearmotors with M1.6 face holes (9 mm pitch, DEFAULT), 6-wire encoder lead. Plug type (PH2.0 or ZH1.5) and the encoder running at 3.3 V are unverified | `params` `N20`; U9; `research/calcs/bom.py` | Cheaper part; caliper and test on arrival (T0, T2). |
| D5 | Wrist actuator Pololu 30:1 HPCB | removed | none | D-001 | Fixed wrist. |
| D6 | Wrist worm set, module 0.5, 80T wheel | removed | none | D-001 | Fixed wrist. |
| D7 | Wrist bearing 6806-2RS | removed | none | D-001 | Fixed wrist. |
| D8 | Wrist home Hall switch (DRV5032) and magnet | removed | The only Hall sensor is the thumb's A3144 | D-001; D-030 | Fixed wrist; the thumb needs a position sensor instead. |
| D9 | Motor drivers: Pololu DRV8874 x6, with VREF resistors 5.1 and 6.8 kohm and a 100 nF on each CS pin | changed | One DRV8833 board per motor (7 bought: 5 plus 2 spare), both bridges in parallel, no current sensing. DRV8876 (Pololu #4036) is the test-gated upgrade (T5) | D-018; D-020; study 06 section 2 | About $10 against $49; force from duty plus fingertip pads. |
| D10 | DRV8874: 47 to 100 uF bulk on VM per carrier | changed | 470 uF bulk on the motor supply and 100 nF across each motor; twist the motor leads | study 06 section 2 | Smaller drivers, one shared supply capacitor. |
| D11 | Analog mux CD74HC4067 breakout, 3.3 V, 100 nF at every high-impedance source | kept | Same part; analog side on the clean `3V3_SENSE` rail; 100 nF at each pad node | D-018; Document 3 mux table | Same; channels reassigned (section F). |
| D12 | EMG front-end: MyoWare 2.0 x4 plus cable shields, powered from 3V3_A | changed | 2 channels by default (room for 4). First order: 3 budget single-supply envelope modules; 2 x MyoWare 2 if T6 fails. Powered from the clean 3.3 V rail | D-016; study 05 sections 1 and 2; `bom.py`; U5 | Budget; chosen in T6 (rest to contraction at least 3:1, motors running). |
| D13 | Tactile sensors: Interlink FSR 400 Short x5 (7.6 mm pad, 5.62 active), 10 kohm divider from 3.3 V | changed | Thin-film 7.6 mm round pad, RP-C7.6-ST class, 6 bought (5 plus 1 spare); active disc 7.6, pocket 8.2 x 0.4 (DEFAULT); 10 kohm divider and 100 nF kept; 6-point calibration per pad | `params` `FSR_*`; `bom.py`; `config.h` `FSR_CAL_POINTS` | Cheaper pad; contact is detected in layers (pad, current, speed). Real pad sizes: T0. |
| D14 | FSR flat rigid backing and 4.5 mm force puck | unknown | Puck and backing: not found | not found | The pad assembly is not designed yet. |
| D15 | Mode switch Omron B3F-1052, 6.0 x 6.0 x 7.3 mm | changed | Sealed 6 x 6 mm tactile switch, any part with overall height at least 8 mm (`MODE_SWITCH` body 6.0, h 8.0, DEFAULT) so the button stands about 1 mm proud of the lid | `params`; `bom.py` | Brand not fixed; pick when bought. |
| D16 | Power button Omron B3F-1055, recessed bezel on the dorsal cuff | changed | A 12 mm panel button on the forearm's rear cover (about y -206), which is also the emergency stop; it presses the soft-power module's button input | study 10 sections 4 and 7; `cad/forearm_layout_v0` | The rear cover is not designed yet. |
| D17 | Power switch Pololu Mini Pushbutton LV (#2808), OFF pin pulse above 1 V | unknown | Base: an AliExpress latching push-button module with an MCU OFF input (listed specs unverified: needs at least 9 V and 3 A, which is above a 2S pack's 8.4 V maximum, so check it); rocker as fallback. Pololu #2808 comes with the driver upgrade. `OFF_PULSE_MS` 100 | D-019; study 06 section 5; `bom.py`; `config.h` | Cost. The module needs a bench check on 6 to 8.4 V (bring-up B1). |
| D18 | Battery 2S1P 18650, about 3,000 mAh, at least 15 A cells; 2 x Ø18.5 x 65; about 95 g; about 22 Wh | changed | Two genuine flat-top cells (Samsung 25R or 30Q, or Molicel P28A) from a US specialist; cell Ø18.5 x 65.2 mm (range 64.8 to 65.2), 46 g each (DEFAULT); about 18 to 22 Wh. Loose in a printed cradle with plate contacts | D-019; D-026; D-037; `params` `CELL_*`; U26 | Fake cells are common on AliExpress; removable cells need no soldered pack. Needs the school's OK for Li-ion (Q7, open). |
| D19 | 10 kohm NTC taped to the cells | kept | Pocket in the cradle for a 10 kohm NTC bead against one cell (mux ch 11) | D-037; Document 3 | Same. |
| D20 | BMS 2S, at least 8 A continuous, about 45 x 15 x 3 mm [VERIFY]; check the over-discharge setting | unknown | 2S balancing BMS, 10 A class, plus a 7.5 A inline blade fuse. Real over-discharge threshold and size: test on arrival | D-019; `bom.py` | Boards vary from 2.5 to 3.0 V per cell; the firmware cut-off acts first (`BATT_CUT_V` 6.4 V = 3.2 V per cell, kept). |
| D21 | Charger: on-board USB-C to 2S CC/CV module; status on mux ch 14; motors off while charging; charge only 0 to 45 degrees C | removed | External 2-bay Li-ion charger, each cell charged apart, outside the hand. The USB-C socket is for programming | D-026; `bom.py` | Cells come out of the hand to charge. The 0 to 45 degree charging rule now belongs to the charger and its users: not found as a written rule (see list). |
| D22 | 5 V regulator MP1584EN at 5.00 V, trimmer locked with adhesive; loads Teensy VIN, DRV2605L, LEDs; under 0.5 A | changed | Same MP1584 module at 5.0 V, trimmer glued; loads: ESP32 5 V pin, the coin vibration motor, the 3.3 V LDO; at most about 0.6 A (calculated) | study 06 section 5; `pins.h` | Same part; the DRV2605L is gone. |
| D23 | 3.3 V analog rail LDO (MCP1700 or TPS7A20) from 5 V, with a 10 uH + 10 uF LC filter, feeding only the 4 MyoWare boards | changed | Low-noise LDO (AP2112K-3.3 or LP5907 class) from 5 V through a ferrite bead; powers the EMG sensors, pad dividers and the mux analog side (`3V3_SENSE`) | study 06 section 5; `bom.py`; Document 3 | Cheaper parts; one clean rail for all analog sensing. |
| D24 | Haptics: DRV2605L plus 8 to 10 mm coin LRA, I2C 0x5A, at least 30 mm from any electrode | changed | 1027 coin vibration motor (ERM) on a logic-level MOSFET, GPIO 43, pulses of 40 ms; mounted in the cuff against skin, at least 30 mm from any electrode | D-017; study 05 section 5; `pins.h`; study 10 | Cheaper, same information. |
| D25 | Indicators: 3 mm bicolour LED plus light pipe; green on pin 13, red on pin 40 | unknown | Bicolour LED on the bay lid's board; green GPIO 48, red GPIO 5. Whether it is active low is open (`LED_ACTIVE_LOW` false is a placeholder) | `pins.h`; `config.h` | New chip's pins; the LED part is not yet bought. |


## E. Section 4: sub-assembly CAD and packaging guide

### E1. Fingers, thumb, flexures and FSR pockets (Rev1 4.1)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| E1 | Graded moment arms: 2.0 mm conduit 7.0 / 5.0 / 4.0 mm palmar of the flexure axis at MCP / PIP / DIP; about 40 % more tip force than a uniform 5 mm arm; MCP-first flexing | changed | MCP 7.5 mm, PIP 5.5 mm (ratio about 1.36); the DIP is fixed. MCP-first closing is the design aim, and per-joint cords make it work | D-014; D-033; `params` `R_MCP`, `R_PIP`; study 03 | Real pin geometry. The closing path is measured on the Stage 1 rig (U15, U20). |
| E2 | Flexures printed with about 5 degrees of extension bias | removed | Cord pre-tension instead (see B29) | D-033 | No flexures. |
| E3 | FSR pocket Ø8.2 x 0.35 mm on the distal pad; 3.5 mm slot for the 15.8 mm tail routed behind the DIP flexure; raised Ø4.5 x 0.4 mm puck | unknown | Pocket Ø8.2 x 0.4 mm (`FSR_POCKET_*`, DERIVED/DEFAULT) on the finger's pad. The tail and wire route and the puck are not designed | `params`; `cad/finger_v2/README.md`; `cad/finger_v1/README.md` line 103 | The RP-C7.6-ST has no 15.8 mm tail. Pad and route to be settled at the first hand build (T0 for real sizes). |
| E4 | Thumb on a rotation base; spring-ball detent at 0 and about 65 degrees; user sets it with the sound hand | changed | See B25 (hard stops, M4 plunger, Hall sensor, lock pin). The sound-hand setting is kept | D-030; D-034 | Strong click-stops needed against pinch loads. |
| E5 | Thumb motor and spool in the thenar block; tendon runs straight to the thumb MCP | changed | Motor in the forearm. Tendon: PTFE sheath, stop in the frame, 12 mm free span to a 683ZZ idler, along the hollow swing axis, off a flared PTFE mouth onto a free printed PC pulley (radius 7.5 mm) on the MCP pin. Travel 7.9 + 9.8 = 17.7 mm | D-031; D-034; `THUMB_*` params | The MCP pin sits only 1.9 mm from the swing axis, so a straight run has almost no lever. |
| E6 | Quick-swap latches: metallic latch sockets with an accessible hook-loop pin, so a finger swaps without opening the palm shell | changed | A finger and its knuckle block swap with two M3 screws. The finger tendon ends in a crimped loop that hooks to the drive tendon at a clevis coupler (Ø2 pin) in the forearm bay | D-029; D-032; `cad/coupler_v1` | Drives are in the forearm. After tendon creep the tendon is renewed, not re-crimped. |

### E2. Palm chassis, motor bank, redirection, mode switch (Rev1 4.2)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| E7 | Carpal bank: four motors flat, side by side, 4 x 12 + 3 x 2 mm = 54 mm span, at least 8 mm behind each for encoder and JST SH plug | removed | Five drives lie across the forearm in one removable frame (3 dorsal, 2 palmar, 12 mm tendon lane between), `DRIVE_PITCH` 15 mm, 8 mm encoder length plus 6 mm cable exit per motor (all PROVISIONAL or DEFAULT) | D-027; `params` `DRIVE_*`, `N20`; `cad/forearm_layout_v0` | Only layout that fits five 59 mm drives with plugs and keeps tendons serviceable. The encoder plug direction is open (adds about 6 mm per drive if it points backward). |
| E8 | Tendon redirection: MR63ZZ idler on a Ø3 pin turns each tendon 90 degrees into the finger conduit | removed | PTFE sheaths run from the forearm comb to the knuckle blocks. One 683ZZ idler, on the thumb only | D-013; D-031 | See B16. |
| E9 | Spool outer hub in a bushing or bearing pocket so the 40 N load is not overhung on the gearbox | kept | Ø3 stub axle pressed into the spool, turning in a 683ZZ bearing; the motor shaft gives torque only | `cad/drive_v0`; design rule 13 | Same principle. |
| E10 | Mode switch pocket on the dorsal palm base; 0.8 mm silicone or TPU membrane, 0.3 mm air gap, raised 1.0 mm guard ring; light pipe beside it | unknown | Switch and LED sit in the bay lid at (-1, -28) and (6, -28). Study 05 plans a membrane of about 1 mm with a nub and a guard ring; the lid's README does not model the membrane or guard ring | D-017; study 05 section 6; `cad/forearm_wrist_v1`; T9 | The false-trigger test (T9: 10 min on a desk and wrist rest, 20 table-edge bumps) decides the guard design. |

### E3. Wrist rotator, harness, forearm bay (Rev1 4.3)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| E11 | Coaxial worm-ring rotator: 80T wheel on the 6806 bearing, 30:1 N20 drives the worm, hard stops at +-100 degrees, software limits at +-90, Hall at 0 degrees | removed | none | D-001 | Fixed wrist. |
| E12 | Harness through the bore: about 30 conductors in a clock-spring coil, at least 1.5 turns of slack, cycle-tested 10,000 rotations | changed | One flat 12-wire harness (5 pads plus common, thumb Hall sensor 3 wires, 3 spares) through a 27.5 x 6 mm bulkhead opening, ending in a 12-pin PH plug on a header board in the bay. No rotation, so no coil and no cycle test | D-013; D-036; study 10 section on the wrist; `WRIST_HARNESS_OPENING`, `HAND_PLUG`, `HAND_CONNECTOR` (PROVISIONAL / DEFAULT); U25 | Fixed wrist. About 30 motor wires stay inside the forearm. Plug size to be calipered (U25). |
| E13 | Forearm bay: slide-out tray, two levels. A: Teensy, mux, MP1584, LDO, Pololu switch, DRV2605L. B: 6 x DRV8874 in a 3 x 2 grid on an aluminium heat-spreader plate | changed | Layout B (D-027): wrist service bay, then the drive cartridge, then the cells over the boards. Drive frame in PC first; aluminium face and bearing plates once the motors are measured (T0). Tray, drive cover, rear cover and end cap are layout-only so far | D-027; D-025; study 10; `cad/forearm_layout_v0` | Chosen by score (126 against 104 and 109). |
| E14 | The 2 x 18650 holder sits beside the tray with foam pads | changed | Printed PETG cradle, 42.8 x 78 x 20.6 mm, dorsal at y -102 to -180 under a screw-down hatch; 1.5 mm hatch foam (`CRADLE_FOAM`); 2 x M3 diagonal tabs into insert bosses on the future tray | D-026; D-037; `cad/battery_cradle_v1`; `params` `CRADLE_*` | Removable cells; the contact sizes are unverified (U26, U27). |
| E15 | Seal the battery bay; no cooling vents (sweat and water) | unknown | The drive bay gets vent slots over the motor cans in the drive cover and tray sides (study 10 heat section). A sealing rule for the battery hatch: not found | study 10 (heat); not found | Heat is tested in T11 (PETG parts under 50 degrees C, motors under 70). |
| E16 | USB-C charge port on the cuff with rubber plug; Teensy micro-USB only through the service hatch | changed | A short right-angle USB-C panel extension on the forearm's side to the ESP32's native USB (programming, not charging); an 8-pin GX12 socket near the elbow for the EMG and vibration cuff | D-027; study 10 section on ports; `bom.py` | Charging is external (D-026). |
| E17 | Strain-relieved grommet at the proximal rim for the 4 MyoWare cable-shield leads | changed | GX12 8-pin panel socket and shielded cuff cable (2 channels plus the vibration motor) | study 10; `bom.py` | Fewer leads; a plug makes the cuff detachable. |
| E18 | Socket fitted by a prosthetist or a scanned check socket; early testing on an able-bodied bypass rig; amputee testing needs clinical supervision | changed | V1 is shown on a stand, with a teammate wearing the EMG electrodes. A wearable version is later, if time allows | D-005 | Scope for a high-school project. The need for clinical supervision before testing on an amputee is not restated in the files read. |

## F. Section 5: power tree, safety rules, pin and mux map

### F1. Safety-rules box

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| F1 | 3.3 V logic only; encoders, mux, FSR dividers, Hall, NTC on 3.3 V; MyoWare on 3V3_A, never 5 V | changed | Same rule for the ESP32-S3. Sensors, pad dividers, mux and the thumb Hall sensor run from the `3V3_SENSE` LDO rail. The N20 encoder running at 3.3 V is unverified | study 06; Document 3 (pin and mux tables); U9 | Same safety idea; one analog rail. |
| F2 | PMODE to GND on all DRV8874; 10 kohm pull-down on nSLEEP; 10 kohm pull-up on the shared nFAULT | unknown | DRV8874 settings no longer apply. How the DRV8833 nSLEEP/nFAULT pins are wired: not found (the pin map has no spare pin for them) | Document 3 pin map note 1; not found | See the "not found" list. |
| F3 | Cut Teensy VIN-VUSB before USB with a battery installed | unknown | See D3 | not found | As D3. |
| F4 | Charge only through the charger module, motors disabled; never charge outside 0 to 45 degrees C | changed | Cells charge outside the hand in a 2-bay charger, supervised, on a fire-safe surface. Firmware cuts for battery over-temperature at 55 degrees C (`TEMP_BATT_CUT_C`) | D-026; study 06 section 7; `config.h` | Charging is external. The 0 to 45 degree charging limit is not restated: not found. |
| F5 | (Rev1 has four rules.) The repo's list has six: genuine cells only; supervised charging, never a 1S charger on a 2S pack, no 3S packs; layers BMS, fuse, firmware cut-offs, soft switch, motor limits; bench supply limited to about 0.3 A at first power-up; log over Bluetooth, never from a mains-powered laptop while electrodes are on a person; power button reachable as an emergency stop | changed | As listed | study 06 section 7 | Added from the new battery and power design. |

### F2. Power tree

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| F6 | VBAT 6.0 to 8.4 V (7.2 V nominal), BMS at least 8 A | kept | Same range. Firmware: warn 6.8 V, cut 6.4 V, collapse 5.9 V (`BATT_*`); BMS 10 A class | `config.h`; D-019 | Same 2S pack. |
| F7 | VBAT divider 100 kohm / 33 kohm to mux ch 11 | changed | Divider ratio 27/127 (`BATT_DIV`, 100 kohm over 27 kohm) to mux ch 10; the INA226 also reads the battery voltage over I2C | `config.h`; Document 3; D-018 | New channel plan and an INA226. |
| F8 | V_SW / VM: 6 A switch rating, firmware budget 4.5 A total, 6 x DRV8874 plus MP1584 | changed | Budget 4.5 A kept (`I_TOTAL_MAX_A`); hard stop 5.5 A (`I_TOTAL_HARD_A`), fuse 7.5 A; 5 x DRV8833 plus the MP1584. Total current read by an INA226 (0x40, 0.1 ohm shunt) | `config.h`; D-018; D-019 | One shared current sensor replaces per-driver sensing. |
| F9 | 5 V rail from MP1584EN, under 0.5 A: Teensy VIN, DRV2605L, 3V3_A LDO | changed | MP1584 at 5.0 V; loads ESP32 5 V pin, vibration motor, LDO; at most about 0.6 A | study 06 section 5 | See D22. |
| F10 | 3V3 digital from the Teensy's onboard regulator: encoders x6, mux, FSR dividers, Hall, NTC, pull-ups | changed | From the ESP32 dev board's regulator for logic; the analog sensing parts are on `3V3_SENSE` | Document 3; study 06 | See D23. |
| F11 | 3V3_A: dedicated LDO plus LC filter, MyoWare x4 only, star ground at AGND | changed | `3V3_SENSE`: LDO plus ferrite, feeding the 2 EMG modules, pads, mux analog and the thumb Hall. Star ground kept | study 06 section 5 | See D23. |
| F12 | Runtime about 2 W, about 10 h on 22 Wh [MEASURE] | unknown | Estimate about 6 h at 3 W on 18 to 22 Wh; T12 target at least 4 h for the stand demo | study 06 section 4; study 09 (T12) | Measured in the day-in-the-life test (T12). |

### F3. Pin map (Rev1 Teensy 4.1 pins against the final ESP32-S3 map, `firmware/odin_hand/src/pins.h`, Document 3 section 3)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| F13 | EMG analog in on pins 14 to 17 (A0 to A3), 2 kHz, dedicated ADC | changed | Two sites on ADC1: GPIO 1 (flexor) and GPIO 2 (extensor). The board's envelope output is sampled at 200 Hz (`SENSE_PERIOD_MS` 5) | `pins.h`; `config.h`; study 07 | Hardware envelope, 2 sites. |
| F14 | EMG ch2 (pronator) and ch3 (supinator) | removed | Optional thumb sites, if used, read through mux channels 5 and 6 (`EMG_THUMB_CH_ENABLED` false) | study 07; Document 3 pin map note 4; U8 | No wrist, so those sites lost their job. |
| F15 | Mux SIG on pin 20; S0 to S3 on pins 21 to 24 | changed | SIG GPIO 6 (ADC1); S0 7, S1 10, S2 3, S3 0 (3 and 0 are strapping pins, wired with care) | `pins.h`; Document 3 note 2 | New chip. |
| F16 | I2C 400 kHz on pins 18/19, DRV2605L only | changed | SDA GPIO 8, SCL GPIO 9; device is the INA226 (0x40) | `pins.h`; `config.h` | DRV2605L removed; INA226 added. |
| F17 | Motor PWM 20 kHz: pins 2 to 7 EN/IN1 (thumb, index, middle, ring, pinky, wrist) | changed | `MOTOR_IN1` GPIO 39, 41, 35, 37, 45 (thumb, index, middle, ring, little); 20 kHz kept (`PWM_FREQ_HZ`) | `pins.h`; `config.h` | Five motors; no wrist. |
| F18 | Pins 28 to 33 PH/IN2 | changed | `MOTOR_IN2` GPIO 40, 42, 36, 38, 46 | `pins.h` | As F17. |
| F19 | Encoder A/B on 0/1, 8/9, 10/11, 34/35, 36/37, 38/39 (six) | changed | `PIN_ENC_A` 11, 13, 15, 17, 21; `PIN_ENC_B` 12, 14, 16, 18, 47. Digits 0 to 3 use hardware pulse counters, digit 4 uses pin interrupts | `pins.h`; D-018 | Five encoders, the ESP32 has 4 counters. |
| F20 | Pin 25: nSLEEP shared (10 kohm pull-down) | unknown | No pin assigned | Document 3 note 1; not found | See F2. |
| F21 | Pin 26: nFAULT shared, wired-OR | removed | No fault input pin; faults come from firmware (stall, current, temperature, watchdog) | Document 3 | DRV8833 boards have no useful fault line in this build; safety is firmware plus the 100 ms watchdog. |
| F22 | Pin 27: mode switch, INPUT_PULLUP, active low | kept | GPIO 44, input with pull-up, switch to ground (UART0 RX pin) | `pins.h` | Same logic. |
| F23 | Pins 13 / 40: LED green / red | changed | GPIO 48 green, GPIO 5 red | `pins.h` | See D25. |
| F24 | Pin 41: power OFF pulse HIGH to the soft switch | changed | GPIO 4, OFF input with 10 kohm pull-down, 100 ms pulse (`OFF_PULSE_MS`, first guess, B1) | `pins.h`; `config.h` | Different switch module. |
| F25 | Pin 12: spare | removed | No pin is spare: all 36 usable GPIO are used. New: vibration motor gate GPIO 43 | Document 3 pin map note 1; `pins.h` | The ESP32 board has fewer free pins. Bench-only uses of GPIO 0, 6 and 47 differ from the hand's map. |

### F4. Multiplexer channels (Rev1 against `pins.h` `MuxChannel`)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| F26 | Ch 0 to 4: motor current (thumb to pinky) | removed | Channels 0 to 4 carry the fingertip pads (thumb to little). Motor current is not per motor: the INA226 reads the total. Channels 7 to 9 are spare for current signals if the DRV8876 upgrade is fitted | `pins.h`; Document 3 mux table; D-018 | DRV8833 boards have no current sense. |
| F27 | Ch 5: motor current (wrist) | removed | Channels 5 and 6 are optional thumb muscle channels | `pins.h`; study 07 | No wrist. |
| F28 | Ch 6 to 10: FSR (thumb to pinky) | changed | Now channels 0 to 4 | `pins.h` | Re-numbered. |
| F29 | Ch 11: VBAT divider | changed | Ch 10 | `pins.h` | Re-numbered. |
| F30 | Ch 12: battery NTC | changed | Ch 11 (battery temperature); ch 12 is the 3.3 V rail monitor, ch 13 the 5 V rail monitor, ch 14 the motor-area thermistor (new) | `pins.h`; Document 3 | Added rail and heat monitoring (study 07, T11). |
| F31 | Ch 13: wrist home Hall | removed | Ch 15 is the thumb's Hall switch instead | `pins.h` | See D8. |
| F32 | Ch 14: charger status | removed | none | D-026 | External charger. |
| F33 | Ch 15: spare | changed | Thumb Hall switch (A3144, 10 kohm pull-up, low = opposed stop) | `pins.h`; Document 3 | See above. |

## G. Section 6: mass budget (estimate, weigh as built)

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| G1 | Hand about 245 g (palm 110, 5 fingers 45, 5 motors 53, spools 12, sensors 15, thumb detent 8) | changed | About 219 g (estimate). Printed hand about 166 g from the real frame report; the five motors sit in the forearm | `research/calcs/phase2_checks.py`; `cad/palm_frame_v1`; `notes/STATUS.md` | Motors moved out; real CAD volumes. Weigh when printed. |
| G2 | Wrist rotator about 85 g | removed | The forearm's collar plus lid, about 40.7 g (estimate), counts in the forearm | D-001; D-036 | No rotator. |
| G3 | Forearm about 330 g | changed | About 583 g (estimate, includes five drives, cells, shell and end cap) | `notes/STATUS.md`; study 10 section 10 | The drives and the longer shell moved into it. |
| G4 | Total about 660 g | changed | About 802 g (estimate), centre of mass about 161 mm in front of the stand face | STATUS.md; `phase2_checks.py` | Sum of the above. Weigh as built. |
| G5 | Target at most 1,000 g total, hand at most 450 g | kept | Same targets; both met on paper | D-027 | Estimates, so unverified until weighed. |

## H. Section 7: verification tests

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| H1 | Back-drive / hold: 0.8 A, brake, 60 s, at most 20 % loss, otherwise hold current; over 60 degrees C case then worm fingers | changed | T3 (see C24) | `research/trade-studies/09-build-stages-and-tests.md` | Same idea, measured as tendon creep. |
| H2 | Grip capability: tip at least 3 N, tripod at least 8 N, power at least 25 N | kept | T5 (single finger) and T7 (whole hand), same targets | study 09 | Same. |
| H3 | Wrist torque / lock | removed | none | D-001 | Fixed wrist. |
| H4 | Harness cycle: 10,000 rotations | removed | none | D-001 | Fixed wrist. |
| H5 | Flexure fatigue: 20,000 cycles per finger, no cracking, return within 5 degrees | changed | T5: 1,000 then 10,000 automatic whole-finger cycles; no cracks, fraying or loss of return | study 09 (T5) | No flexures; the cords and joints are what ages. |
| H6 | Mode-switch false trigger: 10 min on a desk and keyboard wrist rest | kept | T9: same 10 min plus 20 bumps on a table edge; zero false mode changes | study 09 (T9) | Same, slightly stricter. |
| H7 | Power: all motors at trip together, then battery; no BMS trip; Pololu switch under 70 degrees C; rails in tolerance | changed | T10: all five motors at their current limit together, then battery only; no BMS trip; 5 V and 3.3 V rails within plus or minus 5 %; no reset | study 09 (T10); `config.h` `RAIL_TOL` | Different switch and drivers. |
| H8 | (Tests the repo adds beyond Rev1) | changed | T0 arrival check, T1 print coupon, T2 drive characterisation, T4 tendon friction, T6 EMG quality, T8 task tests, T11 heat, T12 runtime, T13 safety (power-loss release) | study 09 | New parts and risks. |

## I. References and the document's own flags

| # | Rev1 item and value | Status | Current value | Where it lives now | Reason |
|---|---|---|---|---|---|
| I1 | Flags: [VERIFY] (measure the part), [MEASURE] (bench test), [TUNE] (user-testing starting point) | kept | Same idea, now written as the tags MEASURED / DERIVED / PROVISIONAL / DEFAULT in `params/`, the "how it is set" column in `config.h`, and the test names T0 to T13 | `params/README.md`; `config.h`; study 09 | The tags say how sure a number is. |
| I2 | References [1] to [22] (Pololu, TI, PJRC, Interlink, Omron, SparkFun, Belter and Dollar, bebionic, patent) | changed | Rev1's list is not carried over. Each study and `research/components/` file lists its own sources, marked V (verified), S (seen) or E (estimate). Belter and Dollar 2013 is still used (D-021) | `research/README.md`; `research/components/` | Most Rev1 parts changed, so their data sheets no longer apply. |


## J. Items not found, and inconsistencies in the repo (for the main session)

**Rev1 items whose current home I could not find** (all marked "unknown" or noted above; none was invented):

1. **Entry and exit fillets at least 3 mm** (B21, C17): no stated rule. Design rules 11 and 14 cover the same aim.
2. **Pad thickness** and whether the pads cover the FSR pockets (B30, B31): only the material (TPU 95A) is decided.
3. **FSR backing and force puck** (D14, E3) and the **wire route** along each finger (B22): not designed.
4. **How the tendon is anchored on the spool** (cross-hole, at least 3 wraps) (C16): not stated; only the coupler end (knotted loop) is.
5. **ESP32 board back-feed protection** when USB and the 5 V rail are both connected (D3, F3): Rev1's "cut VIN-VUSB and fit a Schottky" has no counterpart.
6. **How the five DRV8833 nSLEEP pins are tied** (F2, F20): the pin map says no pin is spare, and no text says how nSLEEP is handled.
7. **The charging temperature rule (0 to 45 degrees C)** (D21, F4): no longer in a firmware or documentation line.
8. **A sealed battery bay** (E15): the drive bay gets vent slots (study 10); nothing says the battery hatch is sealed.
9. **The mode switch's membrane and guard ring** (E10): described in study 05 section 6 but not modelled in `cad/forearm_wrist_v1`.
10. **The statement that clinical supervision is needed before testing on an amputee** (E18): not found in the files read.

**Inconsistencies found**

- `research/calcs/bom.py` (the latching power-switch line, "needs >= 9 V") and `research/trade-studies/06-electronics-power.md` line 53: the cheap latching module is listed as needing 9 V or more, but the pack is 6.0 to 8.4 V. Either the module's real minimum is lower, or it is the wrong module. Check on arrival (bring-up B1).
- `firmware/odin_hand/src/pins.h` line 2 says "All 36 usable GPIO pins"; `docs/build_document3.py` line 94 says "All 36 GPIO pins ... (34 usable plus the two USB pins)". The two should say the same thing.
- `research/trade-studies/10-forearm-packaging.md` line 259 still lists the forearm plus hand as about 783 g (with study 02's 200 g hand); the note below it gives the current 802 g. `notes/STATUS.md` line 85 and this audit use 802 g.
- `research/trade-studies/06-electronics-power.md` line 42 still says the pin budget is "redone in Phase 2"; Document 3 now holds the final map. Harmless, but the study text is out of date.
- Rev1 gives the thumb's opposed stop as about 65 degrees; `params` `THUMB_DETENT_SWING` is 125.3 degrees. They are measured differently (about the tilted swing axis against Rev1's rough angle), so they are not directly comparable. Worth one sentence in Document 1 so a reader is not confused.
