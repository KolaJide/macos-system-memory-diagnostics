import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.diagnostics import (
    diagnose_fixed_threshold,
    diagnose_multi_metric,
    diagnose_sustained_condition,
)

SAMPLE_INTERVAL_SECONDS = 15
OUTPUT_FILE = Path("experiments/results/diagnostic-evaluation.csv")

PHYSICAL_MEMORY = 8 * 1024 ** 3
PAGE_SIZE = 16 * 1024
SWAP_TOTAL = 10 * 1024 ** 3


def make_sample(compressed_percentage, swap_percentage):
    compressed_bytes = PHYSICAL_MEMORY * compressed_percentage / 100
    occupied_pages = int(compressed_bytes / PAGE_SIZE)

    return {
        "physical_memory_bytes": PHYSICAL_MEMORY,
        "page_size_bytes": PAGE_SIZE,
        "vm_statistics": {
            "Pages occupied by compressor": occupied_pages
        },
        "swap": {
            "total_bytes": SWAP_TOTAL,
            "used_bytes": int(SWAP_TOTAL * swap_percentage / 100),
        },
    }


def build_scenarios():
    return {
        "normal": {
            "expected_condition": "normal",
            "samples": [
                make_sample(10, 50),
                make_sample(11, 52),
                make_sample(12, 55),
            ],
        },
        "compressor_only": {
            "expected_condition": "single_signal",
            "samples": [
                make_sample(25, 60),
                make_sample(25, 60),
                make_sample(25, 60),
            ],
        },
        "swap_only": {
            "expected_condition": "single_signal",
            "samples": [
                make_sample(10, 95),
                make_sample(10, 95),
                make_sample(10, 95),
            ],
        },
        "transient_spike": {
            "expected_condition": "transient",
            "samples": [
                make_sample(25, 95),
                make_sample(10, 55),
                make_sample(10, 55),
            ],
        },
        "sustained_condition": {
            "expected_condition": "sustained",
            "samples": [
                make_sample(25, 95),
                make_sample(25, 95),
                make_sample(25, 95),
            ],
        },
    }


def evaluate():
    scenarios = build_scenarios()
    rows = []

    for scenario_name, scenario in scenarios.items():
        history = []

        for sample_number, sample in enumerate(scenario["samples"], start=1):
            elapsed_seconds = (sample_number - 1) * SAMPLE_INTERVAL_SECONDS

            sample["timestamp"] = (
                1000000000 + elapsed_seconds
            )

            history.append(sample)

            results = {
                "fixed_threshold": diagnose_fixed_threshold(sample),
                "multi_metric": diagnose_multi_metric(sample),
                "sustained_condition": diagnose_sustained_condition(history),
            }

            for method, result in results.items():
                rows.append({
                    "scenario": scenario_name,
                    "expected_condition": scenario["expected_condition"],
                    "sample_number": sample_number,
                    "elapsed_seconds": elapsed_seconds,
                    "method": method,
                    "warning": bool(result.get("warnings", [])),
                })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", newline="") as csv_file:
        fieldnames = [
            "scenario",
            "expected_condition",
            "sample_number",
            "elapsed_seconds",
            "method",
            "warning",
        ]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print("Diagnostic experiment completed.")
    print("Scenarios:", len(scenarios))
    print("Samples evaluated:", len(rows))
    print("CSV saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    evaluate()
