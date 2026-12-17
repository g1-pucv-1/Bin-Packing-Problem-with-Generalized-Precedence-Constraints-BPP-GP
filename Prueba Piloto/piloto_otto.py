"""Controlled offline pilot for PrecPack's incumbent repair."""

import argparse
from collections import Counter, deque
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import random
import subprocess
import time

from ortools.sat.python import cp_model


@dataclass
class Instance:
    weights: list
    capacity: int
    arcs: list
    topo: list
    outgoing: list

    @classmethod
    def read(cls, items, graph):
        sections = {}
        for line in items.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line.startswith("<"):
                section = sections.setdefault(line.lower(), [])
            elif line and not line.startswith("#"):
                section.append(line)
        n = int(sections["<number of tasks>"][0])
        weights = [0] * n
        for line in sections["<task times>"]:
            item, weight = map(int, line.split())
            weights[item - 1] = weight
        lines = [line for line in graph.read_text().splitlines() if line.strip()]
        arcs = []
        outgoing = [[] for _ in weights]
        indegree = [0] * n
        for line in lines[1:]:
            i, j, lag = map(int, line.split())
            arcs.append((i - 1, j - 1, lag))
            outgoing[i - 1].append((j - 1, lag))
            indegree[j - 1] += 1
        queue = deque(i for i in range(n) if indegree[i] == 0)
        topo = []
        while queue:
            i = queue.popleft()
            topo.append(i)
            for j, _ in outgoing[i]:
                indegree[j] -= 1
                if indegree[j] == 0:
                    queue.append(j)
        if len(topo) != n or len(arcs) != int(lines[0]) or min(weights) <= 0:
            raise ValueError(f"Invalid benchmark data in {items}")
        return cls(weights, int(sections["<cycle time>"][0]), arcs, topo, outgoing)

    def validate(self, bins, horizon):
        if len(bins) != len(self.weights) or min(bins) < 1 or max(bins) > horizon:
            raise ValueError("Invalid assignment domain")
        loads = [0] * (horizon + 1)
        for b, weight in zip(bins, self.weights):
            loads[b] += weight
        if max(loads) > self.capacity:
            raise ValueError("Capacity violation")
        if any(bins[j] - bins[i] < lag for i, j, lag in self.arcs):
            raise ValueError("Precedence violation")


def read_solution(path, n):
    bins = [0] * n
    for line in path.read_text().splitlines():
        header, items = line.split(":")
        position = int(header.split()[-1])
        for item in map(int, items.split()):
            if bins[item - 1]:
                raise ValueError("Duplicate item")
            bins[item - 1] = position
    return bins


def precpack(exe, items, graph, directory, limit, n):
    start = time.perf_counter()
    subprocess.run(
        [str(exe), "--problem", "bpp-gp", "--instance", str(items),
         "--graph", str(graph), "--output-dir", str(directory),
         "--time-limit", str(limit), "--memory-limit-mb", "4096"],
        check=True, capture_output=True, text=True,
    )
    elapsed = time.perf_counter() - start
    with (directory / "BPP-GP_Results.csv").open(newline="") as file:
        rows = list(csv.DictReader(file))
    if len(rows) != 1:
        raise ValueError(f"Expected one result in {directory}")
    row = rows[0]
    solution, = (directory / "solutions").rglob("*.sol")
    return row, read_solution(solution, n), elapsed


def candidate_deletions(instance, bins):
    horizon = max(bins)
    occupants = [[] for _ in range(horizon + 1)]
    for i, b in enumerate(bins):
        occupants[b].append(i)
    crossing = [[] for _ in occupants]
    for i, j, lag in instance.arcs:
        if bins[j] - bins[i] == lag and lag > 0:
            for b in range(bins[i] + 1, bins[j]):
                crossing[b].append((i, j))
    return sorted(range(1, horizon + 1),
                  key=lambda b: (len(occupants[b]) + len(crossing[b]),
                                 len(occupants[b]), -b)), occupants, crossing


def neighborhood(bins, removed, occupants, crossing, size, rng):
    mandatory = set(occupants[removed])
    nearby = sorted((i for i in range(len(bins)) if i not in mandatory),
                    key=lambda i: (abs(bins[i] - removed), i))
    if rng is not None:
        pool = nearby[:3 * size]
        return mandatory | set(rng.sample(pool, min(size - len(mandatory), len(pool))))
    score = Counter(endpoint for arc in crossing[removed] for endpoint in arc)
    guided = sorted(score, key=lambda i: (-score[i], abs(bins[i] - removed), i))
    selected = mandatory | set(guided[:size - len(mandatory)])
    selected.update([i for i in nearby if i not in selected][:size - len(selected)])
    return selected


def repair(instance, bins, removed, movable, deadline):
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
    solver.parameters.max_time_in_seconds = min(0.25, remaining)
    status = solver.solve(model)
    status_name = solver.status_name(status)
    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        result = [solver.value(variables[i]) for i in range(len(bins))]
        instance.validate(result, horizon)
        return status_name, result
    if status == cp_model.MODEL_INVALID:
        raise ValueError(model.validate())
    return status_name, None


def run_arm(instance, bins, budget, random_seed):
    start = time.perf_counter()
    deadline = start + budget
    rng = random.Random(random_seed) if random_seed is not None else None
    ranked, occupants, crossing = candidate_deletions(instance, bins)
    counts = Counter()
    for target in (24, 48, 80):
        for removed in ranked[:12]:
            if time.perf_counter() >= deadline:
                return bins, counts, time.perf_counter() - start, None
            size = max(target, len(occupants[removed]))
            movable = neighborhood(bins, removed, occupants, crossing, size, rng)
            status, solution = repair(instance, bins, removed, movable, deadline)
            counts[status] += 1
            if solution is not None:
                return solution, counts, time.perf_counter() - start, removed
    return bins, counts, time.perf_counter() - start, None


def run_case(args, items, graph, order):
    instance = Instance.read(items, graph)
    n = len(instance.weights)
    case = args.work / items.stem
    seed, incumbent, seed_wall = precpack(args.exe, items, graph, case / "seed", args.seed_limit, n)
    full, baseline, full_wall = precpack(args.exe, items, graph, case / "full", args.total, n)
    lower, upper = int(seed["lower_bound"]), max(incumbent)
    instance.validate(incumbent, int(seed["upper_bound"]))
    instance.validate(baseline, int(full["upper_bound"]))
    result = {
        "instance": items.stem, "n": n, "lower_seed": lower, "upper_seed": upper,
        "seed_status": seed["status"], "seed_wall_s": round(seed_wall, 6),
        "upper_baseline": max(baseline), "lower_baseline": int(full["lower_bound"]),
        "baseline_status": full["status"], "baseline_wall_s": round(full_wall, 6),
        "repair_budget_s": max(0, args.total - seed_wall),
    }
    arms = [("guided", None), ("random", args.rng + order)]
    if order % 2:
        arms.reverse()
    for arm, rng in arms:
        if lower == upper:
            solution, counts, elapsed, removed = incumbent, {}, 0.0, None
        else:
            solution, counts, elapsed, removed = run_arm(
                instance, incumbent, result["repair_budget_s"], rng)
        result[f"upper_{arm}"] = max(solution)
        result[f"{arm}_s"] = round(elapsed, 6)
        result[f"{arm}_attempts"] = sum(counts.values())
        result[f"{arm}_statuses"] = json.dumps(counts, sort_keys=True)
        result[f"{arm}_removed"] = removed
        result[f"{arm}_certified"] = max(solution) == lower
        if removed is not None:
            with (case / f"{arm}.json").open("w") as file:
                json.dump({"instance": items.stem, "bins": solution}, file)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--rng", type=int, default=20261211)
    parser.add_argument("--per-size", type=int, default=10)
    parser.add_argument("--seed-limit", type=float, default=1)
    parser.add_argument("--total", type=float, default=5)
    args = parser.parse_args()
    if not 0 < args.seed_limit < args.total:
        parser.error("Expected 0 < seed-limit < total")
    args.exe = args.exe.resolve()
    if args.work.exists():
        parser.error("Use a new --work directory for each experiment")
    rng = random.Random(args.rng)
    sample = []
    for n in (500, 750, 1000):
        size = f"n_{n:04d}"
        items = sorted((args.repo / "data/instances/otto" / size).glob("*.txt"))
        selected = rng.sample(items, args.per_size)
        for item in selected:
            graph = args.repo / "data/bpp-gp-graphs/separation-03" / size / f"{item.stem}.graph"
            sample.append((item, graph))
    rng.shuffle(sample)
    with args.results.open("x", newline="") as report:
        writer = None
        for order, (items, graph) in enumerate(sample):
            result = run_case(args, items, graph, order)
            if writer is None:
                writer = csv.DictWriter(report, fieldnames=result)
                writer.writeheader()
            writer.writerow(result)
            report.flush()
            print(f"{order + 1}/{len(sample)} {items.stem}"
                  f" LB={result['lower_seed']} UB={result['upper_seed']}"
                  f" guided={result['upper_guided']} random={result['upper_random']}"
                  f" baseline={result['upper_baseline']}", flush=True)


if __name__ == "__main__":
    main()
