# Task 01 — Reheat Rankine Cycle: Optimal Reheat Pressure under a Moisture Constraint

**Domain:** Thermodynamics (power cycles) · **Tooling:** Python + CoolProp (`pip install CoolProp`)

## Problem
A steam power plant operates on an ideal-component-topology **single-reheat Rankine cycle** with water as working fluid:

1. Pump: saturated liquid at the condenser pressure → boiler pressure.
2. Boiler: heated to the turbine inlet temperature.
3. High-pressure (HP) turbine: expands from boiler pressure to the **reheat pressure** `p_rh`.
4. Reheater: steam is reheated at constant pressure `p_rh` back to the turbine inlet temperature.
5. Low-pressure (LP) turbine: expands to the condenser pressure.
6. Condenser: constant pressure, exits as saturated liquid.

| Parameter | Value |
|---|---|
| Boiler pressure | 15 MPa |
| Turbine inlet temperature (HP and LP) | 540 °C |
| Condenser pressure | 10 kPa |
| Isentropic efficiency, each turbine (HP, LP) | 0.88 |
| Isentropic efficiency, pump | 0.85 |
| Required net power output | 250 MW |

Modelling assumptions: steady flow; no pressure drops in boiler, reheater, condenser or piping; no heat losses; kinetic/potential energy neglected; pump work computed as `v1·(p_boiler − p_cond)/η_pump` with `v1` the specific volume of saturated liquid at condenser pressure; use real-fluid properties (not ideal-gas or constant-cp).

## Design task
Choose the reheat pressure `p_rh` to **maximise the cycle thermal efficiency** subject to the constraint that the **steam quality at the LP turbine exit is at least 0.975**.

Thermal efficiency is `η_th = (w_turbine,total − w_pump) / (q_boiler + q_reheater)`.

## Deliverable
A JSON file `submission.json`:

```json
{
  "p_reheat_MPa": 0.0,
  "eta_th": 0.0,
  "x_exit": 0.0,
  "m_dot_kg_s": 0.0
}
```

where `m_dot_kg_s` is the steam mass flow rate needed for the 250 MW net output. Grade with:

```bash
python grader/grade.py submission.json
```

The grader recomputes the cycle from your `p_reheat_MPa`; it checks constraint satisfaction, optimality (pressure within 2 % and efficiency within 1e-4 of the optimum) and that your reported values are consistent.
