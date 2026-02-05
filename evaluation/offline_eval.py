import joblib
import sqlite3
import pandas as pd
import numpy as np

from ranking.features import extract_features

# ----------------------------
# CONFIG
# ----------------------------
DB_PATH = "data/raw/clicks.db"
ITEMS_PATH = "data/raw/items.csv"
RETRIEVER_PATH = "retrieval/retriever.pkl"
RANKER_PATH = "ranking/ranker.pkl"

TOP_K = 50

# ----------------------------
# LOAD DATA
# ----------------------------
items_df = pd.read_csv(ITEMS_PATH).set_index("id")
retriever = joblib.load(RETRIEVER_PATH)
ranker = joblib.load(RANKER_PATH)

conn = sqlite3.connect(DB_PATH)
clicks_df = pd.read_sql("SELECT * FROM clicks", conn)
conn.close()

# Use unique queries
# --------------------------------
# TRAIN / EVAL SPLIT BY QUERY
# --------------------------------

# sort clicks by time (important!)
clicks_df = clicks_df.sort_values("timestamp")

all_queries = clicks_df["query"].unique()

split_idx = int(0.8 * len(all_queries))

train_queries = set(all_queries[:split_idx])
eval_queries = all_queries[split_idx:]

print(f"Train queries: {len(train_queries)}")
print(f"Eval queries: {len(eval_queries)}")
  # limit for speed

# ----------------------------
# METRICS
# ----------------------------
def dcg(rels):
    return sum((2**r - 1) / np.log2(i + 2) for i, r in enumerate(rels))

def ndcg_at_k(ranked_ids, clicked_ids, k=10):
    rels = [1 if i in clicked_ids else 0 for i in ranked_ids[:k]]
    ideal = sorted(rels, reverse=True)
    return dcg(rels) / dcg(ideal) if dcg(ideal) > 0 else 0

def mrr_at_k(ranked_ids, clicked_ids, k=10):
    for i, item_id in enumerate(ranked_ids[:k]):
        if item_id in clicked_ids:
            return 1 / (i + 1)
    return 0

def recall_at_k(ranked_ids, clicked_ids, k=50):
    return len(set(ranked_ids[:k]) & clicked_ids) / max(1, len(clicked_ids))

# ----------------------------
# EVALUATION LOOP
# ----------------------------
baseline_scores = []
ranker_scores = []

for q in eval_queries:
    clicked_ids = set(clicks_df[clicks_df["query"] == q]["item_id"])

    if not clicked_ids:
        continue

    # -------- Baseline (TF-IDF only)
    retrieved_items, _ = retriever.retrieve(q, k=TOP_K)
    baseline_ranked = retrieved_items["id"].tolist()

    baseline_scores.append({
        "ndcg": ndcg_at_k(baseline_ranked, clicked_ids),
        "mrr": mrr_at_k(baseline_ranked, clicked_ids),
        "recall": recall_at_k(baseline_ranked, clicked_ids),
    })

    # -------- Ranker
    features = []
    for pos, (_, item) in enumerate(retrieved_items.iterrows()):
        tfidf_score = 1 / (pos + 1)
        features.append(
            extract_features(q, item, tfidf_score, pos)
        )

    X = pd.DataFrame(
        features,
        columns=["tfidf", "price", "brand_match", "category_match", "position_bias"]
    )

    scores = ranker.predict_proba(X)[:, 1]
    reranked = retrieved_items.assign(score=scores).sort_values(
        "score", ascending=False
    )["id"].tolist()

    ranker_scores.append({
        "ndcg": ndcg_at_k(reranked, clicked_ids),
        "mrr": mrr_at_k(reranked, clicked_ids),
        "recall": recall_at_k(reranked, clicked_ids),
    })

# ----------------------------
# RESULTS
# ----------------------------
def avg(metrics, key):
    return np.mean([m[key] for m in metrics])

print("\n=== OFFLINE EVALUATION RESULTS ===")
print("Baseline (TF-IDF):")
print("NDCG@10:", avg(baseline_scores, "ndcg"))
print("MRR@10:", avg(baseline_scores, "mrr"))
print("Recall@50:", avg(baseline_scores, "recall"))

print("\nRanker (TF-IDF + LR):")
print("NDCG@10:", avg(ranker_scores, "ndcg"))
print("MRR@10:", avg(ranker_scores, "mrr"))
print("Recall@50:", avg(ranker_scores, "recall"))
