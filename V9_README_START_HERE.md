# KOLAM GEN V9 — Accuracy Focus

This project has **two tabs only**: Reconstruction and Generate New Kolam. Recognition was removed.

## Windows setup
```
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python -m streamlit run app.py
```
Then open http://localhost:8501.

## Changes
- Reconstruction includes **Faithful trace**, **Cleaned trace**, **Smooth redraw**.
- Optional CLAHE contrast enhancement helps faint powder lines on uneven backgrounds.
- Traditional Pulli Lotus generation now searches for symmetric, collision-free dot placements rather than deleting colliding dots. In 18 tested Lotus cases, it retained all 17 intended dots.
- The Traditional-style gallery warns if any other family has suppressed dots.
- Reference-guided mode remains the recommended choice when exact linework preservation is the priority.

## Testing
- Original test_traditional.py: 72 configurations passed.
- Original test_optimized.py: 315 configurations passed.
- Reconstruction smoke test: faithful, clean and auto all produced valid 2x images and close processed-mask verdicts for one synthetic lotus input.
- These tests do NOT prove pixel-perfect reconstruction of real floor photographs or traditional-cultural authenticity. No real-photo benchmark has been established.
