"""Reference-informed procedural Kolam/Rangoli families.

This module uses seven user-provided example images to define visual families.
No ML training is claimed; generated geometries are new procedural compositions,
not verified authentic traditional construction. Reference view displays originals.
"""
from pathlib import Path
import math
from functools import lru_cache
import cv2
import numpy as np

STYLES = [
    'Sikku dot weave', 'Peacock floral', 'Circular ornamental',
    'Interwoven floral', 'Hexagon and star', 'Floral rangoli', 'Lotus floral'
]
APPEARANCES = ['Rice flour on stone', 'Clean line drawing', 'Festive colours']
EXAMPLES = Path(__file__).with_name('reference_examples')


def _points(cx, cy, rx, ry, steps=100, phase=0):
    t=np.linspace(0,2*np.pi,steps,endpoint=True)+phase
    return np.column_stack([cx+rx*np.cos(t), cy+ry*np.sin(t)]).astype(np.float32)


def _rotate(points, angle, shift=(0,0)):
    a=np.deg2rad(angle); r=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]],np.float32)
    return np.asarray(points,np.float32) @ r.T + np.asarray(shift,np.float32)


def _bezier(a,b,c,d,n=40):
    t=np.linspace(0,1,n,dtype=np.float32)[:,None]
    return ((1-t)**3*np.asarray(a)+3*(1-t)**2*t*np.asarray(b)+3*(1-t)*t*t*np.asarray(c)+t**3*np.asarray(d)).astype(np.float32)


def _petal(r0,r1,spread=0.35,n=36):
    a=np.array([0,r0],np.float32); z=np.array([0,r1],np.float32)
    left=_bezier(a,[-spread*r1,.65*r1],[-spread*r1,r1],z,n)
    right=_bezier(z,[spread*r1,r1],[spread*r1,.65*r1],a,n)
    return np.vstack([left,right])


def _spiral(cx,cy,r0,r1,turns,phase=0,n=150):
    t=np.linspace(0,turns*2*np.pi,n)+phase
    rr=np.linspace(r0,r1,n)
    return np.column_stack([cx+rr*np.cos(t), cy+rr*np.sin(t)]).astype(np.float32)


def _hexagon(x,y,r):
    return _points(x,y,r,r,7,phase=np.pi/6)


def _star(cx,cy,r,arms=6,inner=.35):
    t=np.arange(2*arms)*np.pi/arms-np.pi/2
    rad=np.where(np.arange(2*arms)%2==0,r,r*inner)
    p=np.column_stack([cx+rad*np.cos(t),cy+rad*np.sin(t)]).astype(np.float32)
    return np.vstack([p,p[0]])


@lru_cache(maxsize=48)
def _build_base(style, detail=3):
    if style not in STYLES:raise ValueError('Unknown style')
    if not 1<=detail<=5:raise ValueError('Detail must be 1–5')
    lines=[]; fills=[]; dots=[]
    def line(p):lines.append(np.asarray(p,np.float32))
    def fill(p,idx=0):fills.append((np.asarray(p,np.float32),idx));line(p)
    if style=='Sikku dot weave':
        # Curved figure-eight chains, arranged symmetrically on a diamond dot lattice.
        n=3+2*(detail>=3)+2*(detail>=5)
        for j in range(n):
            for i in range(n):
                x=(i-(n-1)/2)*1.12;y=(j-(n-1)/2)*1.12
                if abs(i-(n-1)/2)+abs(j-(n-1)/2) <=(n-1)*.77+0.2: dots.append((x,y))
        for y in np.arange(-(n-1)/2,(n-1)/2+.01):
            selected=[(x,y) for x,z in dots if abs(z-y*1.12)<.05]
            if len(selected)<2:continue
            selected.sort(); x0=selected[0][0];x1=selected[-1][0]
            t=np.linspace(x0-.52,x1+.52,330)
            yy=y*1.12 + .34*np.sin((t-x0)*np.pi/0.56)
            p=np.column_stack([t,yy]);line(p)
            p2=np.column_stack([t,y*1.12-.34*np.sin((t-x0)*np.pi/.56)]);line(p2)
            for x,z in (selected[0],selected[-1]):line(_points(x,z,.48,.45,40))
        for x in np.arange(-(n-1)/2,(n-1)/2+.01):
            selected=[(xx,y) for xx,y in dots if abs(xx-x*1.12)<.05]
            if len(selected)<2:continue
            y0=min(z for _,z in selected);y1=max(z for _,z in selected)
            t=np.linspace(y0-.52,y1+.52,290)
            line(np.column_stack([x*1.12+.32*np.sin((t-y0)*np.pi/.56),t]))
    elif style=='Peacock floral':
        count=9+2*detail
        for i in range(count):
            a=2*np.pi*i/count+0.12
            p=_rotate(_petal(.45,3.75,spread=.18+(i%2)*.04),-np.degrees(a)+90)
            fill(p, i%3)
            line(_rotate(_petal(.9,3.20,spread=.115),-np.degrees(a)+90))
            for t in [2.0,2.5,3.0]:
                px=math.cos(a)*t;py=math.sin(a)*t
                line(_points(px,py,.065,.065,24))
        fill(_points(0,0,.68,.68),1)
        # Bird body, head, neck and eye: recognizable peacock silhouette.
        body=_bezier([.15,-.25],[.5,-.8],[1.2,-.5],[1.45,.5]);line(body)
        neck=_bezier([1.45,.5],[1.08,1.35],[.82,1.8],[.47,2.04]);line(neck)
        line(_points(.38,2.10,.22,.23,45));line(_bezier([.18,2.04],[-.20,1.93],[.12,1.76],[.40,1.95]))
        dots +=[(.37,2.12), (0,0)]
        for a in (65,85,105):line(_bezier([.35,2.3],[.35+0.3*np.cos(np.deg2rad(a)),2.8],[.6,2.76],[.35+.4*np.cos(np.deg2rad(a)),2.9]))
    elif style=='Circular ornamental':
        for r in (.65,1.12,1.65,2.36,2.55,3.15):line(_points(0,0,r,r,220))
        k=12+4*detail
        for i in range(k):
            a=2*np.pi*i/k
            p=_rotate(_petal(1.6,2.37,spread=.13),-np.degrees(a)+90);line(p)
            x,y=3.22*np.cos(a),3.22*np.sin(a)
            line(_spiral(x,y,.04,.54,.8,phase=a+.9,n=60))
            line(_bezier([2.55*np.cos(a),2.55*np.sin(a)], [2.9*np.cos(a+.1),2.9*np.sin(a+.1)], [3.3*np.cos(a+.12),3.3*np.sin(a+.12)], [3.63*np.cos(a+.07),3.63*np.sin(a+.07)]))
        for a in np.linspace(0,2*np.pi,12,endpoint=False):line(_rotate(_petal(.05,.6,.18),-np.degrees(a)+90))
    elif style=='Interwoven floral':
        k=6
        for i in range(k):
            a=360*i/k+15
            p=_rotate(_petal(.55,3.25,.30),a);line(p)
            for offset in [-.22,0,.22]:
                t=np.linspace(-1,1,170)
                x=.75+1.7*np.cos(t*np.pi/2)
                y=.8*np.sin(t*np.pi)+offset
                line(_rotate(np.column_stack([x,y]),a))
            for j in range(4):line(_rotate(_petal(3.02,3.7,.12),a+(j-1.5)*11))
        for i in range(8):
            a=360*i/8
            line(_rotate(_spiral(0,0,.13,.65,.68,phase=.5),a))
    elif style=='Hexagon and star':
        centers=[]
        for j in range(-3,4):
            for i in range(-3,4):
                x=i*1.35+(j%2)*.675;y=j*1.17
                if (x/4.5)**2+(y/4.2)**2 <1:centers.append((x,y))
        for x,y in centers:
            line(_hexagon(x,y,.78))
            line(_star(x,y,.23,arms=6,inner=.13))
        for a in range(0,360,60):
            p=_rotate(_petal(3.88,5.0,.22),a);line(p)
            line(_rotate(_petal(3.98,4.75,.12),a))
    elif style=='Floral rangoli':
        k=8
        for i in range(k):
            a=i*360/k
            fill(_rotate(_petal(.5,2.4,.23),a),i%3)
            line(_rotate(_petal(1.2,2.2,.13),a))
            line(_rotate(_spiral(2.25,0,.03,.4,.6,phase=.3),a))
            for z in range(3):
                p=_rotate(_petal(3.1,4.15,.15),a+(z-1)*11)
                line(p)
        line(_points(0,0,.45,.45,90))
        for i in range(k):
            a=np.deg2rad(360*i/k)
            for r in (2.65,2.85,3.05):dots.append((r*np.cos(a),r*np.sin(a)))
    elif style=='Lotus floral':
        line(_star(0,0,1.35,arms=8,inner=.67))
        line(_points(0,0,.3,.3,60))
        for i in range(8):
            a=i*45
            fill(_rotate(_petal(1.32,3.48,.25),a),i%3)
            line(_rotate(_petal(1.47,3.25,.14),a))
            for q in [-16,16]:line(_rotate(_petal(2.3,3.4,.12),a+q))
        for a in range(0,360,45):line(_rotate(_petal(3.3,4.1,.095),a))
    return {'style':style,'lines':tuple(lines),'fills':tuple(fills),'dots':tuple(dots),'detail':detail}


def build(style, seed=0, detail=3):
    """Reuse immutable base geometry; apply a fresh seeded rigid transform.

    Building dozens of Bézier petals and spirals is only necessary once per
    family/detail pair. Rendering still uses a fresh internal variation seed.
    """
    base = _build_base(style, detail)
    rng=np.random.default_rng(seed)
    lines=base['lines']
    fills=base['fills']
    dots=base['dots']
    # Deterministic variation changes the actual stroke coordinates, not just the floor texture.
    # A uniform transform preserves closed paths and the family-specific arrangement.
    angle = (int(rng.integers(0, 8))*15) if style not in ('Hexagon and star',) else (int(rng.integers(0,6))*10)
    scale = float(rng.uniform(.96, 1.04))
    lines = [_rotate(p*scale,angle) for p in lines]
    fills = [(_rotate(p*scale,angle),ci) for p,ci in fills]
    dots = [tuple(_rotate(np.array([p],np.float32)*scale,angle)[0]) for p in dots]
    return {'style':style,'lines':lines,'fills':fills,'dots':dots,'seed':int(seed),'detail':detail}


def render(geo,appearance='Rice flour on stone',size=900):
    if appearance not in APPEARANCES:raise ValueError('Invalid appearance')
    if not 256<=size<=2400:raise ValueError('size must be 256–2400')
    n=size
    rng=np.random.default_rng(geo['seed']+173)
    if appearance=='Clean line drawing':img=np.full((n,n,3),250,np.uint8);stroke=(28,28,28)
    elif appearance=='Rice flour on stone':
        base=np.array([54,53,52],np.float32)
        noise=rng.normal(0,5.0,(n,n,1)).astype(np.float32)
        img=np.clip(base[None,None,:]+noise,0,255).astype(np.uint8);stroke=(238,240,239)
    else:img=np.full((n,n,3),[58,54,52],np.uint8);stroke=(245,245,245)
    allp=geo['lines']+[np.array(geo['dots'],np.float32)] if geo['dots'] else geo['lines']
    pts=np.vstack([p for p in allp if len(p)])
    vmin=pts.min(axis=0);vmax=pts.max(axis=0);c=(vmin+vmax)/2
    factor=(n*.84)/max(float((vmax-vmin).max()),1)
    def pix(p):return np.round((np.asarray(p)-c)*factor+n/2).astype(np.int32).reshape(-1,1,2)
    color_pal=[(182,131,47),(91,174,60),(102,81,218),(64,198,216)]
    if appearance=='Festive colours':
        for pp,ci in geo['fills']:
            q=pix(pp)
            if len(q)>=3:cv2.fillPoly(img,[q],color_pal[ci%len(color_pal)],lineType=cv2.LINE_AA)
    thick=max(2,int(n/230))
    masks=[]
    for pp in geo['lines']:
        q=pix(pp)
        if len(q)>1:
            cv2.polylines(img,[q],False,stroke,thick,cv2.LINE_AA)
    dotrad=max(2,int(n/260))
    for p in geo['dots']:
        x,y=pix(np.array([p],np.float32))[0,0]
        cv2.circle(img,(int(x),int(y)),dotrad,stroke,-1,cv2.LINE_AA)
    if appearance=='Rice flour on stone':
        # Small deterministic bright grains around drawn lines, without obscuring design.
        mask=cv2.inRange(img,np.array([160,160,160],np.uint8),np.array([255,255,255],np.uint8))
        ys,xs=np.where(mask>0)
        if len(xs):
            ids=rng.choice(len(xs),min(len(xs)//35,9000),replace=False)
            xx=np.clip(xs[ids]+rng.integers(-2,3,len(ids)),0,n-1)
            yy=np.clip(ys[ids]+rng.integers(-2,3,len(ids)),0,n-1)
            img[yy,xx]=np.maximum(img[yy,xx],rng.integers(160,245,(len(ids),1),dtype=np.uint8))
    return img


def generate(style,seed=0,detail=3,appearance='Rice flour on stone',size=900):
    geo=build(style,seed,detail)
    image=render(geo,appearance,size)
    return {'image':image,'style':style,'seed':seed,'detail':detail,'appearance':appearance,
            'path_count':len(geo['lines']),'dot_count':len(geo['dots']),
            'note':'Procedural reference-inspired design, not a verified traditional Kolam.'}


def reference_image(style):
    index=STYLES.index(style)+1
    p=EXAMPLES/f'reference_{index}.jpg'
    return cv2.imread(str(p)) if p.is_file() else None
