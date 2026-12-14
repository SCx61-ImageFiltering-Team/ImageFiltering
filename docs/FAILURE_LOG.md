
# Failure Log – Distributed Image Filtering

This document records important issues encountered during the development, deployment, and testing of the distributed image filtering project.

## Issue 1: Ray Authentication Failure in Docker

### Problem

When starting the Ray head node inside Docker, the container failed to start correctly.

### Error Message

```text
Token authentication is enabled but no authentication token was found.
Run ray get-auth-token --generate to generate one.
```

### Cause

Ray required an authentication token for communication between cluster nodes, but the token was not generated or made available inside the containers.

### Solution

1. Generated a Ray authentication token on the WSL host.
2. Configured the token file with restricted permissions.
3. Mounted the token file into the required Docker services.
4. Configured the `RAY_AUTH_TOKEN_PATH` environment variable.

The actual authentication token was kept private and excluded from source control.

### Verification

- Docker Compose started successfully.
- Ray head became active.
- Worker containers connected successfully.
- `ray status` confirmed cluster availability.
- Distributed image-processing tasks completed successfully.

**Status: RESOLVED**

---

## Issue 2: MPI Node Connectivity

### Problem

The MPI containers needed reliable SSH connectivity to communicate and execute distributed jobs across multiple nodes.

### Cause

MPI remote execution depends on correct node addressing, SSH access, and consistent container configuration.

### Solution

1. Configured SSH access between MPI containers.
2. Checked connectivity from the first MPI node to the other nodes.
3. Verified host resolution and remote login.
4. Confirmed that the MPI environment was correctly configured before running distributed jobs.

### Verification

SSH connectivity was successfully tested using:

```bash
docker exec mpi-node1 ssh -o StrictHostKeyChecking=no mpi-node2 hostname
```

The same test was performed for the remaining MPI nodes.

**Status: RESOLVED**

---

## Issue 3: Ray Task Scheduling Bottleneck

### Problem

An initial Ray implementation waited for each remote task inside a loop using `ray.get()`.

This limited task concurrency and reduced the benefit of distributed execution.

### Cause

Waiting for each task immediately prevented multiple remote tasks from being submitted and executed concurrently.

### Solution

The task submission and result collection logic was improved.

Remote tasks were submitted before collecting their results, allowing Ray to schedule multiple tasks concurrently.

### Verification

The updated implementation completed successfully.

A previous test with an artificial delay showed:

- Updated implementation: 8.61 seconds.
- Original implementation: 9.51 seconds.

These timings belong to the specific test configuration and are not the final full-dataset benchmark results.

**Status: RESOLVED**

---

## Issue 4: Distributed Output Correctness

### Problem

Distributed processing needed to be verified against the Serial implementation to ensure that parallel execution did not change image-processing results.

### Solution

A correctness verification script was used to compare generated output files.

The test checks:

- Missing output files.
- Extra output files.
- Differences between corresponding images.

### Verification

For the tested 100-image CLAHE dataset:

| Comparison | Result |
|---|---|
| Serial vs MPI | 400 files |
| Serial vs Ray | 400 files |
| Missing files | 0 |
| Extra files | 0 |
| Different images | 0 |

Both comparisons passed successfully.

**Status: VERIFIED**

---

## Issue 5: Benchmarking and Resource Limitations

### Problem

The project was developed and tested on a laptop with limited hardware resources.

Running large image-processing workloads locally could increase execution time and resource usage.

### Solution

1. Used Docker containers to organize distributed execution environments.
2. Used smaller datasets during initial development and correctness testing.
3. Used the complete 14,034-image dataset for the final benchmark.
4. Repeated benchmark configurations three times.
5. Used median execution time for performance comparisons.

### Verification

The final benchmark generated raw and summarized CSV files, along with execution-time and speedup charts.

**Status: RESOLVED**

---

## Lessons Learned

- Distributed systems require consistent configuration across cluster nodes.
- Authentication and SSH connectivity must be verified before running distributed jobs.
- Task scheduling and synchronization can significantly affect performance.
- Correctness verification is essential when comparing distributed implementations.
- Benchmark results depend on hardware resources, workload size, and communication overhead.
- Sensitive authentication credentials must never be committed to source control.
- Repeated experiments and median execution times provide more reliable performance comparisons.
