
#!/usr/bin/env bash
set -euo pipefail

RUNS="${1:-3}"

if ! [[ "$RUNS" =~ ^[1-9][0-9]*$ ]]; then
    echo "Usage: $0 [runs]"
    exit 1
fi

HOST_INPUT="/mnt/c/Users/Admin/Downloads/archive/seg_train/seg_train"
DOCKER_INPUT="/dataset"

RAW="benchmarks/full_14034_raw.csv"
SUMMARY="benchmarks/full_14034_summary.csv"
LOG_DIR="benchmarks/logs/full_14034"

# Protect previous results
if [[ -e "$RAW" || -e "$SUMMARY" ]]; then
    echo "Benchmark result files already exist."
    echo "Rename or move them before running again."
    exit 1
fi

# Check host dataset
if [[ ! -d "$HOST_INPUT" ]]; then
    echo "Dataset not found: $HOST_INPUT"
    exit 1
fi

IMAGE_COUNT=$(find "$HOST_INPUT" -type f \
    \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" \) | wc -l)

if [[ "$IMAGE_COUNT" -ne 14034 ]]; then
    echo "Expected 14034 images, found $IMAGE_COUNT"
    exit 1
fi

# Check containers
for container in ray-head mpi-node1 mpi-node2 mpi-node3 mpi-node4 \
    imagefiltering-ray-worker-1 imagefiltering-ray-worker-2 \
    imagefiltering-ray-worker-3 imagefiltering-ray-worker-4; do

    if [[ "$(docker inspect -f '{{.State.Running}}' "$container" 2>/dev/null)" != "true" ]]; then
        echo "Container $container is not running."
        exit 1
    fi
done

# Check Ray cluster resources
RAY_STATUS=$(docker exec ray-head ray status)

if ! printf '%s\n' "$RAY_STATUS" | grep -q '4.0 CPU'; then
    echo "Ray cluster does not have 4 CPUs available."
    echo "$RAY_STATUS"
    exit 1
fi

mkdir -p "$LOG_DIR"

echo "dataset_size,method,workers,run,execution_seconds" > "$RAW"

run_test() {
    local method="$1"
    local workers="$2"
    local run="$3"
    local command_output=""
    local elapsed=""
    local status=0
    local log="$LOG_DIR/${method}_${workers}_${run}.log"

    echo
    echo "========================================"
    echo "Dataset=14034 Method=$method Workers=$workers Run=$run"
    echo "========================================"

    case "$method" in
        Serial)
            command_output=$(python src/serial/image_filter.py \
                --input "$HOST_INPUT" \
                --output data/benchmark_outputs \
                --no-save 2>&1) || status=$?
            ;;

        Ray)
            command_output=$(docker exec ray-head \
                python3 /app/src/distributed/ray_filter.py \
                --address=ray-head:6379 \
                --workers="$workers" \
                --input "$DOCKER_INPUT" \
                --output /app/data/benchmark_outputs \
                --no-save 2>&1) || status=$?
            ;;

        MPI)
            command_output=$(docker exec mpi-node1 mpirun \
                --allow-run-as-root \
                --host mpi-node1,mpi-node2,mpi-node3,mpi-node4 \
                -np "$workers" \
                python3 /app/src/distributed/mpi_filter.py \
                --input "$DOCKER_INPUT" \
                --output /app/data/benchmark_outputs \
                --no-save 2>&1) || status=$?
            ;;

        *)
            echo "Unknown method: $method"
            return 1
            ;;
    esac

    printf '%s\n' "$command_output" | tee "$log"

    if [[ "$status" -ne 0 ]]; then
        echo "Execution failed: $method, workers=$workers, run=$run"
        echo "Check log: $log"
        return 1
    fi

    elapsed=$(printf '%s\n' "$command_output" |
        awk '/Execution time:/ {print $3}' | tail -1)

    if [[ -z "$elapsed" ]]; then
        echo "Could not read execution time. Stopping."
        return 1
    fi

    if ! printf '%s\n' "$command_output" | grep -q 'Output saved: No'; then
        echo "No-save verification failed. Stopping."
        return 1
    fi

    if ! printf '%s\n' "$command_output" | grep -q 'Images processed: 14034'; then
        echo "Image count verification failed. Stopping."
        return 1
    fi

    echo "14034,$method,$workers,$run,$elapsed" >> "$RAW"

    echo "Recorded: $elapsed seconds"
}

echo "Starting benchmark with $IMAGE_COUNT images."
echo "Runs per configuration: $RUNS"
echo "Filtered images will NOT be saved."
echo "Raw results: $RAW"
echo "Summary: $SUMMARY"

# Serial baseline
for run in $(seq 1 "$RUNS"); do
    run_test Serial 1 "$run"
done

# Ray configurations
for workers in 1 2 4; do
    for run in $(seq 1 "$RUNS"); do
        run_test Ray "$workers" "$run"
    done
done

# MPI configurations
for workers in 1 2 4; do
    for run in $(seq 1 "$RUNS"); do
        run_test MPI "$workers" "$run"
    done
done

# Generate summary
python - <<'PY'
import csv
import statistics
from collections import defaultdict

raw_file = "benchmarks/full_14034_raw.csv"
summary_file = "benchmarks/full_14034_summary.csv"

groups = defaultdict(list)

with open(raw_file, newline="") as file:
    for row in csv.DictReader(file):
        key = (row["method"], int(row["workers"]))
        groups[key].append(float(row["execution_seconds"]))

baseline = statistics.median(groups[("Serial", 1)])

with open(summary_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "dataset_size",
        "method",
        "workers",
        "runs",
        "median_seconds",
        "speedup",
        "efficiency"
    ])

    for (method, workers), values in sorted(groups.items()):
        median = statistics.median(values)
        speedup = baseline / median
        efficiency = speedup / workers

        writer.writerow([
            14034,
            method,
            workers,
            len(values),
            f"{median:.4f}",
            f"{speedup:.4f}",
            f"{efficiency:.4f}"
        ])

print("\nRaw results:", raw_file)
print("Summary:", summary_file)
PY

echo
echo "Benchmark completed successfully."
