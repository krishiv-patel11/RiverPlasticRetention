
"""
BEN-002: Computational benchmark visualization
Project: RiverPlasticRetention
Date: 2026-12-21

Source: BEN-002-results.csv
Classification: Infrastructure benchmark
AI-assisted code; student verification required.
"""

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "figures" / "benchmarks"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "benchmarks" / "BEN-002-results.csv"
)

workers = df["workers"]

plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 14,
    "figure.dpi": 150,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False
})


def save_figure(name):
    plt.tight_layout()
    plt.savefig(OUTPUT / f"{name}.png")
    plt.savefig(OUTPUT / f"{name}.svg")
    plt.close()


# Figure 1: Runtime and observed trial ranges
trial_columns = [
    "trial_1_s",
    "trial_2_s",
    "trial_3_s"
]

minimum = df[trial_columns].min(axis=1)
maximum = df[trial_columns].max(axis=1)
median = df["median_time_s"]

errors = [
    median - minimum,
    maximum - median
]

plt.figure(figsize=(8, 5))
plt.bar(
    workers.astype(str),
    median,
    yerr=errors,
    capsize=5
)
plt.xlabel("Parallel workers")
plt.ylabel("Execution time (s)")
plt.title("BEN-002: Computational Runtime")
plt.grid(axis="y", alpha=0.25)
save_figure("BEN-002_runtime")


# Figure 2: Parallel speedup
plt.figure(figsize=(8, 5))
plt.plot(
    workers,
    df["speedup"],
    "o-",
    label="Measured speedup"
)
plt.plot(
    workers,
    workers,
    "--",
    label="Ideal linear speedup"
)
plt.xlabel("Parallel workers")
plt.ylabel("Speedup factor")
plt.title("BEN-002: Parallel Scaling")
plt.xticks(workers)
plt.legend()
plt.grid(alpha=0.25)
save_figure("BEN-002_speedup")


# Figure 3: Parallel efficiency
plt.figure(figsize=(8, 5))
plt.plot(
    workers,
    df["efficiency_percent"],
    "o-"
)
plt.xlabel("Parallel workers")
plt.ylabel("Parallel efficiency (%)")
plt.title("BEN-002: Parallel Efficiency")
plt.xticks(workers)
plt.ylim(0, 110)
plt.grid(alpha=0.25)
save_figure("BEN-002_efficiency")


# Figure 4: Computational throughput
plt.figure(figsize=(8, 5))
plt.bar(
    workers.astype(str),
    df["tasks_per_second"]
)
plt.xlabel("Parallel workers")
plt.ylabel("Tasks per second")
plt.title("BEN-002: Computational Throughput")
plt.grid(axis="y", alpha=0.25)
save_figure("BEN-002_throughput")

print("Four benchmark figures generated.")
print("PNG and SVG versions saved to:", OUTPUT)
