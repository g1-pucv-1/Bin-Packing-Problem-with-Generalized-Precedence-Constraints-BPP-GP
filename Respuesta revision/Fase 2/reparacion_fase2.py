"""Brazos nuevos de la fase 2 (PROTOCOLO.md).

  reparar_global      control "modelo completo": CP-SAT con todos los ítems libres,
                      horizonte igual a la LB, pista igual al incumbente, 1 worker
                      y el presupuesto completo (incluida la construcción del modelo).
  iterativa_aleatoria la iterativa de reparacion_iterativa.py con ítems al azar:
                      mismas posiciones y mismo orden (secuencia()), rondas de 24, 48
                      y 80 ítems; los ítems salen al azar de los 3 × tamaño más
                      cercanos, como la aleatoria de brecha 1 (neighborhood con rng).

Ambas devuelven (solución, conteo_de_estados, segundos, pasos), con la misma forma
que run_iterative, y validan toda solución antes de devolverla.
"""
from collections import Counter
import random
import time

from ortools.sat.python import cp_model

from piloto_otto import candidate_deletions, neighborhood, repair
from reparacion_iterativa import secuencia


def reparar_global(instance, bins, lower, budget):
    inicio = time.perf_counter()
    fin = inicio + budget
    m = cp_model.CpModel()
    x = [m.new_int_var(1, lower, f"b{i}") for i in range(len(bins))]
    m.add_cumulative([m.new_fixed_size_interval_var(v, 1, f"s{i}") for i, v in enumerate(x)],
                     instance.weights, instance.capacity)
    for i, j, lag in instance.arcs:
        m.add(x[j] - x[i] >= lag)
    for v, b in zip(x, bins):
        m.add_hint(v, min(b, lower))
    restante = fin - time.perf_counter()
    if restante <= 0:
        return list(bins), Counter({"BUILD_LIMIT": 1}), time.perf_counter() - inicio, 0
    s = cp_model.CpSolver()
    s.parameters.num_workers = 1
    s.parameters.random_seed = 1
    s.parameters.max_time_in_seconds = restante
    estado = s.solve(m)
    nombre = s.status_name(estado)
    if estado in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        sol = [s.value(v) for v in x]
        instance.validate(sol, lower)
        return sol, Counter({nombre: 1}), time.perf_counter() - inicio, 1
    if estado == cp_model.MODEL_INVALID:
        raise ValueError(m.validate())
    return list(bins), Counter({nombre: 1}), time.perf_counter() - inicio, 0


def _un_paso_aleatorio(instance, bins, deadline, counts, rng):
    ranked, occupants, crossing = candidate_deletions(instance, bins)
    for objetivo, quitar in secuencia(ranked):
        if time.perf_counter() >= deadline:
            return None
        size = max(objetivo, len(occupants[quitar]))
        movable = neighborhood(bins, quitar, occupants, crossing, size, rng)
        status, solution = repair(instance, bins, quitar, movable, deadline)
        counts[status] += 1
        if solution is not None:
            return solution
    return None


def iterativa_aleatoria(instance, bins, lower, budget, seed):
    start = time.perf_counter()
    deadline = start + budget
    rng = random.Random(seed)
    counts = Counter()
    pasos = 0
    actual = list(bins)
    while max(actual) > lower and time.perf_counter() < deadline:
        sol = _un_paso_aleatorio(instance, actual, deadline, counts, rng)
        if sol is None:
            break
        instance.validate(sol, max(actual) - 1)
        actual = sol
        pasos += 1
    return actual, counts, time.perf_counter() - start, pasos
