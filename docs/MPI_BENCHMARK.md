
# Distributed Image Filtering – Benchmark Results

## 1. Environment

- MPI implementation: Open MPI with mpi4py
- Distributed framework: Ray
- Deployment: Docker containers on one physical laptop using WSL2
- Dataset: Intel Image Classification – 14,034 training images
- Image filters:
  1. Grayscale
  2. Gaussian Blur
  3. Canny Edges
  4. CLAHE Contrast Enhancement
- Benchmark repetitions: 3 runs per configuration
- Reported execution time: Median of 3 runs
- Output saving: Disabled during performance benchmarks

## 2. Final Benchmark Results – 14,034 Images

| Method | Workers | Median Time (seconds) | Speedup | Efficiency |
|---|---:|---:|---:|---:|
| Serial | 1 | 142.9727 | 1.0000x | 1.0000 |
| MPI | 1 | 113.0559 | 1.2646x | 1.2646 |
| MPI | 2 | 65.5675 | 2.1805x | 1.0903 |
| MPI | 4 | 55.4355 | 2.5791x | 0.6448 |
| Ray | 1 | 231.5670 | 0.6174x | 0.6174 |
| Ray | 2 | 160.7474 | 0.8894x | 0.4447 |
| Ray | 4 | 163.7703 | 0.8730x | 0.2183 |

## 3. Performance Analysis

- MPI with four processes achieved the best execution time: 55.4355 seconds.
- MPI with four processes was approximately 2.58 times faster than Serial.
- Increasing MPI processes from one to four improved execution time.
- Ray with two workers performed better than Ray with one worker.
- Ray with four workers did not improve on the two-worker configuration.
- Ray configurations were slower than the Serial baseline in this environment.

## 4. Historical Small-Dataset Experiments

Earlier experiments were conducted using 100 and 1,000 images.

These experiments were preliminary tests used to verify distributed execution and investigate performance scaling. The final comparison uses the larger 14,034-image dataset above.

## 5. Correctness Verification

Serial, MPI, and Ray implementations were compared using the project's correctness tests.

The verification checks:
- Missing output files
- Extra output files
- Pixel differences between corresponding filtered images

The tested implementations passed the correctness verification with matching output images.

## 6. Benchmark Methodology

- Each configuration was executed three times.
- The median execution time was used to reduce the effect of individual run variations.
- All configurations processed the same 14,034 input images.
- Four filters were computed independently from the original image.
- Filtered output images were not saved during benchmark runs.
- Only execution timings and benchmark logs were recorded.

Speedup is calculated as:

Speedup = Serial Median Time / Distributed Median Time

Efficiency is calculated as:

Efficiency = Speedup / Number of Workers

## 7. Limitations

- All Docker nodes run on one physical laptop rather than independent physical machines.
- CPU, memory, disk access, and Docker overhead are shared.
- MPI and Ray have different task scheduling and communication overheads.
- The benchmark results represent this specific environment and workload, not universal performance rankings.
- The Serial and MPI timing boundaries differ slightly because MPI distributes image paths before its processing timer starts.

## 8. Final Result

For this image-filtering workload and test environment, MPI with four processes achieved the best measured performance.

The measured median execution time decreased from 142.9727 seconds (Serial) to 55.4355 seconds (MPI with four processes), corresponding to a speedup of approximately 2.58x.
