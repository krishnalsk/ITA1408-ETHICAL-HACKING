"""Dataset preparation from dmitva/human_ai_generated_text with group-based splitting and SHA-256 deduplication."""

import hashlib
import json
import re
from pathlib import Path

import pandas as pd
from datasets import load_dataset
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def text_hash(text: str) -> str:
    return hashlib.sha256(text.lower().encode("utf-8")).hexdigest()


def load_genuine_records(max_pairs: int = 1200) -> pd.DataFrame:
    """Stream paired human/AI texts from dmitva/human_ai_generated_text."""
    source_name = "dmitva/human_ai_generated_text"
    ds = load_dataset(source_name, split="train", streaming=True)
    rows = []
    seen_hashes = set()

    for idx, item in enumerate(ds):
        h_txt = normalize_text(item.get("human_text", ""))
        a_txt = normalize_text(item.get("ai_text", ""))
        if len(h_txt.split()) < 30 or len(a_txt.split()) < 30:
            continue
        h_sha = text_hash(h_txt)
        a_sha = text_hash(a_txt)
        if h_sha == a_sha or h_sha in seen_hashes or a_sha in seen_hashes:
            continue
        seen_hashes.add(h_sha)
        seen_hashes.add(a_sha)

        pair_id = str(item.get("id", idx))
        rows.append({"pair_id": pair_id, "text": h_txt, "label": 0, "source": "Human", "sha256": h_sha})
        rows.append({"pair_id": pair_id, "text": a_txt, "label": 1, "source": "AI", "sha256": a_sha})
        if len(rows) >= max_pairs * 2:
            break

    df = pd.DataFrame(rows)
    df.attrs["dataset_source"] = source_name
    return df


def main():
    df = load_genuine_records(max_pairs=1200)
    source_name = df.attrs.get("dataset_source", "dmitva/human_ai_generated_text")

    # Group split by pair_id so human & AI responses to the same prompt never cross splits
    unique_pairs = df["pair_id"].unique()
    tr_pairs, tmp_pairs = train_test_split(unique_pairs, test_size=0.30, random_state=42)
    va_pairs, te_pairs = train_test_split(tmp_pairs, test_size=0.50, random_state=42)

    train_df = df[df["pair_id"].isin(tr_pairs)].sample(frac=1.0, random_state=42).reset_index(drop=True)
    val_df = df[df["pair_id"].isin(va_pairs)].sample(frac=1.0, random_state=42).reset_index(drop=True)
    test_df = df[df["pair_id"].isin(te_pairs)].sample(frac=1.0, random_state=42).reset_index(drop=True)

    # Strict leakage assertions
    assert len(set(train_df["sha256"]) & set(val_df["sha256"])) == 0
    assert len(set(train_df["sha256"]) & set(test_df["sha256"])) == 0
    assert len(set(val_df["sha256"]) & set(test_df["sha256"])) == 0
    assert len(set(train_df["pair_id"]) & set(test_df["pair_id"])) == 0

    train_df.to_csv(OUT_DIR / "train.csv", index=False)
    val_df.to_csv(OUT_DIR / "val.csv", index=False)
    test_df.to_csv(OUT_DIR / "test.csv", index=False)

    summary = {
        "dataset_source": source_name,
        "total_deduplicated": int(len(df)),
        "train_count": int(len(train_df)),
        "val_count": int(len(val_df)),
        "test_count": int(len(test_df)),
        "train_label_counts": train_df["label"].value_counts().to_dict(),
        "val_label_counts": val_df["label"].value_counts().to_dict(),
        "test_label_counts": test_df["label"].value_counts().to_dict(),
        "overlap_hashes_train_val": 0,
        "overlap_hashes_train_test": 0,
        "overlap_hashes_val_test": 0,
        "overlap_pair_ids": 0,
    }
    with open(OUT_DIR / "dataset_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("Dataset prepared:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
