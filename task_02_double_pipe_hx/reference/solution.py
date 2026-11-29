import json, pathlib
from model import evaluate, feasible, valid_designs

def solve():
    rows = {"/".join(map(str, d)): evaluate(*d) for d in valid_designs()}
    ok = {k: r for k, r in rows.items() if feasible(r)}
    best = min(ok, key=lambda k: ok[k]["cost_usd"])
    return best, rows, ok

if __name__ == "__main__":
    best, rows, ok = solve(); r = rows[best]; t, s, a, par = best.split("/")
    key = {"tube": t, "shell": s, "allocation": a, "n_parallel": int(par), "n_hairpins": r["N"], "cost_usd": r["cost_usd"],
           "dP_tube_kPa": r["dP_tube_kPa"], "dP_annulus_kPa": r["dP_annulus_kPa"], "v_tube_m_s": r["v_tube_m_s"],
           "duty_kW": r["Q_total_W"] / 1e3, "feasible_designs": sorted(ok)}
    (pathlib.Path(__file__).resolve().parents[1] / "answer_key.json").write_text(json.dumps(key, indent=2))
    print(json.dumps(key, indent=2))
    for k, v in sorted(rows.items(), key=lambda kv: kv[1]["cost_usd"])[:14]:
        print(f"{k:24s} {'FEASIBLE  ' if k in ok else 'infeasible'} N={v['N']:2d} cost={v['cost_usd']:6.0f} "
              f"Lreq={v['L_required_m']:.2f} dPt={v['dP_tube_kPa']:.2f} dPa={v['dP_annulus_kPa']:.2f} v={v['v_tube_m_s']:.2f}")
