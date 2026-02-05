import random
import pandas as pd
from faker import Faker

fake = Faker()
random.seed(42)

# ----------------------------
# CONFIG
# ----------------------------
NUM_ITEMS = 50_000
NUM_QUERIES = 100_000

OUTPUT_ITEMS = "data/raw/items.csv"
OUTPUT_QUERIES = "data/raw/queries.csv"

# ----------------------------
# CATEGORY → BRAND MAPPING
# (realistic & important)
# ----------------------------
CATEGORY_BRANDS = {
    "Electronics": ["Apple", "Samsung", "Sony", "Xiaomi", "OnePlus"],
    "Fashion": ["Nike", "Adidas", "Puma", "Zara", "H&M"],
    "Books": ["Penguin", "HarperCollins", "OReilly", "Pearson", "RandomHouse"]
}

# Category-specific price ranges (realistic)
CATEGORY_PRICE_RANGE = {
    "Electronics": (5000, 90000),
    "Fashion": (500, 8000),
    "Books": (200, 2000)
}

# Some keywords users actually search
CATEGORY_KEYWORDS = {
    "Electronics": ["phone", "laptop", "headphones", "camera", "tablet"],
    "Fashion": ["shoes", "tshirt", "jeans", "jacket", "sneakers"],
    "Books": ["python", "machine learning", "data science", "novel", "history"]
}

PRICE_INTENTS = ["cheap", "budget", "affordable", "premium", "best"]

# ----------------------------
# GENERATE ITEMS
# ----------------------------
def generate_items():
    items = []

    for item_id in range(NUM_ITEMS):
        category = random.choice(list(CATEGORY_BRANDS.keys()))
        brand = random.choice(CATEGORY_BRANDS[category])
        price_min, price_max = CATEGORY_PRICE_RANGE[category]

        keyword = random.choice(CATEGORY_KEYWORDS[category])

        title = f"{brand} {keyword}"
        description = (
            f"{fake.sentence()} Ideal for {keyword}. "
            f"Popular in {category.lower()} category."
        )

        items.append({
            "id": item_id,
            "title": title,
            "category": category,
            "price": random.randint(price_min, price_max),
            "brand": brand,
            "description": description
        })

    return pd.DataFrame(items)

# ----------------------------
# GENERATE QUERIES
# ----------------------------
def generate_queries():
    queries = []

    for _ in range(NUM_QUERIES):
        category = random.choice(list(CATEGORY_BRANDS.keys()))
        brand = random.choice(CATEGORY_BRANDS[category])
        keyword = random.choice(CATEGORY_KEYWORDS[category])

        query_type = random.choices(
            population=["brand", "category", "keyword", "mixed", "price_intent"],
            weights=[0.25, 0.2, 0.2, 0.25, 0.1],
            k=1
        )[0]

        if query_type == "brand":
            query = brand

        elif query_type == "category":
            query = category.lower()

        elif query_type == "keyword":
            query = keyword

        elif query_type == "mixed":
            query = f"{brand} {keyword}"

        else:  # price intent
            intent = random.choice(PRICE_INTENTS)
            query = f"{intent} {keyword}"

        queries.append({
            "query": query
        })

    return pd.DataFrame(queries)

# ----------------------------
# MAIN
# ----------------------------
def main():
    print("Generating items...")
    items_df = generate_items()
    items_df.to_csv(OUTPUT_ITEMS, index=False)
    print(f"Saved {len(items_df)} items to {OUTPUT_ITEMS}")

    print("Generating queries...")
    queries_df = generate_queries()
    queries_df.to_csv(OUTPUT_QUERIES, index=False)
    print(f"Saved {len(queries_df)} queries to {OUTPUT_QUERIES}")

if __name__ == "__main__":
    main()
