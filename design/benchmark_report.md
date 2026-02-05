3️⃣ BENCHMARK REPORT
Setup

Tool: Locust
Endpoint: /search
Dataset: 50k items
Test duration: ~60 seconds per run

Concurrency levels:

50 users

100 users

200 users

Results
Users	Requests/sec	Avg Latency	P95 Latency	Failures
50	~100	~180 ms	~240 ms	0%
100	~102	~650 ms	~730 ms	0%
200	~106	~1650 ms	~1750 ms	0%
Observations

Throughput stabilizes around ~100 RPS.

Latency increases non-linearly with concurrency.

No failures observed even at high load.

This indicates:

CPU-bound TF-IDF retrieval

Stable but resource-limited performance

Latency Breakdown

Estimated:

Retrieval: 60–70%

Ranking: 30–40%

Scaling Plan

To handle:

10× items

10× QPS

Planned improvements:

Replace TF-IDF with ANN index

Reduce candidate size

Add caching

Parallelize ranking