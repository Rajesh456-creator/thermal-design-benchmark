# Task 03 — Lean Premixed Combustor: Maximum Equivalence Ratio under an Equilibrium-NO Limit

**Domain:** Combustion thermodynamics · **Tooling:** Python + Cantera (`pip install cantera`), mechanism `gri30.yaml`

## Problem
A gas-turbine primary zone burns **methane** (pure CH₄, 300 K) with **air** (21 % O₂ / 79 % N₂ by mole, **650 K**, from the compressor) at **1.5 MPa**. Fuel and air are mixed adiabatically and burned **adiabatically at constant pressure to chemical equilibrium** (all GRI-Mech 3.0 species, enthalpy-pressure equilibrium).

Reactant enthalpy is the **mass-weighted sum** of the fuel stream enthalpy (CH₄ at 300 K) and the air stream enthalpy (air at 650 K), both at 1.5 MPa.

The equilibrium NO concentration in the products is used as a **screening proxy** for NOx (this is not a kinetic prediction). It is reported as **ppm by volume, dry, corrected to 15 % O₂**:

`NO_15 = X_NO,dry · (20.9 − 15) / (20.9 − O₂,dry[%])`, with `X_NO,dry = X_NO / (1 − X_H₂O)` and `O₂,dry[%] = 100·X_O₂ / (1 − X_H₂O)`.

## Design task
Find the **largest equivalence ratio φ** (the hottest, highest-power operating point) such that **both**:

1. `NO_15 ≤ 1000 ppmvd`
2. Adiabatic flame (equilibrium product) temperature `T_ad ≤ 1700 K` (liner material limit)

## Deliverable
`submission.json`:

```json
{ "phi": 0.0, "T_ad_K": 0.0, "NO_ppmvd_15O2": 0.0, "fuel_air_mass_ratio": 0.0 }
```

Grade with `python grader/grade.py submission.json`. The grader recomputes the equilibrium state from your `phi` and checks both constraints, optimality (φ within 0.5 %, T_ad within 5 K), and your reported values.
