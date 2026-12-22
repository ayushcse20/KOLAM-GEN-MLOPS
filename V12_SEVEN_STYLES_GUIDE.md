# KOLAM GEN V12 — Seven Reference-Inspired Families

This update adds a new **Seven reference-inspired styles** mode to the Generate New Kolam tab.

| Reference | Generator style | Key geometry |
|---|---|---|
| 1 | Sikku dot weave | Repeating loop-like lines arranged over a dot lattice |
| 2 | Peacock floral | Fan petals, floral lines and a stylized bird outline |
| 3 | Circular ornamental | Concentric rings, radial petals and curls |
| 4 | Interwoven floral | Repeated interlacing curves and petal edges |
| 5 | Hexagon and star | Hexagonal network and six-point star symbols |
| 6 | Floral rangoli | Radial petal motifs, sprigs and dotted details |
| 7 | Lotus floral | Central star, surrounding lotus petals, inner arcs |

## How to run

From the `KOLAM_GEN_PROJECT` directory:

```powershell
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python -m streamlit run app.py
```

Go to **Generate New Kolam → Seven reference-inspired styles**. Select a family, appearance, detail, resolution and seed. Use **Show original reference** to compare the uploaded example with the new output.

## What the implementation does and does not do

This is a **procedural reference-informed prototype**, not a trained neural network. It does **not** claim to have learned from seven images. It does not guarantee classical Sikku stroke topology, correct one-stroke construction, or authentic recreation of the submitted exemplars. The original example images are included only as visual references; the generated pictures are produced by code and do not simply copy the originals.

For scientific evaluation, collect labelled examples per family, assess structural correctness with knowledgeable reviewers, and measure photo-to-template and generation quality separately.

Smoke tests: `python test_seven_styles.py`.
