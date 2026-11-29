# Anticipated failure modes — Task 01

> **Status: hypotheses, not measured results.** Update this file with observed frequencies after running trials (see `analysis/`).

1. **Ignoring the quality constraint** and reporting the unconstrained optimum (~2.65 MPa). Covered by `bad_ignores_quality_constraint.json`.
2. **Treating the optimum as interior** (e.g. calculus on η) instead of recognising the binding boundary at x = 0.975.
3. **Ideal-gas or constant-cp steam** instead of real-fluid properties, shifting x_exit and p_rh*.
4. **Wrong pump work** (neglecting η_pump, or using v at the wrong state).
5. **Reheat applied to the wrong state** or only one turbine efficiency applied.
6. **Reporting numbers inconsistent with the chosen p_rh** (caught by recomputation). Covered by `bad_right_pressure_wrong_report.json`.

## Observed (two trials, anecdotal)
Two ChatGPT trials (version and tool mode not recorded; no code execution assumed). Both graded FAIL.

| Trial | p_reheat reported | Recomputed x_exit at that p | eta reported / recomputed | m_dot reported / recomputed |
|---|---|---|---|---|
| 1 | 2.12 MPa (optimum 2.107) | 0.9747 (ok within tolerance) | 0.407 / 0.3895 | 160.6 / 168.1 |
| 2 | 2.30 MPa | 0.9700 (**violates** 0.975) | 0.372 / 0.3896 | 180.6 / 168.8 |

Trial 1 found a near-correct design pressure but reported inconsistent numbers. In trial 2 the model claimed x_exit = 0.975 at 2.3 MPa, whereas the real-fluid value there is 0.970, so its steam properties were off enough to place the constraint boundary at the wrong pressure, and its reported eta and m_dot were also inconsistent. The errors in eta go in opposite directions (+4.5 % vs -4.5 %), so there is no evidence of one systematic bias. Root causes were not diagnosed. This is **n = 2** and supports no claim about failure rates.
