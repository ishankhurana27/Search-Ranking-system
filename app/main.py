from fastapi import FastAPI
from app.api import indexing, search, feedback, metrics

app = FastAPI(title="Mini Search & Ranking System")

app.include_router(indexing.router)
app.include_router(search.router)
app.include_router(feedback.router)
app.include_router(metrics.router)
