"""Hybrid AI Content Detector: DistilRoBERTa classifier + stylometry + sentence-level & uncertainty handling."""

from pathlib import Path
from typing import Any, Dict, List

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from models.stylometry import extract_stylometry, split_sentences

SAVE_DIR = Path(__file__).resolve().parent / "saved_model"
MIN_WORDS_RELIABLE = 40
MIN_SENTENCES_MIXED = 3


class AIContentDetector:
    def __init__(self, model_dir: Path = SAVE_DIR):
        if not (model_dir / "config.json").exists():
            raise FileNotFoundError(
                f"Trained model not found at {model_dir}. Run `python -m models.train_transformer` first."
            )
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(str(model_dir))
        self.model = AutoModelForSequenceClassification.from_pretrained(str(model_dir)).to(self.device)
        self.model.eval()

    def predict_proba_batch(self, texts: List[str], max_len: int = 192) -> List[float]:
        if not texts:
            return []
        enc = self.tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=max_len,
            return_tensors="pt",
        ).to(self.device)
        with torch.no_grad():
            logits = self.model(**enc).logits
            probs = torch.softmax(logits, dim=-1)[:, 1].cpu().numpy().tolist()
        return [float(p) for p in probs]

    def analyze(self, text: str) -> Dict[str, Any]:
        clean = (text or "").strip()
        if not clean:
            raise ValueError("Input text is empty.")

        sty = extract_stylometry(clean)
        sentences = split_sentences(clean) or [clean]

        doc_transformer_prob = self.predict_proba_batch([clean])[0]
        sent_probs = self.predict_proba_batch(sentences, max_len=128)

        # Blend transformer score (80%) and stylometric index (20%)
        blended_prob = round(0.80 * doc_transformer_prob + 0.20 * sty["stylometric_ai_index"], 4)

        sentence_results = []
        ai_sent_count = 0
        human_sent_count = 0
        for s, p in zip(sentences, sent_probs):
            if p >= 0.65:
                s_label = "AI-Generated"
                ai_sent_count += 1
            elif p <= 0.35:
                s_label = "Human-Written"
                human_sent_count += 1
            else:
                s_label = "Uncertain"
            sentence_results.append(
                {
                    "sentence": s,
                    "ai_probability": round(p, 4),
                    "label": s_label,
                }
            )

        n_sent = len(sentence_results)
        ai_ratio = ai_sent_count / max(1, n_sent)
        human_ratio = human_sent_count / max(1, n_sent)

        # Careful handling of short texts and uncertain/mixed predictions
        if sty["word_count"] < MIN_WORDS_RELIABLE:
            label = "Uncertain (Short Text)"
            confidence = round(max(0.5, abs(blended_prob - 0.5) * 2 * 0.6), 4)
            explanation = (
                f"Document has only {sty['word_count']} words (below the {MIN_WORDS_RELIABLE}-word reliability "
                f"threshold). Short texts lack sufficient statistical signal for a definitive prediction."
            )
        elif n_sent >= MIN_SENTENCES_MIXED and ai_ratio >= 0.25 and human_ratio >= 0.25:
            label = "Mixed"
            confidence = round(min(0.92, 0.55 + min(ai_ratio, human_ratio)), 4)
            explanation = (
                f"Detected {ai_sent_count} AI-likely and {human_sent_count} human-likely sentences out of {n_sent} total. "
                f"Document exhibits mixed authorship patterns (burstiness std={sty['sentence_length_std']}, "
                f"TTR={sty['type_token_ratio']})."
            )
        elif 0.40 <= blended_prob <= 0.60:
            label = "Uncertain"
            confidence = round(0.5 + abs(blended_prob - 0.5), 4)
            explanation = (
                f"Blended AI probability ({blended_prob*100:.1f}%) falls in the borderline 40%–60% band. "
                f"Sentence-level signals are inconclusive (burstiness std={sty['sentence_length_std']}, "
                f"TTR={sty['type_token_ratio']})."
            )
        elif blended_prob > 0.60:
            label = "AI-Generated"
            confidence = round(blended_prob, 4)
            explanation = (
                f"Transformer model ({doc_transformer_prob*100:.1f}%) and stylometric uniformity "
                f"(burstiness std={sty['sentence_length_std']}, TTR={sty['type_token_ratio']}) align with "
                f"AI-generated patterns across {ai_sent_count}/{n_sent} sentences."
            )
        else:
            label = "Human-Written"
            confidence = round(1.0 - blended_prob, 4)
            explanation = (
                f"Transformer model ({(1-doc_transformer_prob)*100:.1f}% human) and natural sentence variation "
                f"(burstiness std={sty['sentence_length_std']}, TTR={sty['type_token_ratio']}) indicate "
                f"predominantly human-written text."
            )

        return {
            "label": label,
            "ai_probability": blended_prob,
            "transformer_probability": round(doc_transformer_prob, 4),
            "confidence": confidence,
            "explanation": explanation,
            "stylometry": sty,
            "sentences": sentence_results,
            "authorship_notice": (
                "Statistical and neural predictions estimate likelihood only and do not constitute verified authorship proof."
            ),
        }
