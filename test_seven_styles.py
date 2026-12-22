"""Smoke and output tests for all seven reference-inspired families."""
import cv2
import numpy as np
from seven_styles import STYLES, APPEARANCES, build, generate


def run():
    count=0
    for style in STYLES:
        for detail in (1,3,5):
            for appearance in APPEARANCES:
                r=generate(style,seed=23,detail=detail,appearance=appearance,size=360)
                assert r['image'].shape == (360,360,3)
                assert r['image'].dtype == np.uint8
                assert r['path_count']>0
                assert r['image'].std()>5
                count += 1
        a=generate(style,seed=101,size=360)['image']
        b=generate(style,seed=102,size=360)['image']
        assert not np.array_equal(a,b),style
        assert np.array_equal(a,generate(style,seed=101,size=360)['image'])
    print(f'{count} style/detail/render combinations passed; all seven seed variability/determinism checks passed')

if __name__ == '__main__':run()
