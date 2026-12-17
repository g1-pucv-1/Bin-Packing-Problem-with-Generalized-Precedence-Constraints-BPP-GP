"""Reparación guiada iterativa con orden intercalado.

Cambios respecto de run_arm (piloto_otto.py), con el mismo vecindario guiado y
el mismo subproblema de CP-SAT:

  1. Orden intercalado: primero exactamente la secuencia de run_arm (las 12
     primeras posiciones del orden, con rondas de 24, 48 y 80 ítems) y después
     el resto de las posiciones, también con 24, 48 y 80 ítems.
  2. Iteración: cada solución aceptada (UB - 1) pasa a ser el nuevo incumbente
     y se vuelve a reparar, hasta llegar a la cota inferior o agotar el
     presupuesto, que es el mismo de 0,75 s en total.

Devuelve (mejor_solución, conteo_de_estados, segundos, pasos), donde pasos es
el número de reparaciones aceptadas (0 si no mejoró).
"""
from collections import Counter
import time

from piloto_otto import candidate_deletions, neighborhood, repair

TAMANOS = (24, 48, 80)


def secuencia(ranked):
    for objetivo in TAMANOS:
        for quitar in ranked[:12]:
            yield objetivo, quitar
    for objetivo in TAMANOS:
        for quitar in ranked[12:]:
            yield objetivo, quitar


def un_paso(instance, bins, deadline, counts):
    ranked, occupants, crossing = candidate_deletions(instance, bins)
    for objetivo, quitar in secuencia(ranked):
        if time.perf_counter() >= deadline:
            return None
        size = max(objetivo, len(occupants[quitar]))
        movable = neighborhood(bins, quitar, occupants, crossing, size, None)
        status, solution = repair(instance, bins, quitar, movable, deadline)
        counts[status] += 1
        if solution is not None:
            return solution
    return None


def run_iterative(instance, bins, lower, budget):
    start = time.perf_counter()
    deadline = start + budget
    counts = Counter()
    pasos = 0
    actual = list(bins)
    while max(actual) > lower and time.perf_counter() < deadline:
        sol = un_paso(instance, actual, deadline, counts)
        if sol is None:
            break
        instance.validate(sol, max(actual) - 1)
        actual = sol
        pasos += 1
    return actual, counts, time.perf_counter() - start, pasos
