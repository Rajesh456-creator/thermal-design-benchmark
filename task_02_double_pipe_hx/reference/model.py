"""Physics model for Task 02 (v3): double-pipe heat-exchanger design with stream allocation, parallel banks,
integer hairpin count per bank, wall-viscosity correction, U-bend losses and a cost objective. Water/water, CoolProp."""
import math
import numpy as np
from CoolProp.CoolProp import PropsSI as PS

P_OP = 300e3                                  # Pa, both streams (liquid water)
M_C, M_H = 0.35, 0.45                         # kg/s
T_CI, T_CO, T_HI = 298.15, 328.15, 363.15     # K  (25, 55, 90 degC)
RF = 2.0e-4                                   # m2K/W, fouling on EACH surface
K_WALL = 16.0                                 # W/mK
TUBES = {"T1": (19.05e-3, 15.75e-3), "T2": (25.40e-3, 22.10e-3),
         "T3": (31.75e-3, 28.50e-3), "T4": (38.10e-3, 34.30e-3)}   # (OD, ID) m
SHELLS = {"S1": 52.5e-3, "S2": 62.7e-3, "S3": 77.9e-3}                # outer-pipe ID m
COST_TUBE = {"T1": 600, "T2": 900, "T3": 1350, "T4": 1900}          # USD per hairpin
COST_SHELL = {"S1": 1000, "S2": 1500, "S3": 2100}                     # USD per hairpin
PARALLEL_OPTIONS = (1, 2, 3)                  # number of identical parallel banks (each stream split equally)
HEADER_COST = 1200                            # USD, manifolds, added once whenever n_parallel >= 2
ALLOCATIONS = ("cold_in_tube", "hot_in_tube")
LEG = 1.4                                     # m, straight length of each leg; one hairpin = 2 legs = 2.8 m
K_BEND_TUBE, K_BEND_ANNULUS = 1.5, 2.0        # loss coefficients per hairpin U-bend (based on that stream's velocity)
LIMITS = {"dP_tube_max_kPa": 10.0, "dP_annulus_max_kPa": 0.5, "v_tube_min_m_s": 0.4}
RE_MIN = 3000.0   # both streams must be turbulent (Gnielinski/Petukhov validity); otherwise the design is invalid


def _props(T):
    return {n: PS(k, "T", T, "P", P_OP, "Water") for n, k in
            (("rho", "D"), ("cp", "C"), ("mu", "V"), ("k", "L"))}

def _pr(T):
    p = _props(T); return p["mu"] * p["cp"] / p["k"]

def friction(Re):
    return (0.790 * np.log(Re) - 1.64) ** -2

def nusselt(Re, Pr):
    f = friction(Re)
    return (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(f / 8) * (Pr ** (2 / 3) - 1))

def valid_designs():
    return [(t, s, a, p) for t in TUBES for s in SHELLS for a in ALLOCATIONS for p in PARALLEL_OPTIONS
            if SHELLS[s] - TUBES[t][0] >= 5e-3]

def evaluate(tube, shell, alloc, n_parallel=1, n_hairpins=None):
    """Performance of ONE bank (flows are split equally over n_parallel banks). If n_hairpins is None, use the smallest
    integer number of hairpins per bank that transfers the bank duty."""
    m_c, m_h = M_C / n_parallel, M_H / n_parallel
    d_o, d_i = TUBES[tube]; D_s = SHELLS[shell]
    pc = _props(0.5 * (T_CI + T_CO)); Q = m_c * pc["cp"] * (T_CO - T_CI)                   # duty of one bank
    T_ho = T_HI - Q / (m_h * 4180.0)
    for _ in range(50):
        ph = _props(0.5 * (T_HI + T_ho)); T_ho = T_HI - Q / (m_h * ph["cp"])
    T_hm, T_cm = 0.5 * (T_HI + T_ho), 0.5 * (T_CI + T_CO)
    if alloc == "cold_in_tube":
        pt, pa, m_t, m_a, T_t, T_a, heated = pc, ph, m_c, m_h, T_cm, T_hm, True
    else:
        pt, pa, m_t, m_a, T_t, T_a, heated = ph, pc, m_h, m_c, T_hm, T_cm, False
    D_h = D_s - d_o
    V_t = m_t / pt["rho"] / (math.pi * d_i ** 2 / 4); V_a = m_a / pa["rho"] / (math.pi * (D_s ** 2 - d_o ** 2) / 4)
    Re_t = pt["rho"] * V_t * d_i / pt["mu"]; Re_a = pa["rho"] * V_a * D_h / pa["mu"]
    Pr_t = pt["mu"] * pt["cp"] / pt["k"]; Pr_a = pa["mu"] * pa["cp"] / pa["k"]
    if min(Re_t, Re_a) < RE_MIN:               # correlations not applicable: design is invalid, nothing else is computed
        nan = float("nan"); N_ = n_hairpins if n_hairpins else 0
        return {"regime_ok": False, "L_required_m": nan, "N_required": 0, "N": N_, "duty_met": False,
                "cost_usd": nan, "n_parallel": n_parallel, "Q_total_W": n_parallel * Q, "dP_tube_kPa": nan,
                "dP_annulus_kPa": nan, "v_tube_m_s": V_t, "Re_tube": Re_t, "Re_annulus": Re_a, "U_o": nan,
                "Q_W": Q, "T_hot_out_C": T_ho - 273.15, "lmtd_K": nan, "Tw_tube_K": nan, "Tw_annulus_K": nan}
    dT1, dT2 = T_HI - T_CO, T_ho - T_CI; lmtd = (dT1 - dT2) / math.log(dT1 / dT2)
    h_i = nusselt(Re_t, Pr_t) * pt["k"] / d_i; h_o = nusselt(Re_a, Pr_a) * pa["k"] / D_h
    wall = d_o * math.log(d_o / d_i) / (2 * K_WALL)
    for _ in range(200):                       # fixed-point iteration on wall temperatures
        U_o = 1 / (1 / h_o + RF + wall + (d_o / d_i) * (RF + 1 / h_i))
        q_o = U_o * lmtd; q_i = q_o * d_o / d_i
        if heated: Tw_t, Tw_a, e_t, e_a = T_t + q_i / h_i, T_a - q_o / h_o, 0.11, 0.25
        else:      Tw_t, Tw_a, e_t, e_a = T_t - q_i / h_i, T_a + q_o / h_o, 0.25, 0.11
        h_i_n = nusselt(Re_t, Pr_t) * (Pr_t / _pr(Tw_t)) ** e_t * pt["k"] / d_i
        h_o_n = nusselt(Re_a, Pr_a) * (Pr_a / _pr(Tw_a)) ** e_a * pa["k"] / D_h
        done = abs(h_i_n - h_i) / h_i < 1e-10 and abs(h_o_n - h_o) / h_o < 1e-10
        h_i, h_o = h_i_n, h_o_n
        if done: break
    U_o = 1 / (1 / h_o + RF + wall + (d_o / d_i) * (RF + 1 / h_i))
    L_req = Q / (U_o * math.pi * d_o * lmtd)
    N_req = math.ceil(L_req / (2 * LEG) - 1e-9)
    N = N_req if n_hairpins is None else int(n_hairpins)
    L = 2 * LEG * N
    dP_t = friction(Re_t) * (L / d_i) * pt["rho"] * V_t ** 2 / 2 + N * K_BEND_TUBE * pt["rho"] * V_t ** 2 / 2
    dP_a = friction(Re_a) * (L / D_h) * pa["rho"] * V_a ** 2 / 2 + N * K_BEND_ANNULUS * pa["rho"] * V_a ** 2 / 2
    return {"regime_ok": True, "L_required_m": L_req, "N_required": N_req, "N": N, "duty_met": N >= N_req,
            "cost_usd": n_parallel * N * (COST_TUBE[tube] + COST_SHELL[shell]) + (HEADER_COST if n_parallel >= 2 else 0),
            "n_parallel": n_parallel, "Q_total_W": n_parallel * Q,
            "dP_tube_kPa": dP_t / 1e3, "dP_annulus_kPa": dP_a / 1e3, "v_tube_m_s": V_t,
            "Re_tube": Re_t, "Re_annulus": Re_a, "U_o": U_o, "Q_W": Q, "T_hot_out_C": T_ho - 273.15,
            "lmtd_K": lmtd, "Tw_tube_K": Tw_t, "Tw_annulus_K": Tw_a}

def feasible(r):
    return (r["regime_ok"] and r["duty_met"] and r["dP_tube_kPa"] <= LIMITS["dP_tube_max_kPa"]
            and r["dP_annulus_kPa"] <= LIMITS["dP_annulus_max_kPa"] and r["v_tube_m_s"] >= LIMITS["v_tube_min_m_s"])
