# Validation — Task 03

Run `python reference/validate.py` (also executed in CI). Results from the last run:

| Check | Result |
|---|---|
| Stoichiometric CH₄/air at 298 K, 1 atm: T_ad = 2224 K vs literature ≈ 2226 K | PASS |
| Enthalpy conserved across equilibration (Δh = 0.001 J/kg) | PASS |
| Carbon element balance | PASS |
| T_ad and NO_15 monotonic in φ over 0.30–0.60, so the optimum is unique | PASS |
| NO limit binds first (φ = 0.4082) while the 1700 K limit would allow φ = 0.4789 | PASS |
| Optimal T_ad = 1567.7 K lies strictly between 1500 and 1700 K | PASS |
| Equilibrium NO is pressure-insensitive (Δn = 0 in N₂ + O₂ ⇌ 2NO): 999.9 vs 1000.0 ppm | PASS |

**Known limitations:** Equilibrium NO overstates real combustor NOx (kinetically limited); it is used only as a deterministic, well-defined screening proxy. Results depend on GRI-Mech 3.0 thermo data; tolerances absorb Cantera version differences.
