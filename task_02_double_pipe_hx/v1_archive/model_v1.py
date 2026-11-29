"""Physics model for Task 02: counter-flow double-pipe heat exchanger (water/water), CoolProp properties."""
import numpy as np
from CoolProp.CoolProp import PropsSI as PS

FLUID, P_OP = "Water", 300e3          # both streams at 300 kPa (liquid)
M_COLD, M_HOT = 0.35, 0.45            # kg/s ; cold water in inner tube, hot water in annulus
T_CI, T_CO, T_HI = 298.15, 328.15, 363.15   # 25, 55, 90 degC
RF_I = RF_O = 2.0e-4                  # m2K/W fouling on inner / outer tube surface
K_WALL = 16.0                         # W/mK
TUBES = {"T1": (19.05e-3, 15.75e-3), "T2": (25.40e-3, 22.10e-3),
         "T3": (31.75e-3, 28.50e-3), "T4": (38.10e-3, 34.30e-3)}   # (OD, ID) m
SHELLS = {"S1": 52.5e-3, "S2": 62.7e-3}                             # outer-pipe ID m
LIMITS = {"dP_tube_max_kPa": 20.0, "dP_annulus_max_kPa": 1.5, "v_tube_min_m_s": 0.5}


def _props(T):
    return {n: PS(k, "T", T, "P", P_OP, FLUID) for n, k in
            (("rho", "D"), ("cp", "C"), ("mu", "V"), ("k", "L"))}

def friction(Re):                      # Petukhov smooth-tube Darcy factor
    return (0.790 * np.log(Re) - 1.64) ** -2

def nusselt(Re, Pr):                   # Gnielinski
    f = friction(Re)
    return (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * np.sqrt(f / 8) * (Pr ** (2 / 3) - 1))

def evaluate(tube, shell):
    """Required length and performance of configuration (tube, shell) for the fixed duty."""
    d_o, d_i = TUBES[tube]; D_s = SHELLS[shell]
    pc = _props(0.5 * (T_CI + T_CO))
    Q = M_COLD * pc["cp"] * (T_CO - T_CI)
    T_ho = T_HI - Q / (M_HOT * 4180.0)
    for _ in range(50):                                   # iterate cp_h at hot mean temperature
        ph = _props(0.5 * (T_HI + T_ho))
        T_ho = T_HI - Q / (M_HOT * ph["cp"])
    ph = _props(0.5 * (T_HI + T_ho))
    # tube side
    V = M_COLD / pc["rho"] / (np.pi * d_i ** 2 / 4)
    Re = pc["rho"] * V * d_i / pc["mu"]; Pr = pc["mu"] * pc["cp"] / pc["k"]
    h_i = nusselt(Re, Pr) * pc["k"] / d_i
    # annulus (hydraulic diameter D_s - d_o, no annulus-specific correction)
    D_h = D_s - d_o
    V_a = M_HOT / ph["rho"] / (np.pi * (D_s ** 2 - d_o ** 2) / 4)
    Re_a = ph["rho"] * V_a * D_h / ph["mu"]; Pr_a = ph["mu"] * ph["cp"] / ph["k"]
    h_o = nusselt(Re_a, Pr_a) * ph["k"] / D_h
    R_o = 1 / h_o + RF_O + d_o * np.log(d_o / d_i) / (2 * K_WALL) + (d_o / d_i) * (RF_I + 1 / h_i)
    U_o = 1 / R_o                                          # referred to outer tube area
    dT1, dT2 = T_HI - T_CO, T_ho - T_CI
    lmtd = (dT1 - dT2) / np.log(dT1 / dT2)
    L = Q / (U_o * np.pi * d_o * lmtd)
    dP_t = friction(Re) * (L / d_i) * pc["rho"] * V ** 2 / 2
    dP_a = friction(Re_a) * (L / D_h) * ph["rho"] * V_a ** 2 / 2
    return {"length_m": L, "dP_tube_kPa": dP_t / 1e3, "dP_annulus_kPa": dP_a / 1e3,
            "v_tube_m_s": V, "Re_tube": Re, "Re_annulus": Re_a, "U_o": U_o,
            "Q_W": Q, "T_hot_out_C": T_ho - 273.15, "lmtd_K": lmtd}

def feasible(r):
    return (r["dP_tube_kPa"] <= LIMITS["dP_tube_max_kPa"] and r["dP_annulus_kPa"] <= LIMITS["dP_annulus_max_kPa"]
            and r["v_tube_m_s"] >= LIMITS["v_tube_min_m_s"])

def valid_pairs():
    """A (tube, shell) pair is geometrically valid only if the annular gap is at least 5 mm."""
    return [(t, s) for t in TUBES for s in SHELLS if SHELLS[s] - TUBES[t][0] >= 5e-3]
