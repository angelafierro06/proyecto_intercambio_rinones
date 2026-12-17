# -*- coding: utf-8 -*-
"""
02_simulacion.py -- Programa nacional frente a programas regionales.

Para cada réplica:
  1. Se simulan N parejas paciente-donante incompatibles (frecuencias ABO oficiales).
  2. Se dibuja quién le puede donar a quién (flechas).
  3. Cada pareja se asigna a una coordinación regional (según la Tabla 1 del INS).
  4. Programa NACIONAL: todas las flechas valen.
     Programa REGIONAL: se borran las flechas entre regiones distintas.
  5. Se calcula el máximo de trasplantes con ciclos de 2 y con ciclos de hasta 3 parejas.

Se repite muchas veces con semilla fija: mismas cifras en cualquier computador
(con las mismas versiones de los paquetes).

Uso:   python 02_simulacion.py            (corrida completa, ~20 a 30 minutos)
       python 02_simulacion.py --rapido   (prueba corta, para revisar que todo corre)
"""
import argparse
import os
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from modelo import GRUPOS, una_replica

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")
SEMILLA = 2012          # igual que el código del curso (año del Nobel de Roth y Shapley)


def cargar_parametros():
    par = pd.read_csv(os.path.join(CARPETA, "parametros.csv")).set_index("parametro")["valor"]
    frec = pd.read_csv(os.path.join(CARPETA, "frecuencias_abo.csv")).set_index("grupo")["frecuencia"]
    reg = pd.read_csv(os.path.join(CARPETA, "donantes_vivos_regional.csv"))
    return par, [float(frec[g]) for g in GRUPOS], reg


def resumen_quien(out, parejas, region, nombres_region):
    """Para el caso base: de cada grupo (paciente O, A, B, AB y cada región),
    cuántas parejas hay y cuántas terminan trasplantadas, en cada programa."""
    filas = []
    for k in (2, 3):
        for prog in ("nac", "reg"):
            operadas = {v for c in out[f"ciclos_{prog}_k{k}"] for v in c}
            for g in GRUPOS:
                idx = [i for i, p in enumerate(parejas) if p[0] == g]
                filas.append(("grupo_paciente", g, prog, k, len(idx), sum(i in operadas for i in idx)))
            for r, nombre in enumerate(nombres_region):
                idx = [i for i in range(len(parejas)) if region[i] == r]
                filas.append(("region", nombre, prog, k, len(idx), sum(i in operadas for i in idx)))
    return filas


def trabajo(args):
    """Una réplica de un escenario (se ejecuta en paralelo)."""
    nombre, n, p_cruz, r, frec, pesos, nombres_region, detalle = args
    rng = np.random.default_rng([SEMILLA, n, int(round(p_cruz * 100)), r])
    out = una_replica(n, frec, p_cruz, pesos, rng, detalle=detalle)
    fila = {"escenario": nombre, "N": n, "p_cruz": p_cruz, "replica": r,
            "nac_k2": out["nac_k2"], "reg_k2": out["reg_k2"],
            "nac_k3": out["nac_k3"], "reg_k3": out["reg_k3"]}
    quien = []
    if detalle:
        for tipo, valor, prog, k, n_par, n_trasp in resumen_quien(out, out["parejas"], out["region"], nombres_region):
            quien.append({"replica": r, "tipo": tipo, "valor": valor, "programa": prog,
                          "k": k, "parejas": n_par, "trasplantadas": n_trasp})
    return fila, quien


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapido", action="store_true", help="pocas réplicas, solo para probar")
    rapido = ap.parse_args().rapido

    par, FREC, reg = cargar_parametros()
    PESOS = reg["vivo"].tolist()                 # donantes vivos de riñón por región (Tabla 1)
    REGIONES = reg["region"].tolist()
    N, P = int(par["N_base"]), float(par["p_cruz_base"])

    # (nombre, N, p_cruz, réplicas, ¿guardar detalle de quién pierde?)
    escenarios = [
        ("base",       N,                       P,                         200, True),
        ("N_mitad",    int(par["N_mitad"]),     P,                         200, False),
        ("N_doble",    int(par["N_doble"]),     P,                          30, False),
        ("cruz_baja",  N,                       float(par["p_cruz_baja"]), 100, False),
        ("cruz_alta",  N,                       float(par["p_cruz_alta"]), 100, False),
    ]
    if rapido:
        escenarios = [(a, b, c, 4 if a != "N_doble" else 2, e) for a, b, c, d, e in escenarios]

    filas, quien = [], []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        for nombre, n, p_cruz, reps, detalle in escenarios:
            t0 = time.time()
            tareas = [(nombre, n, p_cruz, r, FREC, PESOS, REGIONES, detalle) for r in range(reps)]
            for fila, q in pool.map(trabajo, tareas):
                filas.append(fila)
                quien.extend(q)
            print(f"{nombre:10s} N={n:3d} p_cruz={p_cruz:.2f} réplicas={reps:3d}  ({time.time() - t0:.0f} s)", flush=True)

    sufijo = "_rapido" if rapido else ""
    pd.DataFrame(filas).to_csv(os.path.join(CARPETA, f"resultados_replicas{sufijo}.csv"), index=False)
    pd.DataFrame(quien).to_csv(os.path.join(CARPETA, f"resultados_quien{sufijo}.csv"), index=False)
    print("Listo. Resultados guardados en la carpeta datos/.")
