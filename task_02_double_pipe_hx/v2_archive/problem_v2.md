# Task 02 (v2) — Double-Pipe Heat Exchanger: Minimum-Cost Design with Stream Allocation and Hairpin Count

**Domain:** Heat-exchanger design · **Tooling:** Python + CoolProp
(v1 of this task, a minimum-length selection without allocation, cost or wall correction, is kept in `v1_archive/`.)

## Problem
Cold water must be heated from 25 °C to 55 °C (0.35 kg/s) by hot water entering at 90 °C (0.45 kg/s) in a **counter-flow double-pipe heat exchanger made of identical hairpins connected in series**. Both streams are liquid water at 300 kPa.

You choose: **(a) the inner tube, (b) the outer pipe, (c) which stream flows in the inner tube** (`cold_in_tube` or `hot_in_tube`; the other stream is in the annulus), and **(d) the integer number of hairpins `N`**.

### Catalogue
| Tube | OD (mm) | ID (mm) | Cost / hairpin | | Outer pipe | ID (mm) | Cost / hairpin |
|---|---|---|---|---|---|---|---|
| T1 | 19.05 | 15.75 | 600 | | S1 | 52.5 | 1000 |
| T2 | 25.40 | 22.10 | 900 | | S2 | 62.7 | 1500 |
| T3 | 31.75 | 28.50 | 1350 | | | | |
| T4 | 38.10 | 34.30 | 1900 | | | | |

Total cost = `N × (tube cost + outer-pipe cost)`. A (tube, outer pipe) pair is geometrically valid only if the annular gap `ID_outer − OD_tube ≥ 5 mm`.

**Hairpin geometry:** each hairpin has two straight legs of 1.4 m, so the heat-transfer length is `L = N × 2.8 m`. Each hairpin has one U-bend on each stream.

### Models (all mandatory, so the answer is unambiguous)
- **Duty and properties:** `Q = ṁ_c·cp_c(T_mean,c)·ΔT_c`, with bulk properties of each stream at its **mean bulk temperature** (300 kPa). The hot outlet temperature follows from `Q = ṁ_h·cp_h(T_mean,h)·ΔT_h`, solved iteratively since `T_mean,h` depends on it.
- **Friction factor (both sides):** Petukhov, `f = (0.790 ln Re − 1.64)⁻²` (Darcy).
- **Nusselt number (both sides):** Gnielinski, `Nu₀ = (f/8)(Re−1000)Pr / [1 + 12.7 (f/8)^½ (Pr^⅔ − 1)]`, **multiplied by the wall-property correction `(Pr_b / Pr_w)^n`**, where `Pr_w` is evaluated at the wall temperature of that side and `n = 0.11` if the fluid on that side is being **heated**, `n = 0.25` if it is being **cooled**.
- **Wall temperatures (mean, fluid-side wall surface):** with `q_o = U_o·LMTD` (heat flux referred to outer tube area) and `q_i = q_o·d_o/d_i`:
  tube side: `T_w = T_b,tube ± q_i/h_i`; annulus side: `T_w = T_b,annulus ∓ q_o/h_o` (sign: wall is hotter than a heated fluid, colder than a cooled fluid). Fouling and wall-conduction temperature drops are **not** included in these wall temperatures. `h_i`, `h_o`, `U_o` and the wall temperatures are mutually dependent: **iterate to convergence**.
- **Annulus:** hydraulic diameter `D_h = D_outer,ID − d_o` for Re, Nu and pressure drop; flow area `π(D_s² − d_o²)/4`.
- **Overall coefficient** referred to the **outer tube surface**, series resistances: annulus convection, **fouling 2.0×10⁻⁴ m²K/W on each surface** (outer surface and inner surface), cylindrical wall conduction (k = 16 W/m·K), inner convection. LMTD for pure counter-flow.
- **Required length** `L_req = Q / (U_o·π·d_o·LMTD)`. The **minimum number of hairpins** is `N_req = ceil(L_req / 2.8 m)`. You may choose `N ≥ N_req`; pressure drops are evaluated at the **actual** `L = 2.8 m × N` of your choice.
- **Pressure drop** of a stream: `ΔP = f·(L/D)·ρV²/2 + N·K·ρV²/2` with `D = d_i` (tube) or `D_h` (annulus), and bend coefficient `K = 1.5` for the tube-side stream and `K = 2.0` for the annulus-side stream (velocity of that stream). No other minor losses.

## Design task
Minimise **total cost** subject to:
1. Tube-side pressure drop ≤ **10 kPa**
2. Annulus-side pressure drop ≤ **1.5 kPa**
3. Inner-tube velocity ≥ **0.6 m/s** (applies to whichever stream is in the tube)
4. Duty met (`N ≥ N_req`)

## Deliverable
`submission.json`:

```json
{ "tube": "T?", "shell": "S?", "allocation": "cold_in_tube", "n_hairpins": 0,
  "cost_usd": 0, "dP_tube_kPa": 0.0, "dP_annulus_kPa": 0.0, "duty_kW": 0.0 }
```

Grade with `python grader/grade.py submission.json`. The grader recomputes everything from your design choices and checks feasibility, minimum cost (design and N must match the optimum), exact cost, pressure drops within 5 % and duty within 1 %.
