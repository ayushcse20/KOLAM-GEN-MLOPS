"""Fast smoke tests; require no training run or Docker daemon."""
import sys
from pathlib import Path
import cv2
import numpy as np
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from prototype_classifier import CLASSES, features
from mlops_pipeline import images_and_hash, split_originals
from api import app


def test_feature_vector_is_finite():
    image=np.full((128,128,3),255,dtype=np.uint8)
    cv2.circle(image,(64,64),30,(0,0,0),2)
    vector=features(image)
    assert vector.ndim==1 and vector.size>50 and np.isfinite(vector).all()


def test_all_four_classes_present():
    examples, hash_string, counts=images_and_hash()
    assert all(counts.get(label,0)>=2 for label in CLASSES)
    assert len(hash_string)==64


def test_split_keeps_originals_separate():
    examples,_,_=images_and_hash()
    training,testing=split_originals(examples)
    assert {p for p,_ in training}.isdisjoint({p for p,_ in testing})
    assert {y for _,y in testing}==set(CLASSES)


def test_health_endpoint():
    response=TestClient(app).get('/health')
    assert response.status_code==200 and response.json()['status']=='ok'


def test_invalid_image_rejected():
    response=TestClient(app).post('/predict',files={'file':('bad.png',b'garbage','image/png')})
    assert response.status_code==400
