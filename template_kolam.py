"""Fast template-guided Kolam-inspired image generation and validation."""
from functools import lru_cache
import cv2
import numpy as np
from kolam_templates import load_templates
from kolam_rules import variation
from template_validator import validate

STYLES=('White rice flour on stone','Clean digital','Festive colour')

@lru_cache(maxsize=16)
def _floor(size):
    # Cached, deterministic floor texture; no recomputation on every image.
    rng=np.random.default_rng(2026)
    noise=rng.normal(0,4,(size,size)).astype(np.float32)
    base=np.clip(44+noise,0,255).astype(np.uint8)
    return cv2.cvtColor(base,cv2.COLOR_GRAY2BGR)


def render(template,style=STYLES[0],size=900):
    size=int(size)
    if size<256 or size>3200:raise ValueError('Output size must be 256–3200.')
    if style not in STYLES:raise ValueError('Unknown render style')
    pts=[np.asarray(p,dtype=float) for p in template.paths]
    all_pts=np.vstack(pts+[np.asarray(template.dots,dtype=float)])
    lo=all_pts.min(0);hi=all_pts.max(0)
    spacing=(size*0.83)/max(np.max(hi-lo),.01)
    mid=(lo+hi)*.5
    def pixel(arr):return np.rint((arr-mid)*spacing+size/2).astype(np.int32)
    if style=='White rice flour on stone':
        img=_floor(size).copy();line=(235,235,235);dot=(245,245,245)
    elif style=='Clean digital':
        img=np.full((size,size,3),255,dtype=np.uint8);line=(30,30,30);dot=(15,15,15)
    else:
        img=np.full((size,size,3),(232,235,243),dtype=np.uint8);line=(185,47,173);dot=(54,68,197)
    polylines=[pixel(p).reshape(-1,1,2) for p in pts]
    thickness=max(2,round(size/270))
    cv2.polylines(img,polylines,False,line,thickness,cv2.LINE_AA)
    for x,y in pixel(np.asarray(template.dots,float)):
        cv2.circle(img,(int(x),int(y)),max(2,round(size/320)),dot,-1,cv2.LINE_AA)
    return img


def generate(family='sikku',seed=0,style=STYLES[0],size=900):
    options=[x for x in load_templates().values() if x.family==family]
    if not options:raise ValueError(f'Unsupported Kolam family: {family}')
    base=options[int(seed)%len(options)]
    selected=variation(base,seed)
    report=validate(selected)
    if not report['valid']:
        raise ValueError('Kolam template failed validation: '+ '; '.join(report['checks']))
    return {'image':render(selected,style,size),'validation':report,'name':selected.name,
            'family':family,'seed':int(seed),'style':style,'geometry':selected}
