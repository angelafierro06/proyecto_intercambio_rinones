# -*- coding: utf-8 -*-
"""
01_datos.py -- Datos oficiales del INS (2024) y parámetros del proyecto.

Los informes del INS son PDF (no hay una base descargable), así que las cifras
se transcriben aquí, cada una con su fuente. El script revisa que las sumas
coincidan con los totales del informe y guarda tres archivos en la carpeta datos/:
    frecuencias_abo.csv, donantes_vivos_regional.csv, parametros.csv
"""
import os
import pandas as pd

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")
os.makedirs(CARPETA, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Frecuencias de grupo sanguíneo (porcentaje de las donaciones aceptadas)
# Fuente: INS, Informe Nacional de Bancos de Sangre 2024, Tabla 7, fila "Nacional"
# (997.115 donaciones aceptadas).
# https://www.ins.gov.co/BibliotecaDigital/informe-nacional-bancos-de-sangre-2024.pdf
# ---------------------------------------------------------------------------
BANCOS_NACIONAL = {"A-": 1.7, "A+": 23.1, "AB-": 0.1, "AB+": 1.3,
                   "B-": 0.5, "B+": 7.7, "O-": 5.4, "O+": 60.2}
# Para el riñón solo importa el ABO: sumamos el Rh negativo y el positivo de cada grupo.
frec = {g: round(BANCOS_NACIONAL[g + "-"] + BANCOS_NACIONAL[g + "+"], 1) / 100
        for g in ["O", "A", "B", "AB"]}
assert abs(sum(frec.values()) - 1) < 1e-9, "las frecuencias deben sumar 100 %"
pd.DataFrame({"grupo": list(frec), "frecuencia": list(frec.values())}) \
    .to_csv(os.path.join(CARPETA, "frecuencias_abo.csv"), index=False)

# ---------------------------------------------------------------------------
# 2. Trasplantes de riñón por coordinación regional y tipo de donante (2024)
# Fuente: INS, Informe Ejecutivo Red Nacional de Donación y Trasplantes 2024,
# Tabla 1, columnas "Trasplante Renal" (solo riñón; no incluye riñón-hígado ni riñón-páncreas).
# https://www.ins.gov.co/BibliotecaDigital/informe-ejecutivo-red-nacional-de-donacion-y-trasplantes-2024-anual.pdf
# ---------------------------------------------------------------------------
regional = pd.DataFrame([
    # region,        cadaverico, vivo, total
    ("Bogotá",         262, 89, 351),
    ("Antioquia",      169, 33, 202),
    ("Valle del Cauca", 121, 54, 175),
    ("Santander",       89,  1,  90),
    ("Atlántico",       36, 22,  58),
    ("Huila",           18,  0,  18),
], columns=["region", "cadaverico", "vivo", "total"])
# Revisión contra los totales del informe (Tabla 1 y Tabla 5): 695, 199 y 894
assert regional["cadaverico"].sum() == 695
assert regional["vivo"].sum() == 199
assert regional["total"].sum() == 894
regional["participacion_vivo"] = regional["vivo"] / regional["vivo"].sum()
regional.to_csv(os.path.join(CARPETA, "donantes_vivos_regional.csv"), index=False)

# Lista de espera de riñón (solo riñón), 31 de diciembre de 2024: Tabla 7 del mismo informe.
LISTA_ESPERA_RINON = 3826

# ---------------------------------------------------------------------------
# 3. Parámetros que NO son observados: se eligen y se justifican
# ---------------------------------------------------------------------------
P_CRUZ_BASE = 0.11     # probabilidad de prueba cruzada positiva (valor del código del curso)
P_CRUZ_BAJA = 0.05     # Saidman et al. (2006): paciente poco sensibilizado, 5 %
P_CRUZ_ALTA = 0.21     # promedio ponderado de Saidman et al. (2006): 0,7019*0,05 + 0,20*0,45 + 0,0981*0,90

# Número de parejas incompatibles por año (no se observa). Lo estimamos así:
#   Los 199 trasplantes de donante vivo de 2024 son parejas COMPATIBLES que sí se operaron.
#   Si una pareja es compatible con probabilidad c = P(ABO compatible) * (1 - P_CRUZ),
#   entonces  parejas_totales = 199 / c   y   parejas_incompatibles = parejas_totales * (1 - c).
def prob_abo_compatible(f):
    grupos = ["O", "A", "B", "AB"]
    def ok(d, p):
        return d == "O" or p == "AB" or d == p
    return sum(f[d] * f[p] for d in grupos for p in grupos if ok(d, p))

c_abo = prob_abo_compatible(frec)
c = c_abo * (1 - P_CRUZ_BASE)
DONANTES_VIVOS = int(regional["vivo"].sum())
n_total = DONANTES_VIVOS / c
N_BASE = round(n_total * (1 - c))
N_MITAD = round(N_BASE / 2)
N_DOBLE = N_BASE * 2

pd.DataFrame([
    ("N_base", N_BASE), ("N_mitad", N_MITAD), ("N_doble", N_DOBLE),
    ("p_cruz_base", P_CRUZ_BASE), ("p_cruz_baja", P_CRUZ_BAJA), ("p_cruz_alta", P_CRUZ_ALTA),
    ("donantes_vivos_riñon", DONANTES_VIVOS), ("lista_espera_riñon", LISTA_ESPERA_RINON),
], columns=["parametro", "valor"]).to_csv(os.path.join(CARPETA, "parametros.csv"), index=False)

if __name__ == "__main__":
    print("Frecuencias ABO:", {g: f"{v:.1%}" for g, v in frec.items()})
    print(regional.to_string(index=False))
    print(f"\nP(compatible por ABO) = {c_abo:.4f}")
    print(f"P(pareja compatible)  = {c_abo:.4f} x (1 - {P_CRUZ_BASE}) = {c:.4f}")
    print(f"Parejas totales que se presentan = {DONANTES_VIVOS} / {c:.4f} = {n_total:.1f}")
    print(f"Parejas incompatibles = {n_total:.1f} x {1 - c:.4f} = {n_total * (1 - c):.1f}  ->  N_base = {N_BASE}")
    print(f"Se probará con N = {N_MITAD} (mitad), {N_BASE} (base) y {N_DOBLE} (doble).")
