"""Reparación iterativa con vecindario elegido por capacidad (diseño para la familia 0–1).

Misma estructura que run_iterative (Brecha 2-3/reparacion_iterativa.py) y el mismo
subproblema de CP-SAT (repair de piloto_otto.py); cambia solo cómo se eligen la
posición a eliminar y los ítems libres.

Variantes (argumento modo):
  "huecos"   posiciones a eliminar de menor a mayor carga; se liberan posiciones
             enteras, de mayor a menor espacio libre, hasta el tamaño del vecindario.
  "mixto"    igual, pero alterna una posición por espacio libre y una por cercanía
             a la eliminada.
  "azar"     control: posiciones enteras al azar (semilla fija por par), con el
             mismo orden de eliminación por carga.
  "bloque_largo"  igual que "bloque", pero cada llamada a CP-SAT puede usar todo
             el presupuesto restante (repair limita cada llamada a 0,25 s).
  "bloque"   bloque contiguo de posiciones alrededor de la eliminada, ampliado
             hacia ambos lados hasta el tamaño del vecindario.
Tamaños de vecindario: 24, 48 y 80 ítems, como la iterativa; "bloque" usa 48,
96, 192 y 320.
"""
from collections import Counter
import random
import time

from ortools.sat.python import cp_model

from piloto_otto import repair

TAMANOS = (24, 48, 80)
TAMANOS_BLOQUE = (48, 96, 192, 320)


def estado(instance, bins):
    H = max(bins)
    ocupantes = [[] for _ in range(H + 1)]
    carga = [0] * (H + 1)
    for i, b in enumerate(bins):
        ocupantes[b].append(i)
        carga[b] += instance.weights[i]
    return H, ocupantes, carga


def orden_eliminacion(H, ocupantes, carga):
    return sorted(range(1, H + 1), key=lambda b: (carga[b], len(ocupantes[b]), -b))


def vecindario(modo, H, ocupantes, carga, cap, quitar, tam, rng):
    libres = set(ocupantes[quitar])
    resto = [b for b in range(1, H + 1) if b != quitar]
    if modo.startswith("bloque"):
        a = b = quitar
        while len(libres) < tam and (a > 1 or b < H):
            if a > 1:
                a -= 1
                libres.update(ocupantes[a])
            if b < H and len(libres) < tam:
                b += 1
                libres.update(ocupantes[b])
        return libres
    if modo == "azar":
        orden = resto[:]
        rng.shuffle(orden)
    else:
        por_hueco = sorted(resto, key=lambda b: (-(cap - carga[b]), abs(b - quitar), b))
        if modo == "huecos":
            orden = por_hueco
        else:
            por_cerca = sorted(resto, key=lambda b: (abs(b - quitar), b))
            orden, vistos = [], set()
            for a, c in zip(por_hueco, por_cerca):
                for b in (a, c):
                    if b not in vistos:
                        vistos.add(b)
                        orden.append(b)
    for b in orden:
        if len(libres) >= tam:
            break
        libres.update(ocupantes[b])
    return libres


# Copia de piloto_otto.repair sin el tope de 0,25 s por llamada.
def repair_largo(instance, bins, removed, movable, deadline):
    horizon = max(bins) - 1
    fixed = [b - (b > removed) for b in bins]
    lo = [1 if i in movable else b for i, b in enumerate(fixed)]
    hi = [horizon if i in movable else b for i, b in enumerate(fixed)]
    for i in instance.topo:
        for j, lag in instance.outgoing[i]:
            lo[j] = max(lo[j], lo[i] + lag)
    for i in reversed(instance.topo):
        for j, lag in instance.outgoing[i]:
            hi[i] = min(hi[i], hi[j] - lag)
    if any(a > b for a, b in zip(lo, hi)):
        return "WINDOW_INFEASIBLE", None
    residual = [instance.capacity] * (horizon + 1)
    for i, b in enumerate(fixed):
        if i not in movable:
            residual[b] -= instance.weights[i]
    model = cp_model.CpModel()
    variables = dict(enumerate(fixed))
    per_bin = [[] for _ in residual]
    for i in sorted(movable):
        w = instance.weights[i]
        possible = [b for b in range(lo[i], hi[i] + 1) if residual[b] >= w]
        if not possible:
            return "CAPACITY_INFEASIBLE", None
        choices = [model.new_bool_var(f"x_{i}_{b}") for b in possible]
        model.add_exactly_one(choices)
        variables[i] = model.new_int_var_from_domain(cp_model.Domain.from_values(possible), f"b_{i}")
        model.add(variables[i] == sum(b * x for b, x in zip(possible, choices)))
        for b, x in zip(possible, choices):
            per_bin[b].append(w * x)
    for b in range(1, horizon + 1):
        if per_bin[b]:
            model.add(sum(per_bin[b]) <= residual[b])
    for i, j, lag in instance.arcs:
        if (i in movable or j in movable) and lo[j] - hi[i] < lag:
            model.add(variables[j] - variables[i] >= lag)
    remaining = deadline - time.perf_counter()
    if remaining <= 0:
        return "BUILD_LIMIT", None
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1
    solver.parameters.max_time_in_seconds = remaining
    status = solver.solve(model)
    status_name = solver.status_name(status)
    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        result = [solver.value(variables[i]) for i in range(len(bins))]
        instance.validate(result, horizon)
        return status_name, result
    if status == cp_model.MODEL_INVALID:
        raise ValueError(model.validate())
    return status_name, None


def secuencia(ranked, tamanos=TAMANOS):
    for tam in tamanos:
        for quitar in ranked[:12]:
            yield tam, quitar
    for tam in tamanos:
        for quitar in ranked[12:]:
            yield tam, quitar


def un_paso(instance, bins, deadline, counts, modo, rng):
    H, ocupantes, carga = estado(instance, bins)
    tamanos = TAMANOS_BLOQUE if modo.startswith("bloque") else TAMANOS
    for tam, quitar in secuencia(orden_eliminacion(H, ocupantes, carga), tamanos):
        if time.perf_counter() >= deadline:
            return None
        movibles = vecindario(modo, H, ocupantes, carga, instance.capacity, quitar,
                              max(tam, len(ocupantes[quitar])), rng)
        reparar = repair_largo if modo == "bloque_largo" else repair
        status, sol = reparar(instance, bins, quitar, movibles, deadline)
        counts[status] += 1
        if sol is not None:
            return sol
    return None


def run_capacidad(instance, bins, lower, budget, modo, semilla=0):
    inicio = time.perf_counter()
    deadline = inicio + budget
    counts, pasos, actual = Counter(), 0, list(bins)
    rng = random.Random(semilla)
    while max(actual) > lower and time.perf_counter() < deadline:
        sol = un_paso(instance, actual, deadline, counts, modo, rng)
        if sol is None:
            break
        instance.validate(sol, max(actual) - 1)
        actual, pasos = sol, pasos + 1
    return actual, counts, time.perf_counter() - inicio, pasos
