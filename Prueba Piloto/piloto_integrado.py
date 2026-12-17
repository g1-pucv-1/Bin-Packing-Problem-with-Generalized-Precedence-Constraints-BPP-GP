"""Paired PrecPack pilot with the optional repair hook enabled."""

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import random
import subprocess
import time

from piloto_otto import Instance, read_solution, run_arm


def run_variant(args, items, graph, instance, arm, index):
    directory = args.work / items.stem / arm
    directory.mkdir(parents=True)
    command = [
        str(args.exe.resolve()), "--problem", "bpp-gp",
        "--instance", str(items), "--graph", str(graph),
        "--output-dir", str(directory), "--time-limit", str(args.total),
        "--memory-limit-mb", "4096",
    ]
    env = os.environ.copy()
    env.pop("PRECPACK_PILOT_REPAIR_PIPE", None)
    telemetry = {"hook": False, "repaired": False, "repair_s": 0,
                 "hook_lb": "", "hook_ub": "", "attempts": 0, "statuses": "{}"}
    if arm != "baseline":
        env["PRECPACK_PILOT_REPAIR_PIPE"] = "1"
    start = time.perf_counter()
    with (directory / "stderr.log").open("w+") as stderr:
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=stderr, text=True, env=env) as proc:
            try:
                for line in proc.stdout:
                    if not line.startswith("REPAIR "):
                        continue
                    _, lower, remaining, *positions = line.split()
                    bins = list(map(int, positions))
                    telemetry.update(hook=True, hook_lb=int(lower), hook_ub=max(bins))
                    instance.validate(bins, max(bins))
                    budget = min(args.repair, max(0, float(remaining) - 0.05))
                    solution, counts, elapsed, removed = run_arm(
                        instance, bins, budget, args.rng + index if arm == "random" else None)
                    telemetry.update(repaired=removed is not None, repair_s=round(elapsed, 6),
                                     attempts=sum(counts.values()),
                                     statuses=json.dumps(counts, sort_keys=True))
                    if removed is None:
                        proc.stdin.write("0\n")
                    else:
                        (directory / "repair.json").write_text(json.dumps(solution))
                        proc.stdin.write(f"{max(solution)} " + " ".join(map(str, solution)) + "\n")
                    proc.stdin.flush()
                if proc.wait() != 0:
                    stderr.seek(0)
                    raise RuntimeError(f"PrecPack exited {proc.returncode}: {stderr.read()}")
            finally:
                if proc.poll() is None:
                    proc.kill()
    wall = time.perf_counter() - start
    with (directory / "BPP-GP_Results.csv").open(newline="") as file:
        row, = list(csv.DictReader(file))
    file, = (directory / "solutions").rglob("*.sol")
    bins = read_solution(file, len(instance.weights))
    upper = int(row["upper_bound"])
    instance.validate(bins, upper)
    if max(bins) != upper:
        raise ValueError("Reported upper bound differs from the assignment horizon")
    return {"arm": arm, "lower": int(row["lower_bound"]), "upper": upper,
            "status": row["status"], "wall_s": round(wall, 6),
            "solver_s": float(row["time_seconds"]), "states": row["bbr_states_created"],
            **telemetry}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--sample-from", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--per-size", type=int, default=4)
    parser.add_argument("--total", type=float, default=5)
    parser.add_argument("--repair", type=float, default=0.75)
    parser.add_argument("--rng", type=int, default=20261211)
    args = parser.parse_args()
    if args.work.exists() or not 0 < args.repair < args.total:
        parser.error("Use a fresh work directory and 0 < repair < total")
    sample = []
    counts = Counter()
    with args.sample_from.open(newline="") as file:
        for row in csv.DictReader(file):
            n = int(row["n"])
            if counts[n] < args.per_size:
                sample.append((n, row["instance"]))
                counts[n] += 1
    if any(counts[n] != args.per_size for n in (500, 750, 1000)):
        parser.error("The input sample is too small for the requested strata")
    with args.results.open("x", newline="") as file:
        writer = None
        for i, (n, name) in enumerate(sample):
            size = f"n_{n:04d}"
            items = args.repo / "data/instances/otto" / size / f"{name}.txt"
            graph = args.repo / "data/bpp-gp-graphs/separation-03" / size / f"{name}.graph"
            instance = Instance.read(items, graph)
            arms = ["baseline", "guided", "random"]
            random.Random(args.rng + i).shuffle(arms)
            for arm in arms:
                result = {"instance": name, "n": n,
                          **run_variant(args, items, graph, instance, arm, i)}
                if writer is None:
                    writer = csv.DictWriter(file, fieldnames=result)
                    writer.writeheader()
                writer.writerow(result)
                file.flush()
                print(f"{i + 1}/{len(sample)} {name} {arm} "
                      f"LB={result['lower']} UB={result['upper']} "
                      f"repair={result['repaired']}", flush=True)


if __name__ == "__main__":
    main()
