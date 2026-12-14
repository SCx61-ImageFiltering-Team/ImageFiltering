
from pathlib import Path
import cv2
import numpy as np
import argparse


def compare_outputs(serial_dir, ray_dir):
    serial_dir = Path(serial_dir)
    ray_dir = Path(ray_dir)

    serial_files = {
        p.relative_to(serial_dir): p
        for p in serial_dir.rglob("*.jpg")
    }

    ray_files = {
        p.relative_to(ray_dir): p
        for p in ray_dir.rglob("*.jpg")
    }

    missing = set(serial_files) - set(ray_files)
    extra = set(ray_files) - set(serial_files)
    different = []

    for rel in sorted(set(serial_files) & set(ray_files)):
        serial_image = cv2.imread(str(serial_files[rel]))
        ray_image = cv2.imread(str(ray_files[rel]))

        if (
            serial_image is None
            or ray_image is None
            or not np.array_equal(serial_image, ray_image)
        ):
            different.append(str(rel))

    print(f"Serial files: {len(serial_files)}")
    print(f"Ray files: {len(ray_files)}")
    print(f"Missing in Ray: {len(missing)}")
    print(f"Extra in Ray: {len(extra)}")
    print(f"Different images: {len(different)}")

    if missing or extra or different:
        raise AssertionError("Correctness verification FAILED")

    print("Correctness verification PASSED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--serial", required=True)
    parser.add_argument("--ray", required=True)
    args = parser.parse_args()

    compare_outputs(args.serial, args.ray)
