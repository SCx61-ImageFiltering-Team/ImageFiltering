# Distributed Image Filtering using Serial, MPI, and Ray

## 1. Project Overview

This project implements and evaluates an image filtering system using three different processing approaches:

- **Serial:** Sequential image processing using Python and OpenCV.
- **MPI:** Distributed image processing using mpi4py and Open MPI.
- **Ray:** Distributed image processing using Ray remote tasks.

The project aims to:

- Implement the same image processing operations using Serial, MPI, and Ray.
- Compare execution time and scalability using different process and worker counts.
- Verify the correctness of distributed outputs against the Serial implementation.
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

The final benchmark uses all 14,034 training images.

The dataset is mounted into Docker containers as a read-only volume. During performance benchmarks, filtered output images are not saved to avoid unnecessary disk usage.

### Dataset Distribution

![Intel Image Classification Dataset](docs/screenshots/dataset_14034.png)

## 4. Image Processing Pipeline

Each input image is processed using four independent filters.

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
│   ├── logs/
│   │   └── full_14034/
│   └── archive/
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
git clone <YOUR_REPOSITORY_URL>
cd ImageFiltering
```

Replace `<YOUR_REPOSITORY_URL>` with the actual repository URL.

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

The training images should be organized as:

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

The Docker Compose configuration mounts the dataset from the configured host directory:

```text
/mnt/c/Users/Admin/Downloads/archive/seg_train/seg_train
```

If the dataset is stored elsewhere, update the dataset volume paths in the Docker Compose files accordingly.

## 7. Implementations

### Serial Implementation

The Serial implementation processes images sequentially using Python and OpenCV.

It serves as the baseline for performance comparisons.

### MPI Implementation

The MPI implementation uses mpi4py and Open MPI