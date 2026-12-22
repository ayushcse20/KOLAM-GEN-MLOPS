"""Broader deterministic generation regression tests for optimized V7."""
import numpy as np
import cv2
from traditional_kolam import FAMILIES, APPEARANCES, generate, nearest_dot_distances


def run():
    count = 0
    for family in FAMILIES:
        for grid in (3, 4, 5, 7, 9, 11, 15):
            for detail in range(1, 6):
                for seed in (0, 1, 19):
                    out = generate(family, grid, detail, seed, 'Clean white lines')
                    assert out['image'].shape == (840, 840, 3)
                    assert out['validation']['closed_paths']
                    assert out['validation']['minimum_dot_clearance'] >= .10
                    assert all(np.linalg.norm(p[0] - p[-1]) < .075 for p in out['paths'])
                    assert len(out['dots']) <= out['requested_dots']
                    count += 1
    for family in FAMILIES:
        for style in APPEARANCES:
            a = generate(family, 9, 4, 123, style, scale=2)
            b = generate(family, 9, 4, 123, style, scale=2)
            assert np.array_equal(a['image'], b['image'])
            assert a['image'].shape == (1680, 1680, 3)
    print(f'PASS: {count} configurations, 9 deterministic 2x render comparisons')


if __name__ == '__main__':
    run()
