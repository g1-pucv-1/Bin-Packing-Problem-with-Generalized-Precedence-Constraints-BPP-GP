"""Witness search at UB(75s)-1 with a 30-minute cap and early conclusive exits."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import json
import multiprocessing as mp
from pathlib import Path
import random
import shutil
import subprocess
import time

from evaluar_75 import SEED, Instance, init_worker, paths, read_solution, save
from piloto_otto import candidate_deletions, neighborhood, repair
from ortools.sat.python import cp_model


def closure_weight(mask, weights):
    total = 0
    while mask:
        bit = mask & -mask
        total += weights[bit.bit_length() - 1]
        mask ^= bit
    return total


def full_model(instance, incumbent, deadline):
    """Exact feasibility with a unit-duration interval per item."""
    horizon = max(incumbent) - 1
    n = len(incumbent)
    predecessors = [1 << i for i in range(n)]
    successors = predecessors.copy()
    for i in instance.topo:
        for j, _ in instance.outgoing[i]:
            predecessors[j] |= predecessors[i]
    for i in reversed(instance.topo):
        for j, _ in instance.outgoing[i]:
            successors[i] |= successors[j]
    capacity = instance.capacity
    lo = [(closure_weight(bits, instance.weights) + capacity - 1) // capacity
          for bits in predecessors]
    hi = [horizon + 1 - (closure_weight(bits, instance.weights) + capacity - 1) // capacity
          for bits in successors]
    for i in instance.topo:
        for j, lag in instance.outgoing[i]:
            lo[j] = max(lo[j], lo[i] + lag)
    for i in reversed(instance.topo):
        for j, lag in instance.outgoing[i]:
            hi[i] = min(hi[i], hi[j] - lag)
    if any(a > b for a, b in zip(lo, hi)):
        return "INFEASIBLE", None
    model = cp_model.CpModel()
    positions = [model.new_int_var(a, b, f"b{i}") for i, (a, b) in enumerate(zip(lo, hi))]
    intervals = [model.new_fixed_size_interval_var(b, 1, f"slot{i}")
                 for i, b in enumerate(positions)]
    model.add_cumulative(intervals, instance.weights, instance.capacity)
    for i, j, lag in instance.arcs:
        if lo[j] - hi[i] < lag:
            model.add(positions[j] - positions[i] >= lag)
    _, occupants, crossing = candidate_deletions(instance, incumbent)
    delete = min(range(1, len(occupants)),
                 key=lambda b: (len(occupants[b]) + len(crossing[b]),
                                sum(instance.weights[i] for i in occupants[b])))
    for i, b in enumerate(incumbent):
        model.add_hint(positions[i], min(hi[i], max(lo[i], b - (b > delete))))
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return "UNKNOWN", None
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1
    solver.parameters.max_time_in_seconds = remaining
    solver.parameters.stop_after_first_solution = True
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise ValueError(model.validate())
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return solver.status_name(status), [solver.value(b) for b in positions]
    return solver.status_name(status), None


def many_neighborhoods(instance, incumbent, budget, seed):
    ranked, occupants, crossing = candidate_deletions(instance, incumbent)
    rng = random.Random(seed)
    counts = Counter()
    start = time.perf_counter()
    deadline = start + budget
    for turn, size in enumerate((24, 48, 80, 120, 180, 240, 320, 480)):
        for removed in ranked[:24]:
            if time.perf_counter() >= deadline:
                return counts, None
            width = max(size, len(occupants[removed]))
            limit = min(len(incumbent), width)
            move = neighborhood(incumbent, removed, occupants, crossing,
                                limit, rng if turn % 2 else None)
            status, candidate = repair(instance, incumbent, removed, move, deadline)
            counts[status] += 1
            if candidate is not None:
                return counts, candidate
    return counts, None


def native_reference(args, row, items, graph, destination, deadline):
    budget = min(300, max(0, deadline - time.monotonic()))
    if budget <= 1:
        return None, None, None, "SKIPPED"
    target = destination / "long_precpack"
    target.mkdir(exist_ok=True)
    command = [str(args.exe.resolve()), "--problem", "bpp-gp", "--instance", str(items),
               "--graph", str(graph), "--output-dir", str(target), "--time-limit", str(budget),
               "--memory-limit-mb", "768"]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        (target / "error.txt").write_text(
            f"Exit {result.returncode}\n{result.stderr}", encoding="utf-8")
        return None, None, None, "FAILED"
    with (target / "BPP-GP_Results.csv").open(newline="") as file:
        native, = list(csv.DictReader(file))
    assignment, = (target / "solutions").rglob("*.sol")
    return (int(native["lower_bound"]), int(native["upper_bound"]),
            read_solution(assignment, int(row["n"])), native["status"])


def evaluate(args, row):
    n = int(row["n"])
    items, graph = paths(args.repo, n, row["family"], row["instance"])
    instance = Instance.read(items, graph)
    upper, lower = int(row["upper"]), int(row["lower"])
    incumbent = read_solution(Path(row["assignment"]), n)
    instance.validate(incumbent, upper)
    assert max(incumbent) == upper and upper > lower
    destination = args.work / row["family"] / row["instance"]
    destination.mkdir(parents=True, exist_ok=True)
    output = destination / "summary.json"
    if output.is_file():
        return json.loads(output.read_text())
    start = time.monotonic()
    deadline = start + args.limit
    telemetry = {"family": row["family"], "n": n, "instance": row["instance"],
                 "sample_rank": int(row["sample_rank"]), "lower75": lower, "upper75": upper,
                 "upper_ref": upper, "lower_ref": lower, "lb_gain": 0, "ub_gain": 0,
                 "status": "", "method": "", "neighborhood_calls": 0,
                 "native_status": "SKIPPED", "reference_cap_s": args.limit}
    print(f"REF inicio {n} {row['family']} {row['instance']} {lower}..{upper}", flush=True)
    counts, solution = many_neighborhoods(instance, incumbent, min(30, args.limit / 6),
                                          SEED + int(row["sample_rank"]))
    telemetry["neighborhood_calls"] = sum(counts.values())
    if solution is not None:
        telemetry.update(status="WITNESS", method="cp_sat_neighborhood")
    else:
        lb, ub, native, native_status = native_reference(
            args, row, items, graph, destination, deadline)
        telemetry["native_status"] = native_status
        if lb is not None:
            instance.validate(native, ub)
            assert lb <= ub and max(native) == ub
            telemetry["lower_ref"] = max(lower, lb)
        if native is not None and ub < upper:
            telemetry.update(status="WITNESS", method="precpack_extended")
            solution = native
        elif telemetry["lower_ref"] == upper:
            telemetry.update(status="PROVEN_AT_75S_UB", method="precpack_extended")
        else:
            status, solution = full_model(instance, incumbent, deadline)
            if status == "INFEASIBLE":
                telemetry.update(status="PROVEN_AT_75S_UB", method="cp_sat_full",
                                 lower_ref=upper)
            elif solution is None:
                telemetry.update(status="UNRESOLVED", method="cp_sat_full")
            else:
                telemetry.update(status="WITNESS", method="cp_sat_full")
    if solution is not None:
        instance.validate(solution, upper - 1)
        telemetry["upper_ref"] = max(solution)
        (destination / "witness.json").write_text(json.dumps(solution))
    assert telemetry["lower_ref"] <= telemetry["upper_ref"]
    telemetry.update(ub_gain=upper - telemetry["upper_ref"],
                     lb_gain=telemetry["lower_ref"] - lower,
                     elapsed_s=round(time.monotonic() - start, 6))
    output.write_text(json.dumps(telemetry))
    print(f"REF {n} {row['family']} {row['instance']} {lower}..{upper}"
          f" -> {telemetry['lower_ref']}..{telemetry['upper_ref']}"
          f" {telemetry['status']} {telemetry['elapsed_s']:.1f}s", flush=True)
    return telemetry


def evaluate_auxiliary(args, row):
    target = args.publish / row["family"] / row["instance"]
    if target.exists():
        return None
    result = evaluate(args, row)
    if target.exists():
        return result
    source = args.work / row["family"] / row["instance"]
    target.parent.mkdir(parents=True, exist_ok=True)
    staged = source.with_name(source.name + ".aux-stage")
    shutil.copytree(source, staged)
    try:
        staged.rename(target)
    except FileExistsError:
        # The primary lane started this case before the result was published.
        pass
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("work/PrecPack"))
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--screen", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--cores", type=int, nargs="+", required=True)
    parser.add_argument("--limit", type=float, default=1800)
    parser.add_argument("--publish", type=Path)
    args = parser.parse_args()
    with args.screen.open(newline="") as file:
        screen = [r for r in csv.DictReader(file) if int(r["lower"]) < int(r["upper"])]
    assert 0 < len(screen) <= 30 and args.limit > 0
    random.Random(SEED).shuffle(screen)
    if args.publish is not None:
        screen = [row for row in reversed(screen)
                  if not (args.publish / row["family"] / row["instance"]).exists()]
    ctx = mp.get_context("spawn")
    queue = ctx.Queue()
    for core in args.cores:
        queue.put(core)
    with ProcessPoolExecutor(len(args.cores), mp_context=ctx,
                             initializer=init_worker, initargs=(queue,)) as pool:
        run = evaluate if args.publish is None else evaluate_auxiliary
        futures = [pool.submit(run, args, row) for row in screen]
        rows = []
        for future in as_completed(futures):
            result = future.result()
            if result is not None:
                rows.append(result)
            save(sorted(rows, key=lambda r: (r["family"], r["n"], r["sample_rank"])), args.results)


if __name__ == "__main__":
    main()
