
"""
BEN-002: Python parallel computational benchmark
Project: RiverPlasticRetention
Date: 2026-12-21

Purpose:
Evaluate generic numerical workload performance.

Classification:
Infrastructure benchmark, not project experimental data.

AI-assisted code. Review and verify before use.
"""

import os

# Prevent nested numerical-library threading.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"

import csv
import platform
import time
import statistics
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import numpy as np

TOTAL_TASKS = 128
ARRAY_SIZE = 100_000
REPETITIONS = 3
WORKER_COUNTS = [1, 2, 4, 6, 8]
SEED = 20261221

OUTPUT = Path(__file__).parent / "BEN-002-results.csv"


def numerical_task(task_id):
    """Execute a deterministic generic numerical workload."""

    rng = np.random.default_rng(SEED + task_id)
    x = rng.uniform(0.01, 10.0, ARRAY_SIZE)

    for _ in range(20):
        x = np.sqrt(x + 1.0) + np.sin(x)

    return float(np.sum(x))


def run_benchmark(workers):
    start = time.perf_counter()

    if workers == 1:
        values = [
            numerical_task(i)
            for i in range(TOTAL_TASKS)
        ]
    else:
        with ProcessPoolExecutor(
            max_workers=workers
        ) as executor:
            values = list(
                executor.map(
                    numerical_task,
                    range(TOTAL_TASKS)
                )
            )

    elapsed = time.perf_counter() - start

    return elapsed, np.array(values)


def main():
    print("BEN-002: Python parallel benchmark")
    print("Platform:", platform.platform())
    print("CPU cores:", os.cpu_count())
    print("NumPy:", np.__version__)
    print("Tasks per run:", TOTAL_TASKS)
    print("Array size:", ARRAY_SIZE)
    print("Repetitions:", REPETITIONS)

    records = []
    baseline = None
    reference = None

    # Warm-up before timed runs.
    numerical_task(0)

    for workers in WORKER_COUNTS:
        times = []

        for trial in range(1, REPETITIONS + 1):
            elapsed, values = run_benchmark(workers)

            if reference is None:
                reference = values.copy()

            consistent = np.allclose(
                values,
                reference,
                rtol=1e-12,
                atol=1e-12
            )

            if not consistent:
                raise RuntimeError(
                    "Numerical consistency failed."
                )

            times.append(elapsed)

            print(
                f"Workers={workers}, "
                f"Trial={trial}, "
                f"Time={elapsed:.4f}s, "
                f"Consistent={consistent}"
            )

        median_time = statistics.median(times)

        if workers == 1:
            baseline = median_time

        speedup = baseline / median_time
        efficiency = speedup / workers
        throughput = TOTAL_TASKS / median_time

        records.append({
            "workers": workers,
            "trial_1_s": times[0],
            "trial_2_s": times[1],
            "trial_3_s": times[2],
            "median_time_s": median_time,
            "speedup": speedup,
            "efficiency_percent": efficiency * 100,
            "tasks_per_second": throughput,
            "numerical_consistency": True
        })

        print(
            f"Median={median_time:.4f}s | "
            f"Speedup={speedup:.2f}x | "
            f"Efficiency={efficiency * 100:.1f}%"
        )
        print("-" * 60)

    with OUTPUT.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys()
        )
        writer.writeheader()
        writer.writerows(records)

    best = min(
        records,
        key=lambda row: row["median_time_s"]
    )

    print("BEST WORKER COUNT:", best["workers"])
    print("BEST SPEEDUP:", round(best["speedup"], 3))
    print("Results saved:", OUTPUT)


if __name__ == "__main__":
    main()
