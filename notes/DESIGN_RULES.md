# Design rules learned (living list)

Rules that came out of calculations, CAD checks or tests. Every part designed from now on follows them, and each rule says where it came from. Add a rule whenever a check or test teaches something general. If a later test overturns one, strike it through and say why.

## Fingers and joints
1. **Two free joints per finger, tip fixed at ≈ 20°.** A fingertip contact on a 3-free-joint, 1-tendon finger can't balance. (calc `finger_statics.py` §2; D-014)
2. **Moment-arm ratio r_MCP / r_PIP ≈ 1.3–1.4** (7.5 / 5.5 mm). The 6 / 5 pair lets the pad slip at μ 0.6. (calc §2)
3. **Ø3 mm steel pins; sustained PLA bearing stress < 5 MPa.** (lit. file takeaway 9; D-014)
4. **Pin holes:** press fit in the outer fork lugs, running fit (+0.2 mm, coupon-confirmed) in the tongue. Drill to size after printing. (lit. takeaway 9; finger_v0)
5. **Pin sits dorsal of the finger's mid-depth** (MCP 2.1 mm, PIP 0.7 mm), so the palm-side tendon gets its moment arm with ≥ 3.9 mm of wall over the pin. (calc §7)
6. **Flexion relief behind every joint:** a link bent 90° swings its palm face to (its depth below the pin) *behind* the pin, about 10 mm at the MCP. The palm must have no material there below the fork-lug circle, and the same goes for each link under the next joint. Otherwise the joint jams at ≈ 50°. (finger_v0 CAD check, 2026-11-22)
7. **Fork-lug ends are circles about the pin, and the next link's body starts ≥ 0.5 mm beyond that circle;** tongue ends are circles too. This gives zero interference over 0–90°. (finger_v0)
8. **Hyperextension stop = a bar across the fork slot on the back, 0.2 mm above the tongue.** It engages just past straight. (finger_v0)
9. **Tendon free spans make the moment arm vary** (MCP 5.7–10.3 mm over 0–90°) and need ≈ 25.5 mm of travel instead of 20.4. Either size the actuator for it (current `TENDON_TRAVEL`) or add constant-radius guides at the joints. Phase 2 decides. (finger_v0 geometry calc)
10. **Keep anchor knots out of the tendon path:** cord holes run beside the tendon channel with ≥ 2 mm wall. (finger_v0)

## Tendons and friction
11. **Every bend the tendon slides over gets a PTFE liner or a polished steel pin**, never a bare printed edge. A fully bent finger alone wraps ≈ 180°, which costs ≈ 30 % even on PTFE. (calc §4; lit. §2.7)
12. **PE braid PE6–PE10 (0.40–0.52 mm); a tension adjuster on every tendon** (braid creeps). (lit. takeaway 10)

## Drives
13. **Spool on its own bearing(s):** the N20 shaft takes only 0.25–0.5 kgf of side load. (actuators.md §2)
14. **Spool radius ≤ 3.5 mm**, so 40 N stays ≤ 1.43 kg·cm (generic gear limit assumed 1.5). (01-actuator)
15. **6 V motor windings only** on the 2S pack. (01-actuator)

## Printing (PLA, school printer: refine after the coupon)
16. **Print the clearance coupon first**; all clearances live in `params/` (`CLEAR_*`). (D-023)
17. **Layers along the finger** (finger lying on its side or back), never upright. Z strength is only 30–50 % of XY. (lit. takeaway 6)
18. **Forks and tongues printed on their side create unsupported ceilings.** The test finger needs tree supports; final parts should be redesigned to print support-free (sloped ceilings, teardrop holes, the tip curl shaped on the palm side). (finger_v0 printability check)
19. **No PLA near heat:** keep motors and drivers away from load-bearing PLA (creep from ≈ 40 °C). (lit. takeaway 7)

## Workflow
20. **Shared dimensions only in `params/`**; CAD scripts import them and run via `uv` (the MCP sandbox can't import them). Inspect in the MCP session. (CLAUDE.md Setup notes)
