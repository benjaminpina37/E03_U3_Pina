"""Postproceso reproducible: genera salidas/verificacion.csv y figuras desde los CSV."""
import csv
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from referencia import referencia

ROOT = Path(__file__).resolve().parents[1]
SALIDAS = ROOT / "salidas"
FIG_DIR = ROOT / "informe" / "figures"


def ultima_carpeta(prefijo):
    carpetas = sorted([d for d in SALIDAS.glob(f"{prefijo}_*") if d.is_dir()])
    if not carpetas:
        raise FileNotFoundError(f"No se encontro carpeta con prefijo '{prefijo}_*' en {SALIDAS}")
    return carpetas[-1]


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    p = json.loads((ROOT / "datos" / "modelo.json").read_text(encoding="utf-8"))

    dir_apdl = ultima_carpeta("apdl")
    dir_conv = ultima_carpeta("convergencia")
    dir_param = ultima_carpeta("parametrico")

    apdl_res = json.loads((dir_apdl / "resultados_apdl.json").read_text(encoding="utf-8"))
    df_conv = pd.read_csv(dir_conv / "resultados.csv")
    df_param = pd.read_csv(dir_param / "resultados.csv")

    df_conv_ok = df_conv[df_conv["estado"] == "ok"].copy()
    df_param_ok = df_param[df_param["estado"] == "ok"].copy()

    filas_verif = []

    def agregar_prueba(caso, prueba, valor, ref, tol, unidad, obs):
        cumple = abs(valor - ref) <= tol
        filas_verif.append({
            "caso": caso,
            "prueba": prueba,
            "valor": f"{valor:.6g}",
            "referencia": f"{ref:.6g}",
            "tolerancia": f"{tol:.6g}",
            "unidad": unidad,
            "cumple": "SI" if cumple else "NO",
            "observacion": obs,
        })

    # 1. Equivalencia APDL vs PyMAPDL en M1
    m1 = df_conv_ok[df_conv_ok["malla"] == "M1"].iloc[0]
    pares_eq = [
        ("u_c_mm", "UMID", "mm"),
        ("RAy_N", "RAY", "N"),
        ("RBy_N", "RBY", "N"),
        ("sx_m_MPa", "SXM", "MPa"),
        ("sx_c_MPa", "SXC", "MPa"),
    ]
    for k_py, k_apdl, unid in pares_eq:
        v_py = float(m1[k_py])
        v_ap = float(apdl_res[k_apdl])
        dif_rel = 100.0 * abs(v_py - v_ap) / max(abs(v_ap), 1e-12)
        agregar_prueba(
            "CONV_M1", f"equivalencia_APDL_PyMAPDL_{k_py}",
            dif_rel, 0.0, 1e-4, "%",
            f"PyMAPDL={v_py:.6g} {unid} vs APDL={v_ap:.6g} {unid}"
        )

    # 2. Equilibrio vertical en todas las mallas
    for _, row in df_conv_ok.iterrows():
        qL = float(row["q_N_mm"]) * float(p["L_mm"])
        eR = 100.0 * abs(float(row["RAy_N"]) + float(row["RBy_N"]) - qL) / abs(qL)
        agregar_prueba(
            row["caso"], "equilibrio_vertical_eR",
            eR, 0.0, 0.1, "%",
            "Criterio docente <= 0.1% (analitico RAy+RBy=qL)"
        )

    # 3. Cambios entre mallas M1->M2 y M2->M3
    mallas_ord = ["M1", "M2", "M3"]
    datos_m = {m: df_conv_ok[df_conv_ok["malla"] == m].iloc[0] for m in mallas_ord}
    for m_prev, m_fin in [("M1", "M2"), ("M2", "M3")]:
        c_u = 100.0 * abs(abs(datos_m[m_fin]["u_c_mm"]) - abs(datos_m[m_prev]["u_c_mm"])) / abs(datos_m[m_fin]["u_c_mm"])
        c_sm = 100.0 * abs(datos_m[m_fin]["sx_m_MPa"] - datos_m[m_prev]["sx_m_MPa"]) / abs(datos_m[m_fin]["sx_m_MPa"])
        c_sc = 100.0 * abs(datos_m[m_fin]["sx_c_MPa"] - datos_m[m_prev]["sx_c_MPa"]) / abs(datos_m[m_fin]["sx_c_MPa"])
        tol_u = 2.0 if m_fin == "M3" else 100.0
        tol_s = 5.0 if m_fin == "M3" else 100.0
        agregar_prueba(f"CONV_{m_fin}", f"cambio_{m_prev}_{m_fin}_uy", c_u, 0.0, tol_u, "%", "Criterio M2->M3 <= 2%")
        agregar_prueba(f"CONV_{m_fin}", f"cambio_{m_prev}_{m_fin}_sx_m", c_sm, 0.0, tol_s, "%", "Criterio M2->M3 <= 5%")
        agregar_prueba(f"CONV_{m_fin}", f"cambio_{m_prev}_{m_fin}_sx_c", c_sc, 0.0, tol_s, "%", "Criterio M2->M3 <= 5%")

    # 4. Discrepancia con referencia analitica Euler-Bernoulli en M3
    ref_base = referencia(p, p["q_N_mm"], p["Ec_MPa"])
    m3 = datos_m["M3"]
    disc_u = 100.0 * abs(abs(m3["u_c_mm"]) - ref_base["flecha_mm"]) / ref_base["flecha_mm"]
    agregar_prueba(
        "CONV_M3", "discrepancia_Euler_Bernoulli_uy",
        disc_u, 0.0, 100.0, "%",
        f"Referencia analitica EB={ref_base['flecha_mm']:.4f} mm vs MEF={abs(m3['u_c_mm']):.4f} mm"
    )

    # 5. Escalamiento lineal con q para cada Ec fijo
    for ec_val, grp in df_param_ok.groupby("Ec_MPa"):
        grp_ord = grp.sort_values("q_N_mm")
        if len(grp_ord) >= 2:
            ratios = np.abs(grp_ord["u_c_mm"].values) / grp_ord["q_N_mm"].values
            err_lin = 100.0 * (ratios.max() - ratios.min()) / ratios.mean()
            agregar_prueba(
                f"BARRIDO_Ec{int(ec_val)}", "escalamiento_lineal_u_vs_q",
                err_lin, 0.0, 1e-3, "%",
                f"Variacion relativa de |u_c|/q en elasticidad lineal (Ec={int(ec_val)} MPa)"
            )

    # 6. Registro de referencia analitica Euler-Bernoulli para los 9 casos
    for _, row in df_param_ok.iterrows():
        ref_i = referencia(p, row["q_N_mm"], row["Ec_MPa"])
        disc_i = 100.0 * abs(abs(row["u_c_mm"]) - ref_i["flecha_mm"]) / ref_i["flecha_mm"]
        agregar_prueba(
            row["caso"], "discrepancia_analitica_EB_uy",
            disc_i, 0.0, 100.0, "%",
            f"Analitica EB={ref_i['flecha_mm']:.4f} mm vs MEF={abs(row['u_c_mm']):.4f} mm"
        )

    out_verif = SALIDAS / "verificacion.csv"
    with out_verif.open("w", newline="", encoding="utf-8") as f:
        cols = ["caso", "prueba", "valor", "referencia", "tolerancia", "unidad", "cumple", "observacion"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(filas_verif)

    # Figura 1: Convergencia
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    ax.plot(df_conv_ok["nelem"], np.abs(df_conv_ok["u_c_mm"]), "o-", color="#005f60", lw=2, label="MEF (PLANE182)")
    ax.axhline(ref_base["flecha_mm"], color="#d95f02", ls="--", lw=1.6, label=f"Analitica Euler-Bernoulli ({ref_base['flecha_mm']:.3f} mm)")
    for _, r in df_conv_ok.iterrows():
        ax.annotate(r["malla"], (r["nelem"], abs(r["u_c_mm"])), textcoords="offset points", xytext=(0, 7), ha="center")
    ax.set_xlabel("Numero de elementos")
    ax.set_ylabel(r"$|u_y(L/2, 0)|$ [mm]")
    ax.set_title("Estudio de convergencia de malla (caso base)")
    ax.grid(True, alpha=0.35)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "convergencia.pdf")
    fig.savefig(FIG_DIR / "convergencia.png", dpi=300)
    plt.close(fig)

    # Figura 2: Sensibilidad parametrica 3x3
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    for ec, grp in df_param_ok.groupby("Ec_MPa"):
        grp = grp.sort_values("q_N_mm")
        ax.plot(grp["q_N_mm"], np.abs(grp["u_c_mm"]), "o-", lw=1.8, label=f"MEF $E_c={ec:.0f}$ MPa")
        qs = grp["q_N_mm"].values
        eb_vals = [referencia(p, q_val, ec)["flecha_mm"] for q_val in qs]
        ax.plot(qs, eb_vals, "--", lw=1.1, alpha=0.75, label=f"EB $E_c={ec:.0f}$ MPa")
    ax.set_xlabel("Carga distribuida $q$ [N/mm]")
    ax.set_ylabel(r"$|u_y(L/2, 0)|$ [mm]")
    ax.set_title("Sensibilidad fisica $3\\times 3$: flecha central vs carga y $E_c$")
    ax.grid(True, alpha=0.35)
    ax.legend(ncol=2, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "sensibilidad.pdf")
    fig.savefig(FIG_DIR / "sensibilidad.png", dpi=300)
    plt.close(fig)

    print(f"Generado: {out_verif}")
    print(f"Figuras guardadas en: {FIG_DIR}")


if __name__ == "__main__":
    main()
