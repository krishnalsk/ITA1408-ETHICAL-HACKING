"""Fine-tune DistilRoBERTa for AI-vs-Human text detection with validation checkpointing."""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "processed"
SAVE_DIR = Path(__file__).resolve().parent / "saved_model"


class TextClassificationDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_len=192):
        self.texts = list(texts)
        self.labels = list(labels)
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        enc = self.tokenizer(
            self.texts[idx],
            truncation=True,
            padding="max_length",
            max_length=self.max_len,
            return_tensors="pt",
        )
        return {
            "input_ids": enc["input_ids"].squeeze(0),
            "attention_mask": enc["attention_mask"].squeeze(0),
            "labels": torch.tensor(int(self.labels[idx]), dtype=torch.long),
        }


def eval_loader(model, loader, device):
    model.eval()
    preds, golds = [], []
    with torch.no_grad():
        for batch in loader:
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            pred = torch.argmax(outputs.logits, dim=-1).cpu().numpy()
            preds.extend(pred.tolist())
            golds.extend(batch["labels"].numpy().tolist())
    return accuracy_score(golds, preds), f1_score(golds, preds, average="macro")


def train(model_name="distilroberta-base", epochs=2, batch_size=16, lr=2e-5, max_train=800, max_val=200):
    torch.manual_seed(42)
    np.random.seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    train_df = pd.read_csv(DATA_DIR / "train.csv")
    val_df = pd.read_csv(DATA_DIR / "val.csv")
    if max_train and len(train_df) > max_train:
        train_df = train_df.sample(n=max_train, random_state=42).reset_index(drop=True)
    if max_val and len(val_df) > max_val:
        val_df = val_df.sample(n=max_val, random_state=42).reset_index(drop=True)

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2).to(device)

    train_ds = TextClassificationDataset(train_df["text"], train_df["label"], tokenizer)
    val_ds = TextClassificationDataset(val_df["text"], val_df["label"], tokenizer)
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False)

    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    total_steps = len(train_loader) * epochs
    scheduler = get_linear_schedule_with_warmup(optimizer, num_warmup_steps=max(1, int(0.1 * total_steps)), num_training_steps=total_steps)

    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    best_f1 = -1.0
    history = []
    t0 = time.time()

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for batch in train_loader:
            optimizer.zero_grad()
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)
            out = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
            out.loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            total_loss += float(out.loss.item())

        avg_loss = total_loss / max(1, len(train_loader))
        val_acc, val_f1 = eval_loader(model, val_loader, device)
        history.append({"epoch": epoch, "train_loss": round(avg_loss, 4), "val_accuracy": round(val_acc, 4), "val_macro_f1": round(val_f1, 4)})
        print(f"Epoch {epoch}/{epochs} | loss={avg_loss:.4f} | val_acc={val_acc:.4f} | val_f1={val_f1:.4f}")

        if val_f1 >= best_f1:
            best_f1 = val_f1
            model.save_pretrained(SAVE_DIR)
            tokenizer.save_pretrained(SAVE_DIR)

    meta = {
        "base_model": model_name,
        "device": str(device),
        "epochs": epochs,
        "train_samples_used": int(len(train_df)),
        "val_samples_used": int(len(val_df)),
        "best_val_macro_f1": round(best_f1, 4),
        "elapsed_seconds": round(time.time() - t0, 1),
        "history": history,
    }
    with open(SAVE_DIR.parent / "training_history.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("Training complete:", json.dumps(meta, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--max-train", type=int, default=800)
    parser.add_argument("--max-val", type=int, default=200)
    args = parser.parse_args()
    train(epochs=args.epochs, batch_size=args.batch_size, max_train=args.max_train, max_val=args.max_val)
