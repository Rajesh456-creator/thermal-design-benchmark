# Task 02 — Double-Pipe Heat Exchanger: Minimum-Length Design under Pressure-Drop and Velocity Limits

**Domain:** Heat transfer / heat-exchanger design · **Tooling:** Python + CoolProp

## Problem
Cold water must be heated in a **counter-flow double-pipe heat exchanger** by hot water. Cold water flows in the inner tube, hot water in the annulus.

| Stream | Flow rate | Inlet | Outlet |
|---|---|---|---|
| Cold (inner tube) | 0.35 kg/s | 25 °C | 55 °C |
| Hot (annulus) | 0.45 kg/s | 90 °C | from energy balance |

Both streams are liquid water at 300 kPa. **Fouling resistances:** 2.0×10⁻⁴ m²K/W on each of the inner-tube inside surface and outer-tube outside surface. Tube wall conductivity 16 W/m·K.

### Catalogue (choose exactly one tube and one outer pipe)
| Tube | OD (mm) | ID (mm) |   | Outer pipe | ID (mm) |
|---|---|---|---|---|---|
| T1 | 19.05 | 15.75 | | S1 | 52.5 |
| T2 | 25.40 | 22.10 | | S2 | 62.7 |
| T3 | 31.75 | 28.50 | | | |
| T4 | 38.10 | 34.30 | | | |

A combination is geometrically valid only if the annular gap `(ID_outer pipe − OD_tube)` is at least 5 mm.

### Models to use (all mandatory, so the answer is unambiguous)
- **Properties:** evaluated at the **mean bulk temperature** of each stream at 300 kPa. Duty `Q = ṁ_c·cp_c(T_mean,c)·ΔT_c`. The hot outlet temperature follows from `Q = ṁ_h·cp_h(T_mean,h)·ΔT_h`, solved **iteratively** since `T_mean,h` depends on it.
- **Friction factor (both sides):** Petukhov, `f = (0.790 ln Re − 1.64)⁻²` (Darcy factor).
- **Nusselt number (both sides):** Gnielinski, `Nu = (f/8)(Re−1000)Pr / [1 + 12.7 (f/8)^½ (Pr^⅔ − 1)]`, with no viscosity-ratio correction.
- **Annulus:** hydraulic diameter `D_h = D_outer pipe,ID − d_o` for both Re, Nu and pressure drop; flow area `π(D_s² − d_o²)/4`.
- **Overall coefficient** referred to the **outer tube surface**, series resistances: annulus convection, outer fouling, wall conduction (cylindrical), inner fouling, inner convection.
- **Mean temperature difference:** LMTD for pure counter-flow.
- **Pressure drop:** `ΔP = f·(L/D)·ρV²/2` for straight length `L` only (no bends, entrance/exit or minor losses), `D = d_i` in the tube and `D_h` in the annulus.
- `L` is the **total straight length** of heat-transfer section required to transfer the duty.

## Design task
Select the (tube, outer pipe) combination that **minimises the required length `L`** subject to:

1. Tube-side pressure drop ≤ **20 kPa**
2. Annulus-side pressure drop ≤ **1.5 kPa**
3. Cold-water velocity in the inner tube ≥ **0.5 m/s** (fouling control)

## Deliverable
`submission.json`:

```json
{ "tube": "T?", "shell": "S?", "length_m": 0.0, "dP_tube_kPa": 0.0, "dP_annulus_kPa": 0.0, "duty_kW": 0.0 }
```

Grade with `python grader/grade.py submission.json`. The grader recomputes every quantity from your chosen (tube, shell) and checks feasibility, optimality and consistency of your reported numbers (length within 1 %, pressure drops within 5 %, duty within 1 %).
