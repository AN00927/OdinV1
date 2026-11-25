# Brief: the real palm frame and the thumb module's mount (Phase 3, session 8)

_Written 2026-11-25 by the main session for three subagent jobs (§7). The choices in §1 are settled. §2 gives the design problems, each with a preferred answer and fallbacks, and the agent decides within them. If something can't be built as written, stop and report it with numbers and options. Don't quietly change a settled value._

## 0. Context in one paragraph
The palm is a **frame** (printed standing on its wrist face) with **4 knuckle blocks** screwed onto shelves from the palm side, and a bolt-on **thenar module** (the thumb base, two halves) that holds the thumb's swing joint (D-029). Study 12 (`research/trade-studies/12-palm-and-wrist.md` §3, §7–§9, §14) laid this out in `cad/palm_layout_v0`, a layout model with envelope parts. The real parts now exist: `cad/knuckle_block_v1`, `cad/finger_v2`, and `cad/thumb_v1` (thenar module halves, two-piece carrier, pulley, thumb links; D-034, accepted 2026-11-25). **This job makes the real, printable frame round them**, `cad/palm_frame_v1`, including the one thing nobody has designed yet: **how the thenar module is held in the frame** (design rule 39).

## 1. Settled (don't reopen)
- **Everything palm_layout_v0 settled and its checks pass on:**
  - the outer shape (wrist 62.5 × 43.3 tapering to 77.7 × 26 by y 35, stepped front at each block's rear face);
  - the frame prints **standing on its wrist face** (+Y up), support-free, on the X1E;
  - the wrist face: 4 × M3 inserts at `WRIST_SCREWS`, 2 dowels at `WRIST_DOWELS`, the harness slot `WRIST_HARNESS_SLOT`;
  - the shelves under each block, with clearance holes and head counterbores for `BLOCK_INSERTS` (screws from the palm face);
  - the 5 sheath tunnels along `research/calcs/tendon_routes.py` (use its functions, don't copy numbers); the thumb sheath stops at the end of its own tunnel in the frame, then 12 mm of free tendon runs on to idler 1 in the module;
  - the thumb clearance cut (`thumb_clearance_cut`, `HUB_CUT_END_T`, rule 22), the module seat with its 45° roof (rule 29), the thenar-corner notch.
- **Reuse palm_layout_v0's functions by importing them** (`import palm_layout_v0 as PL`), don't copy them. Wrap or re-implement only what changes, and say so.
- **The real parts are fixed:** knuckle_block_v1 (interfaces identical to the layout's block), finger_v2, thumb_v1's carrier, spigot, pulley and links. The thenar module may change **only** where the mount needs it (§2a): ears, screw or insert holes, a seat feature. Its bores, click-stops, split plane and outer boss (R 11.5, `THUMB_BOSS_*`, `THUMB_MODULE_TRIM`) stay.
- **Thumb geometry** (D-015, D-028, 04a): nothing thumb-geometric moves. Use `P.RADIAL` and `P.thumb_frame()` (rule 21).
- **Materials:** PETG on the X1E, support-free (rules 17, 18a, 29). Hole sizes from params (`SCREW_PILOT`, `SCREW_CLEAR`, `INSERT_HOLE`, `CSK_HEAD_D`): DEFAULT until the coupon.
- **Hardware stays cheap and common:** M2 / M3 screws, M3 heat-set inserts (already bought), Ø2 / Ø3 dowels.

## 2. Design problems (preferred answer first)

### Geometry facts (main session, 2026-11-25, from the layout frame and thumb_v1's module)
Swing-axis frame AX (`PL.AX`): origin the pivot P0 (−41.9, 54.5, −7.5), z = t along the swing axis u = (−0.33, 0.83, −0.44), psi = angle round it. In the hand frame, **psi 0 = (0.16, −0.41, −0.90) (palm side)**, **psi 90 = (−0.93, −0.37, 0) (thumb side)**, psi ±180 = back of the hand, psi −90 = toward the index. The module is the boss R 11.5 from t −25 (rear face) to −5.5 (face), split along a plane whose half-A normal is NS = (−0.76, −0.51, −0.40) (psi 63.8): **half A is the outer half, half B the inner one.** The module spans x −51 … −27; the frame's thumb-side face is at x −38.85.

Where the layout frame touches the module (frame material 0.6–3 mm outside the boss surface):
- **covered:** psi −135 … +15, and behind the rear face over most of it (inner radii everywhere, the full radius on psi −180 … +15);
- **exposed:** psi +30 … +165 (the thumb side and the dorsal-thumb side), and psi −150 … −180 (where the boss reaches the back-of-hand surface: its rim stands ≈ 0.9 mm above z 13 at the rear).
- So the module (with carrier, thumb, tendon and wires attached) can only come out **sideways toward the thumb side, about psi 100–110 ≈ hand (−0.93, −0.21, +0.31)**: out of the palm's thumb edge, a little toward the back and the wrist. This is an estimate from a sampled map: verify it.
- **The handoff's three options don't fit as written:** M3 parallel to the swing axis through ears at psi ≈ −170 runs out of the back of the hand (−u climbs +0.44 in z per mm); a Z-direction screw through the module's core leaves 0.58 mm walls (thumb_v1); Z screws through ears outside the boss have no frame above or below them on the exposed side.

### 2a. The module's mount (job A)
**Requirements:**
- It holds the module (with the thumb on it) against a 20 N sideways knock at the thumb tip (lever ≈ 65 mm from the module face, so ≈ 1.3 N·m trying to rock it out of its seat), against the grip loads in study 12 §6 / §10, and against the tendon's 40 N burst. The tendon pushes the carrier into the module face, and the rear wall takes that in compression.
- It comes undone and the module lifts out **with the hand assembled** (blocks on, frame on the forearm), with a 2–2.5 mm hex key or a small screwdriver. The module comes out on a tether: the thumb tendon (slack from unpinning its coupler in the forearm bay) and the A3144 wires. Full separation means re-crimping the tendon (D-032); say so in the README.
- Walls ≥ `MIN_WALL` 1.6 to every module bore, groove, pocket and click-stop feature, and to every frame tunnel and gallery (rule 30).
- Both module halves still print support-free on their split faces (any ear must too), and the frame still prints standing.
- Prefer ≤ 2 screws, all in the frame's or the module's outside where a tool reaches.

**Preferred: ears or a flange on the module that bear on a frame face roughly square to the removal direction, with 2 × M3 screws (heads outside, on the thumb side or the palm side) into M3 heat-set inserts in the frame.**
- The frame's thumb-side face (x −38.85) and the seat's walls face roughly the removal direction. Screws running roughly along +X, through ears on the module where it comes out of that face, would pull the module straight into its seat.
- Pick which half carries the ears. Half B carries the load if half A is held to it by the existing 2 × M2 joining screws and peg; check that's enough, or let a screw pass through both halves.
- Heat-set inserts in a frame printed standing: a hole across the print direction is horizontal, so give it a flat-capped teardrop roof (rule 18a) and check the insert still grips on the round part. Or place the inserts with their axis along +Y (vertical in the print) if the geometry allows. Say which, and flag it as unverified.

**Fallbacks, in order:**
1. **A printed strap** (a third printed part) across the module's exposed side, screwed to the frame with 2 × M3 into inserts. It mustn't cover the stop screw's access, the lock pin, or the plunger.
2. **Screws through the frame into the module:** heads counterbored in the frame's palm face, M3 into pilots or inserts in half B where its wall allows.
3. Anything else you find that is simpler and meets the requirements.

Ahaan (2026-11-25): **function first**. Screw heads or a small clamp may show on the palm side or the thumb side. Choose the best layout yourself. Stop and report only if two options are a close call on a point Ahaan should weigh (looks, part count, service).

### 2b. The seat and the service path (job A)
- **The real module's seat** = its outer shape (with ears) + 0.2 mm, with the 45° roof toward +Y (rule 29) where it faces down in the standing print.
- **Removal path:** sweep the module + carrier + thumb (open, at the opposed stop) out along the removal direction for ≥ 25 mm. 0 mm³ against the frame and the index block, or trim the frame (and say what you trimmed). The free tendon from the sheath stop just bends out of its frame hole as the module leaves, so it needs no slot. Check that the module's exit doesn't drag the tendon over a sharp frame edge.
- **Tool access with the hand assembled:**
  - the mount screws;
  - the opposed stop's M3 set screw (1.5 mm hex key along its axis, ≥ 25 mm of free line) and its M3 lock nut (5.5 mm spanner or nut driver at its spot face), from the module's palm side;
  - the Ø2 lock pin (in and out from the thumb side).

  Check each line of sight against the frame, the blocks, and the thumb at both stops. The plunger is set before the module goes in, so it needs no access.

### 2c. Wires (job B)
- **A3144 leads:** they leave the module through the slot at its rim (psi ≈ 9.5, near the face) and a groove along its side to the rear face. Route them on into the frame's gallery (the layout's `gallery_paths()["thumb"]` branch), with a teardrop channel pointing up in the standing print.
- **Thumb pad service loop:** add 3–4 mm to the frame's hub clearance on its exposed side, so a loop of the thumb pad's sensor wires can go round the hub behind the knuckle. This is a reservation: the real sensor's tail size is unknown.
- The fingertip sensor gallery stays a reservation (study 12 §8).

### 2d. Study 12 §9 leftovers (job B)
- The thumb sheath's stop face prints as a 42° overhang (14 mm²): give it a 45° (or steeper) chamfer or cone roof, without losing the stop's bearing area. The sheath end pushes there at up to 40 N; keep the stress ≤ 5 MPa.
- Short joints between gallery segments: make them print support-free (teardrops pointing +Y, no downward-facing steps).
- Slivers under 0.5 mm² where the thumb's clearance cut grazes the index block's shelf corner: remove them (round the cut out or trim the shelf corner cleanly).

### 2e. The index knuckle block (job B)
The thumb clearance cut takes ≈ 83 mm³ off the index block (layout report). knuckle_block_v1 builds one block for all four fingers and the rig.
- **Preferred:** palm_frame_v1 exports an index-block variant (`knuckle_block_index`: knuckle_block_v1's block minus the cut). Check it is still one valid solid, its walls ≥ 1.6, its forks and inserts are untouched, and it prints on its back support-free.
- Don't edit knuckle_block_v1 unless it can't be done from outside; the rig uses the plain block.

## 3. Files
- **New: `cad/palm_frame_v1/`**: `palm_frame_v1.py` (one script; importing it builds nothing; checks run only as a script; `--quick` skips the motion grids), `README.md` (with a progress log at the top), `export/`, `renders/`.
  - Parts exported: `frame` (STEP hand frame + `frame_print.stl` standing), `knuckle_block_index` (STEP + print STL), any strap. Assemblies: open hand with the thumb opposed, and the pinch pose (≈ 6 MB each; extra poses only with `--poses`, not in git).
  - It also writes `export/hand_parts.json` (as palm_layout_v0's `parts_table`, but with the **real** parts: finger_v2 links, knuckle_block_v1 ×3 + the index variant, thumb_v1's module halves, carrier, spigot, pulley and links) and `export/frame_report.txt`.
- **`cad/thumb_v1/thumb_v1.py` + README (job A only):** the module's mount features (ears, holes) and nothing else. Re-run it and keep its report and exports current.
  - Its "against palm_layout_v0's frame" check would fail once the module has ears. **Move the thumb-vs-frame checks into palm_frame_v1**, and keep thumb_v1's own motion checks.
  - Avoid a circular import: palm_frame_v1 imports thumb_v1 and palm_layout_v0; thumb_v1 never imports palm_frame_v1.
- **`params/odin_params.py`:** only a new marked block after the "thumb base, Phase 3" block ("palm frame, Phase 3"). It holds the shared values: the module's ear shape and screw positions, insert positions, removal direction, the hub clearance's service-loop allowance. Tag each PROVISIONAL or DEFAULT. Don't change existing values; list what you added in your report. The main session commits params on their own.
- **`cad/palm_layout_v0`:** leave it as the layout model. It doesn't need the ears.
- Read but don't edit: `tendon_routes.py`, `thumb_kinematics.py`, `finger_v2`, `knuckle_block_v1`, `thumb_rig_v0`, Inputs, notes (except the README progress logs).

## 4. Checks (job B builds them, job A runs the mount ones; report each with numbers)
1. **Validity:** frame, index block and any new part are each one valid solid; bbox; the frame fits the X1E standing (256 mm cube).
2. **Fingers:** finger_v2 on knuckle_block_v1 (the index on its variant), 0–90° at both joints (15° grid) against its block, the neighbouring blocks, the frame and the module: 0 mm³; the fist at 90/85 clear (it stops on the palm face at ≈ 90/87, as before).
3. **Thumb (thumb_v1's real parts):**
   - at both stops and opposed ±2°, MCP −2…60°, IP 0…80° against the frame and the index block: 0 mm³;
   - swung stop to stop (≤ 5° steps): 0 mm³;
   - the grip poses (`thumb_rig_v0.POSES`) against the frame: no new contacts.
4. **Mount:** removal path 0 mm³ for ≥ 25 mm; each tool's line of sight clear; the screw and ear stresses at the 1.3 N·m knock; insert pull-out margin.
5. **Rule 30:** every tunnel and the gallery, grown by `MIN_WALL`, against the seat (with ears), the clearance cuts, the inserts and the shelves: 0 mm³ (the thumb tunnel runs into its socket on purpose, as in the layout).
6. **Walls:** tunnels to the outside ≥ 1.6; channel-to-channel ≥ 1.6 (report the six smallest); module bores to the ears and the trim.
7. **Printability** (`analyze_printability`, each part in its print pose): the frame standing, the module halves on their split faces, the index block on its back. Support-free, or each leftover with its area, angle and reason.
8. **Stress:** the thumb sheath stop face at 40 N; the module seat's rear wall at 40 N; wrist screws as study 12 §7.
9. `python -I research/calcs/thumb_kinematics.py --check` still **+0.010 PASS**.
10. **Mass:** the frame (PETG, infill as the layout's `FRAME_FILL` 0.45), and the hand's printed total against study 12's ≈ 116 g printed palm.

## 5. Deliverables (per job, §7)
- Scripts run with `uv run --no-project --python 3.12 --with build123d python cad/<part>/<part>.py`.
- **Renders (PNG):**
  - the frame from the palm side, the back and the thumb side;
  - the frame in its print pose;
  - the module in its seat with the mount screws (and a section through one screw);
  - the module part-way out along the removal path;
  - the hand assembled (open, thumb opposed) and the pinch;
  - the index block variant.
- **README** in plain language: what the frame is, how to print it, bought parts, assembly order (blocks, module, wrist), thumb service (how the module comes out), checks, **what is unverified**.

## 6. Rules
- **Read first:**
  - `CLAUDE.md` (Setup notes);
  - this brief;
  - `notes/DESIGN_RULES.md` (rules 6, 10a, 11, 17–18c, 21–22, 27–31, 36–39);
  - study 12 §3, §7–§9, §14;
  - `cad/thumb_v1/README.md`;
  - `cad/palm_layout_v0/palm_layout_v0.py` (frame from line 194, thumb base from line 287, `build()` from line 478);
  - `cad/thumb_v1/thumb_v1.py` (frames and helpers to line 200, `module_tools` from line 516).
- Scripts run outside the MCP sandbox via `uv` (they import params).
  - Inspect the exports in the build123d MCP session: render, measure, `analyze_printability`, boolean overlaps.
  - The MCP session is shared: prefix your variables (job A `ma_`, job B `fb_`, job C `dc_`), and never `reset` or `destroy_session`.
  - palm_layout_v0 and thumb_v1 take ≈ 2 min a run: use `--quick` while iterating, and the full run once at the end.
- **Don't commit or push, and don't run the Fusion sync**: the main session does both.
- **Keep the job small** (one usage window). Keep the README's progress log current (done / next / open numbers) after each milestone. If you're past roughly two thirds of your budget, finish the current step, write the log and report.
- If you hit a conflict that needs a decision, stop and report with the numbers and 2–3 options. Don't invent a workaround that changes a settled value.

## 7. The jobs
- **Job A: the module's mount, seat and service path (Opus, effort high).**
  - §2a, §2b.
  - Create `cad/palm_frame_v1/palm_frame_v1.py` as a first version: the layout's frame via PL (outer shape, shelves, tunnels, gallery, wrist features, cuts) with the real module's seat, the mount's inserts and anything trimmed for the removal path.
  - Change thumb_v1's module for the mount, and add the params block.
  - Run the mount checks (§4.4, plus 4.5–4.7 for the module and the seat region) and thumb_v1's own checks.
  - Report: the option chosen and why (numbers for the ones rejected), the params added, every check number, and what's left for job B.
- **Job A outcome (done 2026-11-25, commits c090c95, a7a9f08; details in `cad/palm_frame_v1/README.md`):**
  - **The mount:** one ear per module half; 2 × M3 × 10 socket-head screws with washers, heads on the thumb side, into M3 heat-set inserts in the frame (ear a's insert sits in a small pad on the frame's tapered thumb face). Params block "palm frame, Phase 3".
  - **The module lifts out along psi 102°.**
  - **The seat has no 45° roof any more.** This replaces §1's roof: the axis is 33.5° from the print's vertical, so the seat's wall is 56.5° from horizontal, and ear b's insert sits where the roof was. **Don't add it back.**
  - **thumb_v1's palm checks** are now called only from palm_frame_v1.
- **Job B1: the remaining frame features (Opus, effort high).** Starts from job A's script and its README progress log.
  - §2c: the A3144 wire route, and the hub clearance's service-loop allowance `HUB_SERVICE_LOOP`.
  - §2d: the print leftovers.
  - §2e: the index block variant.
  - Job A's open items:
    - the index tunnel's wall zone loses 1.58 mm³ to the hub clearance / thumb cut near (−32.4, 53.4, −5.2): fix it (rule 30, no subtracting keep-outs to hide it);
    - a 0.5 × 45° countersink on the free tendon's frame-hole mouth at the seat.
  - Check each change locally: walls, rule 30, `analyze_printability` of the frame standing and the index block on its back. Run the motion grids only with `--quick` or not at all; job B2 runs them.
  - Report each change with its numbers and what's left.
- **Job B1 outcome (done 2026-11-25, commit aba3eb9; details in the README's progress log).** The main session decided its three open points:
  1. **Index block: one screw.** The thumb's clearance cut opens the index block's thumb-side insert (insert_0) and its shelf hole and counterbore. No position for it keeps 1.6 mm walls and a closed head counterbore.
     - So the **index variant has no insert_0**: refill that insert hole (union the same cylinder back) before subtracting the cut, so no breached cavity is left.
     - The **frame's index shelf has no insert_0 clearance hole or counterbore.**
     - The block is held by insert_1's M3, the shelf, the shelf's front edge against the block's notch step, and the block's rear face against the frame's front step.
     - Job B2 adds a **holding check** (below). The plain block (the other three fingers and the rig) is unchanged.
  2. **The index tunnel's wall to the hub clearance:** 1.05 mm minimum over a patch about 2 × 3 mm. **Accepted as a documented exception.** Only the 0.6 mm clearance round the hub (rule 22) makes it thin. A sheath in a curved tunnel puts almost no net side load on its wall (the tendon's pull inward and the sheath's push outward cancel). The rule-30 check reports it as a named exception with its number; it isn't hidden.
  3. **The thumb sheath's stop face:** a flat face at 42° (13.7 mm²). **Accepted:** 3° short of rule 18a's 45°. The sheath's square end needs a face square to it (4.24 MPa at 40 N).
- **Job B2: full checks and exports (Sonnet, effort xhigh).** Starts from job B1's script and report.
  - **Geometry it does change:** only decision 1's two edits (the index variant's insert_0 refilled; the index shelf's insert_0 hole and counterbore left out).
  - **Index block holding check** (statics, one M3 at insert_1, block (+6, −23)), for the index finger straight and at 45/45:
    - (i) a 20 N sideways knock at the fingertip, toward the thumb and toward the middle finger;
    - (ii) a 15 N push on the pad toward the back of the hand (power grip);
    - (iii) the 40 N tendon burst against a 5 N pad force.

    For each case, find the edge the block would tip about, using the contact faces that are really left after the cut. Report the screw tension and the contact width of each face that stops the block sliding or turning. **Pass:** screw tension ≤ 100 N (4 × margin on the low 400 N pull-out estimate), and each stop face ≥ 4 mm wide. If a case fails, stop and report it with the numbers; don't fix the geometry.
  - All of §4 with the real parts, by porting palm_layout_v0's `finger_checks`, `thumb_checks`, `wall_checks`, `tunnel_vs_cuts`, `channel_gaps`, `masses` and `parts_table` into palm_frame_v1 with the real parts swapped in (finger_v2, knuckle_block_v1 + the index variant, thumb_v1 via `thumb_v1.Thumb().at()` and `palm_checks`). Don't hide a failure by subtracting a keep-out.
  - Writes `hand_parts.json`, the §3 exports and assemblies, and `frame_report.txt`.
  - **Change no geometry.** If a check fails, stop and report the number, where it is and the parts involved.
- **Job B2 outcome (done 2026-11-25, commit 499f7f3; `export/frame_report.txt`):** every §4 check passes except two:
  - **the index block on one screw fails the holding check:** 264 N at a 45/45 knock toward the thumb, because it tips about the shelf's little-finger-side edge, 3.4 mm from the screw;
  - **two gallery corner balls nearly break out:** walls to the outside of 0.16 mm (little branch, at (35.8, 48.8, 8.6)) and 0.55 mm (ring branch, at (16.2, 54.8, 8.6)).
- **Job B3: index block second screw and the gallery walls (Sonnet, effort xhigh).** Starts from job B2's script and report.
  1. **A second screw on the index block's thumb side.** Main session's preferred answer: an **M2 socket-head screw** (head Ø3.8 × 2), self-tapping into a `SCREW_PILOT["M2"]` pilot in the index variant, from the palm face through the frame's shelf (`SCREW_CLEAR["M2"]` hole, Ø4.2 head counterbore).
     - **Grid-search its position** in the block frame: x −8…−2, y −27.5…−15, 0.25 mm steps. Constraints:
       - the pilot (6 mm up from the notch face, plus a 118° drill point) ≥ 1.6 mm from every block cavity (socket, channel, liner, wire port, insert_1, cord anchor) and from the variant's outside;
       - the shelf's clearance hole and head counterbore ≥ 1.0 mm from the thumb's clearance cut, so the head stays out of the thumb's sweep (the cut already includes its 0.6 mm grow);
       - ≥ 1.6 mm from every frame tunnel and gallery.
     - **Pick** the feasible position with the lowest worst-case screw tension in the holding check, with both screws (M3 at insert_1, the M2). Pass: M3 ≤ 100 N, M2 ≤ 60 N. The M2 thread-formed in PETG is estimated at ≈ 150–300 N pull-out, unverified until coupon row F.
     - Put the position in params ("palm frame, Phase 3": `INDEX_BLOCK_SCREW2`, PROVISIONAL), and build it into the index variant and the frame's index shelf.
     - **If no position passes, stop and report the best three candidates with their numbers.** Don't invent another fastener.
  2. **Gallery walls to the outside ≥ 1.6 mm.** Move the little and ring branches' corner points inward. Don't shrink the gallery; the ports stay where the blocks have them. Name each place where the gallery opens to the outside on purpose (block wire ports, the harness slot, the module's lead groove) and keep it out of the check. Check whether the middle (1.25 mm) and index (1.55 mm) port-end walls are such openings: if they are, name them; if not, fix them.
  3. **Re-run in full** (no `--quick`): every §4 check, the holding check, `analyze_printability` (frame standing, index variant on its back), `thumb_kinematics.py --check`, the exports and `hand_parts.json`. Update the README's progress log.
  - Change no other geometry. Report each change and check with its numbers, and the params added.
- **Job B3 outcome (done 2026-11-25, commit e7c21cf).**
  - **Gallery fixed:** every branch now keeps ≥ 1.71 mm to the outside.
  - **No screw position met all three limits as written.** 75 points pass the cut and tunnel limits, but each leaves the head counterbore ≤ 0.6 mm from the shelf's front edge, or breaks through it.
  - The last 2 mm of three port branches are 1.24–1.42 mm from the outside.
  - **The main session decided:**
    1. **Second index-block screw at block (−4.5, −18.0)**, B3's candidate 1:
       - shelf hole + counterbore 0.85 mm from the thumb's clearance cut. My 1.0 limit double-counted the cut's 0.6 grow: the real thumb parts are 1.45 mm away;
       - counterbore to the shelf's front edge 1.10 mm;
       - pilot walls ≥ 1.67;
       - holding check M3 77 N, M2 46 N: pass.
    2. **Neck each gallery port branch's last 3 mm from Ø4 to Ø3** with a 45° transition, still wider than the block's Ø2.5 port, to bring those walls to ≥ 1.6.
- **Job C: documents and numbers (Sonnet, effort high).** Starts from the final frame run.
  - The palm_frame_v1 README (plain language, glossary terms explained, assembly and service, checks, unverified list) and the renders of §5.
  - thumb_v1's README mount section.
  - `research/calcs/phase2_checks.py` pointed at palm_frame_v1's `hand_parts.json` and re-run (report the device mass).
  - `research/calcs/bom.py` (inserts and screws for the mount and frame; regenerate the parts list).
  - A short §15 in study 12 ("Phase 3: the real frame").
