# -*- coding: utf-8 -*-
"""
03_figuras.py -- Tabla 1 y Figuras 1 a 3 del documento (se guardan en figuras/ y datos/).
Lee los resultados de 02_simulacion.py. Todas las cifras son "por cada 100 parejas
incompatibles" salvo que se diga otra cosa. "Rango" = mínimo y máximo entre réplicas.
"""
import os
from decimal import Decimal, ROUND_HALF_UP

import matplotlib
# matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(BASE, "datos")
FIGS = os.path.join(BASE, "figuras")
os.makedirs(FIGS, exist_ok=True)

COL_NAC, COL_REG = "#1f4e79", "#e08a1e"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

rep = pd.read_csv(os.path.join(DATOS, "resultados_replicas.csv"))
quien = pd.read_csv(os.path.join(DATOS, "resultados_quien.csv"))
par = pd.read_csv(os.path.join(DATOS, "parametros.csv")).set_index("parametro")["valor"]
N_BASE = int(par["N_base"])

# Todo "por cada 100 parejas incompatibles"
for c in ["nac_k2", "reg_k2", "nac_k3", "reg_k3"]:
    rep[c + "_100"] = rep[c] / rep["N"] * 100
for k in (2, 3):
    rep[f"perd_k{k}_100"] = rep[f"nac_k{k}_100"] - rep[f"reg_k{k}_100"]


def resumen(x):
    return x.mean(), x.min(), x.max()


def red(x, dec=1):
    """Redondeo 'normal' (3,85 -> 3,9); el de Python redondea algunos .5 hacia abajo."""
    return Decimal(str(round(float(x), 8))).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)


def coma(x, dec=1):
    return str(red(x, dec)).replace(".", ",")


def fmt(x, dec=1):
    m, lo, hi = resumen(x)
    return f"{red(m, dec)} [{red(lo, dec)}; {red(hi, dec)}]"


# ---------------------------------------------------------------------------
# Tabla 1: caso base y variaciones de la prueba cruzada (N = 108 parejas)
# ---------------------------------------------------------------------------
nombres = {"base": "Base (prueba cruzada 11 %)",
           "cruz_baja": "Prueba cruzada 5 %",
           "cruz_alta": "Prueba cruzada 21 %"}
filas = []
for esc, nom in nombres.items():
    d = rep[rep["escenario"] == esc]
    for k in (2, 3):
        filas.append({
            "Escenario": nom, "Ciclos": "2 parejas" if k == 2 else "hasta 3 parejas",
            "Réplicas": len(d),
            "Nacional": fmt(d[f"nac_k{k}_100"]),
            "Regional": fmt(d[f"reg_k{k}_100"]),
            "Pérdida (por 100)": fmt(d[f"perd_k{k}_100"]),
            "Pérdida (trasplantes por año)": fmt(d[f"nac_k{k}"] - d[f"reg_k{k}"]),
        })
tabla1 = pd.DataFrame(filas)
tabla1.to_csv(os.path.join(DATOS, "tabla1_resultados.csv"), index=False)

# ---------------------------------------------------------------------------
# Figura 1: nacional frente a regional (caso base)
# ---------------------------------------------------------------------------
d = rep[rep["escenario"] == "base"]
fig, ax = plt.subplots(figsize=(6.2, 4.2))
x = np.arange(2)
w = 0.36
for i, (prog, col, lab) in enumerate([("nac", COL_NAC, "Programa nacional"), ("reg", COL_REG, "Programas regionales")]):
    medias = [d[f"{prog}_k{k}_100"].mean() for k in (2, 3)]
    los = [d[f"{prog}_k{k}_100"].mean() - d[f"{prog}_k{k}_100"].min() for k in (2, 3)]
    his = [d[f"{prog}_k{k}_100"].max() - d[f"{prog}_k{k}_100"].mean() for k in (2, 3)]
    barras = ax.bar(x + (i - 0.5) * w, medias, w, color=col, label=lab,
                    yerr=[los, his], capsize=3, error_kw={"lw": 1, "ecolor": "#444"})
    for b, m in zip(barras, medias):
        ax.text(b.get_x() + b.get_width() / 2, 2, coma(m), ha="center", color="white", fontweight="bold")
ax.set_xticks(x, ["Ciclos de 2 parejas", "Ciclos de hasta 3 parejas"])
ax.set_ylabel("Trasplantes por cada 100 parejas incompatibles")
ax.set_ylim(0, 60)
ax.set_title("Dividir el programa por regionales reduce los trasplantes", fontsize=11, loc="left")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
fig.text(0.01, 0.005, f"Promedio de {len(d)} réplicas (N = {N_BASE} parejas); las líneas son el rango (mínimo y máximo).",
         fontsize=7.5, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(FIGS, "figura1_nacional_vs_regional.png"), dpi=200)
plt.show()

# ---------------------------------------------------------------------------
# Figura 2: ¿cambia la conclusión si hay la mitad o el doble de parejas?
# ---------------------------------------------------------------------------
orden = [("N_mitad", "Mitad"), ("base", "Base"), ("N_doble", "Doble")]
fig, ax = plt.subplots(figsize=(6.2, 4.2))
x = np.arange(3)
w = 0.36
tab2 = []
for i, k in enumerate((2, 3)):
    medias, los, his, ns = [], [], [], []
    for esc, _ in orden:
        dd = rep[rep["escenario"] == esc]
        m, lo, hi = resumen(dd[f"perd_k{k}_100"])
        medias.append(m); los.append(m - lo); his.append(hi - m); ns.append(int(dd["N"].iloc[0]))
        tab2.append({"Parejas": int(dd["N"].iloc[0]), "Ciclos": k, "Réplicas": len(dd),
                     "Pérdida por 100": fmt(dd[f"perd_k{k}_100"]),
                     "Pérdida (trasplantes por año)": fmt(dd[f"nac_k{k}"] - dd[f"reg_k{k}"])})
    barras = ax.bar(x + (i - 0.5) * w, medias, w, color=["#6b8fb3", "#1f4e79"][i],
                    label=["Ciclos de 2 parejas", "Ciclos de hasta 3 parejas"][i],
                    yerr=[los, his], capsize=3, error_kw={"lw": 1, "ecolor": "#444"})
    for b, m, h in zip(barras, medias, his):
        ax.text(b.get_x() + b.get_width() / 2, m + h + 0.4, coma(m), ha="center", va="bottom", fontsize=8.5)
ax.axhline(0, color="#999", lw=0.8)
ax.set_xticks(x, [f"{lab}\n({int(rep[rep['escenario'] == esc]['N'].iloc[0])} parejas)" for esc, lab in orden])
ax.set_ylabel("Trasplantes perdidos por cada 100 parejas")
ax.set_title("Con más parejas, dividir el programa pierde menos por cada 100 parejas", fontsize=10.5, loc="left")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
ymax = ax.get_ylim()[1]
ax.set_ylim(min(0, ax.get_ylim()[0]), ymax * 1.12)
fig.text(0.01, 0.005, "Barras: promedio de las réplicas (200, 200 y 30); líneas: rango (mínimo y máximo).", fontsize=7.5, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(FIGS, "figura2_sensibilidad_parejas.png"), dpi=200)
plt.show()
pd.DataFrame(tab2).to_csv(os.path.join(DATOS, "tabla2_sensibilidad_parejas.csv"), index=False)

# ---------------------------------------------------------------------------
# Figura 3: ¿quién queda por fuera? (ciclos de hasta 3, caso base)
# ---------------------------------------------------------------------------
q = quien[quien["k"] == 3]
fig, axes = plt.subplots(1, 2, figsize=(9, 4.0), gridspec_kw={"width_ratios": [4, 5]})
resumen_q = []
for ax, tipo, orden_cat, titulo in [
        (axes[0], "grupo_paciente", ["O", "A", "B", "AB"], "Por grupo sanguíneo del paciente"),
        (axes[1], "region", ["Bogotá", "Valle del Cauca", "Antioquia", "Atlántico", "Santander"], "Por región de la pareja")]:
    qq = q[q["tipo"] == tipo].groupby(["valor", "programa"])[["parejas", "trasplantadas"]].sum()
    qq["tasa"] = qq["trasplantadas"] / qq["parejas"] * 100
    x = np.arange(len(orden_cat))
    for i, (prog, col, lab) in enumerate([("nac", COL_NAC, "Programa nacional"), ("reg", COL_REG, "Programas regionales")]):
        vals = [qq.loc[(c, prog), "tasa"] for c in orden_cat]
        barras = ax.bar(x + (i - 0.5) * 0.38, vals, 0.38, color=col, label=lab)
        for b, v in zip(barras, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.0f}", ha="center", fontsize=8)
    ax.set_xticks(x, orden_cat, rotation=0 if tipo == "grupo_paciente" else 12)
    ax.set_ylim(0, 112)
    ax.set_title(titulo, fontsize=10, loc="left")
    for c in orden_cat:
        for prog in ("nac", "reg"):
            resumen_q.append({"tipo": tipo, "grupo": c, "programa": prog,
                              "parejas_simuladas": int(qq.loc[(c, prog), "parejas"]),
                              "pct_trasplantadas": round(qq.loc[(c, prog), "tasa"], 1)})
axes[0].set_ylabel("% de las parejas que se trasplantan")
axes[1].legend(frameon=False, loc="upper right", fontsize=8.5)
fig.suptitle("Los pacientes O se trasplantan poco en cualquier programa;\ndividir el programa castiga sobre todo a los pacientes A y B y a las regiones pequeñas",
             fontsize=10.5, x=0.01, ha="left")
fig.text(0.01, 0.005, "Ciclos de hasta 3 parejas, caso base. Huila no aparece porque no recibe parejas (0 donantes vivos).",
         fontsize=7.5, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 0.9))
fig.savefig(os.path.join(FIGS, "figura3_quien_pierde.png"), dpi=200)
plt.show()
pd.DataFrame(resumen_q).to_csv(os.path.join(DATOS, "tabla3_quien_pierde.csv"), index=False)

print(tabla1.to_string(index=False))
print()
print(pd.DataFrame(tab2).to_string(index=False))
print()
print(pd.DataFrame(resumen_q).to_string(index=False))
print("\nFiguras guardadas en figuras/ y tablas en datos/.")
