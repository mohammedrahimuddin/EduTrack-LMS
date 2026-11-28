
# Week 9 – Integration and Testing Report

## 1. Objective

The objective of Week 9 was to integrate the trained student at-risk prediction model with the FastAPI serving layer, perform integration testing, conduct load testing with 50 concurrent requests, and document API performance.

## 2. Model and API Integration

The trained Random Forest classification model was integrated with the FastAPI application.

The API provides the following endpoints:

- GET /health – Checks API and model availability.
- POST /predict – Predicts whether a student is at risk.
- POST /retrain – Retrains the prediction model.

The prediction API accepts four input features:

- lessons_completed
- avg_time_per_lesson_mins
- quiz_attempts
- streak_days

The API returns the prediction, risk label, and risk probability.

## 3. Integration Testing

Integration tests were implemented using Pytest and FastAPI TestClient.

Test cases included:

1. Health endpoint verification.
2. Prediction endpoint verification.
3. Invalid input validation.
4. Model training verification.
5. Prediction output validation.
6. Prediction probability validation.

### Test Results

- Total tests: 6
- Passed: 6
- Failed: 0
- Execution time: 5.92 seconds

All six tests passed successfully.

One Starlette deprecation warning related to the use of httpx with TestClient was observed. It did not affect test execution.

## 4. Load Testing

Load testing was performed using an asynchronous Python script with aiohttp.

The test simulated 50 concurrent requests to the prediction endpoint.

### Initial Performance (Before Optimization)

- Total requests: 50
- Concurrent requests: 50
- Successful requests: 50
- Failed requests: 0
- Total duration: 13.5875 seconds
- Average latency: 11971.09 ms
- Median latency: 12599.95 ms
- P95 latency: 13506.12 ms
- Minimum latency: 8516.3 ms
- Maximum latency: 13539.77 ms
- Throughput: 3.68 requests/second

## 5. API Performance Optimization

The API initially loaded the trained model from disk for every prediction request.

To reduce repeated model loading, an in-memory caching mechanism was implemented using Python's functools.lru_cache decorator.

Additional improvements included:

- Using a Pandas DataFrame with explicit feature names.
- Clearing the cached model after successful retraining.
- Improving prediction error handling.

## 6. Optimized Performance Results

After implementing model caching, the same 50-concurrent-request load test was performed again.

- Total requests: 50
- Concurrent requests: 50
- Successful requests: 50
- Failed requests: 0
- Total duration: 6.1939 seconds
- Average latency: 5296.81 ms
- Median latency: 5244.48 ms
- P95 latency: 6135.34 ms
- Minimum latency: 4224.03 ms
- Maximum latency: 6143.93 ms
- Throughput: 8.07 requests/second

## 7. Performance Comparison

| Metric | Before | After |
|---|---:|---:|
| Successful Requests | 50 | 50 |
| Failed Requests | 0 | 0 |
| Average Latency | 11971.09 ms | 5296.81 ms |
| Median Latency | 12599.95 ms | 5244.48 ms |
| P95 Latency | 13506.12 ms | 6135.34 ms |
| Throughput | 3.68 req/s | 8.07 req/s |

Average latency decreased by approximately 55.8%, while throughput increased by approximately 2.19 times.

## 8. Conclusion

The trained Random Forest model was successfully integrated with the FastAPI serving layer.

All six automated tests passed, and the load test successfully processed 50 concurrent requests without failures.

Model caching reduced average prediction latency and improved throughput in the local development benchmark.

These results demonstrate successful integration, functional testing, and initial API performance optimization.

## 9. Limitations

- Performance measurements were collected in a local Windows development environment.
- Results may vary with hardware, system load, and deployment configuration.
- The benchmark does not represent a production-scale performance guarantee.
- Additional testing is required under sustained and larger workloads.
