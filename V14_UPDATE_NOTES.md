# KOLAM GEN V14 — Simpler controls + faster geometry + more cautious prototype recognition

## What was changed
- Removed all user-facing **Seed / Variation seed** inputs. Fresh internal seeds are chosen on Generate clicks; reproducible seeds remain internally stored for downloads and pattern variations.
- Removed user-facing **Pixel resolution / Image size / Download resolution / HQ export** selectors from generation screens. Images are generated at fixed high-quality default size (1024px for seven styles and template mode); other modes use automatic 2x vector re-render for PNG export.
- Added LRU memoization for the base geometry of each of the seven Kolam visual families at each detail level. Fresh transforms are still applied per generation. Cached arrays are not mutated.
- Prevented old generated images from being displayed as though they belonged to a newly selected family, detail or appearance setting in the seven-style and template modes.
- Retained the four-class *experimental* model inside Reconstruction. Retrained the SVM with right-angle rotations in augmentation; inference uses agreement across eight right-angle/flip views and displays **Uncertain** when less than 6/8 agree. It does **not** report probability or independent accuracy.

## What remains limited
Only one actual photograph per Pulli/Sikku/Padi/Lotus class is available. Synthetic augmentation does not create independent examples. The generative designs are reference-inspired procedural compositions; they are not guaranteed to follow all traditional Kolam grammar. No new generative neural model was trained, and no real-world accuracy score is claimed.

## Tests
- 63 seven-style generation combinations and reproducibility/variation checks: passed.
- 108 template configurations: passed.
- 72 traditional-family configurations: passed.
- 315 optimized geometry configurations: passed.
- 21 coordinate-level comparisons against V13 for seven-style geometry: identical.
- Four original reference photos identified consistently across eight orientation/reflection views after augmentation retraining: training-set sanity check only.

## Local benchmark (geometry construction only)
Generating 140 *geometry* variations across seven families at detail 4: V13 median 553.79 ms versus V14 median 117.95 ms over five repeated trials (approximately 4.7x for the geometry step). Full PNG rendering and app responsiveness have not been benchmarked end-to-end; results vary by machine and case.

## Run
```powershell
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python -m streamlit run app.py
```
