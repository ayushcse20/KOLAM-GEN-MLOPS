"""Container-ready prediction API for the MLflow-selected Kolam classifier."""
import io
import json
import logging
import os
import time
from pathlib import Path

import cv2
import joblib
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import RedirectResponse

from prototype_classifier import features

ROOT=Path(__file__).resolve().parent
MODEL_FILE=ROOT/'models'/'kolam_best_model.joblib'
META_FILE=ROOT/'models'/'model_metadata.json'
logging.basicConfig(level=os.getenv('LOG_LEVEL','INFO'),format='%(asctime)s %(levelname)s %(message)s')
log=logging.getLogger('kolam-gen')
app=FastAPI(title='KOLAM GEN Classification API',version='1.0')
_cached=None


def model_and_meta():
    global _cached
    if _cached is None:
        if not MODEL_FILE.exists():
            raise HTTPException(503,'Model not trained: run python mlops_pipeline.py first.')
        _cached=(joblib.load(MODEL_FILE),json.loads(META_FILE.read_text(encoding='utf-8')))
    return _cached


@app.get('/', include_in_schema=False)
def root():
    return RedirectResponse(url='/docs')

@app.get('/health')
def health():
    return {'status':'ok','model_ready':MODEL_FILE.exists()}


@app.post('/predict')
async def predict(file:UploadFile=File(...)):
    t0=time.perf_counter()
    raw=await file.read()
    if len(raw)>10*1024*1024: raise HTTPException(413,'Image exceeds 10 MB')
    img=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
    if img is None or min(img.shape[:2])<32: raise HTTPException(400,'Upload a valid image at least 32x32')
    model,meta=model_and_meta()
    try:
        label=str(model.predict(features(img)[None,:])[0])
    except Exception:
        log.exception('prediction_failed')
        raise HTTPException(500,'Prediction failed')
    elapsed=round((time.perf_counter()-t0)*1000,2)
    log.info('prediction label=%s latency_ms=%s model_run=%s',label,elapsed,meta['run_id'])
    return {'kolam_type':label,'latency_ms':elapsed,'model_run_id':meta['run_id'],
            'warning':'Prototype prediction. Unseen-image accuracy is not independently established.'}
