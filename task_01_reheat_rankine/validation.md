# Validation — Task 01

Run `python reference/validate.py` (also executed in CI). Results from the last run:

| Check | Result |
|---|---|
| Steam-table anchor: T_sat(10 kPa) = 45.81 °C, h_f = 191.81 kJ/kg | PASS |
| First-law closure: q_in − w_net = q_out (to 1e-9) | PASS |
| Efficiency below Carnot bound | PASS (η = 0.3895) |
| Independent EOS: Helmholtz (CoolProp `Water`) vs IAPWS-IF97 backend | PASS (p_rh* = 2.1073 vs 2.1057 MPa) |
| Constraint is binding: unconstrained optimum 2.65 MPa gives x = 0.9618 < 0.975 | PASS |
| η increases monotonically on the feasible side, so the boundary optimum is unique | PASS |
| Pump work magnitude (17.8 kJ/kg) | PASS |

**Why the grader tolerance is what it is:** η is very flat near the optimum (≈2.7×10⁻⁴ difference between the constrained and unconstrained optimum), so the pressure check (±2 %) is the primary discriminator, with η (±1e-4) and the quality constraint as secondary checks.

**Known limitations:** Results depend on the EOS at the ~0.1 % level in p_rh*; tolerances are set wider than that.
