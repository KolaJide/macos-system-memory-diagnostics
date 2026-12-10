import csv
from collections import defaultdict
from pathlib import Path

INPUT_FILE = Path("experiments/results/diagnostic-evaluation.csv")

results = defaultdict(list)

with INPUT_FILE.open(newline="") as csv_file:
    reader = csv.DictReader(csv_file)

    for row in reader:
        results[(row["scenario"], row["method"])].append(row)

print("DIAGNOSTIC EXPERIMENT SUMMARY")
print("=" * 65)

for scenario in [
    "normal",
    "compressor_only",
    "swap_only",
    "transient_spike",
    "sustained_condition",
]:
    print("\nScenario:", scenario)

    for method in [
        "fixed_threshold",
        "multi_metric",
        "sustained_condition",
    ]:
        rows = results[(scenario, method)]
        alert_rows = [
            row for row in rows
            if row["warning"].strip().lower() == "true"
        ]

        if alert_rows:
            first_alert = alert_rows[0]
            alert_text = (
                "YES — first alert at "
                + first_alert["elapsed_seconds"]
                + " seconds"
            )
        else:
            alert_text = "NO"

        print(f"  {method:22} {alert_text}")

print("\nNote: Results describe simulated scenarios, not real-world accuracy.")
