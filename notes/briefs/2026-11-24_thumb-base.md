# Brief: the real thumb: thenar module, carrier and thumb links (Phase 3, session 7)

_Written 2026-11-24 by the main session for the CAD subagent. The choices in §1 are settled; §2 gives the design problems with a preferred answer and fallbacks, and the agent decides within them. If something can't be built as written, stop and report it with numbers and options. Don't quietly change a settled value._

## 0. Context in one paragraph
The thumb swings on a pivot between two click-stops (lateral and opposed) and bends at two joints (MCP = knuckle, IP = tip joint), driven by one tendon. Study 12 (`research/trade-studies/12-palm-and-wrist.md` §3, §5, §6, §9) laid it out as envelopes in `cad/palm_layout_v0` (`module_envelope`, `make_module`, `carrier_envelope`, `make_carrier`, `thumb_clearance_cut`). The thumb rig (`cad/thumb_rig_v0`) has fixed-pose carriers keyed into a socket. **This job turns the envelopes into real, printable parts.** The real palm frame comes next session and is built round what you make here. There will be no separate thumb test seat (Ahaan, 2026-11-24): the thumb is first tested in the real frame.

## 1. Settled (don't reopen)
- **Thumb geometry** (D-015, D-028, study 04a): everything in `params` from `THUMB_L_PROX` to `THUMB_DETENT_SWING`, and `P.thumb_frame()`. Pivot, axis, carrier length/bend, twist, fork angle, link lengths and both stop angles are fixed. Use `P.RADIAL` and `P.thumb_frame()`; never type thumb coordinates (rule 21).
- **Tendon route** (D-031): sheath stops at the end of its tunnel **in the frame** → 12 mm free tendon → **idler 1** (683ZZ on a Ø3 axle clamped between the module halves) at `THUMB_IDLER1_T` −19 → along the swing axis through the hollow pivot → leaves the axis at **G0** (`THUMB_G0_T` −4) over a lined mouth, a 37° turn → onto a **7.5 mm radius** (`THUMB_SECTOR_R`) turn centred on the MCP pin → into the proximal's channel → IP → anchor knot in the tip. Moment arm at the MCP: 7.5 mm, constant. `research/calcs/tendon_routes.py` (`thumb_route`, `thumb_knuckle`) computes these; use it, don't copy its numbers.
- **Module** (D-029): bolt-on, **split in two halves along the plane holding the swing axis and the sheath direction** (`palm_layout_v0.split_plane`), each half printed flat on its split face; bores are open half-grooves. Boss face at `THUMB_BOSS_FACE_T` −5.5; carrier hub out to `THUMB_HUB_END_T` +7.5. Two M3 screws along hand Z from the module's palm face into heat-set inserts in the frame (`MODULE_SCREWS_T`, `MODULE_SCREW_OFF` in palm_layout_v0). Trimmed clear of the index tunnel's frame wall (`index_keepout`); make that trim a **flat cut** (study 12 §9 leftover).
- **Click-stops** (D-030): hard stops at both ends; the **opposed** stop is an **M3 set screw** (≈ 3° per turn, locked with an M3 nut) so the rig's ±2° can be dialled in; an **M4 ball plunger** (strong spring, 12–22 N) clicks into a 90° notch at each stop and presses the carrier onto its stop; an **A3144 Hall switch** in the module + a **Ø3 × 2 magnet** in the carrier report the stop (digital: magnet over the sensor = opposed); a **Ø2 lock pin** holds the thumb in opposition for the first build.
- **Return cords** (D-033): one elastic cord per joint with M2 countersunk clamp screws, as finger_v2.
- **Materials** (D-025): module, carrier, links PETG on the X1E; support-free (rules 17, 18a, 29). Fastener and insert holes from params (`SCREW_PILOT`, `SCREW_CLEAR`, `INSERT_HOLE`, `CSK_HEAD_D`): DEFAULT until the coupon.

## 2. Design problems for you to solve (preferred answer first)
Geometry facts (main session, from `P.thumb_frame()` + `tendon_routes.thumb_knuckle`), in the thumb fork frame at MCP 0° (finger_v2 convention: pin = X, open thumb = +Y, back of the thumb = +Z):
- The pivot P0 is at (0, −3.43, +5.29) and the swing axis u ≈ (0.08, 0.27, −0.96): **the hub sits on the back of the thumb's knuckle**, its axis running from the thumb's back toward its palm side.
- G0 is at (−0.31, −4.51, +9.12), 10.2 mm from the pin. The tendon comes down from G0 to the R 7.5 circle at (y −7.0, z +2.7), wraps behind the pin (111° at MCP 0, 51° at 60°) and leaves at (0, −7.5) into the channel.
- At z = 5.5 (the link's back) that free span is only ≈ 0.5 mm behind the MCP heel's back face. So **the tendon, the MCP heel and finger_v2's central MCP cord lane all want the same place** (x ≈ 0, just behind the heel). That is the main problem.

### 2a. The 7.5 mm turn: a free pulley on the MCP pin (preferred) or the fixed sector
- **Preferred: a printed pulley turning freely on the MCP pin**, tendon groove radius so the tendon centreline sits at 7.5, flanks to ≈ R 8.5, width ≈ 2.4 (keep inside palm_layout_v0's sector disc envelope R 8.5 × `TONGUE_W` so its clearance cut still holds).
  - The tendon leaves it tangentially into the link's channel at (0, −7.5), so the link still sees a constant 7.5 mm arm. Unlike a fixed sector, the tendon doesn't slide on a printed surface when the IP moves (rule 11), so the IP gets its full pull.
  - The proximal's tongue then becomes **two cheeks** either side of the pulley (TONGUE_W 6.8 − pulley slot). Check the pin bearing stress on the cheeks at the 40 N burst (limit 5 MPa, rule 3) and that the cheeks print on the link's back.
  - The pulley prints flat (PETG or PC; say which), runs on the Ø3 MCP pin (`CLEAR_PIN_RUNNING`).
- **Fallback: the fixed sector** on the proximal (study 12's D-031 wording), only if the pulley doesn't fit. Then line its groove (adhesive PTFE film) or report the IP pull loss at μ 0.25 for bare PETG.

### 2b. The MCP return cord and the MCP stop
- **Hyperextension stop** (rule 8a): the proximal's heel stops against the carrier's slot wall ≈ 2–2.5° past straight. The slot wall needs a **central slit** for the pulley and the tendon. Keep heel contact on at least one side, ≥ 1.5 mm wide.
- **MCP cord, preferred:** a lane on the proximal's back **offset sideways** from the tendon plane (clear of the tendon and pulley over MCP −2…60° by ≥ 0.4 mm), from the proximal clamp (finger_v2's, 12.5 mm out) back over the heel to an **M2 countersunk clamp on the carrier hub**: its adjustable end. Report the cord's free length and its arm at 0° and 60° (for `return_cords.py` later).
- **Fallbacks, in order:**
  1. the cord along the outside of one fork lug to a side clamp on the proximal;
  2. a small steel torsion spring on the MCP pin outside a lug (a new purchase: say so).
- **IP cord:** as finger_v2's PIP cord, from the proximal clamp to the distal clamp. The short thumb distal needs `y_clamp` 5.2–8.3 (finger_v2 refuses 11.5).

### 2c. The tunable IP rest stop
The thumb's IP must rest ≈ 0.5° *bent* at the pinch, tunable on the real hand (study 12 §5). Target range −2° (printed heel stop) to ≥ +4° bent, resolution ≤ 0.6°.
- **Preferred: an M2 set screw** whose tip is the stop face the distal's heel rests on. It is reachable from the back of the proximal with the thumb assembled, clear of the PIP cord lane, the tendon channel and liners (≥ 1.2 mm walls), and self-tapping into `SCREW_PILOT["M2"]`. Report degrees per turn. This is a new purchase (M2 cup-point set screws): say what length.
- **Fallback:** a shim pocket in the heel face for stacked 0.1 mm shims (≈ 1.2° each).

### 2d. Swing bearing, retention and the click-stop layout
- **Bearing:** the carrier's spigot (Ø8 nominal; Ø7 minimum) turns in the module's socket, running fit (`CLEAR_PIN_RUNNING`-style clearance: say what you used). The hub's back face runs on the module's face: the tendon pulls the carrier inward (up to ≈ 40 N at the burst).
- **Retention, preferred:** a 45°-chamfered **collar on the spigot captured in a matching groove split across the two module halves**. The carrier can't pull out, and the plunger (up to 22 N outward) can't lift the hub. Keep the axial play ≤ 0.2 mm.
- **Keep every click-stop feature inside the hub's radius at the face plane** if you can, so the frame's hub clearance (palm_layout_v0, `HUB_R` + 0.6) needn't grow. For example:
  - a tab on the hub's back face in an arc groove in the module's face, whose ends are the stops;
  - the M3 set screw is the opposed end, threaded through the module from its **exposed palm-side face** (the module's palm face is the hand's surface there; the frame covers the rest), with its lock nut;
  - the plunger parallel to the axis, with two notches in the hub face;
  - the A3144 pocket in the module face; the magnet pocket in the hub face, opposed position only;
  - the lock pin, insertable and removable with the hand assembled.

  Lay them round the face so each sits wholly in one module half (≥ 1.6 mm from the split plane) and outside the tab's swept arc.
- **If they don't fit in the R 10 boss with `MIN_WALL`:** you may grow the module (a larger boss radius, or local lobes) and/or shrink the spigot to Ø7. Every change to the module's outer shape changes the frame's seat. So put the new outer-shape values in params (§4) and re-run palm_layout_v0's checks (§5). Stop and report if the boss would need > R 12, or if the frame walls or the index tunnel fail.
- **Plunger hole:** M4 threads directly in PETG (tapped M4, or thread-formed by the plunger in a ≈ 3.5 pilot). Say which, and flag it as unverified (no M4 coupon row; Q13 asks about taps). Holding torque estimate at 12 and 22 N (study 12 §6: needs ≥ 51 N·mm).
- **A3144** (TO-92UA, ≈ 4.0 × 3.0 × 1.5 body, 3 leads, DEFAULT until calipered): the gap from magnet to sensor face at opposed should be ≤ 1.5 mm (≈ 100 mT from a 3 × 2 N35 magnet; A3144 operates below ≈ 35 mT). Ensure no trigger at lateral. Run a Ø2.5 wire tunnel (teardrop in the print pose) from the pocket to the module's rear face, where palm_layout_v0's gallery branch to the thenar module arrives. The thumb pad's sensor wires are **not** designed now (they wait for the real sensors), but note where a service loop round the hub could go.

### 2e. G0, the lined mouth
- **Preferred (D-031):** a 1 × 2 PTFE liner along the axis bore through the spigot. Its end is flared onto a printed bell mouth at G0 (bell radius ≥ 2.5; heat- or cone-flared, or slit into 4 petals). The hub carries a slot from G0 to the pulley for the free span (clear of it over MCP 0–60 and the whole swing).
- **Fallback:** a Ø2 × 4 steel dowel (already bought for the couplers) across the exit as the turning surface (rule 11 allows a polished steel pin).

### 2f. Joining the halves, assembly order
- Two alignment pegs (or a peg + slot) across the split. Joining screws if there's room (self-tapping M2 into `SCREW_PILOT`, or M3 + nut), so the module is one unit before it goes into the frame.
- Write the assembly order in the README: thumb links + pulley + pins onto the carrier → tendon threaded → carrier's collar into one half with the idler, axle and liners → close the halves → module into the frame → set screw, plunger, Hall, magnet, lock pin.
- Check that each pin can be pushed in at its step.

## 3. Files you own
- **New:** `cad/thumb_v1/thumb_v1.py` (one script; exports every thumb part), `cad/thumb_v1/README.md`, `cad/thumb_v1/export/`, `cad/thumb_v1/renders/`.
  - Parts: `thenar_module_a`, `thenar_module_b`, `carrier`, `thumb_pulley` (or none), `thumb_proximal`, `thumb_distal`.
- **Thumb links:** build them from `cad/finger_v2/finger_v2.py` (import it, don't copy it).
  - Proximal: `make_proximal(l_prox=P.THUMB_L_PROX)` + your changes.
  - Distal: `make_distal(l_mid=18.0, l_tip=P.THUMB_L_DIST - 18.0, dip=0.0, y_clamp=…)`. 18.0 is thumb_rig_v0's `THUMB_L_MID`: import it from there or add `THUMB_L_MID` to params.
  - Don't edit finger_v2: if a helper needs a new argument, wrap or re-implement it in thumb_v1 and say so.
  - **The links' outer shape away from the MCP joint must equal finger_v2's at the thumb lengths:** pad point and tip outline identical, so study 04a, the thumb rig and the palm checks hold. Prove it (pad point, and the volume difference located only at the joint features).
- **`params/odin_params.py`:** only a new clearly marked block after the thumb tendon block ("thumb base, Phase 3"). It holds every value the frame or another part must share: the module's outer shape (boss radius and extent, any lobes, the flat trim), the module screw positions, hub radius, spigot and collar, and the bought-part sizes (plunger, A3144, magnet, set screws, lock pin), tagged PROVISIONAL or DEFAULT. Don't change any existing value. List what you added in your report; the main session commits params on their own.
- **`cad/palm_layout_v0/palm_layout_v0.py`:** only to make its module and carrier envelopes read the new params (replace its local `BOSS_R`, `BOSS_BACK_T`, `HUB_R` use, `SPIGOT_R`, `MODULE_SCREWS_T`, `MODULE_SCREW_OFF`; add lobes or the flat trim to `module_envelope`). Re-run it and keep its exports and report current. Keep it importing finger_v1 and thumb_rig_v0: their outer shapes are unchanged.
- Read but don't edit: `tendon_routes.py`, `thumb_kinematics.py`, `thumb_rig_v0.py`, `knuckle_block_v1.py`, Inputs, notes.

## 4. Checks (report each with numbers)
1. **Validity:** every part one valid solid; key dimensions measured.
2. **Thumb motion in the module and carrier:** at both stops and at opposed ±2°, MCP 0–60° (10° grid, plus −2° hyperextension), IP 0–80° (plus the rest-stop range): 0 mm³ between links, pulley, carrier, module. The same vs palm_layout_v0's frame and index block. The open thumb swung stop to stop (≤ 5° steps): 0 mm³.
3. **Grip poses** (`thumb_rig_v0.POSES` pinch, tripod, key) with the real parts against the frame and the index/middle: no new contacts.
4. **Stops:**
   - each hard stop lands at its φ (opposed adjustable ±2° by the set screw: give °/turn; lateral within ±0.5°);
   - the MCP heel stop angle; the IP rest-stop range and °/turn;
   - the plunger lines up with a notch at each stop; holding torque at 12 / 22 N;
   - the magnet over the sensor at opposed (gap), and how far apart they are at lateral.
5. **Tendon:**
   - the path traced with `tendon_routes.thumb_knuckle` at MCP 0 / 30 / 60 at both stops: turn at G0, wrap, arm = 7.5;
   - a Ø0.5 rod along every free span clear of every part except the surfaces it is meant to touch (liner bores, G0 mouth, pulley groove, idler);
   - the travel for MCP 0–60 / IP 0–80 against study 12's 7.9 / 17.7 mm.
6. **Cords:** both cords' paths clear of the tendon and pulley over the range; free lengths and arms.
7. **Walls:** ≥ 1.6 between every bore, pocket, thread and the outside or split face. Report the minimums, and any value below 1.6 with its reason.
8. **Stress:** cheek pin bearing at 40 N; collar against 22 N of plunger force; spigot bending at a 5 N tip force (≈ 55 mm lever); module screws.
9. **Printability** (`analyze_printability` in each part's print pose): support-free, or what's left with the reason. Module halves on their split faces; links on their backs; carrier in the pose you choose (explain).
10. **palm_layout_v0 re-run** (if the module or carrier envelope changed): every check still passes, especially rule 30 (tunnels vs the module seat and the clearance cuts) and the walls round the index and thumb tunnels.
11. `python -I research/calcs/thumb_kinematics.py --check` still **+0.010 PASS** (nothing thumb-geometric should move).
12. **Mass** of each part (PETG, infill as palm_layout_v0) vs study 12's ≈ 17 g for thumb links + carrier + module.

## 5. Deliverables
- `cad/thumb_v1/thumb_v1.py`: run with `uv run --no-project --python 3.12 --with build123d python cad/thumb_v1/thumb_v1.py`. Importing it builds nothing; checks run only as a script. It writes `export/thumb_report.txt`.
- **Exports:** a STEP per part in the hand frame (opposed stop, MCP/IP 0); an STL per part in its print pose; assembly STEPs at open-opposed, pinch and key-lateral.
- **Renders (PNG):**
  - the module halves open (inside faces) with the idler, collar groove and click-stop features;
  - the carrier from the hub side and the fork side;
  - the thumb knuckle cut through the tendon plane showing pulley, G0 and heel;
  - the assembled thumb at both stops in the frame (palm_layout_v0 frame);
  - each part in its print pose.
- **README** in plain language:
  - what each part is;
  - material and print pose;
  - bought parts with sizes;
  - the assembly order;
  - how to set the opposed stop, the IP rest stop and the plunger;
  - the checks;
  - **what is unverified** (coupon-dependent holes, M4 threads in PETG, A3144 and magnet sizes, plunger force, flare method).
- **Report back** (your final message), short:
  - the choices you made in §2 and why;
  - the params you added;
  - every check's number;
  - what's unverified;
  - anything the main session must decide or Ahaan must buy.

## 6. Rules
- Read first: `CLAUDE.md` (Setup notes), `notes/DESIGN_RULES.md` (6, 7, 8a, 10a, 11, 17–18c, 21–24, 27–31, 33, 35), study 12 §3, §5, §6, §9, `cad/palm_layout_v0/palm_layout_v0.py` (thumb section from line 287), `cad/thumb_rig_v0/thumb_rig_v0.py` (carrier, knuckle_sweep, POSES), `cad/finger_v2/finger_v2.py`.
- Scripts run outside the MCP sandbox via `uv` (they import params). Inspect the exports in the build123d MCP session: render, measure, `analyze_printability`, boolean overlaps. The MCP session may be shared: prefix your variables with `t_`, and never `reset` or `destroy_session`.
- **Don't commit or push, and don't run the Fusion sync**: the main session does both.
- If you get stuck on a conflict that needs a decision (module > R 12, a frame wall failing, no cord route), stop and report with the numbers and 2–3 options, rather than inventing a workaround that changes a settled value.
- If your context gets long, keep a short progress log at the top of `cad/thumb_v1/README.md` (done / next), so the work can be resumed.
