# Distributed Image Filtering Using Serial, MPI, and Ray

## 1. Project Overview

Processing large image datasets can be time-consuming when every image is handled sequentially.

This project implements and evaluates an image filtering system using three different processing approaches:

- **Serial:** Sequential image processing using Python and OpenCV.
- **MPI:** Distributed image processing using mpi4py and Open MPI.
- **Ray:** Distributed image processing using Ray remote tasks.

The main objectives are:

- Implement the same image processing operations using Serial, MPI, and Ray.
- Compare execution time and scalability using different process and worker counts.
- Verify distributed outputs against the Serial implementation.
- Process a large image dataset.
- Provide a web application for uploading images and viewing filtered results.

## 2. Technologies Used

- Python
- OpenCV
- NumPy
- Pillow
- mpi4py
- Open MPI
- Ray
- Docker
- Docker Compose
- Streamlit
- Matplotlib

## 3. Dataset

The project uses the Intel Image Classification dataset, which contains six categories:

- Buildings
- Forest
- Glacier
- Mountain
- Sea
- Street

The complete training dataset contains **14,034 images**.

| Dataset | Number of Images |
|---|---:|
| Initial test dataset | 100 |
| Intermediate dataset | 1,000 |
| Final benchmark dataset | 14,034 |

The final performance benchmark uses the complete training dataset.

The dataset is mounted into Docker containers as a read-only volume. During performance benchmarks, filtered output images are not saved to avoid unnecessary disk usage.

## 4. Image Processing Pipeline

Each input image is processed using four independent filters:

1. **Grayscale:** Converts the original image to grayscale.
2. **Gaussian Blur:** Applies Gaussian smoothing using a 5×5 kernel directly to the original color image.
3. **Canny Edge Detection:** Detects edges using the grayscale version of the original image.
4. **CLAHE Contrast Enhancement:** Improves local contrast using Contrast Limited Adaptive Histogram Equalization while preserving image colors.

Each input image produces four output files:

- `_gray.jpg`
- `_blur.jpg`
- `_edges.jpg`
- `_enhanced.jpg`

**Important:** All four filters operate independently on the original input image. The output of one filter is never used as the input to another filter.

## 5. Project Structure

```text
ImageFiltering/
├── app/
│   └── streamlit_app.py
├── src/
│   ├── serial/
│   │   └── image_filter.py
│   └── distributed/
│       ├── mpi_filter.py
│       └── ray_filter.py
├── benchmarks/
│   ├── full_14034_raw.csv
│   ├── full_14034_summary.csv
│   ├── run_benchmarks.sh
│   ├── plot_results.py
│   ├── archive/
│   └── logs/
├── tests/
│   └── test_correctness.py
├── docs/
│   ├── MPI_BENCHMARK.md
│   ├── FOUR_WORKERS_TEST.md
│   ├── FAILURE_LOG.md
│   ├── architecture.png
│   ├── execution_time_14034.png
│   ├── speedup_14034.png
│   ├── screenshots/
│   └── archive/
├── Dockerfile
├── Dockerfile.mpi
├── docker-compose.yml
├── docker-compose.mpi.yml
├── requirements.txt
├── CONTRIBUTIONS.md
└── README.md
```

## 6. Installation and Setup

### Prerequisites

The project requires:

- Python 3
- Docker Desktop
- Docker Compose
- WSL2 with Ubuntu (for the tested Windows environment)

### Clone the Project

```bash
git clone https://github.com/SCx61-ImageFiltering-Team/ImageFiltering.git
cd ImageFiltering
```

### Create and Activate a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Prepare the Dataset

Download and extract the Intel Image Classification dataset.

The training images should be organized as follows:

```text
seg_train/
└── seg_train/
    ├── buildings/
    ├── forest/
    ├── glacier/
    ├── mountain/
    ├── sea/
    └── street/
```

The Docker Compose configuration mounts the dataset from the configured host directory.

For the original tested environment, the dataset path was:

```text
/mnt/c/Users/Admin/Downloads/archive/seg_train/seg_train
```

If the dataset is stored elsewhere, update the dataset volume paths in the Docker Compose files accordingly.

## 7. Implementations

### 7.1 Serial Implementation

The Serial implementation processes images sequentially using Python and OpenCV.

It serves as the baseline for performance comparisons.

### 7.2 MPI Implementation

The MPI implementation uses **mpi4py** and **Open MPI** to distribute image processing tasks across multiple processes.

The workload is divided among MPI processes, allowing multiple images to be processed concurrently.

The implementation is containerized using Docker and configured through `docker-compose.mpi.yml`.

### 7.3 Ray Implementation

The Ray implementation uses Ray remote tasks to distribute image processing workloads.

Images are submitted as independent remote tasks, allowing Ray to schedule processing across available workers.

The Ray cluster is containerized using Docker Compose.

## 8. Distributed Execution Environment

Docker is used to create isolated execution environments for MPI and Ray.

### MPI Environment

The MPI environment contains four MPI nodes:

- `mpi-node1`
- `mpi-node2`
- `mpi-node3`
- `mpi-node4`

These containers run on the same physical laptop. They represent separate execution containers, not four physical computers.

### Ray Environment

The Ray environment contains:

- One Ray head node.
- Four Ray worker containers.

The worker containers provide distributed task execution through the Ray cluster.

**Hardware note:** All distributed experiments were performed on the same physical laptop. Therefore, the results represent container-based distributed execution on one machine.

## 9. Streamlit Web Application

The project includes a Streamlit web application that provides a simple interface for image filtering.

The application allows users to:

1. Upload an image.
2. Process the uploaded image.
3. View the original image.
4. View the four filtered results.
5. Download the processed images.

### Run the Application

Activate the Python virtual environment and run:

```bash
streamlit run app/streamlit_app.py
```

Open the local address displayed by Streamlit, normally:

```text
http://localhost:8501
```

The web application processes uploaded images locally through its image filtering pipeline.

## 10. Correctness Testing

Correctness is verified by comparing the outputs of distributed implementations against the Serial implementation.

The project includes:

```text
tests/test_correctness.py
```

The comparison checks:

- Missing output files.
- Extra output files.
- Different image outputs.

### Verified Results

For the 100-image correctness test:

| Comparison | Serial Files | Compared Files | Missing | Extra | Different |
|---|---:|---:|---:|---:|---:|
| Serial vs MPI | 400 | 400 | 0 | 0 | 0 |
| Serial vs Ray | 400 | 400 | 0 | 0 | 0 |

Both comparisons passed.

Each input image generates four filtered outputs, which explains the 400 output files.

## 11. Performance Benchmarking

The project evaluates performance using the complete training dataset.

Each configuration was executed three times, and the median execution time was used for comparison.

Filtered output images were not saved during these performance benchmarks to avoid unnecessary disk usage.

### 11.1 Benchmark Results

| Implementation | Processes / Workers | Median Execution Time (seconds) | Speedup |
|---|---:|---:|---:|
| Serial | 1 | 142.97 | 1.00× |
| MPI | 1 | 113.06 | 1.26× |
| MPI | 2 | 65.57 | 2.18× |
| MPI | 4 | 55.44 | 2.58× |
| Ray | 1 | 231.57 | 0.62× |
| Ray | 2 | 160.75 | 0.89× |
| Ray | 4 | 163.77 | 0.87× |

### 11.2 Execution Time Comparison

This chart compares the median execution time of the Serial, MPI, and Ray implementations. Lower execution time indicates better performance.

![Execution Time Comparison](docs/execution_time_14034.png)

### 11.3 Speedup Comparison

This chart compares the speedup of each distributed configuration against the Serial baseline. A speedup greater than 1.0 indicates better performance than Serial.

![Speedup Comparison](docs/speedup_14034.png)

### 11.4 Performance Analysis

The benchmark results demonstrate that:

- MPI with four processes achieved the best performance.
- MPI with four processes completed the workload in approximately 55.44 seconds.
- This represents a speedup of approximately 2.58× compared with the Serial implementation.
- MPI performance improved as the number of processes increased in the tested configurations.
- Ray was slower than the Serial implementation in these experiments.

Ray's performance was affected by task scheduling, communication overhead, and container-based execution overhead.

All experiments were conducted on the same physical laptop using Docker containers. Therefore, the results represent container-based distributed execution rather than execution across multiple physical machines.

## 12. Known Issues and Troubleshooting

Some technical issues occurred during development, including Ray authentication configuration and MPI SSH connectivity.

These issues were investigated and resolved during project development.

Further technical details are documented in:

```text
docs/FAILURE_LOG.md
```

## 13. Team Contributions

The project was developed as a team project.

Team member names and responsibilities are documented in:

```text
CONTRIBUTIONS.md
```

## 14. Conclusion

This project demonstrates how image filtering workloads can be implemented using Serial, MPI, and Ray.

The experimental results show that MPI achieved the best performance among the tested configurations, while Ray introduced additional overhead in this particular environment.

The project also includes correctness verification, performance benchmarking, Docker-based distributed environments, and a Streamlit web application.

Overall, the project demonstrates the importance of selecting an appropriate distributed computing framework and evaluating its performance under realistic execution conditions.

##Project Demo

Watch our project demonstration video to see the image filtering system, the four filters, the distributed implementations (Serial, MPI, and Ray), and the performance comparison.

"Watch the Project Demo Video" (docs/demo/Distributed_Image_Filtering_Final_Video.mp4)
