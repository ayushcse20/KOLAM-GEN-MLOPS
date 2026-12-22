"""Reproducible MLflow-tracked Kolam classification experiments.

The split is made at the ORIGINAL IMAGE level before any augmentation.
Run from the project root: python mlops_pipeline.py
"""
import csv
import hashlib
import json
import os
from collections import Counter
from pathlib import Path

import cv2
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from prototype_classifier import CLASSES, DATASET, augment, decode, features

ROOT = Path(__file__).resolve().parent
MODEL_OUT = ROOT / 'models' / 'kolam_best_model.joblib'
META_OUT = ROOT / 'models' / 'model_metadata.json'


def images_and_hash(dataset=DATASET):
    examples=[]
    digest=hashlib.sha256()
    for label in CLASSES:
        folder=Path(dataset) / label.lower()
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() not in {'.jpg','.jpeg','.png'}:
                continue
            data=path.read_bytes()
            decode(data)
            digest.update(f'{label}/{path.name}\n'.encode())
            digest.update(hashlib.sha256(data).digest())
            examples.append((str(path), label))
    counts=Counter(label for _,label in examples)
    if not examples or any(counts[lbl]<2 for lbl in CLASSES):
        raise ValueError('Each class needs at least two original images for a stratified split.')
    return examples,digest.hexdigest(),dict(counts)


def split_originals(examples, test_size=0.25, seed=42):
    return train_test_split(examples, test_size=test_size, random_state=seed,
                            stratify=[label for _,label in examples])


def build_train_features(originals, augmentation_count=4, seed=42):
    rng=np.random.default_rng(seed)
    xx=[]; yy=[]
    for path,label in originals:
        im=decode(Path(path).read_bytes())
        for img in augment(im, rng, count=augmentation_count):
            xx.append(features(img))
            yy.append(label)
    return np.asarray(xx, dtype=np.float32),np.asarray(yy)


def build_test_features(originals):
    xx=[]; yy=[]
    for path,label in originals:
        xx.append(features(decode(Path(path).read_bytes())))
        yy.append(label)
    return np.asarray(xx, dtype=np.float32),np.asarray(yy)


def run_experiments(test_size=0.25, seed=42, augmentation_count=4, register=True):
    import mlflow
    import mlflow.sklearn

    os.chdir(ROOT)
    mlflow.set_tracking_uri('sqlite:///' + str((ROOT/'mlflow.db').resolve()).replace('\\','/'))
    mlflow.set_experiment('KOLAM_GEN_Classification')
    examples, dataset_hash, counts=images_and_hash()
    train_orig,test_orig=split_originals(examples,test_size=test_size,seed=seed)
    x_train,y_train=build_train_features(train_orig,augmentation_count,seed)
    x_test,y_test=build_test_features(test_orig)
    (ROOT/'reports').mkdir(exist_ok=True)
    with (ROOT/'reports'/'data_split.csv').open('w',newline='',encoding='utf-8') as out:
        wr=csv.writer(out); wr.writerow(['path','class','partition'])
        for partition,items in [('train',train_orig),('test',test_orig)]:
            for path,label in items:
                wr.writerow([str(Path(path).relative_to(ROOT)),label,partition])

    candidates={
        'SVM':make_pipeline(StandardScaler(),SVC(C=1.5,kernel='rbf',gamma='scale',class_weight='balanced')),
        'RandomForest':RandomForestClassifier(n_estimators=150,random_state=seed,class_weight='balanced'),
        'KNN':make_pipeline(StandardScaler(),KNeighborsClassifier(n_neighbors=3)),
    }
    results=[]
    for name,model in candidates.items():
        with mlflow.start_run(run_name=name) as run:
            model.fit(x_train,y_train)
            predictions=model.predict(x_test)
            metrics={
                'test_accuracy':float(accuracy_score(y_test,predictions)),
                'test_macro_f1':float(f1_score(y_test,predictions,labels=CLASSES,average='macro',zero_division=0)),
                'original_train_count':len(train_orig),
                'original_test_count':len(test_orig),
            }
            mlflow.log_params({'model_type':name,'random_seed':seed,'test_fraction':test_size,
                'augmentations_per_original':augmentation_count,'feature_extractor':'HOG+edge+HSV',
                'dataset_sha256':dataset_hash,'class_counts':json.dumps(counts,sort_keys=True)})
            mlflow.log_metrics(metrics)
            mlflow.sklearn.log_model(model, name='model', skops_trusted_types=['sklearn.tree._tree.Tree'])
            prefix=ROOT/'reports'/name.lower()
            (prefix.with_suffix('.txt')).write_text(classification_report(y_test,predictions,labels=CLASSES,
                                                    zero_division=0),encoding='utf-8')
            np.savetxt(str(prefix)+'_confusion_matrix.csv',confusion_matrix(y_test,predictions,labels=CLASSES),
                       fmt='%d',delimiter=',')
            mlflow.log_artifact(str(prefix.with_suffix('.txt')))
            mlflow.log_artifact(str(prefix)+'_confusion_matrix.csv')
            mlflow.log_artifact(str(ROOT/'reports'/'data_split.csv'))
            results.append({'model':name,'run_id':run.info.run_id, **metrics, 'estimator':model})
            print(name,'accuracy',round(metrics['test_accuracy'],3),'macro F1',round(metrics['test_macro_f1'],3),
                  'run',run.info.run_id)
    winner=max(results,key=lambda r:(r['test_macro_f1'],r['test_accuracy']))
    MODEL_OUT.parent.mkdir(exist_ok=True)
    joblib.dump(winner['estimator'],MODEL_OUT)
    meta={'model':winner['model'],'run_id':winner['run_id'],'dataset_sha256':dataset_hash,
          'original_counts':counts,'train_count':len(train_orig),'test_count':len(test_orig),
          'macro_f1':winner['test_macro_f1'],'accuracy':winner['test_accuracy'],
          'note':'Held-out images from this small user-curated dataset; not a real-world accuracy guarantee.'}
    META_OUT.write_text(json.dumps(meta,indent=2),encoding='utf-8')
    if register:
        mlflow.register_model('runs:/' + winner['run_id'] + '/model','KolamGenClassifier')
    print('BEST:',winner['model'],'model saved to',MODEL_OUT)
    print('Dataset:',counts,'test originals:',len(test_orig))
    return meta


if __name__ == '__main__':
    run_experiments()
