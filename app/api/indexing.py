from fastapi import APIRouter
import pandas as pd
import joblib
from retrieval.tf_idf_retriever import TfidfRetriever

router = APIRouter()

@router.post("/items/bulk")
def bulk_index():
    items = pd.read_csv("data/raw/items.csv")

    retriever = TfidfRetriever()
    retriever.fit(items)

    joblib.dump(retriever, "retrieval/retriever.pkl")

    return {"status": "indexed", "items": len(items)}
