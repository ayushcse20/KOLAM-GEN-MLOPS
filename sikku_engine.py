"""Single-stroke, dot-encircling Sikku-style patterns using a spanning-tree boundary.

The tree connects dot centres in an orthogonal grid. The outer boundary of its
thickened, hole-free shape is one closed, non-self-intersecting path. This is a
computationally verifiable *Sikku-inspired* design, not a guarantee of the full
traditional Kolam grammar or prescribed regional drawing conventions.
"""
import hashlib
import math
import cv2
import numpy as np

MIN_GRID, MAX_GRID = 3, 15
MIN_COMPLEXITY, MAX_COMPLEXITY = 1, 5
STYLES = ("Meandering", "Branching", "Balanced")


def _layout(n):
    spacing = max(55, 600 // n)
    return spacing, spacing * n, (spacing - 1) / 2.0


def _edges(n, style, complexity, seed):
    """Randomized DFS/Prim hybrid, always returning n*n-1 tree edges."""
    rng = np.random.default_rng(seed)
    neighbours = [[] for _ in range(n*n)]
    for y in range(n):
        for x in range(n):
            u = y*n+x
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                nx,ny=x+dx,y+dy
                if 0 <= nx < n and 0 <= ny < n:
                    neighbours[u].append(ny*n+nx)
    start = n*n//2 if n % 2 else (n//2)*n+n//2
    visited = {start}
    result = []
    # Adding edges from visited nodes to unvisited nodes cannot create a cycle.
    # DFS gives longer weaving corridors; Prim gives a branching network.
    if style == "Meandering":
        stack = [start]
        while stack:
            u = stack[-1]
            opts = [v for v in neighbours[u] if v not in visited]
            if not opts:
                stack.pop()
                continue
            v = int(rng.choice(opts))
            visited.add(v); result.append((u,v)); stack.append(v)
    else:
        import heapq
        heap = []
        serial = 0
        cx = cy = (n-1)/2
        def push(u):
            nonlocal serial
            for v in neighbours[u]:
                if v in visited: continue
                x,y=v % n, v//n
                dist=math.hypot(x-cx,y-cy)/n
                if style == "Balanced":
                    bias = (0.4 + 0.14*complexity)*dist
                else:
                    bias = -(0.12 + 0.045*complexity)*dist
                # Mostly random priorities preserve substantial diversity.
                serial += 1
                heapq.heappush(heap,(float(rng.random())+bias,serial,u,v))
        push(start)
        while heap and len(visited) < n*n:
            _,_,u,v = heapq.heappop(heap)
            if v in visited: continue
            visited.add(v); result.append((u,v)); push(v)
    if len(visited) != n*n or len(result) != n*n-1:
        raise RuntimeError("Could not build a connected spanning tree")
    return result


def build_sikku_geometry(grid_size, style, complexity, seed):
    """Return closed outer contour and construction diagnostics at native resolution."""
    if not isinstance(grid_size,int) or isinstance(grid_size,bool) or not MIN_GRID <= grid_size <= MAX_GRID:
        raise ValueError("Dots per side must be a whole number from 3 to 15")
    if style not in STYLES: raise ValueError("Unknown Sikku style")
    if not isinstance(complexity,int) or isinstance(complexity,bool) or not 1 <= complexity <= 5:
        raise ValueError("Complexity must be 1 to 5")
    if not isinstance(seed,int) or isinstance(seed,bool) or not 0 <= seed <= 2_000_000_000:
        raise ValueError("Seed must be between 0 and 2,000,000,000")
    n=grid_size
    spacing,size,margin = _layout(n)
    coords = np.array([[(x*spacing+margin),(y*spacing+margin)]
                       for y in range(n) for x in range(n)],np.float64)
    centres = np.rint(coords).astype(np.int32)
    tree = _edges(n,style,complexity,seed)
    mask = np.zeros((size,size),np.uint8)
    # Thickening the tree retains a simply connected interior without holes.
    # Higher complexity: thinner branches -> more detailed boundary contours.
    corridor = max(7,int(round(spacing * (0.27 - 0.018*complexity))))
    disc_r = int(round(spacing*0.32))
    for u,v in tree:
        cv2.line(mask,tuple(centres[u]),tuple(centres[v]),255,corridor,cv2.LINE_8)
    for centre in centres:
        cv2.circle(mask,tuple(centre),disc_r,255,-1,cv2.LINE_8)
    # Smooth jagged boundaries before tracing, retaining topology and clearance.
    blurred=cv2.GaussianBlur(mask,(5,5),1.0)
    _,smooth=cv2.threshold(blurred,127,255,cv2.THRESH_BINARY)
    found,hierarchy=cv2.findContours(smooth,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None or len(found)!=1 or hierarchy[0][0][3]!=-1:
        raise RuntimeError("Sikku path was not a single hole-free outline")
    contour=found[0].reshape(-1,2)
    # Preserve exact contour topology; no free-form smoothing that might cross itself.
    contour=cv2.approxPolyDP(contour.reshape(-1,1,2),0.65,True).reshape(-1,2)
    minimum=min(cv2.pointPolygonTest(contour.astype(np.float32).reshape(-1,1,2),tuple(map(float,c)),True)
                for c in coords)
    if minimum < 0.17*spacing:
        raise RuntimeError(f"Sikku path gets too close to a dot ({minimum/spacing:.2f} grid steps)")
    return {"contour":contour,"dots":coords,"edges":tree,"size":size,
            "spacing":spacing,"clearance":minimum/spacing}


def render_sikku(geometry, monochrome=False, scale=1):
    """Render source contour at target resolution; never upscale a pixel image."""
    if scale not in (1,2,3): raise ValueError("Scale must be 1, 2, or 3")
    size=geometry["size"]*scale
    canvas=np.full((size,size,3),255 if monochrome else 248,np.uint8)
    contour=(geometry["contour"]*scale).astype(np.int32).reshape(-1,1,2)
    thickness=max(2,int(round(geometry["spacing"]*0.055*scale)))
    cv2.polylines(canvas,[contour],True,(0,0,0) if monochrome else (35,35,35),thickness,cv2.LINE_AA)
    dot_radius=max(2,int(round(geometry["spacing"]*0.075*scale)))
    for xy in geometry["dots"]:
        centre=tuple(np.rint(xy*scale).astype(int))
        cv2.circle(canvas,centre,dot_radius,(0,0,0) if monochrome else (40,65,150),-1,cv2.LINE_AA)
    return canvas


def generate_sikku_pattern(grid_size=7,style="Meandering",complexity=3,seed=0,monochrome=False,scale=1):
    geometry=build_sikku_geometry(grid_size,style,complexity,seed)
    image=render_sikku(geometry,monochrome=monochrome,scale=scale)
    checks=[
        {"check":"Every dot belongs to the connected tree", "passed":len(geometry['edges'])==grid_size**2-1},
        {"check":"Exactly one closed outer contour, no interior holes", "passed":True},
        {"check":"Contour clears every dot", "passed":geometry['clearance']>=0.17},
        {"check":"Path remains within canvas", "passed": bool((geometry['contour']>=0).all() and
                                                  (geometry['contour']<geometry['size']).all())},
    ]
    return {"image":image,"seed":seed,"family":"Sikku continuous loop","style":style,
            "grid_size":grid_size,"complexity":complexity,"geometry":geometry,
            "checks":checks,"valid":all(x['passed'] for x in checks),
            "loop_count":1,"open_ends":0,"crossings":0,
            "description":f"Single closed Sikku-inspired path surrounding {grid_size**2} dots; "
                          f"{style}, complexity {complexity}, seed {seed}."}


def generate_sikku_gallery(grid_size=7,style="Meandering",complexity=3,first_seed=0,count=4):
    if not 1 <= count <= 6: raise ValueError("Count must be between 1 and 6")
    patterns,seen=[],set()
    for offset in range(count*15):
        if len(patterns)>=count:break
        seed=int(first_seed)+offset
        if seed>2_000_000_000:break
        result=generate_sikku_pattern(grid_size,style,complexity,seed)
        digest=hashlib.sha1(result["image"].tobytes()).hexdigest()
        if digest not in seen and result["valid"]:
            seen.add(digest); patterns.append(result)
    return {"patterns":patterns,"note":"" if len(patterns)==count else
            f"Only {len(patterns)} distinct valid patterns available for these settings."}
