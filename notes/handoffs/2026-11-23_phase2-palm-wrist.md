# Handoff: finish Phase 2 — palm, wrist interface, thumb tendon, Phase 2 checks

_Written 2026-11-23 at the end of session 4, for the next Claude session (Opus, effort xhigh). Read `notes/STATUS.md` first; this file says what to do next and where to stop._

## 1. Your job, and where to stop
Phase 2 ("Dimensions") is about two-thirds done. The finger, the thumb geometry, the forearm and the materials are settled. What's missing is everything **between the wrist and the knuckles**. Then come the Phase 2 checks and a checkpoint with Ahaan.

**Do, in this order:**
1. **Palm and wrist interface layout** (§3): parameters in `params/`, a palm layout study, and a checked layout model `cad/palm_layout_v0/`.
2. **Thumb tendon route and moment arms** (§4).
3. **Phase 2 checks** (§5): force, travel, stress, mass, for the whole hand + forearm.
4. **Phase 2 checkpoint package for Ahaan** (§6).

**Stop and write the next handoff** (`notes/handoffs/<date>_<topic>.md`, plus STATUS) when §6 is ready, before any Phase 3 work.

Hand off earlier if any of these happen:
- the palm forces a thumb re-solve that **fails** (new decision for Ahaan);
- bench results arrive that move many params at once (calipered motors, the coupon);
- the conversation has been compacted twice (quality drops; a fresh session with a handoff is better).

## 2. What is settled (don't reopen without asking Ahaan)
- **D-024 frame:** +X ulnar (little finger), +Y distal, +Z dorsal, origin at the wrist-plane centre. Thumb side −X: always write `P.RADIAL`, and take thumb geometry from `P.thumb_frame(stop)`.
- **Fingers (D-014, `cad/finger_v1`):**
  - Ø3 steel pins; MCP + PIP joints; DIP fixed at 20°.
  - One flexor tendon, elastic-cord return.
  - Prints on its back with no supports. Heel stops against the fork's slot wall.
  - **Fingertip end corners R4.5 (D-028, `FINGERTIP_END_R`).** The palm's knuckle forks must use finger_v1's fork design (`F.fork_slot`, heel stop, no bar).
- **Thumb (D-015, D-028; study 04a):**
  - Passive swing between two click-stops, flexion by motor.
  - Pivot (−41.9, 54.5, −7.5); opposed stop 38.1° (passes 37.5–38.5); links 24.7 / 31.2 mm; margin only +0.010.
  - The real thumb's opposed stop must be **adjustable** (≈ ±2°): set screw, swappable insert, or similar. The printed thumb rig (`cad/thumb_rig_v0`) decides the final angle.
- **Forearm (D-027, study 10, layout B):**
  - 230 mm long. The tension adjusters and couplers sit on the **forearm side** of the wrist, in the service bay behind the wrist bulkhead (y 0 to −5).
  - The hand detaches from the forearm: lift the front cover, unhook 5 couplers, unplug the 12-pin connector, undo the wrist screws.
  - **Where each tendon crosses the wrist plane is fixed: `P.WRIST_TENDON_XZ`.** The palm's tendon fan-out starts there.
- **Materials (D-025):**
  - Palm and hand structure in **PETG** on the X1E; pads TPU 95A; PLA for fixtures only.
  - Aluminium only as 2.5D plates, **machined by the shop teacher from our Fusion model plus a dimensioned drawing**.
  - Steady stress in printed parts ≤ 5 MPa (`SUSTAINED_STRESS_MAX`); across-layer strength × 0.4 (`Z_STRENGTH_FACTOR`).
- **Tendons (D-013, rules 9, 11, 12):**
  - PE braid in 2 × 4 mm PTFE sheaths through the fixed wrist; free spans at the finger joints (Ahaan: guides later).
  - `TENDON_TRAVEL` 25.5 mm.
  - Every bend the tendon slides over gets a PTFE liner or a polished steel pin.
  - The thumb tendon turns onto the pivot axis over a **683ZZ bearing idler** (study 02 §6).

## 3. Palm and wrist interface (main task)
**What the palm must hold:**
- **Four finger knuckle forks:**
  - spacing `FINGER_PITCH` 19.5, the knuckle arc `MCP_Y` 91.8 with `MCP_Y_OFFSETS`;
  - pins `MCP_PIN_DORSAL_OFFSET` above mid-depth;
  - flexion relief behind each pin (rule 6), 10 mm at the MCP;
  - the tongue clearance behind the pin (rule 23).
- **Thumb socket:**
  - the hollow swing pivot at `THUMB_PIVOT` along the swing axis `u`, with the two click-stops (opposed one adjustable);
  - the **bending cut-out** for the first 18 mm of the thumb's proximal link (rule 22, `knuckle_sweep()` in `cad/thumb_rig_v0`).
- **Tendon fan-out:** the five sheaths enter at the wrist (`WRIST_TENDON_XZ`) and stop at sheath end stops in the palm; then free tendon to each knuckle.
  - Keep each sheath's total bend small (study 02 calc §4 assumed ≈ 35° of fan-out for 88–94 % efficiency).
  - Where the tendon leaves the sheath and enters the finger's MCP channel, follow rule 11 (liner or pin at any bend).
  - Thumb: its sheath runs across the palm base to the hollow pivot, then over the 683ZZ idler onto the pivot axis.
- **Wrist joint, hand side:** how the palm bolts to the forearm's wrist bulkhead (fixed wrist).
  - Inserts or screws, alignment features, the 12-pin hand connector.
  - Wire channels for 5 fingertip pressure sensors and the thumb (D-017). The sensor tail route waits for the real sensor (STATUS open problem 7). Leave a channel and say so.
- **Palm shell:** `PALM_WIDTH` 84.5, `PALM_THICKNESS` 26 (≈ reference hand).
  - Decide the split (e.g. palmar base + dorsal cover, or one piece + cover) for support-free PETG printing (rules 17, 18a–c) and for assembly access to the sheaths and pins.

**How:**
1. **Ask Ahaan first (one AskUserQuestion round, options + recommendation)** about anything that changes the plan. Likely candidates:
   - palm split and assembly order;
   - the adjustable-stop mechanism;
   - how the hand fastens to the wrist bulkhead (screws into heat-set inserts is the default until the coupon decides the fastener standard);
   - a cosmetic cover or not.
2. Write a short study `research/trade-studies/12-palm-and-wrist.md` (plain language, "In plain terms", terms explained, sources and verified-vs-estimated marks, like 10 and 11). Index it in `research/README.md`.
3. Put shared palm and wrist values in `params/` (palm section), **committed on their own with the reason**.
4. Build `cad/palm_layout_v0/palm_layout_v0.py`: a layout model, not print-ready parts, like `cad/forearm_layout_v0`. Run it via `uv` (CLAUDE.md Setup notes). Check:
   - fingers 0–90° at every knuckle with zero overlap;
   - thumb at both stops plus its knuckle sweep 0–60° clear of the palm;
   - each sheath's bend radius and total bend;
   - walls ≥ `MIN_WALL`;
   - pin bearing stress < 5 MPa;
   - augura printability of the printable shells in their print pose.
   Render, then sync to Fusion (`tools/fusion_sync.py`, add the folder to `FOLDERS`).
5. **If the palm moves anything 04a assumed** (MCP positions, palm box edges, palm thickness, pivot neighbourhood), re-run `python -I research/calcs/thumb_kinematics.py --check`.
   - If the margin drops below 0, the thumb must be re-solved: study 04a, `--pf-multistart`.
   - Hand that search to an Opus subagent; it takes 30–40 min of compute.
   - If it still fails, stop and ask Ahaan (D-028's alternatives are the menu).

## 4. Thumb tendon route
Path: through the hollow pivot, over the 683ZZ idler, then round the knuckle. The −57° fork angle means ≈ 60–100° of wrap when the thumb is open (STATUS open problem 2).

Work out:
- the moment arms at the thumb MCP and IP across 0–60° / 0–80°;
- the tendon travel the thumb needs;
- whether the closing path matches `THUMB_CLOSE_PATH_THETA` (3.8°, the thumb's IP-vs-MCP rate the 04a design assumes);
- friction losses (rule 11);
- whether one thumb drive (slot P1, front palmar) gives enough pinch force.

Add the route to the palm layout model. If the route can't give the assumed closing path, that's an 04a input change: re-run `--check` and report.

## 5. Phase 2 checks (all as scripts in `research/calcs/`, re-runnable)
- **Force:** fingertip and pinch force per digit from motor stall torque, spool radius, sheath and liner friction, and moment arms. Extend `finger_statics.py`; keep D-021's targets and state them honestly.
- **Travel:** tendon travel per digit vs spool turns and the encoder count; free spans vs guides (rule 9).
- **Stress:**
  - pin bearing and lug stresses in PETG (< 5 MPa steady);
  - the wrist joint under a 0.5 kg object at the fingertips;
  - the stand plate (forearm horizontal case 1.24 + 1.55 N·m, study 10).
- **Mass and balance:** CAD volumes × `P.DENSITY[P.MATERIAL[...]]` for hand + forearm (forearm ≈ 592 g already). Target ≤ 1 kg total.
- **Heat:** confirm motors and drivers sit only against PC/ASA or aluminium (rule 19b).

## 6. Phase 2 checkpoint package (the stopping point)
- **A team-facing .docx** (`tools/docx_helpers.py`, plain language, glossary, "In plain terms"; **not** Claude Docs). Contents:
  - the full dimension set;
  - one picture per module;
  - the checks with pass/fail;
  - what is still PROVISIONAL and which bench test settles it;
  - the decisions Ahaan must make before Phase 3.
- Update `notes/STATUS.md`, `DECISIONS.md` (new D-0xx entries), `DESIGN_RULES.md` and `OPEN_QUESTIONS.md`.
- Then write the next handoff. Phase 3 is real part CAD; Stage 1 rig build, then the hand.

## 7. Results that may arrive from the team meanwhile
| Result | Do |
|---|---|
| Coupon printed (`research/print-tolerances.md`) | Set `CLEAR_*` in params (own commit); re-export the affected parts; decide the fastener standard (heat-set inserts vs printed threads). |
| finger_v1 hand-pull tests | Guides vs free spans (rule 9); stop angles; friction. |
| Thumb rig tests | Move `THUMB_PHI_OPPOSED` toward the best carrier; re-run `--check` and the rig script. If no carrier pinches, ask Ahaan about the fixed-thumb fallback. |
| Motors calipered (T0) | Update `params/N20`; re-run `cad/drive_v0` and `cad/forearm_layout_v0`. The encoder plug direction may add ≈ 6 mm per drive (study 10 §11). |
| School checks (see OPEN_QUESTIONS) | Aluminium alloy and thickness → `AL_STOCK_T`; TPU diameter; Form 3 resins; lathe; the PC fume rule. |
| Forearm thickness measured | Replace the 0.80 / 0.85 × width assumption in `FOREARM_STATIONS`; re-run the forearm layout. |
| (Any time; a cheap Sonnet job) | Add D-026's parts to `research/calcs/bom.py`: cradle contacts rated ≥ 5 A (or a 2 × 18650 holder), a 2-bay Li-ion charger, a GX12 8-pin pair, a USB-C panel extension. Drop the 2S balance charger if nothing else needs it. Regenerate the sheet and study 08, and report the new total against the $350 cap. |

## 8. Working rules (from CLAUDE.md and Ahaan's preferences)
- **Commits:** Ahaan Nigam is the sole author. **No Co-authored-by or other AI credit.** Short plain subjects. Work on `main`, push to `origin/main`. Params changes go in their own commit with the reason.
- **CLAUDE.md is local only now** (gitignored by Ahaan). Edit it freely, but it won't be committed.
- **Ask early and often:** options + a recommendation (first option, "(Recommended)"). Tell Ahaan explicitly when to pause, test or restart something.
- **Keep costs low:**
  - Pick the subagent model for the task (CLAUDE.md): Opus for judgement (design, geometry solves, reviews); **Sonnet on high/xhigh for well-outlined tasks** (wiring params into scripts, text updates from settled decisions, re-running checks).
  - Don't resume a finished agent with a huge context when a fresh, well-briefed one is cheaper.
- **Fusion:** every new or changed part goes to project **Odinv1** with `tools/fusion_sync.py`. Have no other Fusion document open while it runs. A big update can time out on the tool side while Fusion keeps working: check open documents and versions afterwards.
- **Before calling a part done** (CLAUDE.md): renders, key dimensions, fits against mating parts, augura printability, unverified items noted, Fusion sync.
- **Team documents:** .docx files, plain language, no "what changed" lists.

## 9. Files to read for this job
1. `notes/STATUS.md`
2. `notes/DESIGN_RULES.md`: all of it, especially 5–11, 17–19f and 21–26.
3. `params/odin_params.py`: hand layout, thumb, forearm and wrist sections.
4. `cad/finger_v1/finger_v1.py` (fork and tongue builders), `cad/thumb_rig_v0/thumb_rig_v0.py` (a palm block with forks, thumb socket and bending cut-out: the nearest thing to a palm so far).
5. `research/trade-studies/02-actuator-placement.md` §4–6 (sheaths, wrist plate, thumb route), `04-thumb.md`, `04a-thumb-kinematics.md` ("Tip-shape check"), `10-forearm-packaging.md` §4–6 (wrist bay and tendon crossing points), `11-materials-and-processes.md` §6.
6. `research/calcs/finger_statics.py`, `thumb_kinematics.py --check`.
