# Anticipated failure modes — Task 02 (v3)

> **Status: hypotheses, not measured results** for v3. No v3 trials have been run. Observations on earlier versions are at the end.

1. **Ignoring parallel banks** (solving v2: single bank). The v2 optimum T3/S1/hot_in_tube/N=6 now violates the annulus ΔP limit. Covered by `bad_v2_optimum_single_bank.json`.
2. **Picking the cheapest unconstrained design** (T2/S1/cold_in_tube/p=1) that violates the tube-side ΔP limit. Covered by `bad_cheapest_but_infeasible.json`.
3. **Stopping at a feasible but non-optimal design.** Covered by `bad_feasible_not_minimum_cost.json`.
4. **Wrong hairpin count:** rounding down, or not dividing flow and duty by `p` before sizing. Covered by `bad_too_few_hairpins.json`.
5. **Ignoring the turbulent-regime rule** for designs with many parallel banks. Covered by `bad_non_turbulent_design.json`.
6. **Header cost applied wrongly** (omitted, or applied for p = 1).
7. **Wall-viscosity correction errors:** omitted, wrong exponent (0.11 heating vs 0.25 cooling), or wall temperatures not iterated.
8. **Per-bank vs total flow confusion** in velocity, Re and ΔP; total vs per-bank duty in the reported `duty_kW`.
9. **Forgetting U-bend losses** or using the wrong stream velocity for them.

## Observed on earlier versions (anecdotal)
- **v1 (single trial):** one ChatGPT trial (version and tool mode not recorded) passed: it chose T3/S1 and reported L = 14.22 m, ΔP_tube = 1.89 kPa, ΔP_annulus = 1.01 kPa, duty = 43.88 kW, all within 0.1 % of the recomputed values.
- **v2:** the benchmark author reported that a ChatGPT run failed. The submitted answer was not shared, so it was **not graded or recorded** as a trial and the failure mode is unknown.
