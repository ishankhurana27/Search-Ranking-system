import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import sqlite3
import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from ranking.features import extract_features
from retrieval.tf_idf_retriever import TfidfRetriever

# ----------------------------
# CONFIG
# ----------------------------
DB_PATH = "data/raw/clicks.db"
ITEMS_PATH = "data/raw/items.csv"
RETRIEVER_PATH = "retrieval/retriever.pkl"
MODEL_PATH = "ranking/ranker.pkl"

TOP_K = 10   # items shown per query

# ----------------------------
# LOAD DATA
# ----------------------------
print("Loading items...")
items_df = pd.read_csv(ITEMS_PATH).set_index("id")

print("Loading retriever...")
retriever: TfidfRetriever = joblib.load(RETRIEVER_PATH)

print("Loading clicks...")
conn = sqlite3.connect(DB_PATH)
clicks_df = pd.read_sql("SELECT * FROM clicks", conn)
conn.close()

print(f"Total clicks: {len(clicks_df)}")

# ----------------------------
# BUILD TRAINING DATA
# ----------------------------
X = []
y = []

print("Building training data...")

for _, click in clicks_df.iterrows():
    query = click["query"]
    clicked_item_id = click["item_id"]

    # retrieve same results user saw
    retrieved_items, scores = retriever.retrieve(query, k=TOP_K)

    for position, (idx, row) in enumerate(retrieved_items.iterrows()):
        item_id = row["id"]
        tfidf_score = scores[position]

        features = extract_features(
            query=query,
            item=row,
            tfidf_score=tfidf_score,
            position=position
        )

        X.append(features)

        # label
        y.append(1 if item_id == clicked_item_id else 0)

X = pd.DataFrame(X, columns=[
    "tfidf",
    "price",
    "brand_match",
    "category_match",
    "position_bias"
])
y = pd.Series(y)

print(f"Training samples: {len(X)}")

# ----------------------------
# TRAIN RANKER
# ----------------------------
print("Training Logistic Regression ranker...")

model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced"
)

model.fit(X, y)

joblib.dump(model, MODEL_PATH)

print("✅ Ranker trained and saved to", MODEL_PATH)
