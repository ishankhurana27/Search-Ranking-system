2️⃣ EVALUATION REPORT
Offline Evaluation
Setup

Click logs split into:

80% training queries

20% evaluation queries

Metrics:

NDCG@10

MRR@10

Recall@50

Results
System	NDCG@10	MRR@10	Recall@50
TF-IDF baseline	0.9789	1.0	1.0
TF-IDF + ranker	0.9792	1.0	1.0
Interpretation

TF-IDF baseline is already very strong due to clean synthetic data.

Ranker shows a small but consistent improvement in NDCG.

MRR and Recall saturate because clicked items are usually already top-ranked.

Qualitative Evaluation

For intent-driven queries:

Example: “cheap phone”

Observation:

TF-IDF produces similar scores for many items

Ranker promotes lower-priced items

Shows learning from price-sensitive clicks

Conclusion:

Ranker improves intent alignment

Gains are more visible qualitatively than in aggregate metrics

Online-ish Learning

Learning loop:

Search → Clicks → Store → Retrain → Deploy


As more clicks accumulate:

Ranker confidence increases

Intent-specific patterns strengthen

Re-ranking becomes more pronounced