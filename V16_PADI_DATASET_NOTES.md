# V16 — Padi dataset update

- Added 15 user-provided Padi Kolam reference photographs to `dataset_prototype/padi/`, alongside the previous Padi example.
- Kept the existing Pulli, Sikku, and Lotus references (one example each).
- Retrained the **four-class SVM classifier** with image augmentations and balanced class weights.
- The Kolam generation algorithm is unchanged; this classification model is **not** a trained Kolam image generator.
- The app still exposes only type and complexity in the Generate tab. Experimental type suggestions remain in Reconstruction.
- Validation caveat: there is no independent multi-class test set. Training-set results and augmentations cannot establish accuracy on unseen images.
- Dataset rights: the images were supplied by the user; confirm reuse rights before publication or redistribution.

To retrain after adding real images to class folders:
`python prototype_classifier.py`
