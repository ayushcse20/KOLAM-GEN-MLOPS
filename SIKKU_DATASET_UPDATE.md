# KOLAM GEN — Additional Sikku Images

## New batch
Received **14 images labelled Sikku**. All originals are kept in `dataset_review/sikku_batch_20261128/` for review. Two images duplicate designs already stored in Sikku and were excluded from training:
- Image 4: same artwork as existing `sikku_02.png` (different rendering/crop)
- Image 5: exact duplicate of existing `sikku_11.png`

Image 2 is the same design previously stored under Pulli (`uploaded_pulli_10.png`). It was moved to Sikku according to this latest user-provided label; the prior Pulli copy is preserved in `dataset_review/relabelled_from_pulli/`. Pulli and Sikku classifications can overlap culturally; review this decision when building a formal research dataset.

## Dataset counts (unique labelled training files)
- Pulli: 27
- Sikku: 28
- Padi: 28
- Lotus: 16
- Total: 99 originals

## Training
The four-class SVM classifier and the raster reference-structure bank were rebuilt. Synthetic augmentations increase training examples but are **not independent samples**. Classification accuracy on unfamiliar Kolams has **not** been established. The generator reuses extracted reference geometry and does not learn entirely new knot topology.

Only a curated subset of usable images is selected for the visual generator by default. The full structure bank retains all extractable images for later inspection.
