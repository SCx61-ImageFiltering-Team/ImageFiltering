
import cv2
import ray
import time
import argparse
from pathlib import Path


@ray.remote(num_cpus=1)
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

    return str(image_path)


def main():
    parser = argparse.ArgumentParser(description="Ray Image Filtering")
    parser.add_argument("--address", type=str, default=None)
    parser.add_argument("--input", default="data/subset")
    parser.add_argument("--output", default="data/processed_ray")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Process images without saving filtered outputs"
    )

    args = parser.parse_args()

    if args.workers < 1:
        parser.error("--workers must be at least 1")

    input_dir = Path(args.input)
    output_dir = Path(args.output)

    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    images = sorted(
        p for p in input_dir.rglob("*")
        if p.is_file()
        and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )

    if not images:
        print("No images found.")
        return

    if args.address:
        ray.init(address=args.address)
    else:
        ray.init(num_cpus=args.workers)

    try:
        start = time.perf_counter()

        results = []

        for start_index in range(0, len(images), args.workers):
            batch = images[start_index:start_index + args.workers]

            futures = [
                process_image.remote(
                    str(image_path),
                    str(output_dir),
                    not args.no_save
                )
                for image_path in batch
            ]

            results.extend(ray.get(futures))

        elapsed = time.perf_counter() - start

        print(f"Images processed: {len(results)}")
        print(
            "Filters applied: Grayscale, Gaussian Blur, "
            "Canny Edges, CLAHE Contrast Enhancement"
        )
        print(f"Workers (CPUs): {args.workers}")
        print(f"Output saved: {'No' if args.no_save else 'Yes'}")
        print(f"Execution time: {elapsed:.4f} seconds")

    finally:
        ray.shutdown()


if __name__ == "__main__":
    main()
