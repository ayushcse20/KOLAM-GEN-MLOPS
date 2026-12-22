# V11 template-guided Kolam images

This version adds four small, separate modules:
- `kolam_templates.py`: three inspectable, fixed dot/path templates.
- `kolam_rules.py`: jointly rotates/reflection-transforms dots and paths (preserves structure).
- `template_validator.py`: checks path closure, valid segments, and exact point-to-segment dot clearance in bounded NumPy batches. It does not certify traditional Kolam authenticity.
- `template_kolam.py`: renders validated geometry to clean, rice-flour-style, or festive-colour PNG arrays with a reusable background.

## UI
Open Generate New Kolam -> Template-guided Kolam Images. Select Sikku, Pulli, or Padi, rendering style, image size, and seed; click Generate and download PNG.

## Accuracy limits
These are **starter Kolam-inspired templates**, not an authenticated dataset of traditional Kolams. The Sikku template consists of multiple enclosed eye-shaped curves and **is not a certified single-stroke traditional Sikku Kolam**. All templates are fixed geometries, so rotating an already symmetrical template might not produce a visually new design. The validator proves closure and dot clearance only; it does not prove historical/cultural validity, curve-crossing correctness, or matching a particular reference drawing.

To generate exact copies of real Kolams, obtain verified reference path templates or images with permission, trace their paths, and add them to the template bank. Reference-guided mode remains useful for retaining a supplied example.

## Tests
Run `python test_templates.py`, `python test_traditional.py`, and `python test_optimized.py` from the project folder. Previous modes and Reconstruction remain installed. Recognition stays removed.
