"""Reference-guided Kolam tracing and faithful geometric variants.

This module preserves the ink geometry of a user-provided example; it cannot
certify cultural authenticity, infer invisible strokes, or invent a new grammar.
"""
import cv2
import numpy as np


def extract_ink(image, method='auto', invert=False, max_side=1400):
    if image is None or min(image.shape[:2]) < 32:
        raise ValueError('A readable image of at least 32x32 pixels is required.')
    h,w=image.shape[:2]
    if max(h,w)>max_side:
        factor=max_side/max(h,w)
        image=cv2.resize(image,(max(1,round(w*factor)),max(1,round(h*factor))),interpolation=cv2.INTER_AREA)
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY) if image.ndim==3 else image.copy()
    contrast=cv2.createCLAHE(clipLimit=2.0,tileGridSize=(8,8)).apply(gray)
    soft=cv2.GaussianBlur(contrast,(3,3),0)
    _,otsu=cv2.threshold(soft,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    adaptive=cv2.adaptiveThreshold(soft,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,41,9)
    if method=='adaptive': binary=adaptive
    elif method=='otsu':binary=otsu
    elif method=='auto':
        # Select adaptive only when the global mask occupies an implausibly high
        # proportion of the image; avoiding strong assumptions about shape.
        occupancy=min(np.mean(otsu>0),np.mean(otsu==0))
        binary=adaptive if occupancy>.43 else otsu
    else: raise ValueError('Unknown threshold method')
    # Minority is usually Kolam foreground. Manual invert corrects exceptions.
    mask=binary>0 if np.mean(binary>0)<.5 else binary==0
    if invert:mask=~mask
    # Crop around structure so rotations and exports retain a centered design.
    mask=mask.astype(np.uint8)
    n,labels,stats,_=cv2.connectedComponentsWithStats(mask,8)
    keep=np.zeros(n,bool)
    for k in range(1,n):
        if stats[k,cv2.CC_STAT_AREA]>=max(3,int(mask.size*.000008)):
            keep[k]=True
    mask=(keep[labels]*255).astype(np.uint8)
    if cv2.countNonZero(mask)==0:
        raise ValueError('No usable lines detected. Try a cleaner image or invert the foreground.')
    return mask


def variants(mask, output_size=1024):
    """Four EXACT geometry-preserving isometries; no AI hallucination."""
    yy,xx=np.where(mask>0)
    h,w=mask.shape
    pad=max(18,round(.07*max(h,w)))
    crop=mask[max(0,yy.min()-pad):min(h,yy.max()+pad+1),max(0,xx.min()-pad):min(w,xx.max()+pad+1)]
    transforms=[('Original',crop),('Rotate 90°',cv2.rotate(crop,cv2.ROTATE_90_CLOCKWISE)),
                ('Mirror',cv2.flip(crop,1)),('Rotate 180°',cv2.rotate(crop,cv2.ROTATE_180))]
    results=[]
    for name,part in transforms:
        ph,pw=part.shape
        box=round(output_size*.84)
        s=min(box/ph,box/pw)
        new=cv2.resize(part,(max(1,round(pw*s)),max(1,round(ph*s))),interpolation=cv2.INTER_NEAREST)
        canvas=np.zeros((output_size,output_size),np.uint8)
        y=(output_size-new.shape[0])//2;x=(output_size-new.shape[1])//2
        canvas[y:y+new.shape[0],x:x+new.shape[1]]=new
        results.append((name,canvas))
    return results


def render(mask,appearance='Rice flour on dark stone',seed=0):
    h,w=mask.shape
    base=np.empty((h,w,3),np.uint8)
    if appearance=='Clean white lines':
        base[:]=(21,21,21);ink=(246,246,246)
    elif appearance=='Festive colour':
        base[:]=(32,27,31);ink=(104,219,252)
    else:
        rng=np.random.default_rng(seed)
        noise=cv2.resize(rng.normal(0,3,(max(1,h//8),max(1,w//8))).astype('float32'),(w,h))
        for c,bg in enumerate((48,49,50)):
            base[:,:,c]=np.clip(bg+noise,0,255).astype('uint8')
        ink=(236,241,243)
    # Soft AA edge while preserving local path geometry in the original mask.
    alpha=cv2.GaussianBlur(mask.astype('float32')/255,(3,3),.5)[...,None]
    return np.clip(base.astype('float32')*(1-alpha)+np.asarray(ink,'float32')*alpha,0,255).astype('uint8')
