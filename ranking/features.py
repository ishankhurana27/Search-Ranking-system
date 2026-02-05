def extract_features(query, item, tfidf_score, position):
    """
    Returns feature vector for (query, item)
    """
    q = query.lower()

    brand_match = int(item["brand"].lower() in q)
    category_match = int(item["category"].lower() in q)

    price_norm = item["price"] / 100000  # normalize
    position_bias = 1 / (position + 1)   # simple propensity correction

    return [
        tfidf_score,
        price_norm,
        brand_match,
        category_match,
        position_bias
    ]
