# KOLAM GEN V9 — accuracy-focused changes

- Reconstruction includes **Cleaned trace**: retains foreground mask topology and anti-aliases the exported edges. Faithful Trace and Smooth Redraw remain.
- Optional CLAHE contrast enhancement helps faint white powder lines, but can amplify textured floors; compare both settings.
- Reconstruction comparison values only measure agreement with the **thresholded mask** and must not be represented as ground-truth accuracy.
- Traditional generation now explicitly reports how many intended dots were kept and warns when some dots were suppressed to avoid drawing across strokes. It does not claim fully valid traditional grammar in that case.
- Reference-guided mode preserves the linework from a genuine uploaded Kolam, and should be preferred when fidelity matters more than novelty.
- The package retains only Reconstruction and Generate New Kolam; Recognition is absent.

**Limitations:** This version is not a traditional-authenticity classifier. Image thresholding cannot recover occluded or missing lines, and template-inspired output is not a guarantee of traditional correctness.
