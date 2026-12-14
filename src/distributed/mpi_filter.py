
import cv2
import argparse
from pathlib import Path
from mpi4py import MPI


def process_image(image_path, output_dir, save_output=True):
    image_path = Path(image_path)

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError(f"Cannot read image: {image_path}")

    # 1. Grayscale from original
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. Gaussian Blur from original color image
    blurred = cv2.GaussianBlur(image, (5, 5), 0)

    # 3. Canny from original grayscale image
    edges = cv2.Canny(gray, 100, 200)

    # 4. CLAHE preserving colors
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced_l = clahe.apply(l_channel)
    enhanced_lab = cv2.merge((enhanced_l, a_channel, b_channel))
    enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

    if save_output:
        class_name = image_path.parent.name
        class_output_dir = Path(output_dir) / class_name
        class_output_dir.mkdir(parents=True, exist_ok=True)

        name = image_path.stem

        cv2.imwrite(str(class_output_dir / f"{name}_gray.jpg"), gray)
        cv2.imwrite(str(class_output_dir / f"{name}_blur.jpg"), blurred)
        cv2.imwrite(str(class_output_dir / f"{name}_edges.jpg"), edges)
        cv2.imwrite(str(class_output_dir / f"{name}_enhanced.jpg"), enhanced)


def main():
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()
    size = comm.Get_size()

    parser = argparse.ArgumentParser(description="MPI Image Filtering")
    parser.add_argument("--input", default="data/subset")
    parser.add_argument("--output", default="data/processed_mpi")
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Process images without saving filtered outputs"
    )

    args = parser.parse_args()

    input_dir = Path(args.input)
    output_dir = Path(args.output)

    images = None

    if rank == 0:
        if not input_dir.exists():
            raise FileNotFoundError(
                f"Input directory not found: {input_dir}"
            )

        images = sorted(
            str(p) for p in input_dir.rglob("*")
            if p.is_file()
            and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
        )

    images = comm.bcast(images, root=0)

    if not images:
        if rank == 0:
            print("No images found.")
        return

    chunks = None

    if rank == 0:
        chunks = [images[i::size] for i in range(size)]

    local_images = comm.scatter(chunks, root=0)

    comm.Barrier()
    start = MPI.Wtime()

    for image_path in local_images:
        process_image(image_path, output_dir, not args.no_save)

    comm.Barrier()
    local_elapsed = MPI.Wtime() - start

    total_elapsed = comm.reduce(
        local_elapsed,
        op=MPI.MAX,
        root=0
    )

    processed_count = comm.reduce(
        len(local_images),
        op=MPI.SUM,
        root=0
    )

    if rank == 0:
        print(f"MPI Nodes/Processes: {size}")
        print(f"Images processed: {processed_count}")
        print(
            "Filters applied: Grayscale, Gaussian Blur, "
            "Canny Edges, CLAHE Contrast Enhancement"
        )
        print(f"Output saved: {'No' if args.no_save else 'Yes'}")
        print(f"Execution time: {total_elapsed:.4f} seconds")


if __name__ == "__main__":
    main()
