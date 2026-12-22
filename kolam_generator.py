"""Generate new Sikku-inspired Kolam images using a closed-loop tile grammar."""
from hashlib import sha1
from kolam_grammar import make_grammar
from kolam_validator import validate_kolam
from kolam_renderer import render_kolam

RENDER_STYLES=('Rice flour on stone','Clean digital','Festival colour')


def generate_kolam(n=7,detail=3,seed=0,render_style='Rice flour on stone',scale=1):
    geometry=make_grammar(n=n,seed=int(seed),detail=detail)
    validation=validate_kolam(geometry)
    if not validation['valid']:
        raise ValueError(f"Invalid generated Kolam: {validation['checks']}")
    img=render_kolam(geometry,style=render_style,scale=scale)
    return {'image':img,'geometry':geometry,'validation':validation,'seed':int(seed),
            'grid_size':n,'style':render_style,'detail':detail}


def generate_kolam_gallery(n=7,detail=3,seed=0,render_style='Rice flour on stone',count=4):
    results=[];seen=set()
    for i in range(max(12,count*6)):
        if len(results)==count:break
        try:
            out=generate_kolam(n,detail,int(seed)+i,render_style)
        except ValueError:
            continue
        digest=sha1(out['geometry']['bits'].tobytes()).hexdigest()
        if digest not in seen:
            seen.add(digest);results.append(out)
    return results
