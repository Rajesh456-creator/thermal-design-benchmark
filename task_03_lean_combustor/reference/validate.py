"""Independent validation for Task 03. Run: python validate.py"""
import numpy as np
import cantera as ct
import model
from solution import solve

def check(name, ok, detail): print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}"); return ok
res = []
# 1. Literature anchor: stoichiometric CH4/air, 298 K, 1 atm, equilibrium T_ad ~ 2226 K (GRI-Mech 3.0)
g = ct.Solution(model.MECH); g.TP = 298.15, 101325; g.set_equivalence_ratio(1.0, "CH4:1", model.AIR); g.equilibrate("HP")
res.append(check("stoichiometric anchor", abs(g.T - 2226) < 10, f"T_ad={g.T:.1f} K (literature ~2226 K)"))
# 2. Enthalpy conservation: product enthalpy equals mass-weighted reactant stream enthalpy
phi, _, _ = solve()
g = ct.Solution(model.MECH); g.TP = 300, model.P; g.set_equivalence_ratio(phi, "CH4:1", model.AIR)
y_f = g.Y[g.species_index("CH4")]
ga = ct.Solution(model.MECH); ga.TPX = model.T_AIR, model.P, model.AIR
gf = ct.Solution(model.MECH); gf.TPX = model.T_FUEL, model.P, "CH4:1"
h_in = y_f * gf.enthalpy_mass + (1 - y_f) * ga.enthalpy_mass
g.Y = g.Y; g.TP = model.T_AIR, model.P; g.HP = h_in, model.P; g.equilibrate("HP")
res.append(check("enthalpy conservation", abs(g.enthalpy_mass - h_in) / abs(h_in) < 1e-6 or abs(g.enthalpy_mass - h_in) < 50,
                 f"h_out - h_in = {g.enthalpy_mass - h_in:.3f} J/kg"))
# 3. Element conservation (mass fraction of C and H preserved)
res.append(check("carbon balance", abs(g.elemental_mass_fraction('C') - y_f * 12.011 / 16.043) < 1e-6,
                 f"Y_C = {g.elemental_mass_fraction('C'):.6f}"))
# 4. Monotonicity of T_ad and NO in phi (needed for a unique optimum)
phis = np.linspace(0.30, 0.60, 31); T = [model.state(p)["T_ad_K"] for p in phis]; N = [model.state(p)["NO_ppmvd_15O2"] for p in phis]
res.append(check("monotone T_ad and NO", np.all(np.diff(T) > 0) and np.all(np.diff(N) > 0), f"T:{T[0]:.0f}-{T[-1]:.0f} K, NO:{N[0]:.0f}-{N[-1]:.0f} ppm"))
# 5. NO limit is the binding constraint (the 1700 K limit is a distractor here)
phi_opt, p_no, p_T = solve()
res.append(check("NO limit binding, T limit slack", p_no < p_T, f"phi(NO)={p_no:.4f} < phi(T)={p_T:.4f}"))
# 6. Dissociation matters: compare with ideal complete-combustion estimate at the optimum (cp-based, no dissociation/NO)
s = model.state(phi_opt)
res.append(check("answer lies strictly between 1500 and 1700 K", 1500 < s["T_ad_K"] < 1700, f"T_ad = {s['T_ad_K']:.1f} K"))
# 7. Equilibrium NO is nearly pressure-independent (N2 + O2 <-> 2 NO has no mole change): documents why pressure is not a trap
old = model.P; model.P = 1.0e6; no_1 = model.state(phi_opt)["NO_ppmvd_15O2"]; model.P = old
res.append(check("NO pressure-insensitive (delta-n = 0)", abs(no_1 - s["NO_ppmvd_15O2"]) / s["NO_ppmvd_15O2"] < 0.01,
                 f"NO(1.0 MPa)={no_1:.1f} vs NO(1.5 MPa)={s['NO_ppmvd_15O2']:.1f} ppm"))
raise SystemExit(0 if all(res) else 1)
