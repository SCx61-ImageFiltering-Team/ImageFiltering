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

### Dataset Distribution

![Dataset Distribution](docs/screenshots/dataset_14034.png)

## 4. Image Processing Pipeline

Each input image is processed using four independent filters:

1. **Grayscale:** Converts the original image to grayscale.
2. **Gaussian Blur:** Applies Gaussian smoothing using a 5×5 kernel directly to the original color image.
3. **Canny Edge Detection:** Detects edges using the grayscale version of the original image.
4. **CLAHE Contrast Enhancement:** Improves local contrast using Contrast Limited Adaptive Histogram Equalization while preserving image colors.

Each input image produces four output files:

- `_gray.jpg`
- `_blur.jpg`
- `_edges
