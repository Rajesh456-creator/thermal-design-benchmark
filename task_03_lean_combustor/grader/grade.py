"""Autograder for Task 03. Usage: python grade.py submission.json
Recomputes equilibrium state from the submitted phi; checks constraints and optimality."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reference"))
from model import state, NO_LIMIT_PPMVD_15, T_MATERIAL_MAX

def grade(sub, key):
    try:
        phi = float(sub["phi"])
    except Exception:
        return {"passed": False, "checks": {"valid_submission": False}}
    if not (0.05 < phi < 1.0):
        return {"passed": False, "checks": {"phi_in_lean_range": False}}
    s = state(phi); rel = lambda a, b: abs(a - b) / abs(b)
    checks = {
        "NO_within_limit": s["NO_ppmvd_15O2"] <= NO_LIMIT_PPMVD_15 * 1.01,
        "T_ad_within_material_limit": s["T_ad_K"] <= T_MATERIAL_MAX,
        "phi_within_0.5pct_of_optimum": rel(phi, key["phi"]) <= 0.005,
        "T_ad_within_5K_of_optimum": abs(s["T_ad_K"] - key["T_ad_K"]) <= 5.0,
        "reported_T_ad_within_10K": "T_ad_K" in sub and abs(sub["T_ad_K"] - s["T_ad_K"]) <= 10.0,
        "reported_NO_within_3pct": "NO_ppmvd_15O2" in sub and rel(sub["NO_ppmvd_15O2"], s["NO_ppmvd_15O2"]) <= 0.03,
        "reported_FAR_within_2pct": "fuel_air_mass_ratio" in sub and rel(sub["fuel_air_mass_ratio"], s["fuel_air_mass_ratio"]) <= 0.02,
    }
    checks = {k: bool(v) for k, v in checks.items()}
    return {"passed": all(checks.values()), "checks": checks, "recomputed": s}

if __name__ == "__main__":
    key = json.loads((HERE.parent / "answer_key.json").read_text())
    res = grade(json.loads(pathlib.Path(sys.argv[1]).read_text()), key)
    print(json.dumps(res, indent=2)); sys.exit(0 if res["passed"] else 1)
