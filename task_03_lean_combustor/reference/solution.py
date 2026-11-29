"""Maximise T_ad (i.e. phi) subject to NO@15%O2 <= limit and T_ad <= T_MATERIAL_MAX. Both are monotonic in phi."""
import json, pathlib
from scipy.optimize import brentq
from model import state, NO_LIMIT_PPMVD_15, T_MATERIAL_MAX

def solve():
    p_no = brentq(lambda x: state(x)["NO_ppmvd_15O2"] - NO_LIMIT_PPMVD_15, 0.3, 0.6, xtol=1e-10)
    p_T = brentq(lambda x: state(x)["T_ad_K"] - T_MATERIAL_MAX, 0.3, 0.7, xtol=1e-10)
    return min(p_no, p_T), p_no, p_T

if __name__ == "__main__":
    phi, p_no, p_T = solve(); s = state(phi)
    key = {"phi": phi, "binding_constraint": "NO" if p_no < p_T else "T_material",
           "phi_at_NO_limit": p_no, "phi_at_T_limit": p_T, "T_ad_K": s["T_ad_K"],
           "NO_ppmvd_15O2": s["NO_ppmvd_15O2"], "fuel_air_mass_ratio": s["fuel_air_mass_ratio"]}
    (pathlib.Path(__file__).resolve().parents[1] / "answer_key.json").write_text(json.dumps(key, indent=2))
    print(json.dumps(key, indent=2))
