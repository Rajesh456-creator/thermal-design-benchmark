# Anticipated failure modes — Task 03

> **Status: hypotheses, not measured results.** Update with observed frequencies after running trials.

1. **Using the material temperature limit as the binding constraint** (φ ≈ 0.479, T = 1700 K). Covered by `bad_uses_material_limit_instead_of_NO_limit.json`.
2. **Complete-combustion / constant-cp hand calculation** with no dissociation or equilibrium NO.
3. **Wrong reactant enthalpy:** treating all reactants at 650 K or at 300 K instead of mass-weighting fuel and air streams.
4. **Wrong O₂ correction:** wet-basis NO, or using 21 % instead of 20.9 % in the correction.
5. **Mole vs mass confusion** in φ or fuel-air ratio reporting.
6. **Ignoring equilibrium constraint ordering** and reporting an arbitrary lean φ. Covered by `bad_unconstrained_stoichiometric.json`.

## Observed (two trials, anecdotal)
Two ChatGPT trials (version and tool mode not recorded). Both graded FAIL.

| Trial | phi reported (optimum 0.4082) | T_ad reported / recomputed | NO_15 reported / recomputed (limit 1000) | FAR reported / recomputed |
|---|---|---|---|---|
| 1 | 0.4485 | 1678 / 1644 K | 1000 / 1211 ppm | 0.02619 / 0.02619 |
| 2 | 0.447 | 1700 / 1641 K | 450 / 1203 ppm | 0.0261 / 0.0261 |

Both submissions violate the NO limit by ~20 % (recomputed NO ≈ 1200 ppm) because both chose φ ≈ 0.45, well above the true NO-limited optimum. Their fuel-air mass ratios were right for the φ they chose, so the stoichiometric arithmetic was fine; the errors are in temperature and equilibrium-NO estimates (T_ad overestimated by 34-59 K, NO underestimated by 17 % in trial 1 and by ~63 % in trial 2). In trial 2 the reported T_ad = 1700 K coincides with the material limit, which may indicate the model targeted that distractor constraint, but the root cause of either failure was not diagnosed. This is **n = 2** and supports no claim about failure rates.
