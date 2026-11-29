"""Reference solution: maximise eta_th over p_rh subject to x_exit >= X_MIN."""
import json, pathlib
import numpy as np
from scipy.optimize import brentq
from model import cycle, X_MIN

def solve():
    grid = np.linspace(1.0e6, 8.0e6, 1401)
    feas = [p for p in grid if cycle(p)["x_exit"] >= X_MIN]
    best_grid = max(feas, key=lambda p: cycle(p)["eta_th"])
    # unconstrained optimum (~2.65 MPa) lies at a higher p_rh than the constraint allows (see validation.md),
    # so the constrained optimum sits on the boundary x_exit = X_MIN: refine it by root finding.
    p_star = brentq(lambda p: cycle(p)["x_exit"] - X_MIN, 1.5e6, 4.0e6, xtol=1e-3)
    assert abs(p_star - best_grid) < 2e4, "grid optimum and boundary root disagree"
    return p_star

if __name__ == "__main__":
    p = solve(); c = cycle(p)
    key = {"p_reheat_MPa": p / 1e6, "eta_th": c["eta_th"], "x_exit": c["x_exit"],
           "w_net_kJ_per_kg": c["w_net"] / 1e3, "m_dot_kg_s": c["m_dot"]}
    out = pathlib.Path(__file__).resolve().parents[1] / "answer_key.json"
    out.write_text(json.dumps(key, indent=2)); print(json.dumps(key, indent=2))
