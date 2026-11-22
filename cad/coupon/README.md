# Print-tolerance test coupon

**Print this before any real part.** Every printer makes holes a little smaller and outer edges a little bigger than the CAD. How much depends on the printer, the slicer and the filament. This coupon measures it for the school printer, so the hand's pin holes, shaft holes, tube holes and knuckle slots come out right the first time. (It answers unknown **U2** in `notes/OPEN_QUESTIONS.md`.)

![coupon](renders/coupon_top.png)

## Files
| File | What |
|---|---|
| `export/coupon_plate.stl` / `.3mf` | The plate (75 × 78.5 mm, 6 mm thick, with a 12 mm block at the back). Print it as exported: flat, block at the back. |
| `export/coupon_tabs.stl` / `.3mf` | Two loose 4.0 mm tabs for row H. Print as exported: one lying flat, one standing up. |
| `export/*.step` | The same, for Fusion. |
| `clearance_coupon.py` | The build123d script that makes it. Change sizes there, not in Fusion. |

## Print settings (write down what you actually used)
PLA, 0.4 mm nozzle, 0.2 mm layers, 3 walls, 20 % infill, no supports, no brim unless it warps. **Don't scale it**, and turn off any "hole compensation" or "XY size compensation" unless you'll always print the hand with it on. Write the printer model, slicer, filament brand and temperatures in the results file. Expect roughly 1 hour and 20–25 g of filament (estimated from the CAD volume of 35 cm³; the slicer gives the real figure).

## What each row tests (sizes in mm, left → right; every row gets bigger to the right)
| Row | Sizes | Test it with |
|---|---|---|
| A | 1.9 · 2.0 · 2.1 · 2.2 · 2.3 · 2.4 | **2 mm steel pin** (finger joints) and **2 mm OD PTFE tube** |
| B | 2.9 · 3.0 · 3.1 · 3.2 · 3.3 · 3.4 | **3 mm steel pin** (knuckle / thumb pivot / axles) |
| C | D-hole, nominal −0.15 · −0.10 · −0.05 · 0 · +0.10 · +0.20 | **N20 motor shaft** (3 mm with a flat at 2.5 mm). For pressing a spool onto the motor. Test once motors arrive. |
| D | 3.9 · 4.0 · 4.1 · 4.2 · 4.3 · 4.4 | **4 mm OD PTFE tube** (tendon sheath through the wrist) |
| E | 0.8 · 1.0 · 1.2 · 1.4 · 1.6 · 2.0 | **Tendon line** (0.5–0.6 mm braid). Smallest hole it slides through freely. |
| F | 1.6 · 1.8 · 2.4 · 2.5 · 2.7 · 3.4 | M2 screw: 1.6 / 1.8 = thread straight into plastic, 2.4 = passes through. M3 screw: 2.5 / 2.7 = thread into plastic, 3.4 = passes through. |
| G | 3.2 · 3.5 · 3.8 · 4.0 · 4.2 · 4.5 | **Heat-set brass inserts** (M2: first two; M3: last four). Use the sizes the insert seller lists. |
| H | slots 4.0 · 4.1 · 4.2 · 4.3 · 4.4 · 4.6 wide, 4 mm deep | The two loose **4.0 mm tabs**: which slot lets a tab slide in with no side wobble? This sets the gap between a finger's knuckle and the palm's fork. |
| I | horizontal holes through the back block: 2.2 · 2.4 · 3.2 · 3.4 · 4.2 · 1.2 | Same pins and tube, but in holes **printed on their side**. Shows how much worse sideways holes are. |

## How to judge a fit
- **Press fit:** goes in with firm thumb pressure or a light tap, then stays put when the coupon is turned over. Used where a pin must not move (pin held in the outer fork).
- **Running fit:** the pin turns and slides freely with no wobble you can feel. Used where a joint rotates on the pin.
- **Loose:** visible wobble. Too big.

**Tip:** drill-bit shanks are accurate round gauges. If you don't have the steel pins yet, test with a 2.0 mm and 3.0 mm drill bit held by the cutting end.

For each row, record the **smallest** hole that gives a press fit and the smallest that gives a running fit, in `research/print-tolerances.md`. Take a photo of the coupon with the pins in it. These numbers go into the master parameter file in Phase 2.
