"""Evaluate the trained AI Content Detector on the held-out test set and curated probes."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from models.detector import AIContentDetector

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "processed"
PROBE_PATH = ROOT / "data" / "probe_samples.json"
OUT_DIR = Path(__file__).resolve().parent


def evaluate_all():
    detector = AIContentDetector()
    test_df = pd.read_csv(DATA_DIR / "test.csv")

    texts = test_df["text"].tolist()
    y_true = test_df["label"].tolist()

    probs = []
    batch_size = 32
    for i in range(0, len(texts), batch_size):
        probs.extend(detector.predict_proba_batch(texts[i : i + batch_size]))

    y_pred = [1 if p >= 0.5 else 0 for p in probs]

    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    auc = roc_auc_score(y_true, probs)
    cm = confusion_matrix(y_true, y_pred)
    report = classification_report(y_true, y_pred, target_names=["Human-Written", "AI-Generated"], output_dict=True)

    # Save Confusion Matrix PNG
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Human-Written", "AI-Generated"],
        yticklabels=["Human-Written", "AI-Generated"],
        ax=ax,
    )
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    ax.set_title("Held-Out Test Set Confusion Matrix")
    plt.tight_layout()
    cm_path = OUT_DIR / "confusion_matrix.png"
    plt.savefig(cm_path, dpi=220)
    plt.close(fig)

    # Run curated ChatGPT / Gemini / Human / Mixed / Short probes
    probe_results = []
    if PROBE_PATH.exists():
        probes = json.loads(PROBE_PATH.read_text(encoding="utf-8"))
        for item in probes:
            res = detector.analyze(item["text"])
            probe_results.append(
                {
                    "id": item["id"],
                    "source": item["source"],
                    "expected": item["expected"],
                    "predicted": res["label"],
                    "ai_probability": res["ai_probability"],
                    "confidence": res["confidence"],
                    "word_count": res["stylometry"]["word_count"],
                }
            )

    metrics = {
        "test_samples": len(y_true),
        "accuracy": round(float(acc), 4),
        "precision": round(float(prec), 4),
        "recall": round(float(rec), 4),
        "f1_score": round(float(f1), 4),
        "roc_auc": round(float(auc), 4),
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
        "probe_results": probe_results,
    }
    with open(OUT_DIR / "evaluation_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print("Evaluation Metrics:", json.dumps({k: v for k, v in metrics.items() if k != "classification_report"}, indent=2))
    return metrics


if __name__ == "__main__":
    evaluate_all()
