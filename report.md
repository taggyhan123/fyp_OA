# LLM API Benchmark Report

## Task 1: Latency vs Input Length

Sent 10 requests per input length with max output tokens = 64.

| Input Length (tokens) | Avg Latency (s) |
|---|---|
| 10 | 0.853 |
| 50 | 0.850 |
| 100 | 0.898 |
| 500 | 0.822 |
| 1000 | 0.818 |
| 2000 | 0.884 |
| 5000 | 0.885 |
| 10000 | 0.982 |

![Latency vs Input Length](latency_plot.png?v=2)

At small input sizes (10-2000 tokens), latency stays relatively flat at ~0.82-0.90s because the 64-token output dominates. But with larger inputs, latency increases noticeably. At 10,000 tokens, latency reaches 0.982s, which is an increase from baseline. This shows that input processing does have an effect, especially at larger scales. 

## Task 2: Throughput vs Concurrency

Each concurrency level had N workers each sending 10 requests. Input fixed at 100 tokens.

| Concurrency | Total Requests | Total Time (s) | Throughput (req/s) |
|---|---|---|---|
| 1 | 10 | 9.04 | 1.11 |
| 2 | 20 | 9.52 | 2.10 |
| 4 | 40 | 8.86 | 4.51 |
| 8 | 80 | 9.03 | 8.86 |
| 16 | 160 | 10.39 | 15.40 |
| 32 | 320 | 11.39 | 28.09 |

![Throughput vs Concurrency](throughput_plot.png?v=2)

Throughput goes up almost linearly with concurrency. The server seems to handle parallel requests well since the total time barely increases even with more concurrent workers. At 32 workers it still hasn't really plateaued so the server can probably handle even more.

## Development Workflow

I used Claude Code to help code the testing function.
After running the initial tests with input lengths up to 2000 tokens, I analyzed the results and noticed the latency curve appeared flat. This prompted me to expand the test range to include larger inputs (5000 and 10000 tokens) to better understand how input size affects performance at scale. 
 