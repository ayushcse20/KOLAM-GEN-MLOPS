# V15 — Two-input Kolam generator

The **Generate New Kolam** tab now exposes exactly two selections:

1. **Kolam Type:** Padi, Pulli, Sikku, Lotus, Peacock Floral, Circular Ornamental, Interwoven Floral, Hexagon and Star, Floral Rangoli.
2. **Complexity:** Simple, Medium, Complex.

Press **Generate Kolam** to get one image and a **Download Kolam PNG** button.
The random seed, resolution, grid density and rice-flour rendering appearance are internal. Changing the selections hides any previous output until a new one is generated. Reconstruction and the experimental type suggestion remain unchanged. Legacy generation modules remain in the source code for compatibility but their advanced controls are no longer shown.

## Implementation

- `simple_generator.py` routes the selected family to existing optimized traditional or reference-inspired generators.
- `app.py:create_tab()` is the only public generation UI. It has two select boxes and one generate button.
- Complexity maps to internal details 1/3/5, and (for traditional generators) 5/7/9 grid sizes.
- Exports use 1680×1680 for traditional and 1200×1200 for reference-inspired families.
- These are **procedural Kolam-inspired illustrations**, not guaranteed authentic reproductions of a named historical design. The 4-image prototype classifier does **not** train image generation.

## Running

From the folder containing `app.py`:

```powershell
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python -m streamlit run app.py
```

## Verification

- Python syntax checks passed for `app.py` and `simple_generator.py`.
- All nine types generated 3-channel images successfully at Medium complexity.
- UI could not be executed in the current environment because Streamlit is not installed there; it will be installed from requirements.txt when running locally.
