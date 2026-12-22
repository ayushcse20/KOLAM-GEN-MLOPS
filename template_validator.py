"""Vectorized, exact-segment dot-distance check; no guessed validity fallback."""
import numpy as np


def validate(template, min_clearance=0.10):
    dots=np.asarray(template.dots,dtype=float)
    reasons=[]
    if len(dots)==0 or not template.paths: reasons.append('missing dots or curves')
    min_dist=float('inf')
    for path in template.paths:
        p=np.asarray(path,dtype=float)
        if len(p)<4 or not np.isfinite(p).all() or np.linalg.norm(p[0]-p[-1])>1e-5:
            reasons.append('an open or invalid path'); continue
        a,b=p[:-1],p[1:]
        d=b-a
        lensq=np.einsum('ij,ij->i',d,d)
        if (lensq<1e-14).any():
            reasons.append('a zero-length segment');continue
        # bounded batches: avoids allocating a very large [dots, segments] array
        for start in range(0,len(a),96):
            aa=a[start:start+96];dd=d[start:start+96];ll=lensq[start:start+96]
            v=dots[:,None,:]-aa[None,:,:]
            t=np.clip(np.einsum('dsi,si->ds',v,dd)/ll[None,:],0,1)
            closest=aa[None,:,:]+t[:,:,None]*dd[None,:,:]
            distances=np.linalg.norm(dots[:,None,:]-closest,axis=2)
            min_dist=min(min_dist,float(distances.min()))
    if min_dist<min_clearance:reasons.append(f'dot/line clearance {min_dist:.3f} < {min_clearance:.3f}')
    return {'valid':not reasons,'closed_paths':len(template.paths),
            'dots':len(template.dots),'minimum_dot_clearance':round(min_dist,4),
            'checks':reasons}
