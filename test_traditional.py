import sys
import cv2
import numpy as np
from traditional_kolam import generate,FAMILIES,APPEARANCES

def test():
    tested=0
    for family in FAMILIES:
        for grid in (3,5,7,11):
            for detail in (1,3,5):
                for seed in (0,1):
                    obj=generate(family,grid,detail,seed,'Clean white lines')
                    assert obj['image'].shape==(840,840,3)
                    assert len(obj['paths'])>0
                    for path in obj['paths']:
                        assert len(path)>5
                        assert np.linalg.norm(path[0]-path[-1]) < .075, (family,grid)
                    tested+=1
    for family in FAMILIES:
        a=generate(family,7,3,0,'Clean white lines')['image']
        b=generate(family,7,3,1,'Clean white lines')['image']
        assert not np.array_equal(a,b),family
    assert generate('Sikku Dot Weave',7,3,0,scale=2)['image'].shape ==(1680,1680,3)
    print('PASS',tested,'configurations, distinct seeded outputs and 2x export')

if __name__=='__main__':test()
