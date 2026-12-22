"""Smoke tests for the Learn to Draw walkthrough."""
import numpy as np
from drawing_tutorial import build_tutorial
from simple_generator import generate_for_user, TYPE_OPTIONS, COMPLEXITY_OPTIONS


def test_all():
    count = 0
    for family in TYPE_OPTIONS:
        for level in COMPLEXITY_OPTIONS:
            img = generate_for_user(family, level)["image"]
            guide = build_tutorial(img, family)
            assert len(guide["frames"]) == len(guide["instructions"]) == 5
            assert all(frame.shape == img.shape and frame.dtype == img.dtype
                       for frame in guide["frames"])
            assert np.array_equal(guide["frames"][-1], img)
            count += 1
    return count


if __name__ == "__main__":
    n = test_all()
    print(f"{n} Kolam family/complexity tutorials passed")
