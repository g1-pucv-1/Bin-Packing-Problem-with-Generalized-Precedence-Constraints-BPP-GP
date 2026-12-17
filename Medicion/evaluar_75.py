"""Timed BPP-GP configurations and outcome-independent screening order."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse
import csv
import ctypes
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "outputs"))
from piloto_otto import Instance, read_solution, run_arm

SEED = 20261211
ARMS = ("baseline", "extra_init", "random", "guided")


def init_worker(queue):
    core = queue.get()
    if sys.platform == "win32":
        api = ctypes.WinDLL("kernel32", use_last_error=True)
        api.GetCurrentProcess.restype = ctypes.c_void_p
        api.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        if not api.SetProcessAffinityMask(api.GetCurrentProcess(), 1 << core):
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        os.sched_setaffinity(0, {core})


def paths(repo, n, family, name):
    size = f"n_{n:04d}"
    return (repo / "data/instances/otto" / size / f"{name}.txt",
            repo / "data/bpp-gp-graphs" / family / size / f"{name}.graph")


def solve(args, n, family, name, arm, index):
    items, graph = paths(args.repo, n, family, name)
    destination = args.work / family / name / arm
    destination.mkdir(parents=True, exist_ok=True)
    dataset = Instance.read(items, graph)
    result_file = destination / "telemetry.json"
    if result_file.is_file():
        return json.loads(result_file.read_text())
    env = os.environ.copy()
    for var in ("PRECPACK_PILOT_REPAIR_PIPE", "PRECPACK_PILOT_EXTRA_INIT"):
        env.pop(var, None)
    if arm in ("guided", "random"):
        env["PRECPACK_PILOT_REPAIR_PIPE"] = "1"
    if arm == "extra_init":
        env["PRECPACK_PILOT_EXTRA_INIT"] = "1"
    command = [
        str(args.exe.resolve()), "--problem", "bpp-gp", "--instance", str(items),
        "--graph", str(graph), "--output-dir", str(destination), "--time-limit", "75",
        "--memory-limit-mb", "24576",
    ]
    data = {"instance": name, "n": n, "family": family, "arm": arm,
            "sample_rank": index, "hook_ub": None, "hook_lb": None,
            "repair_ub": None, "repair_s": 0, "attempts": 0, "statuses": "{}"}
    start = time.monotonic()
    with (destination / "stderr.log").open("w+") as stderr:
        with subprocess.Popen(command, stdin=subprocess.PIPE, env=env,
                              stdout=subprocess.PIPE, stderr=stderr, text=True) as proc:
            try:
                for line in proc.stdout:
                    if not line.startswith("REPAIR "):
                        continue
                    _, lower, remaining, *positions = line.split()
                    bins = list(map(int, positions))
                    dataset.validate(bins, max(bins))
                    solution, counts, elapsed, removed = run_arm(
                        dataset, bins, min(0.75, max(0, float(remaining) - 0.05)),
                        SEED + index if arm == "random" else None)
                    data.update(hook_ub=max(bins), hook_lb=int(lower),
                                repair_s=round(elapsed, 6), attempts=sum(counts.values()),
                                statuses=json.dumps(counts, sort_keys=True))
                    if removed is None:
                        proc.stdin.write("0\n")
                    else:
                        (destination / "repair.json").write_text(json.dumps(solution))
                        data["repair_ub"] = max(solution)
                        proc.stdin.write(f"{max(solution)} " + " ".join(map(str, solution)) + "\n")
                    proc.stdin.flush()
                if proc.wait() != 0:
                    stderr.seek(0)
                    raise RuntimeError(f"{name} {arm} {proc.returncode}: {stderr.read()}")
            finally:
                if proc.poll() is None:
                    proc.kill()
    with (destination / "BPP-GP_Results.csv").open(newline="") as file:
        row, = list(csv.DictReader(file))
    assignment_file, = (destination / "solutions").rglob("*.sol")
    bins = read_solution(assignment_file, n)
    upper, lower = int(row["upper_bound"]), int(row["lower_bound"])
    dataset.validate(bins, upper)
    assert max(bins) == upper and lower <= upper
    if data["repair_ub"] is not None:
        assert upper <= data["repair_ub"]
    data.update(lower=lower, upper=upper, status=row["status"], solver_s=float(row["time_seconds"]),
                peak_bytes=int(row["bbr_peak_memory_bytes"]),
                wall_s=round(time.monotonic() - start, 6),
                states=int(row["bbr_states_created"]), assignment=str(assignment_file))
    result_file.write_text(json.dumps(data))
    return data


def pilot_case(args, n, name, rank):
    arms = list(ARMS)
    random.Random(SEED + rank).shuffle(arms)
    rows = []
    for arm in arms:
        row = solve(args, n, "separation-03", name, arm, rank)
        rows.append(row)
        print(f"P75 {name} {arm} {row['lower']}..{row['upper']} {row['status']}", flush=True)
    return rows


def screen_stratum(args, n, family, quota, names):
    rows = []
    opened = 0
    for rank, name in enumerate(names, 1):
        row = solve(args, n, family, name, "baseline", rank)
        rows.append(row)
        opened += row["upper"] > row["lower"]
        print(f"S75 {n} {family} {rank} {name} {row['lower']}..{row['upper']} ({opened}/{quota})",
              flush=True)
        if opened == quota:
            return rows
    raise RuntimeError(f"Stratum {n} {family} lacked {quota} open cases")


def save(rows, path):
    if not rows:
        return
    temp = path.with_suffix(".tmp")
    with temp.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "screen"))
    parser.add_argument("--repo", type=Path, default=Path("work/PrecPack"))
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--cores", type=int, nargs="+", required=True)
    args = parser.parse_args()
    ctx = mp.get_context("spawn")
    queue = ctx.Queue()
    for core in args.cores:
        queue.put(core)
    with ProcessPoolExecutor(len(args.cores), mp_context=ctx,
                             initializer=init_worker, initargs=(queue,)) as pool:
        if args.mode == "pilot":
            with Path("outputs/resultados_integrados.csv").open(newline="") as file:
                sample = list(dict.fromkeys((int(r["n"]), r["instance"]) for r in csv.DictReader(file)))
            assert len(sample) == 12
            futures = [pool.submit(pilot_case, args, n, name, i)
                       for i, (n, name) in enumerate(sample)]
        else:
            with Path("outputs/resultados_otto.csv").open(newline="") as file:
                excluded = {r["instance"] for r in csv.DictReader(file)}
            futures = []
            for n, family, quota in ((750, "separation-01", 8), (750, "separation-03", 7),
                                     (1000, "separation-01", 7), (1000, "separation-03", 8)):
                directory = args.repo / "data/instances/otto" / f"n_{n:04d}"
                names = sorted(p.stem for p in directory.glob("*.txt") if p.stem not in excluded)
                random.Random(SEED + n).shuffle(names)
                futures.append(pool.submit(screen_stratum, args, n, family, quota, names))
        rows = []
        for future in as_completed(futures):
            rows.extend(future.result())
            save(sorted(rows, key=lambda r: (r["family"], r["n"], r["sample_rank"], r["arm"])),
                 args.results)


if __name__ == "__main__":
    main()
