from fastapi import APIRouter
import joblib
import pandas as pd

from ranking.features import extract_features

router = APIRouter()

# ----------------------------
# LOAD MODELS (ONCE AT STARTUP)
# ----------------------------
retriever = joblib.load("retrieval/retriever.pkl")
ranker = joblib.load("ranking/ranker.pkl")

items_df = pd.read_csv("data/raw/items.csv").set_index("id")

RETRIEVE_K = 200   # candidate generation
RERANK_K = 20      # final results

# ----------------------------
# SEARCH ENDPOINT
# ----------------------------
@router.get("/search")
def search(q: str, k: int = RERANK_K, user_id: str | None = None):
    # 1. Retrieve candidates
    retrieved_items, tfidf_scores = retriever.retrieve(q, k=RETRIEVE_K)

    feature_rows = []
    result_rows = []

    # 2. Build feature matrix
    for position, (_, item) in enumerate(retrieved_items.iterrows()):
        item_id = int(item["id"])
        tfidf_score = tfidf_scores[position]

        features = extract_features(
            query=q,
            item=item,
            tfidf_score=tfidf_score,
            position=position
        )

        feature_rows.append(features)
        result_rows.append({
            "id": item_id,
            "price": int(item["price"]),
            "tfidf_score": float(tfidf_score),
            "position": position + 1
        })

    # 3. Score with ranker
    X = pd.DataFrame(
        feature_rows,
        columns=[
            "tfidf",
            "price",
            "brand_match",
            "category_match",
            "position_bias"
        ]
    )

    scores = ranker.predict_proba(X)[:, 1]

    # 4. Attach scores
    for i, s in enumerate(scores):
        result_rows[i]["score"] = float(s)

    # 5. Sort by ranker score
    ranked_results = sorted(
        result_rows,
        key=lambda x: x["score"],
        reverse=True
    )
    # ranked_results = result_rows 

    return {
        "query": q,
        "items": ranked_results[:k]
    }
