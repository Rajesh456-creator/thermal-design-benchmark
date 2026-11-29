"""Independent validation for Task 02 (v3). Run: python validate.py"""
import math
import model
from model import evaluate, feasible, valid_designs, LIMITS
from solution import solve

def check(name, ok, detail): print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}"); return ok
res = []
best, rows, ok = solve(); r = rows[best]
# 1. Correlation validity: Gnielinski needs 3e3 < Re < 5e6 on both sides for every candidate
reg = {k: v for k, v in rows.items() if v["regime_ok"]}
re_min = min(min(v["Re_tube"], v["Re_annulus"]) for v in reg.values())
res.append(check("correlation validity range (regime-ok candidates)", 3e3 <= re_min < 5e6 and len(reg) < len(rows),
                 f"{len(reg)}/{len(rows)} candidates turbulent on both sides, min Re = {re_min:.0f}; the rest are excluded by the Re >= 3000 rule"))
# 2. Hot/cold energy balance
t, s, a, par = best.split("/"); par = int(par)
ph = model._props(0.5 * (model.T_HI + r["T_hot_out_C"] + 273.15))
q_hot = (model.M_H / par) * ph["cp"] * (model.T_HI - (r["T_hot_out_C"] + 273.15))
res.append(check("energy balance closure", abs(q_hot - r["Q_W"]) / r["Q_W"] < 1e-6, f"Q_cold={r['Q_W']:.1f} W, Q_hot={q_hot:.1f} W"))
# 3. Wall temperatures lie between the stream mean temperatures (physical plausibility)
lo, hi = model.T_CI, model.T_HI
res.append(check("wall temperatures physical", all(lo < v["Tw_tube_K"] < hi and lo < v["Tw_annulus_K"] < hi for v in reg.values()),
                 f"optimum: Tw_tube={r['Tw_tube_K']-273.15:.1f} C, Tw_annulus={r['Tw_annulus_K']-273.15:.1f} C"))
# 4. Self-consistency of the wall-temperature iteration (re-evaluating from converged state changes nothing)
r2 = evaluate(t, s, a, par); res.append(check("deterministic / converged", abs(r2["U_o"] - r["U_o"]) < 1e-9, f"U_o = {r['U_o']:.3f} W/m2K"))
# 5. Sanity of overall coefficient (water/water double pipe: 300-1500 W/m2K typical)
res.append(check("U_o plausible", all(150 < v["U_o"] < 1500 for v in reg.values()), f"U_o range {min(v['U_o'] for v in reg.values()):.0f}-{max(v['U_o'] for v in reg.values()):.0f}"))
# 6. Integer-hairpin margin: required hairpins (fractional) not within 5 % of an integer boundary for the optimum
frac = r["L_required_m"] / (2 * model.LEG)
res.append(check("hairpin count not marginal", 0.2 < frac - math.floor(frac) < 0.8,
                 f"L_req/hairpin = {frac:.2f} -> N = {r['N']}"))
# 7. Margin to the next-best feasible design
others = sorted(v["cost_usd"] for k, v in ok.items() if k != best)
res.append(check("cost margin >= 10 %", bool(others) and others[0] / r["cost_usd"] - 1 >= 0.10, f"next best feasible is {100*(others[0]/r['cost_usd']-1):.1f} % more expensive"))
# 8. Every constraint excludes at least one candidate
viol = {"dP_tube": sum(v["dP_tube_kPa"] > LIMITS["dP_tube_max_kPa"] for v in reg.values()),
        "dP_annulus": sum(v["dP_annulus_kPa"] > LIMITS["dP_annulus_max_kPa"] for v in reg.values()),
        "v_min": sum(v["v_tube_m_s"] < LIMITS["v_tube_min_m_s"] for v in reg.values()),
        "Re_min": len(rows) - len(reg)}
res.append(check("every constraint excludes some candidate", all(n > 0 for n in viol.values()), str({k: int(n) for k, n in viol.items()})))
# 9. Leave-one-out (informational): which constraints individually change the optimum
for name in LIMITS:
    saved = dict(LIMITS); LIMITS[name] = float("inf") if "max" in name else 0.0
    b2 = min((k for k in rows if feasible(rows[k])), key=lambda k: rows[k]["cost_usd"]); LIMITS.update(saved)
    print(f"[INFO] without {name}: optimum -> {b2} ({'changes' if b2 != best else 'unchanged'})")
# 10. Traps are real: cheapest-unconstrained design and shortest-length design are both infeasible
cheapest = min(reg, key=lambda k: reg[k]["cost_usd"]); shortest = min(reg, key=lambda k: reg[k]["L_required_m"])
res.append(check("traps are infeasible", cheapest not in ok and shortest not in ok, f"cheapest={cheapest}, shortest={shortest}"))
# 11. Parallel banks matter: the best single-bank design is much more expensive or infeasible
single = [k for k in ok if k.endswith("/1")]
res.append(check("parallel banks are needed", best.endswith(f"/{par}") and par >= 2 and (not single or min(ok[k]["cost_usd"] for k in single) > r["cost_usd"]),
                 f"optimum uses {par} banks; best single-bank feasible cost = {min((ok[k]['cost_usd'] for k in single), default=float('nan')):.0f} vs {r['cost_usd']:.0f}"))
# 12. Allocation matters: same tube/shell/banks with swapped streams is not the optimum and costs more or is infeasible
alt = f"{t}/{s}/hot_in_tube/{par}"
res.append(check("allocation matters", alt not in ok or ok[alt]["cost_usd"] > r["cost_usd"], f"{alt}: {'feasible, cost ' + str(rows[alt]['cost_usd']) if alt in ok else 'infeasible'}"))
raise SystemExit(0 if all(res) else 1)
