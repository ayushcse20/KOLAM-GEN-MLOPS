# KOLAM GEN V8 — reconstruction and visual fidelity update

## What changed

1. **Faithful trace reconstruction (new default)** in the Reconstruction tab. Preserves the image's extracted foreground pixels, components and holes, rather than simplifying stroke contours or estimating a single line width. The earlier Smooth redraw remains selectable.
2. **Threshold selection** (auto / Otsu / adaptive) is now exposed for reconstructing difficult scans. The foreground inversion and dot-area controls remain available.
3. **Reference-guided Kolam Images** is a new Generate-tab mode. Upload a real Kolam example; it extracts the actual ink shape and exports the original, 90° rotation, horizontal mirror and 180° rotation. These transformations preserve the traced topology and visual structure instead of producing arbitrary abstract motifs.
4. Reference-mode exports can use clean white-line, rice-flour-like or festive-colour rendering.
5. All V7 generators, the existing Variations, and older engines are retained in this edition. Recognition has been removed from the interface and code.

## Tested
- V7 traditional family tests: 72 configurations passed.
- V7 optimized suite: 315 configurations plus 9 deterministic re-render checks passed.
- New reference test: foreground extraction, four 1024×1024 transforms and faithful trace compared against the working mask passed for a synthetic test input.
- Python modules compiled successfully.

## Important limitations
- **Reference-guided generation does not invent a new traditional Kolam**: it traces and transforms a supplied reference, preserving what was visible to the extractor. You must provide a real Kolam image to ground the output in an actual design.
- No algorithm can recreate obscured strokes reliably from a blurred or heavily shadowed photo without stronger assumptions or a validated trained model.
- Faithful tracing preserves real features but may also preserve remaining shadows/noise; smooth redraw is more aesthetic but may distort geometry.
- Existing template modes are still Kolam-inspired, not expert-certified exact traditional patterns. They are retained for experimentation.
- The Streamlit browser interface was not automatically tested in this environment (Streamlit is not installed); install requirements and run locally.

## Start on Windows
```powershell
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python -m streamlit run app.py
```
Open http://localhost:8501.

Recommended: begin with a high-contrast photographed or scanned real Kolam, try Reconstruction > Faithful trace; then Generate New Kolam > Reference-guided Kolam Images.
