# Validation — Task 02 (v3)

Run `python reference/validate.py` (also executed in CI). Results from the last run (72 candidate designs = valid tube/shell pairs × 2 allocations × 3 bank counts):

| Check | Result |
|---|---|
| 60 of 72 candidates are turbulent on both sides (min Re = 3113); the other 12 are excluded by the explicit Re ≥ 3000 rule | PASS |
| Hot/cold energy balance closure (per-bank Q = 21 939.4 W both sides) | PASS |
| Wall temperatures lie between the stream inlet temperatures (optimum: tube wall 48.7 °C, annulus wall 60.4 °C) | PASS |
| Wall-temperature fixed-point iteration deterministic and converged | PASS |
| U_o plausible for water/water (220–825 W/m²K across turbulent candidates) | PASS |
| Hairpin count not marginal: L_req / 2.8 m = 4.59, so N = 5 | PASS |
| Next-best feasible design (T3/S2/hot_in_tube/p=1, N = 8, cost 22 800) is 12.9 % more expensive | PASS |
| Every constraint excludes at least one candidate (ΔP_tube: 20, ΔP_annulus: 15, v_min: 23, Re_min: 12) | PASS |
| Traps infeasible: cheapest design (T2/S1/cold_in_tube/p=1, cost 13 300) and shortest-length design (T4/S1/cold_in_tube/p=3) | PASS |
| Parallel banks needed: best single-bank feasible cost 22 800 vs 20 200 with two banks | PASS |
| Allocation matters: swapping streams (T2/S1/hot_in_tube/p=2) is feasible but costs 24 000 | PASS |

**Optimum:** T2 / S1 / `cold_in_tube`, p = 2 banks, N = 5 hairpins per bank, cost 20 200 (ΔP_tube 2.64 kPa, ΔP_annulus 0.25 kPa, tube velocity 0.46 m/s). 12 designs are feasible.

**Leave-one-out (informational):** removing the annulus ΔP limit changes the optimum (to T3/S1/cold_in_tube/p=1); removing the velocity limit changes it (to T3/S1/cold_in_tube/p=2); removing the tube-side ΔP limit alone does **not** change it (the designs it excludes that are cheaper than the optimum are also excluded by the annulus limit), so that constraint is individually redundant.

**Known limitations / sensitivities:**
- The optimum's tube velocity (0.46 m/s) is 15 % above the 0.4 m/s limit and its cost margin to the next feasible design is 12.9 %; all models are prescribed, so these margins are meant to absorb only property-library differences, not alternative correlations.
- A design that is not turbulent on both sides is invalid by rule; the grader reports it as a failed `turbulent_regime_both_sides` check.
- The grader requires the exact optimal design and N.
