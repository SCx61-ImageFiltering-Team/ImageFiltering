
# Ray Cluster – Four Worker Test

## 1. Cluster Configuration

- 1 Ray Head node
- 4 Ray Worker nodes
- 1 CPU allocated per worker
- Total available worker CPUs: 4
- Deployment: Docker containers on one physical laptop

## 2. Cluster Verification

The Ray cluster was verified before running the benchmarks.

- Active nodes: 5
- Pending nodes: 0
- Failed nodes: 0
- Total available CPUs: 4

## 3. Task Distribution Test

An earlier cluster test used 20 tasks.

| Worker | Tasks Executed |
|---|---:|
| Worker 1 | 5 |
| Worker 2 | 5 |
| Worker 3 | 5 |
| Worker 4 | 5 |

All four workers successfully participated in task execution.

## 4. Final Image Processing Benchmark

- Dataset: 14,034 images
- Filters: Grayscale, Gaussian Blur, Canny Edges, CLAHE Contrast Enhancement
- Benchmark repetitions: 3 per configuration
- Output saving: Disabled

### Performance Results

| Ray Workers | Median Execution Time (seconds) | Speedup |
|---|---:|---:|
| 1 | 231.5670 | 0.6174x |
| 2 | 160.7474 | 0.8894x |
| 4 | 163.7703 | 0.8730x |

### Serial Baseline

- Serial median execution time: 142.9727 seconds

## 5. Performance Observations

- Two Ray workers achieved the best Ray execution time.
- Four workers did not improve performance compared with two workers.
- All Ray configurations were slower than the Serial baseline in this environment.
- Distributed scheduling, task communication, and shared laptop resources may contribute to the overhead.

## 6. Correctness Verification

The Ray implementation was compared against the Serial implementation.

The project's correctness test checks:
- Missing output files
- Extra output files
- Pixel differences between corresponding output images

The tested Ray outputs matched the Serial outputs.

## 7. Conclusion

The Ray cluster was successfully deployed with four worker nodes and processed the full 14,034-image dataset.

Although the four-worker configuration demonstrated successful distributed execution, it did not provide the best performance in this environment. The two-worker configuration achieved a slightly lower median execution time.

These results demonstrate that adding workers does not necessarily improve performance when task scheduling overhead and hardware resource limitations are significant.
