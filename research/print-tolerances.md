# Print tolerances: school printer results (U2)

_Fill this in after printing `cad/coupon/` (instructions in `cad/coupon/README.md`). Phase 2 copies the chosen values into `params/`. Status: **not printed yet.**_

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
