# -*- coding: utf-8 -*-
"""
modelo.py -- Funciones del modelo de intercambio de riñones
(Roth, Sönmez y Ünver, 2004). Lo usan 02_simulacion.py y 03_figuras.py.

Idea del modelo (en palabras):
  * Cada "pareja" tiene un paciente y un donante que no se pueden trasplantar entre sí.
  * Hay una flecha de la pareja i a la pareja j si el donante de i le sirve al paciente de j.
  * Un intercambio es un ciclo de flechas (i -> j -> i, o i -> j -> k -> i).
  * Cada pareja puede estar en un solo ciclo. Se busca el máximo de trasplantes.
"""
from __future__ import annotations

import numpy as np
import networkx as nx
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix

GRUPOS = ["O", "A", "B", "AB"]


def compatible_abo(donante: str, paciente: str) -> bool:
    """Regla ABO: el donante sirve si es O, o si el paciente es AB, o si son iguales."""
    return donante == "O" or paciente == "AB" or donante == paciente


def simular_parejas(n: int, frec, p_cruz: float, rng) -> list[tuple[str, str]]:
    """Genera n parejas INCOMPATIBLES (paciente, donante).
    Una pareja entra si es incompatible por ABO o si su prueba cruzada es positiva."""
    parejas = []
    while len(parejas) < n:
        p = rng.choice(GRUPOS, p=frec)
        d = rng.choice(GRUPOS, p=frec)
        if (not compatible_abo(d, p)) or rng.random() < p_cruz:
            parejas.append((str(p), str(d)))
    return parejas


def matriz_flechas(parejas, p_cruz: float, rng) -> np.ndarray:
    """A[i, j] = True si el donante de i le sirve al paciente de j
    (compatible por ABO y prueba cruzada negativa)."""
    n = len(parejas)
    A = np.zeros((n, n), dtype=bool)
    for i in range(n):
        for j in range(n):
            if i != j and compatible_abo(parejas[i][1], parejas[j][0]) and rng.random() > p_cruz:
                A[i, j] = True
    return A


def max_trasplantes(A: np.ndarray, k: int):
    """Máximo de trasplantes con ciclos de largo <= k (programación entera).
    Devuelve (total de trasplantes, lista de ciclos elegidos)."""
    G = nx.from_numpy_array(A.astype(int), create_using=nx.DiGraph)
    ciclos = list(nx.simple_cycles(G, length_bound=k))
    if not ciclos:
        return 0, []
    filas, cols = [], []
    for c_idx, c in enumerate(ciclos):
        for v in c:
            filas.append(v)
            cols.append(c_idx)
    M = coo_matrix((np.ones(len(filas)), (filas, cols)), shape=(A.shape[0], len(ciclos))).tocsr()
    peso = np.array([len(c) for c in ciclos], dtype=float)
    res = milp(-peso,
               constraints=LinearConstraint(M, 0, 1),      # cada pareja, en un solo ciclo
               integrality=np.ones(len(ciclos)),
               bounds=Bounds(0, 1))
    elegidos = [ciclos[i] for i in np.flatnonzero(res.x > 0.5)]
    return int(round(-res.fun)), elegidos


def asignar_regiones(n: int, pesos, rng) -> np.ndarray:
    """Asigna cada pareja a una región al azar, con probabilidad proporcional a `pesos`."""
    p = np.asarray(pesos, dtype=float)
    p = p / p.sum()
    return rng.choice(len(p), size=n, p=p)


def una_replica(n: int, frec, p_cruz: float, pesos_region, rng, detalle: bool = False):
    """Una réplica: mismas parejas, programa nacional frente a programas regionales."""
    parejas = simular_parejas(n, frec, p_cruz, rng)
    A_nac = matriz_flechas(parejas, p_cruz, rng)
    region = asignar_regiones(n, pesos_region, rng)
    A_reg = A_nac & (region[:, None] == region[None, :])    # quita flechas entre regiones distintas
    out = {}
    for k in (2, 3):
        tn, cn = max_trasplantes(A_nac, k)
        tr, cr = max_trasplantes(A_reg, k)
        out[f"nac_k{k}"] = tn
        out[f"reg_k{k}"] = tr
        if detalle:
            out[f"ciclos_nac_k{k}"] = cn
            out[f"ciclos_reg_k{k}"] = cr
    if detalle:
        out["parejas"] = parejas
        out["region"] = region
    return out
