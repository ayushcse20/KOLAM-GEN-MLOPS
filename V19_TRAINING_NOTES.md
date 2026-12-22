# KOLAM GEN V19: Four-class balanced prototype

The user-supplied images have been added without changing the simple generation UI.

| Label | Original photos | Synthetic samples (32 per photo) |
|---|---:|---:|
| Pulli | 16 | 512 |
| Sikku | 16 | 512 |
| Padi | 16 | 512 |
| Lotus | 16 | 512 |
| **Total** | **64** | **2048** |

Run `python prototype_classifier.py` in the project directory to retrain after placing additional images in `dataset_prototype/<class>/`.

The SVM is a **Kolam type classification prototype**, not a learned image generator. Kolam generation remains procedural/reference-inspired. In-sample identification or augmented samples do not demonstrate accuracy on unfamiliar photos. All four categories may overlap visually (e.g., some lotus patterns contain padi motifs).

Run application with `python -m streamlit run app.py`.
