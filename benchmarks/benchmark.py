
import argparse
import csv
import os
import time
import psutil
import urllib.request
from datetime import datetime


METRICS_URL = "http://127.0.0.1:9108/metrics"


def find_application():
    """Find the running macOS memory diagnostics application."""

    matches = []

    for process in psutil.process_iter(["pid", "cmdline"]):
        try:
            command = " ".join(process.info["cmdline"] or [])

            if "app.main" in command:
                if process.pid != os.getpid():
                    matches.append(process)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if len(matches) == 0:
        raise RuntimeError(
            "Diagnostics application not found. "
            "Start it using: python -m app.main --interval 15"
        )

    if len(matches) > 1:
        raise RuntimeError(
            "Multiple diagnostics processes found. "
            "Please ensure only one is running."
        )

    return matches[0]


def measure_endpoint_latency():
    """Measure the Prometheus metrics endpoint response time."""

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(
            METRICS_URL, timeout=5
        ) as response:
            response.read()

        return round(
            (time.perf_counter() - start) * 1000, 2
        )

    except Exception:
        return None


def run_benchmark(duration, interval):
    """Monitor application CPU, memory and endpoint latency."""

    process = find_application()

    print("Benchmark started.")
    print("Application PID:", process.pid)
    print("Duration:", duration, "seconds")
    print("Sampling interval:", interval, "seconds")

    process.cpu_percent(interval=None)

    results = []
    start_time = time.monotonic()

    while time.monotonic() - start_time < duration:

        sample_start = time.monotonic()

        try:
            cpu = process.cpu_percent(interval=None)

            memory_mb = (
                process.memory_info().rss / (1024 * 1024)
            )

            latency = measure_endpoint_latency()

            elapsed = time.monotonic() - start_time

            results.append({
                "elapsed_seconds": round(elapsed, 2),
                "cpu_percent": cpu,
                "memory_mb": round(memory_mb, 2),
                "endpoint_latency_ms": latency
            })

            print(
                f"Time: {elapsed:.1f}s | "
                f"CPU: {cpu:.2f}% | "
                f"Memory: {memory_mb:.2f} MB | "
                f"Endpoint: {latency} ms"
            )

        except psutil.NoSuchProcess:
            print("Application stopped during benchmark.")
            break

        remaining = interval - (
            time.monotonic() - sample_start
        )

        if remaining > 0:
            time.sleep(remaining)

    if not results:
        raise RuntimeError("No benchmark measurements collected.")

    os.makedirs("benchmarks/results", exist_ok=True)

    filename = (
        "benchmarks/results/benchmark_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".csv"
    )

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    average_cpu = sum(
        row["cpu_percent"] for row in results
    ) / len(results)

    average_memory = sum(
        row["memory_mb"] for row in results
    ) / len(results)

    average_latency_values = [
        row["endpoint_latency_ms"]
        for row in results
        if row["endpoint_latency_ms"] is not None
    ]

    average_latency = (
        sum(average_latency_values) /
        len(average_latency_values)
        if average_latency_values else None
    )

    print("\nBENCHMARK SUMMARY")
    print("-----------------")
    print("Samples collected:", len(results))
    print(f"Average CPU usage: {average_cpu:.2f}%")
    print(f"Average memory usage: {average_memory:.2f} MB")

    if average_latency is not None:
        print(
            f"Average endpoint latency: "
            f"{average_latency:.2f} ms"
        )
    else:
        print("Endpoint latency: unavailable")

    print("Results saved to:", filename)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Benchmark macOS memory diagnostics application"
    )

    parser.add_argument(
        "--duration",
        type=int,
        default=120,
        help="Benchmark duration in seconds"
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=2,
        help="Sampling interval in seconds"
    )

    args = parser.parse_args()

    if args.duration <= 0 or args.interval <= 0:
        parser.error("Duration and interval must be positive.")

    run_benchmark(args.duration, args.interval)

