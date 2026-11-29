"""Physics model for Task 03: lean premixed CH4/air combustor primary zone (Cantera, GRI-Mech 3.0, HP equilibrium)."""
import cantera as ct

MECH = "gri30.yaml"
P = 1.5e6            # Pa
T_AIR = 650.0        # K
T_FUEL = 300.0       # K
AIR = "O2:0.21,N2:0.79"   # mole basis
NO_LIMIT_PPMVD_15 = 1000.0   # equilibrium-NO proxy limit, ppmv dry corrected to 15 % O2
T_MATERIAL_MAX = 1700.0      # K, liner/turbine material limit on adiabatic flame temperature


def state(phi):
    """Adiabatic equilibrium products at equivalence ratio phi (fuel at T_FUEL and air at T_AIR mixed adiabatically)."""
    g = ct.Solution(MECH)
    g.TP = 300.0, P
    g.set_equivalence_ratio(phi, "CH4:1", AIR)
    Y = g.Y.copy(); y_f = Y[g.species_index("CH4")]
    ga = ct.Solution(MECH); ga.TPX = T_AIR, P, AIR
    gf = ct.Solution(MECH); gf.TPX = T_FUEL, P, "CH4:1"
    h_mix = y_f * gf.enthalpy_mass + (1 - y_f) * ga.enthalpy_mass   # mass-weighted enthalpy of the two streams
    g.Y = Y; g.TP = T_AIR, P
    g.HP = h_mix, P
    g.equilibrate("HP")
    x_h2o, x_o2, x_no = (g[s].X[0] for s in ("H2O", "O2", "NO"))
    no_dry = x_no / (1 - x_h2o)
    o2_dry_pct = 100 * x_o2 / (1 - x_h2o)
    no_15 = no_dry * (20.9 - 15.0) / (20.9 - o2_dry_pct)
    return {"T_ad_K": g.T, "NO_ppmvd_15O2": no_15 * 1e6, "O2_dry_pct": o2_dry_pct,
            "fuel_air_mass_ratio": y_f / (1 - y_f)}
