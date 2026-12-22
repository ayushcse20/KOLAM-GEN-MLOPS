# KOLAM GEN V20 — Data-driven reference structure generation

## What changed

The 64 uploaded, labelled Kolam photographs are processed to build
`kolam_structure_bank.npz`. The build reads each original image, extracts
candidate foreground linework, normalizes it into a common canvas, and records
per-example structural-density measurements.

For **Padi, Pulli, Sikku, Lotus**, the Generate button now uses the structure
bank, rather than the earlier freeform motif generator. The other five choices
continue to use the earlier procedural modes.

The public UI is unchanged: **Kolam Type** and **Complexity** only, then
**Generate Kolam**. There are no seed, style, or resolution controls.

## What this method does not do

This is **reference-conditioned image generation from preprocessed examples**, NOT
a trained diffusion model, CNN-based generative model, or learned Sikku grammar.
It preserves most extracted line structures and varies them with whole-image
rotations/reflections. Generated images may remain recognizably similar to a
training photograph. Complexity reflects an approximate ranking of extracted
stroke density, not proven construction difficulty. Some extraction artifacts
can remain, especially around captions and textured backgrounds.

A human-reviewed subset of examples excludes poor masks from actual generation;
all 64 are retained in the labelled dataset and structure bank for future work.

## Rebuild after adding photographs

Put correctly labelled JPG/PNG files in
`dataset_prototype/{padi,pulli,sikku,lotus}/` and run:

```
python learned_generator.py
```

Then inspect the rebuilt masks; add good example filenames to `GOOD_SOURCES`
inside `learned_generator.py` to enable them for generation. The four-type
SVM classifier is separate and can still be retrained using
`python prototype_classifier.py`.

## Authenticity and evaluation

No claim of traditional-rule validation, novelty or generalization accuracy
is justified by these 64 examples. Proper next step: manually annotated dot
locations and vector path traces, with topological checks for loop continuity
and dot clearance, plus evaluation on an unseen image set.
