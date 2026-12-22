"""Template-guided, seed-variable Kolam illustration generator.

Three explicit Kolam design families. Paths are mathematical, editable and reproducible.
This is NOT a learned generator and is NOT an authenticity certifier. In particular,
traditional community-specific Kolam grammar needs expert-curated reference templates.
"""
import math
from functools import lru_cache

import cv2
import numpy as np

FAMILIES = ('Sikku Dot Weave', 'Pulli Lotus', 'Padi Kolam')
APPEARANCES = ('Rice flour on dark stone', 'Clean white lines', 'Festive colour')


def bezier(points, samples=28):
    p = np.asarray(points, dtype=float)
    t = np.linspace(0, 1, samples)[:, None]
    return ((1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3])


def catmull_closed(points, tension=.75, samples=22):
    """Periodic cubic Hermite interpolation through hand-authored vertices."""
    p=np.asarray(points,float)
    curves=[]
    for i in range(len(p)):
        p0,p1,p2,p3=p[(i-1)%len(p)],p[i],p[(i+1)%len(p)],p[(i+2)%len(p)]
        m1=tension*(p2-p0)/2; m2=tension*(p3-p1)/2
        t=np.linspace(0,1,samples,endpoint=False)[:,None]
        curves.append((2*t**3-3*t**2+1)*p1+(t**3-2*t**2+t)*m1+(-2*t**3+3*t**2)*p2+(t**3-t**2)*m2)
    return np.vstack(curves)


def ring(x,y,rx,ry=None,angle=0,samples=140):
    ry=rx if ry is None else ry
    t=np.linspace(0,2*math.pi,samples,endpoint=False)
    xy=np.column_stack((rx*np.cos(t),ry*np.sin(t)))
    co,si=math.cos(angle),math.sin(angle)
    return xy@np.array([[co,si],[-si,co]])+np.array([x,y])


def rotate(points,theta):
    co,si=math.cos(theta),math.sin(theta)
    return np.asarray(points)@np.array([[co,si],[-si,co]])


def polar(r,angle):
    return np.array([r*math.cos(angle),r*math.sin(angle)])


def petals(n,inner,outer,width=.62):
    """Petals as two cubic arcs, each a closed loop with tapered tips."""
    paths=[]
    for j in range(n):
        a=2*math.pi*j/n+math.pi/2
        q=polar(inner,a);tip=polar(outer,a)
        side=polar(1,a+math.pi/2)
        left=bezier([q,q+side*width,tip+side*width*.58,tip],30)
        right=bezier([tip,tip-side*width*.58,q-side*width,q],30)
        paths.append(np.vstack([left,right]))
    return paths


def outer_diya(seed,complexity):
    paths=[]
    if complexity<3:return paths
    for i in range(4):
        a=i*math.pi/2
        # Elegant tulasi-style curls outside the central square: no disconnected random arcs
        base=np.array([[2.4,0],[2.65,.28],[2.85,.35],[3.03,.10],[2.83,-.10],[2.65,.05]])
        paths.append(rotate(catmull_closed(base,tension=.65),a))
    return paths


def pulli_lotus(grid, detail, seed):
    """Diamond pulli lattice with deliberately arranged lotus lines and flour dots."""
    rng=np.random.default_rng(seed)
    layers=[]
    # main 8-petal lotus; central ring and 8 smaller inner petals
    petals_n=(8,10,12)[seed%3]
    layers.extend(petals(petals_n, .70, 2.15, .66+0.035*detail))
    layers.extend(petals(petals_n, .27, .95, .25))
    layers.append(ring(0,0,.28))
    # A pair of decorative thin rings around the central flower; stays inside petal tips.
    if detail >= 3:
        layers.append(ring(0,0,.54))
    if detail>=4:
        for k in range(8):
            a=2*math.pi*k/8+math.pi/2
            layers.append(ring(*polar(2.7,a),.09))
    # Find symmetric eight-dot rings in negative space instead of hiding dots
    # that would cross the hand-authored lotus petals. Search uses actual path
    # clearance rather than a visual guess; keep the two rings well separated.
    dot_rings = []
    for lo, hi in ((1.18, 1.55), (1.85, 2.35)):
        # Batch all 36 candidate dot rings into a single distance query.
        # Previous code re-traversed every curve for each ring separately.
        candidates = []
        for radius in np.linspace(lo, hi, 9):
            for phase in (0.0, .25, .5, .75):
                candidates.append([polar(radius, 2*math.pi*(k+phase)/8 + math.pi/2)
                                   for k in range(8)])
        candidates = np.asarray(candidates)
        scores = nearest_dot_distances(candidates.reshape(-1, 2), layers).reshape(-1, 8).min(axis=1)
        dot_rings.extend(map(tuple, candidates[int(np.argmax(scores))]))
    dots = [(0., 0.)] + dot_rings
    return layers,np.array(dots), 'Lotus petals with symmetric pulli dots placed in checked clear corridors'


def padi_kolam(grid, detail, seed):
    """Padi-style stepped enclosure: paired corner turns and concentric square frames."""
    layers=[]
    d=2.04 + .06*(seed%3)
    # four square concentric enclosures, soft stepped corners
    for j in range(2+(detail>=3)+(detail>=5)+(seed%3==2)):
        a=d-j*.28
        e=.22
        # rounded square authored vertex sequence
        sq=[(-a+e,-a),(a-e,-a),(a,-a+e),(a,a-e),(a-e,a),(-a+e,a),(-a,a-e),(-a,-a+e)]
        layers.append(catmull_closed(sq,.22,28))
    # characteristic stepped gateways in cardinal direction outside square
    for j in range(4):
        theta=j*math.pi/2
        U=np.array([[-.57,-2.22],[-.57,-2.5],[-.35,-2.68],[.35,-2.68],[.57,-2.5],[.57,-2.22]])
        layers.append(rotate(catmull_closed(U,.25),theta))
    # centre fourfold jasmine/petal and dots
    layers.extend(petals(4 if seed%2 else 8,.14,.79,.40))
    layers.append(ring(0,0,.14))
    if detail>=4:
        for j in range(4):
            a=j*math.pi/2+math.pi/4
            layers.append(ring(*polar(2.58,a),.13))
    dots=np.array([(x,y) for y in (-1.22,0,1.22) for x in (-1.22,0,1.22)])
    # remove dot center since central motif occupies it
    dots=np.array([p for p in dots if np.linalg.norm(p)>.1])
    return layers,dots,'Traditional padi-inspired nested square enclosure and central flower'


def weave_kolam(grid, detail, seed):
    """Classical-looking diamond-pulli rows with eye-loop weave and crossing points.

    Every visible dot is placed inside a smooth eye-shaped lobe; crossings occur
    only between consecutive dots. No arbitrary motif scatter is used.
    """
    rng=np.random.default_rng(seed)
    n=int(grid)
    if n%2==0:n-=1
    n=max(3,min(n,11))
    centre=n//2
    gap=.84 if n<=7 else .68
    row_gap=.75*gap
    paths=[]; dots=[]
    for r in range(n):
        count=n-2*abs(r-centre)
        y=(r-centre)*row_gap
        x0=-(count-1)*gap/2
        x1=-x0
        x=np.linspace(x0,x1,max(48,28*count))  # adaptive visual sampling instead of excessive 95/count
        amp=gap*(.24 + .012*(detail-3) + .016*(seed%3))
        up=y-amp*np.cos(math.pi*(x-x0)/gap)
        down=y+amp*np.cos(math.pi*(x-x0)/gap)
        # With one dot, use a single unbroken eye-shaped drop.
        right=bezier([[x1,up[-1]],[x1+.68*gap,y-amp],[x1+.68*gap,y+amp],[x1,down[-1]]],40)
        left=bezier([[x0,down[0]],[x0-.68*gap,y+amp],[x0-.68*gap,y-amp],[x0,up[0]]],40)
        route=np.vstack((np.column_stack((x,up)),right,np.column_stack((x[::-1],down[::-1])),left))
        paths.append(route)
        for j in range(count):dots.append((x0+j*gap,y))
    # Four tiny traditional edge flourish curls at higher details, only outside dot grid.
    if detail>=5:
        far=(n-1)*row_gap/2 + .58*gap
        for theta in (0,math.pi/2,math.pi,3*math.pi/2):
            paths.append(rotate(ring(0,-far,.12*gap),theta))
    return paths,np.asarray(dots), 'Diamond pulli setting with eye-loops and crossings between dots'


def nearest_dot_distances(dots, paths, chunk_size=2048):
    """Minimum distance for each dot to sampled curve vertices, bounded memory.

    Avoid materializing a huge (number_of_dots x number_of_curve_points x 2)
    array and avoid calculating the same distances twice.
    """
    dots = np.asarray(dots, dtype=np.float64).reshape(-1, 2)
    if len(dots) == 0:
        return np.empty(0, dtype=np.float64)
    minima = np.full(len(dots), np.inf)
    for path in paths:
        for start in range(0, len(path), chunk_size):
            points = path[start:start + chunk_size]
            # squared distances, without creating a 3-D vector tensor
            dx = dots[:, 0, None] - points[None, :, 0]
            dy = dots[:, 1, None] - points[None, :, 1]
            np.minimum(minima, np.min(dx * dx + dy * dy, axis=1), out=minima)
    return np.sqrt(minima)


@lru_cache(maxsize=96)
def _cached_structure(family, grid, detail, seed):
    """Geometry is independent of appearance/resolution, cache for export and reuse."""
    builders = {'Pulli Lotus': pulli_lotus,
                'Padi Kolam': padi_kolam,
                'Sikku Dot Weave': weave_kolam}
    paths, dots, info = builders[family](grid, detail, seed)
    dots = np.asarray(dots, dtype=float).reshape(-1, 2)
    distances = nearest_dot_distances(dots, paths)
    visible = dots[distances >= .10]
    min_dist = float(distances[distances >= .10].min()) if len(visible) else 999.
    closed = all(np.linalg.norm(path[0] - path[-1]) < .075 for path in paths)
    if not closed or (len(visible) and min_dist < .10):
        raise ValueError('Kolam structure check failed (open path or dot collision)')
    return paths, dots, visible, info, min_dist, closed


def generate(family='Pulli Lotus',grid=7,detail=3,seed=0,style='Rice flour on dark stone',scale=1):
    if family not in FAMILIES:raise ValueError('Unknown Kolam family')
    if not 3<=int(grid)<=15:raise ValueError('Grid must be 3–15')
    if not 1<=int(detail)<=5:raise ValueError('Detail must be 1–5')
    if style not in APPEARANCES:raise ValueError('Unknown style')
    if scale not in (1,2,3):raise ValueError('Scale must be 1, 2 or 3')
    paths, dots, visible, info, min_dist, closed = _cached_structure(
        family, int(grid), int(detail), int(seed))
    img=render(paths,visible,style=style,scale=scale,seed=seed)
    return {'validation': {'closed_paths':closed,'dot_retention':len(visible)/max(len(dots),1),
                           'all_dots_preserved':len(visible)==len(dots),
                           'minimum_dot_clearance':min_dist,
                           'visible_dots':len(visible),'paths':len(paths)},'image':img,'paths':paths,'dots':visible,'requested_dots':len(dots),'visible_dots':len(visible),
            'family':family,'seed':seed,'detail':detail,'grid':grid,'style':style,'description':info}


@lru_cache(maxsize=3)
def _cached_floor(style, scale):
    """Reuse an identical high-quality floor texture across generation calls.

    Keeping the floor fixed makes it easier to compare the *Kolam* variations.
    Only the returned copy is drawn on; the cached source cannot be mutated.
    """
    size = 840 * scale
    if style == 'Clean white lines':
        color = (22, 22, 22)
    elif style == 'Festive colour':
        color = (39, 25, 30)
    else:
        color = (54, 51, 46)
    img = np.empty((size, size, 3), dtype=np.uint8)
    if style == 'Clean white lines':
        img[:] = color
    else:
        rng = np.random.default_rng(314159)
        low = rng.normal(0, 3.5, (max(1, size // 5), max(1, size // 5))).astype(np.float32)
        noise = cv2.resize(low, (size, size), interpolation=cv2.INTER_LINEAR)
        for channel in range(3):
            img[:, :, channel] = np.clip(color[channel] + noise, 0, 255).astype(np.uint8)
    return img


def render(paths, dots, style='Rice flour on dark stone', scale=1, seed=0):
    """Render all paths in one OpenCV call per layer and reuse precomputed coordinates."""
    size = 840 * scale
    margin = 85 * scale
    ink = ((247, 247, 247) if style == 'Clean white lines' else
           (138, 235, 250) if style == 'Festive colour' else (237, 242, 243))
    img = _cached_floor(style, scale).copy()

    # Compute extent without concatenating large geometry arrays.
    extent = max((float(np.max(np.abs(path))) for path in paths), default=1.0)
    if len(dots):
        extent = max(extent, float(np.max(np.abs(dots))))
    extent = max(extent, 1.0)
    pix = (size / 2 - margin) / extent
    polylines = [np.round(path * pix + size / 2).astype(np.int32).reshape((-1, 1, 2))
                 for path in paths]
    thickness = max(2, int(3.6 * scale))

    if style == 'Rice flour on dark stone':
        halo = img.copy()
        cv2.polylines(halo, polylines, True, (120, 125, 130), thickness + 5 * scale, cv2.LINE_AA)
        cv2.polylines(img, polylines, True, ink, thickness, cv2.LINE_AA)
        cv2.addWeighted(img, .90, halo, .10, 0, img)

    cv2.polylines(img, polylines, True, ink, thickness, cv2.LINE_AA)
    dotcolor = (241, 240, 236) if style != 'Festive colour' else (120, 170, 250)
    for x, y in dots:
        center = (int(round(size / 2 + x * pix)), int(round(size / 2 + y * pix)))
        cv2.circle(img, center, max(2, int(3.3 * scale)), dotcolor, -1, cv2.LINE_AA)
    return img
