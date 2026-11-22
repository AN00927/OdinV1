# Fingers, joints, tendons and printed structure: material data and design precedent

Literature and datasheet review for Odin Pro V1 (research input for Phase 1; not a team-facing document).
Compiled 2026-11-21. Scope: printed TPU and PLA, fasteners in PLA, tendon materials and friction, joint mechanisms used by other hands, force and task targets.

**How to read the status labels**

| Label | Meaning |
| --- | --- |
| **V** (verified) | I read the number in the cited source (datasheet, paper text or abstract, figure). Values read off a graph are marked "graph". |
| **S** (summary only) | The number came from a search-engine summary or snippet of the cited page; I did not open the page myself. Treat it as likely but check before relying on it. |
| **E** (estimate) | My own calculation or engineering judgement, built on the cited data. Shows the working. |

Source numbers in square brackets refer to Section 5.

---

## 1. Design-relevant takeaways

1. **TPU stiffness cannot be taken from a datasheet.** The quoted Young's modulus of "95A" TPU ranges from 9.4 MPa to 67 MPa depending on brand, sheet revision and test method [2][3][4][5] (V/S); NinjaFlex 85A is 12 MPa [1] (V). TPU is non-linear (stress at 100% strain 10.5–11.1 MPa, at 300% 20–21 MPa [2][5], V) and softens on the first few loadings before stabilising [11] (V). A flexure's stiffness also goes with thickness cubed, so a ±0.1 mm print error on a 1.0 mm hinge changes stiffness by about −27%/+33% (E). **Plan:** print hinge coupons on the school printer with the actual filament, pre-cycle them about 10 times, then measure torque against angle.
2. **TPU must bend along its layers, never across them.** Printed TPU has nearly the same modulus in every direction (UltiMaker 67 MPa XY vs 56 MPa Z; BASF 48.4 vs 46.7 MPa), but its strength and stretch collapse across layers: break stress 23.7–44.2 MPa (XY) vs 6.4–12.2 MPa (Z), elongation >560–661% vs 82–192%, tear strength 90 kN/m (XY) vs 14 kN/m (ZX) [4][5] (V). **Plan:** lay every flexure flat in the XY plane, with its long axis (the bending-strain direction) along the extrusion lines and with perimeters (contours) running along the hinge [9] (V). Dry the filament; drying it longer raises stiffness and strength [10] (V).
3. **Bending fatigue of TPU in XY is unlikely to be what limits life.** Five unloaded NinjaFlex living hinges (1.5 mm long × 1.0 mm thick × 25 mm wide), folded 180° at 2.22 Hz, all passed **>2,000,000 cycles with no visible damage**. Under the same test PLA lasted 163 ± 30 cycles, nylon 199, PETG 857 and PP about 1.07 million [8] (V). The pure-bending surface-strain estimate for that hinge is about 100% (ε ≈ tθ/2L = 1.0·π/3.0) (E), so printed TPU tolerates large cyclic strain when nothing else loads it. I found **no published strain-life (ε–N) curve for printed TPU**. **Suggested starting limit (E):** keep the flexure surface strain at or below 20% along the layers (it gives margin for tendon-induced combined loading), and design so there is essentially no bending strain across the layers.
4. **Expect a TPU or urethane spring to lose 20–40% of its return force when held bent.** A cast polyurethane 90A flexure held at 0.54 rad (31°) lost **29% of its torque in 30 min** (k(t) = 0.176 + 0.0303e^(−0.0156t) + 0.0437e^(−0.00125t) N·m/rad, t in s) [12] (V). BASF TPU 95A shows **38% compression set after 72 h at 23 °C and 90% after 24 h at 70 °C** [5] (V). **Plan:** size the return spring at 1.5–2× the needed force (E), store the hand open, keep it out of hot cars, and measure overnight relaxation on a coupon. If the loss is too large, use a steel torsion spring or an elastic-cord return, or carry the load in a pin joint and use TPU only as the spring.
5. **A plain TPU flexure probably cannot carry the tendon's compression load on its own (E).** The tendon pulls the two segments together with roughly T + F ≈ 20–60 N. Taking a 10 mm wide × 1.0 mm thick × 6 mm long strip with E = 30 MPa, fixed at both ends (K = 0.5), the Euler buckling load is P = π²EI/(KL)² ≈ 27 N. The strip would therefore buckle or shift at normal grip forces. Precedents work around this. SDM used deep (12.7 mm) cast flexures and modest loads [12]. MERO used rolling-contact surfaces held by elastic ligaments [36]. Commercial hands use pins and linkages [38]. **Implication:** if TPU is used, add a contact or rolling surface that carries the compression (hybrid joint), or use TPU only as the return spring.
6. **PLA is stiff in every direction but weak and brittle across layers.** UltiMaker PLA (well-tuned printer): E = 3250/3292/3071 MPa (XY/YZ/Z); break stress 45.5/56.0/33.1 MPa; elongation at break 7.8/4.2/2.0% [16] (V). In another study, upright (Z) prints were about 91% weaker than on-edge prints (55 MPa) [17] (V). **Design assumption (E):** Z strength is 30–50% of XY. Print the finger segments lying on their side, with the pin axis vertical (Z), so that finger bending stresses and pin-bearing loads stay within layers, and so the pin holes come out round.
7. **PLA softens around 55–60 °C and creeps under sustained load.** Tg 59.1 °C, HDT 58.8 °C at 0.455 MPa, Vicat 64.5 °C [16] (V). Over 3 h tensile creep on a Type IV bar, creep was about 70 µm at 25 °C/10 MPa, about 290 µm at 25 °C/20 MPa and about 1.8 mm at 40 °C/20 MPa; at 60 °C the bars **ruptured** within about 25 min (10 MPa) and about 1–2 min (20 MPa) [18] (V, graph). **Plan (E):** keep sustained stresses in PLA (pin bearing, screw bosses, tendon anchors) below about 5 MPa, warn users about hot cars and dashboards, and never use PLA as a spring or living hinge.
8. **Heat-set inserts are far stronger than needed.** M3 brass heat-set inserts in PLA pulled out at 1354–1552 N peak (27 specimens) [19] (V), about 30× a 50 N tendon load. Design rules: at least 70% infill around the insert and a wall of at least 2.4 mm around the pre-hole [20] (V). Harsh ageing (thermal, humidity, UV) cut pull-out by about 70% in another study [24] (V). No M2/M2.5 data was found; my guess is roughly 40–60% of the M3 value (E). Self-tapping screws into printed holes are adequate for parts that are rarely taken apart [21][22]. Avoid printed threads at M2–M3.
9. **Printed pin joints in PLA:** 10 mm PLA joints turned with the least resistance at **0.15–0.25 mm clearance** [26] (S). For small steel pins (E): print the hole about 0.1–0.2 mm undersize, then drill or ream it to the pin size plus about 0.05–0.1 mm. Dry PLA on steel has a sliding friction coefficient of about 0.3–0.5 (0.49 measured [27], S). Wear of the PLA by a smooth steel pin is small at finger sliding distances (E: a Ø2 mm pin turning 90° and back slides about 3.1 mm per cycle, so 100k cycles is about 0.31 km, roughly 5 µm of wear at 15.2 µm/km [27]). Holes going oval from creep, and the tendon sawing grooves into PLA edges, are the bigger risks. Bearing stress (E): a 60 N joint load on a Ø3 mm pin in two 2.5 mm lugs gives about 4 MPa; on a Ø2 mm pin in 2 mm lugs about 7.5 MPa. **Prefer pins of Ø3 mm or more.**
10. **Tendon: use braided UHMWPE (Dyneema/"PE braid") of about 0.4–0.5 mm.** Nominal strength by size: PE4 0.33 mm ≈ 50 lb (222 N), PE6 0.405 mm ≈ 80 lb (356 N), PE10 0.52 mm ≈ 120 lb (534 N) [28] (V for the chart; brand ratings vary by about ±20–40% [28] S). Knots in braid keep only about 63–80% of the line's strength [29] (S). Worked example (E): 50 N peak × safety factor 3 ÷ knot efficiency 0.6 = 250 N rated needed, so use PE6–PE10. 0.5 mm braid at 50 N sits at about 9% of its rating, which also limits creep. Braid stretches 3–5% before breaking, versus 20–30% for nylon monofilament [30] (S), so nylon is too stretchy for precise control. Dyneema creeps under sustained load (DLR measured tendon-position drift) [32] (V), so **include a tension adjuster**. Over small pulleys Dyneema outlasted steel cable of the same diameter about 100× [32] (V).
11. **Tendon friction is the largest hidden loss.** Capstan law: T_out = T_in·e^(−μθ). When a finger is fully closed its tendon turns through roughly the sum of its joint angles (about 90 + 100 + 80 = 270° = 4.7 rad) wherever it slides over curved guides rather than rollers. With μ = 0.3 (braid on printed PLA, estimated), only about 24% of the tendon force reaches the DIP; with μ = 0.1 (on PTFE or polished steel, estimated), about 62% (E). Friction losses reached 30% across 7 pulleys in the DLR Awiwi finger [32] (V). Cheap PTFE tube varies: a standard PTFE tube showed "relatively high friction", while better-extruded PTFE (a 3D-printer feeder tube) and a metal spring tube did better [35] (V). **Plan:** line every bend with PTFE or use polished steel pins or rollers, keep the palm routing nearly straight, and measure the loss with a hanging weight and a luggage scale.
12. **Flexion order in an underactuated finger is set by moment arm ÷ stiffness.** With a spring at each joint, the free-motion balance is T·r_i = k_i·(θ_i − θ_i0) (E, standard statics; this is the approach used in [13]), so the joint with the largest r_i/k_i bends first. SDM: proximal:distal stiffness ratio **0.19**, rest angles **25°/45°**; "the distal joint moves very little until the proximal joint completes its full range of motion" [12] (V). Successor designs used **1:5** [41] (S). Dollar & Howe recommend a proximal:distal torque ratio (normalised by stiffness) of about **0.6** for poor object-position information and about **1.0** for good information [13] (V). A warning from the Tact paper: the Dextrus finger, tendon-driven with a free DIP, flexed in sequence, looked unnatural and produced only **1.7 N** at the tip, against 4.2 N for Tact's four-bar finger and 3–16 N for commercial fingers [39][38] (V). Tendon-sheath friction drops the tension toward the tip, so it also shifts flexion toward the proximal joints (E).
13. **Targets set by commercial hands (all measured by Belter et al. [38], V):** power grip 62–77 N; palmar/tripod 11–78 N; lateral 16–51 N; individual fingertip holding force 3–16 N; finger speed 37.8–103.3 °/s for fingers, thumbs 36.6–110.6 °/s (pick-and-place needs 172–200 °/s); hand 420–615 g; full system as worn 527–746 g. Proposed ADL grip minimums: 45 N (Vinet) to 68 N (Heckathorne) [38] (V). Odin's targets (pinch ≥ 3 N, tripod ≥ 8 N, power ≥ 25 N) sit **below** every commercial hand measured. That is defensible for a student prototype but should be stated as such.
14. **Range of motion:** people use only part of their finger joint range in daily tasks (functional mean MCP 61°, PIP 60°, DIP 39° [47], S). Commercial hands use MCP 0–90°, PIP 0–90° and a DIP fixed at about 20° [38][39] (V). Odin's planned 90/100/80° is ample. A 0–90° range per joint, as on the MERO rolling-contact hand [36] (V), is enough.

---

## 2. Material property tables

### 2.1 TPU filaments (printed unless noted)

| Material | Shore | Young's modulus | Strength | Elongation at break | Test, orientation, notes | Src | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NinjaTek NinjaFlex | 85A | 12 MPa | 26 MPa UTS; yield 4 MPa at 65% | 660% | ASTM D638 Type IV, 100% fill, diagonal infill; orientation not stated | [1] | V |
| NinjaTek Cheetah | 95A | 26 MPa | 39 MPa UTS; yield 9 MPa at 55% | 580% | same | [1] | V |
| Polymaker PolyFlex TPU95 (current TDS) | 95A | 33.6 ± 0.9 MPa (XY) | stress at 100/200/300/400% strain: 11.1/15.0/21.0/25.8 MPa | 551 ± 24% (XY) | ISO 37; printed 230 °C, 100% infill, 2 shells; no Z data | [2] | V |
| Polymaker PolyFlex TPU95 (older TDS) | 95A | 9.4 ± 0.3 MPa | n/a | 330 ± 15% | ISO 527 / GB/T 1040 | [3] | S |
| UltiMaker TPU 95A | 96A / 48D | 67 ± 6 (XY), 67 ± 2 (YZ), 56 ± 3 (Z) MPa | break 23.7 (XY), 37.9 (YZ), **6.4 (Z)** MPa; no yield | >560% (XY), >700% (YZ), **82 ± 18% (Z)** | ASTM D3039; flexural modulus 62.6/55.1/62.6 MPa; Charpy notched 36 kJ/m²; HDT 50.3 °C; 0.4 mm nozzle, 0.15 mm layers, 100% infill | [4] | V |
| BASF Ultrafuse TPU 95A | 92A / 45D | 48.4 (XY), 46.7 (ZX) MPa | break 44.2 (XY), **12.2 (ZX)** MPa; stress at 50% strain 8.3/7.9 MPa | 661% (XY), **192% (ZX)** | ISO 527; tear strength 90 (XY), 8 (XZ), 14 (ZX) kN/m; **compression set 38% (23 °C, 72 h), 90% (70 °C, 24 h)**; Tg −25 °C; abrasion 64 mm³ | [5] | V |
| eSUN eTPU-95A | 95A | n/a | 35 MPa | ≥800% | GB/T 1040; aggregator/retailer copy of TDS V4.0 | [6] | S |
| SUNLU TPU 95A | 95A | n/a | 31 ± 3 MPa | >900% | retailer page | [7] | S |
| Push Plastic TPU (lab test) | n/a | n/a | 12.4 MPa UTS (3 specimens) | n/a | 100% infill, 0/90 lines, 0.2 mm layers, 210 °C | [54] | V |
| Overture TPU | 95A | not found | not found | not found | gap | n/a | n/a |

Spread: XY break strength 12–44 MPa and modulus 9–67 MPa across these sources. The differences come from test standards (ISO 37 vs ISO 527 vs ASTM D638/D3039), strain rate, print settings and moisture [10], not only from the brand.

### 2.2 TPU behaviour relevant to flexures

| Property | Data | Src | Status |
| --- | --- | --- | --- |
| Folding endurance, NinjaFlex living hinge | 1.5 × 1.0 × 25 mm hinge, 180° folds, 2.22 Hz, servo rig, unloaded, pre-bent 10× at 80 °C: **>2,000,000 cycles (5/5), no surface damage**. PLA 163 ± 30, nylon 12: 199 ± 57, PETG 857 ± 93, PP 1,071,928 ± 57,456 | [8] | V |
| Same TPU hinge, axial pull | 0.59 kgf (≈ 5.8 N) before 100 µm of axial movement; 27.3 ± 6.0 kgf (≈ 267 N) to break | [8] | V |
| Estimated surface strain in that test | ≈ tθ/2L = 1.0 × π / (2 × 1.5) ≈ 100% (pure-bending upper estimate; the real strain spreads and is lower) | n/a | E |
| Urethane flexure stress relaxation | SDM IE90A flexure at 0.54 rad: torque −29% in 30 min; second-order Kelvin fit above; flexure deflection nearly linear with torque; centre of rotation moves slightly with angle | [12] | V |
| Compression set | 38% (23 °C/72 h), 90% (70 °C/24 h), BASF TPU 95A | [5] | V |
| First-cycle softening (Mullins effect) | Most softening happens in the first loadings, after which the response stabilises (two printed TPUs) | [11] | V |
| Print parameters | Contours essential; alternating 0/90° or ±45° raster recommended; unidirectional 90° infill without outlines delaminated. Raster angle has little effect at low strain | [9] | V |
| Moisture and raster | Filament dried 8 h gave higher stress and modulus than 3 h. 90° raster fails at lower strain (weak interlayer bond); 0° raster shows the largest absolute stress relaxation | [10] | V |
| Co-printed PLA–TPU flexures | 6 interface/material groups: cylindrical and tapered interfaces met the strength target, but **all groups struggled in fatigue** | [14] | V (abstract) |
| Pneumatic TPU bellows (different loading) | Mean 6410 cycles at 3 bar | [55] | S |
| Print orientation advice (hobby source) | Print flat so the hinge runs along the layers and bends across layer lines, not pulling them apart; 95A is a good default for living hinges | [51] | S (anecdotal) |

**Worked flexure example (E)**, for a 15 mm finger: w = 10 mm, t = 1.0 mm, L = 6 mm, E = 30 MPa (mid-range; true value 9–67 MPa).
I = wt³/12 = 0.83 mm⁴; k = EI/L ≈ 4.2 N·mm/rad (range 1.3–9.3 for E = 9–67); torque at 90° ≈ 6.5 N·mm; surface strain at 90° = tθ/2L ≈ 13%, at 100° ≈ 15%; tendon tension to hold the joint closed with a 5 mm moment arm ≈ 1.3 N. So the flexure takes only a few percent of the tendon budget. Its return torque is also small, so friction in the sheath and the drag of any cosmetic glove could stop the finger from fully reopening. Buckling under tendon compression, about 27 N for this strip, is the weak point (takeaway 5).

### 2.3 PLA (printed)

| Property | XY (flat) | YZ (side) | Z (upright) | Src | Status |
| --- | --- | --- | --- | --- | --- |
| Young's modulus | 3250 ± 119 MPa | 3292 ± 101 MPa | 3071 ± 181 MPa | [16] | V |
| Tensile yield | 52.5 MPa | 59.0 MPa | no yield | [16] | V |
| Tensile stress at break | 45.5 MPa | 56.0 MPa | 33.1 MPa | [16] | V |
| Elongation at break | 7.8% | 4.2% | 2.0% | [16] | V |
| Flexural modulus / strength | 3019 MPa / 96.8 MPa | 2894 / 101.3 MPa | 2740 / 52.0 MPa | [16] | V |
| Charpy notched; hardness | 3.9 kJ/m²; 84 Shore D | n/a | n/a | [16] | V |
| Thermal | Tg 59.1 °C; HDT 58.8 °C at 0.455 MPa; Vicat 64.5 °C; Tm 151.8 °C; density 1.24 g/cm³ | n/a | n/a | [16] | V |
| Other study, on-edge vs upright | 55 MPa, 3.5 GPa on edge; upright about 91% lower strength and 40% lower modulus; shear 36 MPa (45° flat) vs 18 MPa (upright) | n/a | n/a | [17] | V (abstract) |
| Another lab, flat | UTS 47.5 MPa | n/a | n/a | [54] | V |
| Living-hinge folding | 163 ± 30 cycles to failure (180° folds) | n/a | n/a | [8] | V |

UltiMaker test settings: 0.4 mm nozzle, 0.15 mm layers, 100% infill, 215×20×4 mm bars [16]. School-printer parts will probably be weaker in Z.

**PLA tensile creep, 3 h, Type IV bar, UltiMaker PLA** [18] (V, read from graphs, ±10%):

| Temperature | 10 MPa | 20 MPa |
| --- | --- | --- |
| 25 °C | ≈ 70 µm | ≈ 290 µm |
| 40 °C | ≈ 130 µm | ≈ 1.8 mm |
| 60 °C | rupture at about 25 min | rupture within about 1–2 min |

**Tribology:** PLA on steel, pin-on-disc, μk 0.492, wear 15.2 µm/km. Printed samples had lower wear and higher μ than injection-moulded ones; μ falls as sliding speed rises; sliding across the rasters gives higher μ than along them [27] (S).

### 2.4 Fastening in PLA

| Method | Data | Src | Status |
| --- | --- | --- | --- |
| M3 heat-set insert, PLA | Peak pull-out 1353.6 ± 7.5 to 1551.5 ± 20.4 N; walls 1.28–1.92 mm (20% more wall gave only 4.6% more force); cross-zag infill weakest; 2 of 27 failures came from defective insert threads; inserted at 190 °C | [19] | V (abstract) |
| Insert joint design | Infill in the joining zone ≥ 70% (biggest effect); wall around the pre-hole ≥ 2.4 mm (more gives no gain) | [20] | V (abstract) |
| Insert ageing | Harsh artificial ageing cut pull-out about 70%; joints still worked | [24] | V (abstract) |
| Inserts vs screws (CNC Kitchen) | Cheapest inserts pulled out more easily than an M3 screw in an undersized printed hole; mid-price beat expensive; in torque tests the M3 bolt failed first; any insert beats none for torque | [21] | V (qualitative) |
| Printed vs insert threads (SLS PA12, M8) | Printed 3.41 kN, heat-set 3.83 kN, Helicoil 4.78 kN | [23] | V (abstract) |
| Insert installation | Iron at printing temperature + 10 °C | [25] | S |
| Self-tapping screws | Pilot ≈ screw shank/minor diameter, tolerant of variation [22] (V); aim for 75–80% thread engagement [53] (S); PETG M3 hole 2.90 mm horizontal / 2.60 mm vertical [53] (S). Estimate for PLA M3 thread-forming: 2.5–2.7 mm; test on a coupon (E) | [22][53] | V/S/E |
| M2, M2.5 inserts in PLA | No data found | n/a | gap |

### 2.5 Printed pin joints: clearance and practice

| Item | Data | Src | Status |
| --- | --- | --- | --- |
| 10 mm PLA FFF rotational joint | Lowest running resistance at clearance 0.15–0.25 mm (measured by motor current) | [26] | S (abstract) |
| Print-in-place hinge (0.4 mm nozzle, 0.2 mm layers) | 0.30–0.40 mm gap; must exceed one layer height in Z and about one extrusion width in XY | [52] | S |
| Separately printed pin, inserted later | 0.15–0.25 mm per side (0.30–0.50 mm on diameter) | [52] | S |
| Note | Sources mix "per side" and "on diameter"; print a graded clearance coupon | [52] | S |
| Steel pin in PLA (practice) | Print undersize, then drill or ream; keep bearing stress at or below about 5 MPa (≥ Ø3 mm pin) | n/a | E |

### 2.6 Tendon materials

| Line | Diameter | Nominal strength | Stretch, creep, notes | Src | Status |
| --- | --- | --- | --- | --- | --- |
| PE braid PE1 / 1.5 / 2 / 3 | 0.165 / 0.205 / 0.235 / 0.285 mm | 15 / 20 / 25 / 35 lb (67 / 89 / 111 / 156 N) | Generic chart; PE number sets diameter only | [28] | V (chart) |
| PE braid PE4 / 5 / 6 | 0.330 / 0.370 / 0.405 mm | 50 / 60 / 80 lb (222 / 267 / 356 N) | same | [28] | V |
| PE braid PE10 / 12 / 14 | 0.520 / 0.570 / 0.620 mm | 120 / 140 / 160 lb (534 / 623 / 712 N) | The chart lists PE8 as 0.407 mm / 100 lb, which looks like an error in the source | [28] | V |
| Brand spread | n/a | YGK PE8 rated 80–113 lb; one brand's PE1.5 is 18 lb, another's 24 lb | Buy from a brand that publishes diameter and strength; AliExpress ratings unverified | [28] | S |
| Braid, knotted | n/a | Palomar about 63–80% of line strength; "a variety of knots should give >70%" | Efficiency only meaningful against measured, not labelled, strength | [29] | S |
| Braid elongation | n/a | n/a | <3% to just over 5% at break; nylon/fluoro monofilament 20–30%+ | [30] | S |
| HMPE creep (rope data) | n/a | n/a | At 20% of breaking load and about 20 °C: SK75 about 0.1%/month, SK78 about 0.033%/month (vendor model) | [31] | S |
| Dyneema in a robot hand (DLR Awiwi) | n/a | n/a | Creep made joint-position estimates drift (1.3 for Dyneema vs 0.3 for steel after 5 min, units probably degrees); Dyneema lasts about 100× steel over small pulleys; up to 30% friction loss across 7 pulleys | [32] | V |
| InMoov practice | about 0.75 mm | "200 lb" braid | Nylon not recommended (stretches); braided stainless leader wears printed holes; Palomar knot; washer at fingertip; springs in tubes keep tension | [43] | S |
| Nylon-coated stainless steel 7×7 (SDM) | 0.94 mm | 540 N | Run in nylon 11 tube, 3.2 mm OD / 2.0 mm ID | [12] | V |
| Stainless 7×7 (supplier) | 0.6 / 0.8 mm | 215.6 / 460.6 N | One supplier's chart | [37] | S |
| Braided steel cable (Tact) | n/a | n/a | Wound on a printed ABS spool | [39] | V |

### 2.7 Friction and the capstan equation

| Pair | μ | Src | Status |
| --- | --- | --- | --- |
| Dyneema Purity SGX yarn on metal (ASTM D3108) | < 0.10 | [33] | S |
| Steel rider on bulk UHMWPE | 0.05 ± 0.02 (1 rpm) to 0.13 ± 0.03 (800 rpm) | [34] | S |
| UHMWPE in general | "comparable to PTFE", lower than nylon or acetal | [56] | S |
| Elastic string on printed link (MERO joint model) | 0.25 (assumed model value) | [36] | V |
| PLA on steel | 0.49 (dry, pin-on-disc) | [27] | S |
| Four sheath types under a 2 kg load, 10–100 mm bend diameters (MM-Hand) | Standard PTFE: relatively high μ (extrusion/bore finish); higher-quality PTFE feeder tube: lower; metal spring tube: low; Shimano SP41 lubricated housing: low kinetic but high static friction. Numbers in figure only | [35] | V (qualitative) |
| **Braid on printed PLA guide** | **0.2–0.3 assumed; no measurement found** | n/a | E |

**Fraction of tendon tension transmitted, T_out/T_in = e^(−μθ)** (E):

| μ \ total wrap | 90° | 180° | 270° (fully closed finger) | 360° |
| --- | --- | --- | --- | --- |
| 0.05 | 0.92 | 0.85 | 0.79 | 0.73 |
| 0.10 | 0.85 | 0.73 | 0.62 | 0.53 |
| 0.20 | 0.73 | 0.53 | 0.39 | 0.28 |
| 0.30 | 0.62 | 0.39 | 0.24 | 0.15 |
| 0.50 | 0.46 | 0.21 | 0.09 | 0.04 |

Add the palm and forearm routing bends to the finger's joint angles. Friction also causes hysteresis: the finger needs more force to close than it gives back on opening, so a weak return spring may not reopen it fully.

**PTFE tube sizes (E, from general availability; not checked against a datasheet):** sellers commonly list 1 × 2 mm, 1.5 × 2.5 mm, 2 × 3 mm and 2 × 4 mm (ID × OD). A 0.4–0.5 mm braid runs easily in a 1 mm bore. The 2 × 4 mm 3D-printer Bowden tube is the easiest to find in good quality [35].

---

## 3. Mechanism precedent

| Design | Joints | Tendon / actuation | Return | Key numbers | Lessons for Odin | Src | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **SDM hand / grasper** (Dollar & Howe 2006) | Cast polyurethane flexures (IE90A), stiff links IE72DC, pads IE35A; flexures thin in plane, 12.7 mm deep | One nylon-coated 7×7 steel cable per finger (0.94 mm, 540 N) in nylon 11 tube (2 mm ID); underactuated, 2 joints | Flexures | Stiffness ratio 0.19 (prox/dist); rest angles 25°/45°; flexure torque −29% in 30 min; SDM finger 39 g vs 200 g aluminium | Stiffness ratio plus rest angle sets flexion order; flexure damping kills oscillation; relaxation is real | [12][13] | V |
| **Yale OpenHand** (Model T/T42/O) | T42 offers flexure-flexure, pivot-flexure or pivot-pivot fingers; cast PMC-780 urethane flexures, Vytaflex 30 pads | Spectra (UHMWPE) line; Dynamixel or hobby servo; Model O uses Dynamixel XM430 | Flexures, or springs/elastic bands for pin joints ("tendons can only pull") | Open source | Casting flexures cut part count and improves robustness; pin joints need their own return element | [40] | S |
| **e-NABLE Flexy-Hand 2** | Printed flexible-filament hinges (Filaflex per NIH 3D entry; NinjaFlex in other builds) | Tendons in internal channels with adjustable tensioners; nylon line or PowerPro Spectra braid; wrist-driven (body-powered, not confirmed in sources) | Flexible hinges; no elastic cords | A 2024 dissertation (Gallup) models NinjaFlex joint tendon-force vs flexion; numbers not retrieved | Flexure return works at low forces; nylon's stretch gives "adaptive" grip but loses force | [42][15] | S |
| **InMoov hand** | Printed pin joints (details not retrieved) | 2 braided lines per finger (flex + extend) on one servo horn (MG996R common); about 200 lb braid | Antagonistic extensor tendon; springs in tubes keep tension | n/a | Tendon slip and knotting are the main build problems; braided stainless wears printed holes; leave adjustment range | [43] | S |
| **Open Bionics Ada** (derived from Dextrus) | Printed fingers; BOM calls for 200 g NinjaFlex + 100 g PLA/ABS (flexible joints inferred) | 5 × Firgelli/Actuonix PQ12 linear actuators, tendon string | Flexible parts (inferred) | Actuators alone about US$330 | Linear actuators plus tendons is a proven open layout; Brunel hand: no data found | [44] | S |
| **Dextrus** (Open Hand Project) | Tendon-driven, free DIP | Tendon | n/a | 1.71 N fingertip force; 428 g | Free DIP plus tendon gave sequential, unnatural flexion and low tip force | [39] | V |
| **Tact** (Slade et al. 2015) | Four-bar coupled MCP–PIP, DIP fixed | DC motor with printed ABS spool winding braided steel cable; no non-backdrivable gearing (power drawn to hold) | Cable drives both ways; elastic band gives adaptive grip | 350 g; about US$250 total (motors about $70); tip force 4.21 N; 249.8 °/s | Slick plastic fingertips could not pinch a battery (needs rubber pads); linkages give consistent motion and more tip force than a pure tendon | [39] | V |
| **MERO hand** (Liu et al. 2019) | **Rolling-contact (CORE) joints**: cylinder (r = 5 mm) rolling on link, held by 2 elastic-string ligaments (2 mm rubber core, PP braid) | One elastic tendon per finger, 1 motor flexes all fingers, 12 g servo rotates thumb | Ligaments act like a torsion spring | 336 g without electronics; 220 mm long; each joint 0–90°; repeatability SD < 1.8° | Survives backward bend, sideways bend, twist and dislocation; MCP flexes first by design; elastic string stiffness very non-linear; motor stall needs a clutch | [36] | V |
| **i-Limb / i-Limb Pulse** | MCP + PIP, DIP fixed about 20° | Motor in finger, worm drive; tendon loop around a bearing at the finger base couples PIP to MCP (ratio 1.09) | Spring + tendon give compliance | 450–615 g; tip 3.1–11.2 N | Coupling by tendon loop is commercially proven | [38] | V |
| **Bebionic / v2** | MCP + PIP, DIP fixed | Linear drive in palm; four-bar rod (PIP:MCP 1.14) | Pinned slot lets the finger be forced closed without damage | 495–539 g; tip 12–16 N; power 62–77 N | Mechanical overload path protects the drive | [38] | V |
| **Vincent** | MCP + PIP | Motor in finger; two wire links (PIP:MCP 1.27) | Bent links act as springs | Large finger tip 4.8–8.4 N | n/a | [38] | V |
| **Michelangelo** | Single segment, MCP only (0–35°) | One central brushless motor, cam and links; second motor for thumb | Compliant plastic links (index, middle) and extension springs (ring, little) | 420 g hand; 746 g system; palmar 78 N | One drive for all fingers can still give high grip force | [38] | V |
| **HACKberry** (exiii) | not retrieved | Arduino Micro; myoelectric | n/a | < US$300; open source | Gap: check GitHub BOM | [46] | S |
| **Open Bionics Hero** (commercial) | not retrieved | 4–5 motors | n/a | Hand 280–340 g (retailer); whole prosthesis < 1 kg; Hero RGD 25 N finger grip; Hero PRO up to 80 N grip | Lightest commercial reference | [45] | S |

**Return-method comparison (summary of the above, E):**

| Return method | Precedent | Pros | Cons / unknowns |
| --- | --- | --- | --- |
| TPU flexure (printed) | Flexy-Hand, Ada, OpenHand (cast) | No assembly, robust to impacts, built-in damping | Stiffness uncertain (×7 spread), relaxes 20–40%, buckles under tendon compression, joint centre wanders |
| Pin + torsion spring | OpenHand pivot fingers | Predictable stiffness, no relaxation (steel) | Small springs hard to source and fit; no data gathered (gap) |
| Pin + elastic cord or band on the back | Tact/Bebionic (adaptive element), MERO ligaments | Cheap, adjustable | Rubber ages and creeps; very non-linear stiffness [36] |
| Second (extensor) tendon | InMoov, DLR Awiwi | Active opening, can cancel creep | Needs slack management, double the friction, more routing |
| Rolling contact + elastic ligaments | MERO (CORE), Pisa/IIT SoftHand | Carries compression in contact; survives dislocation | Tendon length changes with angle (harder to model); ligament material ageing |

**Range of motion**

| Source | MCP | PIP | DIP | Status |
| --- | --- | --- | --- | --- |
| Human, "normal" values commonly cited (brief) | about 90° | about 100° | about 80° | not verified here |
| Human, functional mean in 11 ADLs (Hume 1990) | 61° | 60° | 39° | S [47] |
| Human, functional range in 20 Sollerman tasks (Bain 2015) | 19–71° | 23–87° | 10–64° | S [47] |
| i-Limb / Bebionic (published) | 0–90° | 0–90° / 10–90° | fixed about 20° | V [38] |
| Measured MCP travel in speed tests | Vincent 0–102°, i-Limb 0–91°, i-Limb Pulse 0–60°, Bebionic 0–60.6°, Michelangelo 0–35° | n/a | n/a | V [38] |
| MERO (rolling contact) | 0–90° | 0–90° | 0–90° | V [36] |

---

## 4. Force, speed, mass and task data

**Commercial hands, measured by Belter et al. 2013 [38] (V)**

| Hand | Power (N) | Palmar / tripod (N) | Lateral (N) | Fingertip, single (N) | Speed (°/s) | Mass |
| --- | --- | --- | --- | --- | --- | --- |
| i-Limb Pulse | 65.3 (71.4 with pulse mode); small grip 50.8 | 10.8 (17.1) | 17.0 (32.1) | 3.1–6.4 (6.2–11.2 pulse) | 60.5–110.6 | 460–465 g hand; system 539 g |
| Bebionic | 77.4 | 29.5 | 17.6 | 12.3–16.1 | 36.6–45.8 | 495–539 g |
| Bebionic v2 | 62.4 | 22.5 | 16.4 | 14.5 | 96.4 | system 527 g |
| Michelangelo | not achievable | 78.1 | 50.8 | n/a | 86.9 | about 420 g hand; system 746 g |
| i-Limb (fingers only) | n/a | n/a | n/a | 5.2–7.7 | 81.8–95.4 | 450–615 g |
| Vincent (fingers only) | n/a | n/a | n/a | 3.0–8.4 | 87.9–103.3 | n/a |

Published (manufacturer) figures in the same paper: Bebionic 75 N power, 34 N tripod, 15 N lateral; Michelangelo 70 N precision, 60 N lateral; i-Limb Pulse 136 N power [38] (V).

**Other hands:** Tact 350 g, 4.21 N tip, 249.8 °/s [39] (V); Dextrus 428 g, 1.71 N tip [39] (V); MERO 336 g without electronics [36] (V); Hero hand 280–340 g, 25–80 N grip depending on model [45] (S).

**Human and ADL requirements**

| Quantity | Value | Src | Status |
| --- | --- | --- | --- |
| Human hand mass | about 400 g; prosthesis users already call 400 g hands "too heavy" | [38][39] | V |
| Human precision grasp force | mean 95.6 N | [38] | V |
| Human power grasp force | up to 400 N | [38] | V |
| Grip force sufficient for ADLs | 68 N (Heckathorne); minimum 45 N for practical use (Vinet) | [38] | V |
| Grasp use in ADLs | power 35%, precision 30%, lateral 20%, plus hook, tripod, point | [38] | V |
| Finger speed for pick-and-place | 172–200 °/s; human maximum 2290 °/s | [38] | V |
| Closing time | 0.8 s sufficient (Tüzeren); 1.0–1.5 s adequate (Dechev); too fast makes myoelectric stopping harder | [38] | V |
| Users who find their myoelectric hand too slow | 100% of females, 76% of males, 50% of children surveyed | [38] | V |
| Key-pinch force for 12 ADL tasks (Smaby et al. 2004) | 1.4 N (remote button) to 31.4 N (plug into outlet); 9 of 12 tasks < 10.5 N | [48] | S |
| Earlier 6-task version | 1.7–24.9 N; all but plug and zipper ≤ 8.3 N; grasp openings < 2.5 mm | [48] | S |
| Mechanical keyboard switch | Cherry MX Red/Brown actuation 45 cN (0.44 N), 2.0 mm pre-travel, 4.0 mm total; Brown tactile peak 55 cN; Blue about 50 cN actuation / 60 cN peak | [49] | S |
| Laptop scissor keys | about 0.5–0.7 N (brief value) | n/a | not verified (gap) |
| LEGO 2×4 separation | about 15.6 N (novelty site, no method); LEGO's official clutch value is confidential | [50] | S, low confidence |
| Game controller buttons and triggers | not found | n/a | gap: measure with a kitchen scale |
| Smartphone touch | Capacitive screens need a conductive contact patch, not force (general knowledge); prosthetic fingertip would need conductive TPU or fabric | n/a | not verified (gap) |

---

## 5. Sources

1. NinjaTek, Technical Specs (NinjaFlex, Cheetah, Armadillo). https://ninjatek.com/support/technical-specs/
2. Polymaker, PolyFlex TPU95 technical data sheet (wiki). https://wiki.polymaker.com/polymaker-products/more-about-our-products/documents/technical-data-sheets/tpu/polyflex-tm-tpu95
3. Polymaker, PolyFlex TPU95 TDS, older revision (Farnell copy). https://www.farnell.com/datasheets/3209335.pdf
4. UltiMaker, TPU 95A Technical Data Sheet v2.01, 15 Sep 2025. https://um-support-files.ultimaker.com/materials/2.85mm/tds/TPU-95A/TDS-TPU95A-V2.01-250915.pdf
5. BASF Forward AM, Ultrafuse TPU 95A TDS v1.0, 25 Jan 2021. https://cdn.shopify.com/s/files/1/0264/8791/4555/files/Ultrafuse_TPU_95A_TDS_EN_v1.0.pdf
6. eSUN eTPU-95A: aggregator https://plahunter.pages.dev/data-sheets/esun/tpu-etpu-95a ; retailer https://filament2print.com/en/flexible-tpe-tpu/2909-esun-etpu-95a.html ; official TDS (not read) https://grobotronics.com/images/datasheets/eSUN_eTPU-95A-Filament_TDS_V4.0.pdf
7. SUNLU TPU 95A product page. https://sunlu.com/products/tpu-95a-flexible-filament
8. Balderrama-Armendariz, MacDonald, Valadez, Espalin, "Folding endurance appraisal for thermoplastic materials printed in fusion deposition technology", SFF Symposium 2016, pp. 2348–2357. https://utw10945.utweb.utexas.edu/sites/default/files/2016/188-Balderrama-Armendariz.pdf
9. Bruère et al., "The influence of printing parameters on the mechanical properties of 3D printed TPU-based elastomers", Progress in Additive Manufacturing, 2023. https://consensus.app/papers/details/w:e481afdb-3ae3-4d29-ba0e-cd93bf701f72/
10. Etiwa et al., "Influence of 3D printing process parameters on the anisotropic viscoelastic behavior of TPU", Multifunctional Materials and Structures, 2025. https://consensus.app/papers/details/w:33ee7ab1-733c-469c-8c19-01c8af3c1819/
11. Song et al., "Rate-dependent energy dissipation in additively manufactured thermoplastic polyurethanes", Int. J. Mech. Sci., 2026. https://consensus.app/papers/details/w:0a39d5c1-c042-4dfb-ac71-f0a5a3ba46f0/
12. Dollar & Howe, "A robust compliant grasper via shape deposition manufacturing", IEEE/ASME Trans. Mechatronics 11(2), 2006. https://www.eng.yale.edu/grablab/pubs/Dollar_mechatronics.pdf
13. Dollar & Howe, "Joint coupling design of underactuated grippers", ASME IDETC 2006, DETC2006-99645. https://www.eng.yale.edu/grablab/pubs/DollarIDETC2006.pdf
14. TU Delft MSc thesis (2019), "Strength and fatigue analysis of FDM-fabricated non-assembly bi-material compliant mechanisms". https://repository.tudelft.nl/record/uuid:d56d1fb2-f863-4c77-bbb4-a406f365e926
15. Gallup, "Predicting the response of an underactuated, 3D printed prosthetic hand", PhD dissertation, UNLV, 2024. https://oasis.library.unlv.edu/thesesdissertations/4993
16. UltiMaker, PLA Technical Data Sheet v2.00, 20 Apr 2022 (copy hosted by Alloys). https://www.alloys.com.au/Documents/Ultimaker-PLA-TDS-v5.00.pdf
17. Gonabadi et al., "The effect of processing parameters on the mechanical characteristics of PLA produced by a 3D FFF printer", Int. J. Adv. Manuf. Technol., 2020. https://consensus.app/papers/details/w:791217f4-c856-4d4d-b200-5d6015472d06/
18. Dogan, "Short-term creep behaviour of different polymers used in additive manufacturing under different thermal and loading conditions", Strojniški vestnik – J. Mech. Eng. 68(7-8):451–460, 2022, doi:10.5545/sv-jme.2022.191. https://ojs30.sv-jme.eu/index.php/sv-jme/article/download/191/118/2454
19. László et al., "Mechanical performance of heat-set threaded inserts in FDM-printed PLA components", 2026. https://consensus.app/papers/details/w:0d1297c2-58c8-4751-a14f-2208a99a38d2/
20. Kastner et al., "Investigation of the pull-out behaviour of metal threaded inserts in thermoplastic fused-layer modelling (FLM) components", J. Manuf. Mater. Process. 7(1):42, 2023. https://www.mdpi.com/2504-4494/7/1/42
21. Hackaday (2019) on CNC Kitchen's insert tests. https://hackaday.com/2019/12/12/are-you-getting-your-moneys-worth-from-threaded-inserts/ (video: https://www.youtube.com/watch?v=G-UF4tv3Hvc)
22. Hackaday (2025), "No need for inserts if you're prepared to use self-tappers". https://hackaday.com/2025/09/02/no-need-for-inserts-if-youre-prepared-to-use-self-tappers/
23. Śliwka et al., "Load-bearing assessment of threads in 3D-printed polymer elements", Polymers, 2025. https://consensus.app/papers/details/w:f2a11ba3-c4cf-4a01-8234-677d503e4e56/
24. Vasić et al., "Assessment of the drone arm's plastic–metal joint mechanical resistance following natural and artificial aging", Materials, 2025. https://consensus.app/papers/details/w:e63c9d02-664b-458f-bc47-6c0695acb879/
25. Prusa Research, heat-set inserts M3 product page. https://www.prusa3d.com/en/product/heat-set-inserts-m3-standard-100-pcs/
26. "An approach for designing 3D-printed assembled rotational joints and assemblies for mechanisms and robot models", Technologies 13(10):436 (MDPI). https://www.mdpi.com/2227-7080/13/10/436
27. Pawlak / Wieleba, PLA tribology (FFF vs injection moulding). https://yadda.icm.edu.pl/baztech/element/bwmeta1.element.baztech-8fe00cc3-68fd-45bf-be4c-e0712e79c308/c/PAWLAKWIELEBA.pdf
28. Addict Tackle, "Decoding fishing line ratings: PE ratings, diameters and strength". https://www.addicttackle.com.au/blogs/tips-tricks/decoding-fishing-line-ratings-a-guide-to-pe-ratings-diameters-and-strength ; brand variation: https://rcfishing.blogspot.com/2013/10/pe-line-rating-chart.html
29. Sport Fishing reader knot challenge https://www.sportfishingmag.com/best-fishing-knots-main-line-to-terminal-gear/ ; Popular Science knot tests https://www.popsci.com/story/diy/tie-the-strongest-fishing-knots/ ; Field & Stream on knot-efficiency baselines https://www.fieldandstream.com/stories/fishing/knot-strength-isnt-all-about-line-strength
30. Sport Fishing line test https://www.sportfishingmag.com/?p=47152 ; Saltwater Sportsman, "Monofilament versus braid" https://saltwatersportsman.com/?p=53570
31. Samson Rope, "Understanding creep" https://samsonrope.com/resources/general/understanding-creep ; DSM, SK78 mooring-line white paper https://www.dsm.com/content/dam/dsm/dyneema/en_gb/documents/whitepaper-sk78-selecting-the-right-fiber-for-mooring-lines.pdf
32. Friedl, Chalon, Reinecke, Grebenstein (DLR), "FRCEF: The new friction reduced and coupling enhanced finger for the Awiwi hand". https://elib.dlr.de/100496/1/FRCEF.pdf
33. DSM, Dyneema Purity SGX fiber document. https://www.dsm.com/content/dam/dsm/biomedical/en_us/documents/document-dyneema-purity-sgx-fiber.pdf
34. NASA technical report on steel/UHMWPE sliding friction. https://ntrs.nasa.gov/api/citations/19830005998/downloads/19830005998.pdf
35. Li et al., "MM-Hand: A 21-DOF multi-modal modular dexterous robotic hand with remote actuation", arXiv 2604.17245, 2026. https://arxiv.org/abs/2604.17245
36. Liu, Xu, Siciliano, Ficuciello, "The MERO hand: a mechanically robust anthropomorphic prosthetic hand using novel compliant rolling contact joint", IEEE/ASME AIM 2019, pp. 126–132. https://rii.sjtu.edu.cn/images/0/01/AIM2019.Liu.pdf
37. Supplier chart, 316 stainless 7×7 wire rope. https://zgdntl.en.made-in-china.com/product/EKPxRzbXCwVq/China-316-7X7-5mm-Stainless-Steel-Wire-Rope.html
38. Belter, Segil, Dollar, Weir, "Mechanical design and performance specifications of anthropomorphic prosthetic hands: a review", JRRD 50(5):599–618, 2013. https://www.eng.yale.edu/grablab/pubs/Belter_JRRD2013.pdf
39. Slade, Akhtar, Nguyen, Bretl, "Tact: design and performance of an open-source, affordable, myoelectric prosthetic hand", IEEE EMBC 2015. https://www.aadeelakhtar.com/s/Slade2015-EMBC-TactHand.pdf
40. Yale OpenHand Project https://www.eng.yale.edu/grablab/openhand/ ; OpenHand Finger Guide https://www.eng.yale.edu/grablab/openhand/OpenHand%20Finger%20Guide.pdf ; Ma, Odhner, Dollar, IEEE RAM 24(1), 2017 https://www.eng.yale.edu/grablab/pubs/Ma_RAM2017.pdf
41. Odhner et al., ICRA 2012 (successor hand, 1:5 stiffness ratio). https://www.eng.yale.edu/grablab/pubs/Odhner_ICRA2012.pdf
42. e-NABLE, The Flexy Hand https://enablingthefuture.org/upper-limb-prosthetics/the-flexy-hand/ ; NIH 3D entry https://3d.nih.gov/entries/3DPX-020268 ; e-NABLE hardware sources https://enablingthefuture.org/hardware-sources/
43. InMoov, "Lining and tightening the tendons" https://inmoov.fr/lining-and-tighting-the-tendons/ ; InMoov forum thread https://groups.google.com/g/inmoov/c/9E-mELHNH_s
44. Open Bionics Ada hand: Instructables https://instructables.com/Ada-Robotic-Hand-Open-Bionics ; YouMagine https://youmagine.com/designs/ada-robotic-hand
45. Open Bionics: Hero Arm https://openbionics.com/hero-arm-overview/ ; Hero RGD https://openbionics.com/hero-rgd/ ; brochure https://openbionics.com/wp-content/uploads/2025/05/Marketing-Brochure-March-2025-US-B2B-EMAIL.pdf ; retailer specs https://ortoped.ca/Hero-Arm/family-31049
46. exiii HACKberry: https://3dprint.com/68553/exiii-hackberry-bionic-hand/ ; https://wevolver.com/hiroshi.yamaura/exiii-hackberry
47. Hume et al., "Functional range of motion of the joints of the hand", J. Hand Surg. Am. 15(2):240, 1990 (abstract via search); Bain et al. 2015, "The functional range of motion of the finger joints" (link from search, not opened): https://pmc.ncbi.nlm.nih.gov/articles/PMC4372184/
48. Smaby et al., "Identification of key pinch forces required to complete functional tasks", JRRD 41(2):215–224, 2004; abstracts: https://stanfordhealthcare.org/publications/381/38137.html and https://web.stanford.edu/group/rrd/3rdVA/smaby.html
49. Cherry MX2A Red datasheet https://cdn.sparkfun.com/assets/a/9/b/6/2/MX2A_RED-Datasheet-EN_US.pdf ; MX2A Brown https://www.cherry.de/en-us/product/mx2a-brown ; Deskthority, Cherry MX https://deskthority.net/wiki/Cherry_MX
50. Brick Architect on LEGO clutch power https://brickarchitect.com/cite/C2 ; "Bananas for Scale" 2×4 brick https://sean-reid.github.io/bananas-for-scale/thing/lego-brick-2x4/
51. Print3DBuddy, "How to print TPU hinges / living hinges" (hobby guide). https://print3dbuddy.pages.dev/posts/how-to-print-tpu-hinges-living-hinges/
52. JLC3DP, "Print-in-place hinge clearance" https://jlc3dp.com/blog/print-in-place-hinge ; Sovol, "FDM tolerances and clearances" https://www.sovol3d.com/blogs/news/fdm-3d-printing-tolerances-clearances-how-to-design-parts-that-fit
53. Essentra, screws for 3D-printed parts https://www.essentracomponents.com/en-gb/news/product-resources/which-fasteners-for-3d-parts-your-queries-answered ; MakerWorld PETG hole-size table https://makerworld.com/en/community/post/1182854
54. Alkunte, Rajeshirke, Huseynov, Fidan, "Fatigue life prediction of functionally graded TPU and PLA components produced by material extrusion", SFF Symposium 2023, pp. 68–. https://utw10945.utweb.utexas.edu/sites/default/files/2023/007%20FatigueLifePredictionofFunctionallyGradedTPUandPLAComponentsProducedbyMaterialExtrusion.pdf
55. Fatigue of FFF-printed TPU pneumatic actuators, Int. J. Adv. Manuf. Technol., 2024, doi:10.1007/s00170-024-14216-0. https://link.springer.com/article/10.1007/s00170-024-14216-0
56. Wikipedia, "Ultra-high-molecular-weight polyethylene" (friction comparison). https://en.wikipedia.org/wiki/Ultra-high-molecular-weight_polyethylene

---

## 6. Uncertainties, gaps and how we would find out

| # | Unknown | Why it matters | How to find out (cheap) |
| --- | --- | --- | --- |
| U1 | Real stiffness of TPU hinges from the school printer and filament (datasheet spread ×7) | Return force, flexion order (r/k), motor budget | Print 3 coupon hinges at 2–3 thicknesses; pre-cycle 10×; hang known weights on a lever and photograph the angle; fit k |
| U2 | TPU relaxation over hours to days, and recovery after release | Finger may not reopen after being held closed | Clamp coupons at 90° overnight; measure torque or angle immediately after release and 1 h later |
| U3 | No ε–N fatigue curve for printed TPU; the >2M-cycle result was unloaded and at a different geometry | Life of a loaded flexure | Motorised cycling rig (one servo) on 3 coupons at the chosen strain; inspect every 10k cycles |
| U4 | Whether a TPU flexure buckles under 20–60 N tendon compression (my estimate says yes at about 27 N) | Joint stability, choice of joint type | Load a printed finger joint with the tendon at 10/20/40 N and watch for shifting; compare pin and hybrid versions |
| U5 | Z-direction (layer) strength of PLA on the school printer | Safety of lugs, anchors and bosses | Print 3 upright and 3 flat bars; pull with a luggage scale and lever, or bend to break |
| U6 | Friction of braid on printed PLA, PTFE and steel pins (μ assumed 0.05–0.3) | Fingertip force could be 25–80% of the tendon force | Hang 1–2 kg on the tendon over a printed guide and a PTFE-lined guide at 90°/180°; read the pull force on a luggage scale; μ = ln(T_in/T_out)/θ |
| U7 | True strength and diameter of the AliExpress braid we buy; knot efficiency of our anchor | Tendon failure | Pull 3 samples with the chosen knot or anchor to failure using water jugs; measure diameter with calipers |
| U8 | Tendon creep under sustained grip | Grip loosens, position drifts | Hang 50 N (5 kg) on 300 mm of line for a week; measure the length change |
| U9 | M2/M2.5 insert and self-tapper holding in our PLA | Small fasteners in fingers | Not critical (loads are low); spot-check by pulling one with a luggage scale |
| U10 | Clearance for steel pins in our printed holes | Joint friction and play | Graded-hole coupon (pin + 0.0 to +0.3 mm in 0.05 mm steps) with the real pin |
| U11 | Task forces not found: game controller buttons and triggers, laptop keys, LEGO separation, touchscreen requirement | Validation tasks | Measure with a kitchen scale (press until it actuates); test a touchscreen with candidate fingertip materials (conductive TPU, conductive fabric) |
| U12 | Precedent details not retrieved: HACKberry mechanism, Open Bionics Brunel, InMoov pin-joint details, Flexy-Hand tendon forces (Gallup 2024), torsion-spring and shock-cord data | Completeness of the comparison | Read the HACKberry GitHub BOM, the Gallup dissertation PDF and the OpenHand Finger Guide in a later pass if needed |
| U13 | Several values are "S" (from search summaries): eSUN/Sunlu TPU, PE-braid brand spread, knot efficiencies, Smaby task forces, Cherry forces, clearance guides, Hero specs | Could be mis-transcribed | Open the cited pages before quoting them in team documents |
| U14 | The PLA creep figures are read off graphs; the absolute creep strain depends on gauge length (Type IV bar, about 25–33 mm) | Sustained-load limit | Treat as trends; the 5 MPa sustained-stress limit is a judgement, not a tested value |
