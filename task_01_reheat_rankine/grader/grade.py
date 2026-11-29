"""Autograder for Task 01. Usage: python grade.py submission.json
The grader does NOT trust reported numbers: it recomputes the cycle from the submitted p_reheat_MPa."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "reference"))
from model import cycle, X_MIN

def grade(sub, key):
    checks = {}
    try:
        p = float(sub["p_reheat_MPa"])
    except Exception:
        return {"passed": False, "checks": {"valid_submission": False}}
    if not (0.05 < p < 15.0):   # physical plausibility: reheat pressure must be below boiler pressure
        return {"passed": False, "checks": {"physically_plausible_pressure": False}}
    c = cycle(p * 1e6)
    checks["constraint_x_exit_ge_min"] = c["x_exit"] >= X_MIN - 1e-3
    checks["p_reheat_within_2pct_of_optimum"] = abs(p - key["p_reheat_MPa"]) / key["p_reheat_MPa"] <= 0.02
    checks["eta_within_1e-4_of_optimum"] = abs(c["eta_th"] - key["eta_th"]) <= 1e-4
    rel = lambda a, b: abs(a - b) / abs(b)
    checks["reported_eta_consistent"] = "eta_th" in sub and rel(sub["eta_th"], c["eta_th"]) <= 2e-3
    checks["reported_x_exit_consistent"] = "x_exit" in sub and abs(sub["x_exit"] - c["x_exit"]) <= 5e-3
    checks["reported_m_dot_consistent"] = "m_dot_kg_s" in sub and rel(sub["m_dot_kg_s"], c["m_dot"]) <= 0.01
    checks = {k: bool(v) for k, v in checks.items()}
    return {"passed": all(checks.values()), "checks": checks,
            "recomputed": {"eta_th": c["eta_th"], "x_exit": c["x_exit"], "m_dot_kg_s": c["m_dot"]}}

if __name__ == "__main__":
    key = json.loads((HERE.parent / "answer_key.json").read_text())
    res = grade(json.loads(pathlib.Path(sys.argv[1]).read_text()), key)
    print(json.dumps(res, indent=2)); sys.exit(0 if res["passed"] else 1)
