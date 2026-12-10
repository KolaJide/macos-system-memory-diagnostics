# Performance Benchmark Results

## 1. Objective

Measure the resource overhead of the macOS memory diagnostics
application and the response time of its Prometheus metrics endpoint.

## 2. Test Environment

- Platform: Apple Silicon macOS
- Python version: 3.9
- Application: macOS System Memory Diagnostics
- Application collection interval: 15 seconds
- Benchmark sampling interval: 2 seconds
- Metrics endpoint: http://127.0.0.1:9108/metrics
- Monitoring infrastructure: Prometheus and Grafana running in Docker

## 3. Benchmark Results

Two preliminary benchmark runs were completed, each lasting
60 seconds and collecting 30 samples.

| Measurement | Run 1 | Run 2 |
|---|---:|---:|
| Average CPU usage (%) | 0.38 | 0.35 |
| Maximum CPU usage (%) | 1.00 | 1.10 |
| CPU 95th percentile (%) | 0.90 | 1.00 |
| Average memory (MB) | 7.54 | 8.02 |
| Maximum memory (MB) | 11.25 | 12.14 |
| Memory 95th percentile (MB) | 10.34 | 10.70 |
| Average endpoint latency (ms) | 11.11 | 10.97 |
| Maximum endpoint latency (ms) | 32.62 | 27.37 |
| Endpoint latency 95th percentile (ms) | 14.63 | 17.96 |
| Samples collected | 30 | 30 |

## 4. Initial Observations

- Average application CPU usage remained below 0.4% in both runs.
- Average application memory usage was approximately 8 MB.
- Average metrics endpoint response time was approximately 11 ms.
- Endpoint response times varied between samples.
- The two runs produced reasonably similar average measurements.

## 5. Limitations

- Only two 60-second benchmark runs have been completed.
- Measurements were collected under one operating condition.
- CPU and memory measurements represent the Python application
  process, not the complete Docker monitoring stack.
- Endpoint latency measures the local HTTP metrics response,
  not diagnostic computation time or memory-pressure detection time.
- These measurements do not establish diagnostic accuracy,
  false-positive rate or missed-detection rate.
- Further repeated tests and controlled workload experiments
  are required.

## 6. Preliminary Conclusion

The initial measurements indicate low resource consumption by
the diagnostics application under the tested conditions.

These results are preliminary and are not sufficient to establish
final performance acceptance. Further experiments will compare
collection intervals and diagnostic behaviour under controlled
conditions.

## 7. Raw Results

- benchmarks/results/benchmark_20261210_003012.csv
- benchmarks/results/benchmark_20261210_003635.csv
- benchmarks/results/benchmark_20261210_004232.csv
