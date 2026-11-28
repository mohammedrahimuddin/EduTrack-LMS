
import asyncio
import aiohttp
import time
import json
import statistics
from pathlib import Path


API_URL = "http://127.0.0.1:8000/predict"
TOTAL_REQUESTS = 50
CONCURRENCY = 50

PAYLOAD = {
    "lessons_completed": 15,
    "avg_time_per_lesson_mins": 20,
    "quiz_attempts": 3,
    "streak_days": 5,
}


async def send_request(session, semaphore, results):
    async with semaphore:
        start = time.perf_counter()

        try:
            async with session.post(
                API_URL,
                json=PAYLOAD
            ) as response:
                await response.json()
                elapsed = (time.perf_counter() - start) * 1000

                results.append({
                    "status": response.status,
                    "latency_ms": elapsed,
                })

        except Exception as exc:
            elapsed = (time.perf_counter() - start) * 1000

            results.append({
                "status": "error",
                "latency_ms": elapsed,
                "error": str(exc),
            })


async def main():
    semaphore = asyncio.Semaphore(CONCURRENCY)
    results = []

    timeout = aiohttp.ClientTimeout(total=30)

    start_time = time.perf_counter()

    async with aiohttp.ClientSession(timeout=timeout) as session:
        tasks = [
            send_request(session, semaphore, results)
            for _ in range(TOTAL_REQUESTS)
        ]

        await asyncio.gather(*tasks)

    total_time = time.perf_counter() - start_time

    successful = [
        item for item in results
        if item["status"] == 200
    ]

    failed = len(results) - len(successful)

    latencies = [
        item["latency_ms"] for item in successful
    ]

    if latencies:
        sorted_latencies = sorted(latencies)

        metrics = {
            "total_requests": TOTAL_REQUESTS,
            "concurrent_requests": CONCURRENCY,
            "successful_requests": len(successful),
            "failed_requests": failed,
            "total_duration_seconds": round(total_time, 4),
            "average_latency_ms": round(
                statistics.mean(latencies), 2
            ),
            "median_latency_ms": round(
                statistics.median(latencies), 2
            ),
            "p95_latency_ms": round(
                sorted_latencies[
                    max(0, int(0.95 * len(sorted_latencies)) - 1)
                ], 2
            ),
            "min_latency_ms": round(min(latencies), 2),
            "max_latency_ms": round(max(latencies), 2),
            "throughput_requests_per_second": round(
                len(successful) / total_time, 2
            ),
        }
    else:
        metrics = {
            "total_requests": TOTAL_REQUESTS,
            "concurrent_requests": CONCURRENCY,
            "successful_requests": 0,
            "failed_requests": failed,
            "total_duration_seconds": round(total_time, 4),
        }

    output_path = (
        Path(__file__).resolve().parents[1]
        / "artifacts"
        / "load_test_results.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )

    print("\nLOAD TEST RESULTS")
    print("-" * 40)
    print(json.dumps(metrics, indent=2))
    print("\nResults saved:", output_path)


if __name__ == "__main__":
    asyncio.run(main())
