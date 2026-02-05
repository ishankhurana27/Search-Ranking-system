1. Problem Overview

The goal of this project is to design and implement a mini search and ranking system for products/articles that:

Retrieves relevant candidates for a user query

Ranks them using learned signals

Improves rankings over time using user click feedback

Can be evaluated both offline and under load

The system mimics a real-world search engine pipeline on a smaller scale.

2. High-Level Architecture
2.1 Two-Stage Retrieval + Ranking Pipeline
User Query
   ↓
TF-IDF Retriever (Candidate Generation)
   ↓
Top-N Candidates (e.g., 200)
   ↓
Feature Extraction
   ↓
Learning-to-Rank Model (Logistic Regression)
   ↓
Final Top-K Results (e.g., 20)

Why two stages?

Retrieval must be fast and scale to many items

Ranking can be more expensive but runs on fewer candidates

This separation is standard in production systems (Google, Amazon, etc.)

3. Data Generation
3.1 Items Dataset

~50,000 synthetic items

Fields:

id

title

description

category

brand

price

The data is intentionally diverse to support:

lexical matching (TF-IDF)

intent learning (price, brand, category)

3.2 Queries Dataset

~100,000 synthetic queries

Mix of:

brand-based queries (“apple phone”)

intent-based queries (“cheap phone”, “budget electronics”)

category-based queries (“electronics”, “shoes”)

3.3 Click Logs

Clicks are simulated to resemble real user behavior

Stored in SQLite (clicks.db)

Fields:

user_id

query

item_id

position

timestamp

4. Retrieval System
4.1 TF-IDF Retriever

Uses scikit-learn TF-IDF

Index built over item text fields

Returns top-N candidates per query

Why TF-IDF?

Simple and interpretable

Strong lexical baseline

Easy to benchmark and explain

Suitable for small–medium scale datasets

TF-IDF serves as the retriever-only baseline for evaluation.

5. Ranking System (Learning to Rank)
5.1 Ranker Model

Logistic Regression

Trained on click feedback

Predicts probability of click for each (query, item) pair

Why Logistic Regression (not deep models)?

Fast to train and infer

Interpretable coefficients

Appropriate for limited synthetic data

Easy to reason about during interviews

5.2 Features Used

For each candidate item:

Feature	Description
TF-IDF score	Lexical relevance
Price	Captures price sensitivity
Brand match	Query contains brand
Category match	Query contains category
Position bias	Corrects for ranking position

These features allow the ranker to learn user intent beyond text similarity.

6. Feedback Loop (Online-ish Learning)
6.1 Click Collection

Every click is logged via:

POST /feedback/click


Clicks are written to SQLite for simplicity and durability

6.2 Learning Loop
Search → Clicks → Store → Retrain Ranker → Deploy Updated Model


This simulates online learning, but in a safe, offline-retraining manner.

7. Evaluation Strategy
7.1 Offline Evaluation

Metrics used:

NDCG@10 – ranking quality

MRR@10 – how early clicked items appear

Recall@50 – retrieval completeness

Two systems compared:

TF-IDF only (baseline)

TF-IDF + ranker

Key observation:

TF-IDF already performs very well on synthetic data

Ranker shows small but consistent NDCG improvement

Larger gains observed in qualitative analysis (price-sensitive queries)

This behavior is expected due to:

Clean synthetic data

Strong lexical signals

Conservative click simulation

7.2 Qualitative Evaluation

For intent-driven queries like:

cheap phone
budget electronics


The ranker:

Promotes lower-priced items

Breaks ties between near-identical TF-IDF results

Demonstrates learned user preference

8. Performance Benchmarking
8.1 Method

Load tested using Locust

Endpoint tested: GET /search

Concurrency levels:

50, 100, 200 users

8.2 Results Summary
Users	RPS	Avg Latency	P95 Latency	Failures
50	~100	~180 ms	~240 ms	0%
100	~102	~650 ms	~730 ms	0%
200	~106	~1650 ms	~1750 ms	0%
Interpretation:

Throughput plateaus around ~100 RPS

Latency grows non-linearly due to CPU-bound TF-IDF

No failures → system is stable under load

9. Latency Budget Breakdown

Approximate split:

Retrieval (TF-IDF): 60–70%

Ranking (LR + features): 30–40%

This validates the two-stage architecture, where ranking cost scales with candidate count rather than corpus size.

10. Caching Strategy

Potential optimizations:

Cache results for frequent queries

Cache TF-IDF vectors in memory

Cache top-k results for popular searches

Caching would significantly reduce latency for repeated queries.

11. Monitoring & Metrics

Key metrics to monitor in production:

Query latency (P95 / P99)

Click-through rate (CTR)

Null-result rate

Slow queries

Feature drift (e.g., price distributions)

12. Scaling Plan (10× Items & QPS)

To scale to:

500k items

10× QPS

Planned changes:

Replace TF-IDF with ANN (FAISS)

Reduce candidate size before ranking

Parallelize ranking

Add aggressive caching

Use distributed vector storage

13. Limitations

Synthetic data limits realism

Click simulation may still bias toward retriever

No real-time online model updates

Simple ranker model

These are acceptable trade-offs for a prototype.

14. Conclusion

This project demonstrates:

A complete search + ranking pipeline

Learning from implicit feedback

Proper evaluation and benchmarking

Production-aware design decisions

Despite using simple models, the system reflects real-world search engineering principles and is extensible to larger-scale deployments.