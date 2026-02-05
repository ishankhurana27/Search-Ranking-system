import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


import pandas as pd
import joblib
from retrieval.tf_idf_retriever import TfidfRetriever


print("Loading items...")
items = pd.read_csv("data/raw/items.csv")

print("Building TF-IDF index...")
retriever = TfidfRetriever()
retriever.fit(items)

joblib.dump(retriever, "retrieval/retriever.pkl")

print("✅ TF-IDF index saved")
