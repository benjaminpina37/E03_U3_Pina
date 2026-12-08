"""Referencia Euler-Bernoulli, independiente del solver; unidades N-mm-MPa."""

def seccion(p, Ec):
    """Devuelva ybar_mm y D_N_mm2 usando ambas capas de ancho b."""
    b = float(p["b_mm"])
    hm = float(p["hm_mm"])
    hc = float(p["hc_mm"])
    Em = float(p["Em_MPa"])
    Ec = float(Ec)

    Am = b * hm
    Ac = b * hc
    ym = hm / 2.0
    yc = hm + hc / 2.0

    ybar_mm = (Em * Am * ym + Ec * Ac * yc) / (Em * Am + Ec * Ac)

    Im = b * (hm ** 3) / 12.0
    Ic = b * (hc ** 3) / 12.0
    D_N_mm2 = Em * (Im + Am * (ym - ybar_mm) ** 2) + Ec * (Ic + Ac * (yc - ybar_mm) ** 2)

    return ybar_mm, D_N_mm2


def referencia(p, q, Ec):
    """Devuelva flecha_mm (magnitud), RAy_N, RBy_N, sx_m_MPa y sx_c_MPa."""
    L = float(p["L_mm"])
    hm = float(p["hm_mm"])
    hc = float(p["hc_mm"])
    Em = float(p["Em_MPa"])
    q = float(q)
    Ec = float(Ec)

    ybar_mm, D_N_mm2 = seccion(p, Ec)

    flecha_mm = 5.0 * q * (L ** 4) / (384.0 * D_N_mm2)
    RAy_N = q * L / 2.0
    RBy_N = q * L / 2.0

    M_max = q * (L ** 2) / 8.0
    sx_m_MPa = -Em * M_max * (hm / 2.0 - ybar_mm) / D_N_mm2
    sx_c_MPa = -Ec * M_max * (hm + hc / 2.0 - ybar_mm) / D_N_mm2

    return {
        "ybar_mm": ybar_mm,
        "D_N_mm2": D_N_mm2,
        "flecha_mm": flecha_mm,
        "RAy_N": RAy_N,
        "RBy_N": RBy_N,
        "sx_m_MPa": sx_m_MPa,
        "sx_c_MPa": sx_c_MPa,
    }
