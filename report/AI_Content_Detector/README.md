# AI Content Detection System

A hybrid AI-generated text detection system combining a fine-tuned DistilRoBERTa transformer classifier with interpretable NLP stylometric features (burstiness, type-token ratio, token entropy, and function-word distribution).

## Features
- **Input Formats**: Direct text paste, `.txt`, `.docx`, and `.pdf` file uploads.
- **Classification Tiers**: `Human-Written`, `AI-Generated`, `Mixed`, and `Uncertain` (for short `<40`-word or borderline `40%–60%` texts).
- **Sentence-Level Analysis**: Per-sentence AI probability highlighting and explanation.
- **Evaluation**: Held-out test metrics (Accuracy, Precision, Recall, F1-score, ROC-AUC, Confusion Matrix) and curated ChatGPT/Gemini/Human probes.
- **Secure Scan History**: SQLite storage with SHA-256 document hashing and parameterized queries.
- **Downloadable Reports**: Exportable `.docx` and `.pdf` analysis reports with authorship disclaimers.

## Setup & Execution
```powershell
pip install -r requirements.txt
python -m data.prepare_dataset
python -m models.train_transformer --epochs 2 --max-train 800 --max-val 200
python -m models.evaluate
pytest tests/
streamlit run app/dashboard.py
```

## Authorship Disclaimer
Automated detection outputs estimate statistical and neural likelihood, not verified proof of authorship. No detector achieves 100% accuracy.
