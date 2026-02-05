import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import random
import pandas as pd
import requests
from tqdm import tqdm

SEARCH_URL = "http://127.0.0.1:8000/search"
CLICK_URL = "http://127.0.0.1:8000/feedback/click"

ITEMS_PATH = "data/raw/items.csv"
QUERIES_PATH = "data/raw/queries.csv"

# ----------------------------
# LOAD DATA
# ----------------------------
items_df = pd.read_csv(ITEMS_PATH).set_index("id")
queries_df = pd.read_csv(QUERIES_PATH)

# ----------------------------
# CLICK PROBABILITY
# ----------------------------
def click_probability(query, item):
    prob = 0.05  # base noise

    q = query.lower()

    if item["brand"].lower() in q:
        prob += 0.25

    if item["category"].lower() in q:
        prob += 0.15

    # cheaper items more likely for price queries
    if "cheap" in q or "budget" in q:
        prob += max(0, (1 - item["price"] / 100000)) * 0.3

    return min(max(prob, 0.01), 0.9)

# ----------------------------
# MAIN LOOP
# ----------------------------
def simulate_clicks(num_queries=10_000):
    sampled_queries = queries_df.sample(num_queries)

    for _, row in tqdm(sampled_queries.iterrows(), total=num_queries):
        query = row["query"]
        user_id = f"user_{random.randint(1, 1000)}"

        resp = requests.get(
            SEARCH_URL,
            params={"q": query, "k": 10, "user_id": user_id},
            timeout=5
        )

        if resp.status_code != 200:
            continue

        results = resp.json()["items"]

        # ----------------------------
        # USER BEHAVIOR MODEL
        # ----------------------------

        # 70% → user considers top 3
        # 30% → user considers top 10 (noise)
        if random.random() < 0.7:
            candidate_results = results[:3]
        else:
            candidate_results = results[:10]

        # compute click probabilities
        probs = []
        for r in candidate_results:
            item = items_df.loc[r["id"]]
            probs.append(click_probability(query, item))

        # normalize probabilities
        total = sum(probs)
        if total == 0:
            continue

        probs = [p / total for p in probs]

        # sample clicked item
        clicked = random.choices(candidate_results, weights=probs, k=1)[0]

        # log click
        requests.post(
            CLICK_URL,
            json={
                "user_id": user_id,
                "query": query,
                "item_id": clicked["id"],
                "position": clicked["position"]
            }
        )

# ----------------------------
# RUN
# ----------------------------
if __name__ == "__main__":
    simulate_clicks()
    print("✅ Click simulation with noise completed")
