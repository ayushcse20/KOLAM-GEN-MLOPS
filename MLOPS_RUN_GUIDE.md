# KOLAM GEN — exact Windows PowerShell MLOps run guide

1. Install Python 3.11, Git, VS Code and Docker Desktop. Start Docker Desktop.
2. In VS Code open **KOLAM_GEN_PROJECT** (the folder containing `app.py`).
3. Open Terminal → New Terminal (PowerShell).
4. Create environment: `py -3.11 -m venv .venv`
5. Activate: `.\.venv\Scripts\Activate.ps1` (PowerShell may require `Set-ExecutionPolicy -Scope Process Bypass`).
6. Install: `python -m pip install --upgrade pip`, then `python -m pip install -r requirements-mlops.txt`.
7. Test: `python -m pytest -q tests`.
8. Train and track: `python mlops_pipeline.py`. This trains SVM/RandomForest/KNN on an original-image train/test split, logs metrics to MLflow, registers the winning model, and saves `models/kolam_best_model.joblib`.
9. MLflow UI (new terminal): `python -m mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000`; open http://127.0.0.1:5000.
10. Start the main app (new terminal): `python -m streamlit run app.py`; open http://localhost:8501.
11. Start the inference API (new terminal): `python -m uvicorn api:app --reload --port 8000`; open http://127.0.0.1:8000/docs and test an image.
12. Docker: `docker compose up --build -d`; open http://localhost:8501 and http://localhost:8000/docs.
13. Logs: `docker compose logs -f api`.
14. Git setup: `git init`, `git add .`, `git commit -m "Add MLOps pipeline to KOLAM GEN"`; create a blank GitHub repo and follow the `git remote add origin ...` and `git push -u origin main` commands shown on GitHub. A second team member should make and push their own meaningful changes.
15. GitHub → Actions → view green test run for screenshot.

**Do not claim an accuracy number until reviewing the actual MLflow results.** A small dataset and rotation duplicates can cause misleading validation; this pipeline splits originals before augmentation. A model trained for classification is not the same as a model that learns to draw novel Kolams.

## Required presentation evidence (college)
- Slide 1: system architecture and scope (existing project with training-to-deployment MLOps).
- Slide 2: dataset count/split, feature extraction, requirements and Dockerfile.
- Slide 3: Git history (both team members), MLflow experiment runs and registered model.
- Slide 4: pytest output, GitHub Actions success.
- Slide 5: running Streamlit + API docs, prediction logs, lessons learned.
- Additional unpresented slide: repository link and run instructions.
