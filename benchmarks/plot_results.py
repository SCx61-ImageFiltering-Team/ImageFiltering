
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


INPUT_FILE = Path("benchmarks/full_14034_summary.csv")
OUTPUT_DIR = Path("docs")

OUTPUT_DIR.mkdir(exist_ok=True)

with INPUT_FILE.open(newline="") as file:
    rows = list(csv.DictReader(file))

if not rows:
    raise ValueError("The benchmark summary CSV is empty.")

dataset_sizes = {int(row["dataset_size"]) for row in rows}

if len(dataset_sizes) != 1:
    raise ValueError("Expected results for exactly one dataset size.")

dataset_size = dataset_sizes.pop()

configs = [
    ("Serial", 1, "Serial"),
    ("MPI", 1, "MPI-1"),
    ("MPI", 2, "MPI-2"),
    ("MPI", 4, "MPI-4"),
    ("Ray", 1, "Ray-1"),
    ("Ray", 2, "Ray-2"),
    ("Ray", 4, "Ray-4"),
]

def get_value(method, workers, field):
    for row in rows:
        if (
            row["method"] == method
            and int(row["workers"]) == workers
        ):
            return float(row[field])

    raise ValueError(
        f"Missing result: {method}, workers={workers}"
    )


labels = [config[2] for config in configs]
times = [
    get_value(method, workers, "median_seconds")
    for method, workers, _ in configs
]
speedups = [
    get_value(method, workers, "speedup")
    for method, workers, _ in configs
]

# Execution time chart
fig, ax = plt.subplots(figsize=(11, 6))

bars = ax.bar(labels, times)
ax.bar_label(bars, fmt="%.2f s", padding=3)

ax.set_title(
    f"Execution Time: Serial vs MPI vs Ray ({dataset_size} Images)"
)
ax.set_xlabel("Method and Number of Workers")
ax.set_ylabel("Median Execution Time (seconds)")
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(
    OUTPUT_DIR / "execution_time_14034.png",
    dpi=200
)
plt.close(fig)

# Speedup chart
fig, ax = plt.subplots(figsize=(11, 6))

bars = ax.bar(labels, speedups)
ax.bar_label(bars, fmt="%.2fx", padding=3)

ax.axhline(
    1,
    linestyle="--",
    linewidth=1,
    label="Serial baseline"
)

ax.set_title(
    f"Speedup Compared with Serial ({dataset_size} Images)"
)
ax.set_xlabel("Method and Number of Workers")
ax.set_ylabel("Speedup")
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(
    OUTPUT_DIR / "speedup_14034.png",
    dpi=200
)
plt.close(fig)

print("Charts generated successfully:")
print(" - docs/execution_time_14034.png")
print(" - docs/speedup_14034.png")
