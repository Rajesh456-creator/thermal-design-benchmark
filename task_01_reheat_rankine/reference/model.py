"""Physics model for Task 01: single-reheat Rankine cycle (water/steam, CoolProp IF97-quality EOS)."""
from CoolProp.CoolProp import PropsSI as PS

FLUID = "Water"
P_BOILER = 15.0e6      # Pa
T_MAX = 540.0 + 273.15 # K, turbine inlet (both HP and LP)
P_COND = 10.0e3        # Pa
ETA_T = 0.88
ETA_P = 0.85
W_NET_TARGET = 250.0e6 # W
X_MIN = 0.975          # minimum LP turbine exit quality


def cycle(p_rh):
    """Evaluate the cycle for a reheat pressure p_rh [Pa]. Returns dict (SI, per kg of steam)."""
    h1 = PS("H", "P", P_COND, "Q", 0, FLUID)
    v1 = 1.0 / PS("D", "P", P_COND, "Q", 0, FLUID)
    w_pump = v1 * (P_BOILER - P_COND) / ETA_P          # incompressible pump, v at saturated liquid
    h2 = h1 + w_pump
    h3 = PS("H", "P", P_BOILER, "T", T_MAX, FLUID)
    s3 = PS("S", "P", P_BOILER, "T", T_MAX, FLUID)
    h4 = h3 - ETA_T * (h3 - PS("H", "P", p_rh, "S", s3, FLUID))
    h5 = PS("H", "P", p_rh, "T", T_MAX, FLUID)
    s5 = PS("S", "P", p_rh, "T", T_MAX, FLUID)
    h6 = h5 - ETA_T * (h5 - PS("H", "P", P_COND, "S", s5, FLUID))
    q6 = PS("Q", "P", P_COND, "H", h6, FLUID)
    x6 = 1.0 if q6 < 0 else q6                           # CoolProp returns -1 when superheated
    w_t = (h3 - h4) + (h5 - h6)
    q_in = (h3 - h2) + (h5 - h4)
    w_net = w_t - w_pump
    return {"eta_th": w_net / q_in, "x_exit": x6, "w_net": w_net, "q_in": q_in,
            "m_dot": W_NET_TARGET / w_net, "w_pump": w_pump}
