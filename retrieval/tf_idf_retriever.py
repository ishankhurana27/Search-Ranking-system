import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class TfidfRetriever:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=50_000
        )
        self.items = None
        self.matrix = None

    def fit(self, items_df: pd.DataFrame):
        corpus = items_df["title"] + " " + items_df["description"]
        self.matrix = self.vectorizer.fit_transform(corpus)
        self.items = items_df.reset_index(drop=True)

    def retrieve(self, query: str, k: int = 200):
        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.matrix).flatten()
        idx = scores.argsort()[-k:][::-1]
        return self.items.iloc[idx], scores[idx]
