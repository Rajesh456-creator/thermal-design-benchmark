"""Independent validation for Task 01. Run: python validate.py"""
import numpy as np
from scipy.optimize import brentq
import model
from CoolProp.CoolProp import PropsSI as PS

def check(name, ok, detail): print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}"); return ok
res = []
# 1. Property sanity vs steam tables (Cengel A-5: Tsat(10 kPa)=45.81 C, h_f=191.81 kJ/kg)
Ts = PS("T", "P", 10e3, "Q", 0, "Water") - 273.15; hf = PS("H", "P", 10e3, "Q", 0, "Water") / 1e3
res.append(check("steam-table anchor", abs(Ts - 45.81) < 0.05 and abs(hf - 191.81) < 0.3, f"Tsat={Ts:.2f} C, hf={hf:.2f} kJ/kg"))
# 2. Energy balance: q_in - w_net = q_out (condenser heat rejection from state 6 to state 1)
c = model.cycle(2.107e6)
h1 = PS("H", "P", model.P_COND, "Q", 0, "Water")
# recompute h6 independently
s5 = PS("S", "P", 2.107e6, "T", model.T_MAX, "Water"); h5 = PS("H", "P", 2.107e6, "T", model.T_MAX, "Water")
h6 = h5 - model.ETA_T * (h5 - PS("H", "P", model.P_COND, "S", s5, "Water"))
q_out = h6 - h1
res.append(check("first-law closure", abs(c["q_in"] - c["w_net"] - q_out) / c["q_in"] < 1e-9,
                 f"q_in-w_net={c['q_in']-c['w_net']:.1f}, q_out={q_out:.1f} J/kg"))
# 3. Carnot bound
res.append(check("below Carnot", c["eta_th"] < 1 - (PS('T','P',model.P_COND,'Q',0,'Water')) / model.T_MAX, f"eta={c['eta_th']:.4f}"))
# 4. Independent EOS: repeat optimisation with IAPWS-IF97 backend
model.FLUID = "IF97::Water"
p97 = brentq(lambda p: model.cycle(p)["x_exit"] - model.X_MIN, 1.5e6, 4e6, xtol=1e-3)
model.FLUID = "Water"
p_hel = brentq(lambda p: model.cycle(p)["x_exit"] - model.X_MIN, 1.5e6, 4e6, xtol=1e-3)
res.append(check("EOS cross-check (Helmholtz vs IF97)", abs(p97 - p_hel) / p_hel < 0.005, f"p_rh*: {p_hel/1e6:.4f} vs {p97/1e6:.4f} MPa"))
# 5. Optimum structure: unconstrained optimum is infeasible, so the constraint is binding
grid = np.linspace(1.0e6, 6.0e6, 1001); eta = np.array([model.cycle(p)["eta_th"] for p in grid])
p_unc = grid[eta.argmax()]; x_unc = model.cycle(p_unc)["x_exit"]
res.append(check("constraint is binding", x_unc < model.X_MIN, f"unconstrained p_rh={p_unc/1e6:.2f} MPa, x={x_unc:.4f} < {model.X_MIN}"))
# 6. Uniqueness: eta increases monotonically on the feasible side up to the boundary
feas = grid[grid <= p_hel]; e = np.array([model.cycle(p)["eta_th"] for p in feas])
res.append(check("monotone on feasible side", np.all(np.diff(e) > 0), f"eta({feas[0]/1e6:.1f})={e[0]:.5f} -> eta(p*)={e[-1]:.5f}"))
# 7. Unit sanity: pump work magnitude (v*dP/eta ~ 0.001 m3/kg * 15 MPa / 0.85 ~ 17.6 kJ/kg)
res.append(check("pump work magnitude", 15e3 < c["w_pump"] < 20e3, f"w_pump={c['w_pump']/1e3:.2f} kJ/kg"))
raise SystemExit(0 if all(res) else 1)
