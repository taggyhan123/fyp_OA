import os
import time
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
import matplotlib.pyplot as plt
import numpy as np

# API config
BASE_URL = "http://localhost:8000/v1"
API_KEY = os.environ.get("LLM_API_KEY")
MODEL = "Qwen/Qwen3-4B-Instruct-2507"
MAX_OUTPUT_TOKENS = 64

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


def generate_prompt(num_tokens):
    base = "the quick brown fox jumps over the lazy dog "
    words_needed = int(num_tokens / 1.3)
    prompt = (base * (words_needed // len(base.split()) + 1))
    return prompt[:int(num_tokens * 4)]  


def call_api(prompt):
    start = time.time()
    try:
        client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=MAX_OUTPUT_TOKENS,
        )
        return time.time() - start
    except Exception as e:
        print(f"Error: {e}")
        return None


def benchmark_latency():
    """Task 1: measure avg latency for different input lengths."""

    input_lengths = [10, 50, 100, 500, 1000, 2000, 5000, 10000]
    latencies = []

    for length in input_lengths:
        print(f"\nInput length: {length} tokens")
        prompt = generate_prompt(length)

        times = []
        for i in range(10):
            lat = call_api(prompt)
            if lat is not None:
                times.append(lat)
                print(f"  [{i+1}/10] {lat:.3f}s")

        avg = np.mean(times) if times else 0
        latencies.append(avg)
        print(f"  -> avg: {avg:.3f}s")

    return input_lengths, latencies


def benchmark_throughput():
    """Task 2: measure throughput at different concurrency levels."""
    print("\n--- Task 2: Throughput vs Concurrency ---")

    concurrency_levels = [1, 2, 4, 8, 16, 32]
    throughputs = []
    fixed_prompt = generate_prompt(100)

    for conc in concurrency_levels:
        print(f"\nConcurrency: {conc}")

        def worker():
            for _ in range(10):
                call_api(fixed_prompt)

        start = time.time()
        with ThreadPoolExecutor(max_workers=conc) as pool:
            futures = [pool.submit(worker) for _ in range(conc)]
            for f in futures:
                f.result()

        elapsed = time.time() - start
        total_reqs = conc * 10
        tp = total_reqs / elapsed
        throughputs.append(tp)
        print(f"  {total_reqs} reqs in {elapsed:.2f}s -> {tp:.2f} req/s")

    return concurrency_levels, throughputs


def save_plots(input_lengths, latencies, concurrency_levels, throughputs):
    # latency plotg
    plt.figure(figsize=(10, 6))
    plt.plot(input_lengths, latencies, marker='o', linewidth=2, markersize=8)
    plt.xlabel('Input Length (tokens)')
    plt.ylabel('Latency (seconds)')
    plt.title('Latency vs Input Length')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('latency_plot.png', dpi=150)
    plt.close()
    print("\nSaved latency_plot.png")

    # throughput plot
    plt.figure(figsize=(10, 6))
    plt.plot(concurrency_levels, throughputs, marker='s', linewidth=2, markersize=8, color='orange')
    plt.xlabel('Concurrency Level')
    plt.ylabel('Throughput (requests/sec)')
    plt.title('Throughput vs Concurrency')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('throughput_plot.png', dpi=150)
    plt.close()
    print("Saved throughput_plot.png")


if __name__ == "__main__":
    print(f"Endpoint: {BASE_URL}")
    print(f"Model: {MODEL}")

    input_lengths, latencies = benchmark_latency()
    concurrency_levels, throughputs = benchmark_throughput()
    save_plots(input_lengths, latencies, concurrency_levels, throughputs)

    print("\nDone!")
    print(f"  Latency range: {min(latencies):.3f}s - {max(latencies):.3f}s")
    print(f"  Throughput range: {min(throughputs):.2f} - {max(throughputs):.2f} req/s")
