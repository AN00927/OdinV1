# Print tolerances: school printer results (U2)

_Fill this in after printing `cad/coupon/` (instructions in `cad/coupon/README.md`). Phase 2 copies the chosen values into `params/`. Status: **PLA coupon printed and caliper-measured (2026-12-07, section at the end); PETG coupon not printed yet.**_

Holes and slots differ between printers and plastics, so there is **one section per printer + material** (design rule 16a). The first one, **Bambu X1E + PETG**, sets the `CLEAR_*` values in `params/` (`CLEAR_FOR`). For each further pair (next: X1E + PC, for the drive spools and block), copy the whole section below and change its title.

## Coupon 1: Bambu X1E + PETG

### Print setup
| Item | Value |
|---|---|
| Printer model | Bambu Lab X1E |
| Nozzle | |
| Slicer + version | |
| Filament (brand, colour) | PETG: |
| Nozzle / bed temperature | |
| Layer height, walls, infill | |
| Hole / XY compensation in slicer (should be 0); elephant-foot setting | |
| Date printed, by | |

### Results (hole sizes in mm from the coupon rows)
| Row | Tested with | Smallest press fit | Smallest running fit | Notes |
|---|---|---|---|---|
| A | 2 mm steel pin | | | |
| A | 2 mm OD PTFE tube | | | |
| B | 3 mm steel pin | | | |
| C | N20 D-shaft (after motors arrive) | | | |
| D | 4 mm OD PTFE tube | | | |
| E | tendon line (diameter: ) | — | smallest free-sliding: | |
| F | M2 screw into plastic (1.6 / 1.8) | | — | which holds better? |
| F | M3 screw into plastic (2.5 / 2.7) | | — | |
| G | M2 / M3 heat-set inserts (insert OD: ) | best hole: | — | |
| H | flat tab (tab_z) in slot | — | slot with no wobble: | |
| H | standing tab (tab_xy) in slot | — | slot with no wobble: | |
| I | horizontal holes, 2 / 3 mm pins, 4 mm tube, tendon | | | |

### Derived clearances (Phase 2 fills these in)
| Parameter | Value | From |
|---|---|---|
| Pin hole, running fit, vertical (add to pin Ø) | | A/B |
| Pin hole, press fit, vertical | | A/B |
| Pin hole, running fit, horizontal | | I |
| D-shaft press fit | | C |
| PTFE tube press fit | | D |
| Lug side gap (per side) | | H |

## Coupon 0: PLA, 100 % infill (printer not recorded)

Measured by Ahaan with calipers, 2026-12-07. Raw sheet: `research/PLTWTolerances.xlsx` (numbers in tenths of an inch). Analysis: `python -I research/calcs/print_tolerances.py`; findings and what they mean for the hand: `research/print-fit-inventory.md`, "What the PLA coupon showed".

| Row | Result (mm) |
|---|---|
| D (3.9 to 4.4) | prints 0.03 to 0.11 small from 4.1 up; 4.0 and 3.9 read -0.22 and -0.37 (probably the caliper) |
| G (3.2 to 4.5) | 3.5 to 4.5: 0.03 to 0.22 small; 3.2 not reliable (caliper) |
| H (slots) | 4.6 -> 4.55, 4.4 -> 4.42, 4.3 -> 4.37, 4.2 -> 4.22, 4.1 -> 3.94 (assumed order; 4.0 not recorded); slot length 8.0 -> 8.00 |
| I (round, sideways) | 4.2 -> 4.06 x 3.61 (top sags); smaller ones not reliable (caliper); 1.2 unmeasurable |
| A, B, E, F, C | too small for the caliper jaws: pin test still to do |

### Pin test (to fill in)
| Row | Tested with | Smallest it goes into | Smallest it turns freely in | Notes |
|---|---|---|---|---|
| A | 2 mm pin or 2.0 drill shank | | | |
| B | 3 mm pin or 3.0 drill shank | | | |
| E | tendon line | — | smallest it slides through: | |
| F | M2 / M3 screws | | — | which hole holds best |
| H | flat tab (measure it: ) | — | slot with no wobble: | |
| H | standing tab (measure it: ) | — | slot with no wobble: | |
| I | pins sideways | | | |
