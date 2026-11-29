"""Autograder for Task 02 (v2). Usage: python grade.py submission.json
Recomputes everything from the submitted (tube, shell, allocation, n_parallel, n_hairpins); reported numbers are cross-checked."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reference"))
from model import evaluate, valid_designs, LIMITS

def grade(sub, key):
    design = (sub.get("tube"), sub.get("shell"), sub.get("allocation"), sub.get("n_parallel"))
    n = sub.get("n_hairpins")
    if design not in valid_designs() or not isinstance(n, int) or n < 1 or n > 50:
        return {"passed": False, "checks": {"valid_design_choice": False}}
    r = evaluate(*design, n_hairpins=n)
    rel = lambda a, b: abs(a - b) / abs(b)
    checks = {
        "turbulent_regime_both_sides": r["regime_ok"],
        "duty_met_with_submitted_hairpins": r["duty_met"],
        "dP_tube_within_limit": r["dP_tube_kPa"] <= LIMITS["dP_tube_max_kPa"],
        "dP_annulus_within_limit": r["dP_annulus_kPa"] <= LIMITS["dP_annulus_max_kPa"],
        "tube_velocity_ge_min": r["v_tube_m_s"] >= LIMITS["v_tube_min_m_s"],
        "is_minimum_cost_design": design == (key["tube"], key["shell"], key["allocation"], key["n_parallel"]) and n == key["n_hairpins"],
        "reported_cost_exact": r["regime_ok"] and sub.get("cost_usd") == r["cost_usd"],
        "reported_dP_tube_within_5pct": "dP_tube_kPa" in sub and rel(sub["dP_tube_kPa"], r["dP_tube_kPa"]) <= 0.05,
        "reported_dP_annulus_within_5pct": "dP_annulus_kPa" in sub and rel(sub["dP_annulus_kPa"], r["dP_annulus_kPa"]) <= 0.05,
        "reported_duty_within_1pct": "duty_kW" in sub and rel(sub["duty_kW"], r["Q_total_W"] / 1e3) <= 0.01,
    }
    checks = {k: bool(v) for k, v in checks.items()}
    return {"passed": all(checks.values()), "checks": checks,
            "recomputed": {k: (float(r[k]) if k != "N_required" else int(r[k])) for k in
                           ("N_required", "cost_usd", "dP_tube_kPa", "dP_annulus_kPa", "v_tube_m_s")}}

if __name__ == "__main__":
    key = json.loads((HERE.parent / "answer_key.json").read_text())
    res = grade(json.loads(pathlib.Path(sys.argv[1]).read_text()), key)
    print(json.dumps(res, indent=2)); sys.exit(0 if res["passed"] else 1)
