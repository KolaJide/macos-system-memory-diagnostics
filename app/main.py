"""
Main entry point for the macOS system memory diagnostics application.
"""

import argparse
import logging
import time

from app.memory_collector import collect_memory_metrics
from app.diagnostics import (
    diagnose_fixed_threshold,
    diagnose_multi_metric,
    diagnose_sustained_condition,
)
from app.metrics_exporter import (
    start_metrics_server,
    update_metrics,
)


# Store recent samples for sustained-condition analysis.
memory_history = []


def configure_logging():
    """Configure application logging."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s: %(message)s",
    )


def run_diagnostics(metrics):
    """Run all three diagnostic methods."""

    global memory_history

    memory_history.append(metrics)

    # Keep only the most recent 10 samples.
    memory_history = memory_history[-10:]

    return {
        "fixed_threshold": diagnose_fixed_threshold(metrics),
        "multi_metric_correlation": diagnose_multi_metric(metrics),
        "sustained_condition": diagnose_sustained_condition(
            memory_history,
            required_samples=3,
        ),
    }


def run_application(interval, port):
    """Collect, analyse and export memory metrics repeatedly."""

    configure_logging()

    logging.info("Starting macOS memory diagnostics application.")

    try:
        start_metrics_server(port=port)
        logging.info(
            "Prometheus metrics available at http://127.0.0.1:%s",
            port,
        )

        while True:
            try:
                metrics = collect_memory_metrics()

                diagnostic_results = run_diagnostics(metrics)

                update_metrics(metrics, diagnostic_results)

                logging.info(
                    "Memory collection and diagnostics completed."
                )

                for method, result in diagnostic_results.items():
                    if result.get("warnings"):
                        logging.warning(
                            "%s: %s",
                            method,
                            "; ".join(result["warnings"]),
                        )

            except Exception:
                logging.exception(
                    "An error occurred during the monitoring cycle."
                )

            time.sleep(interval)

    except KeyboardInterrupt:
        logging.info("Memory diagnostics application stopped.")


def main():
    """Parse command-line options and start the application."""

    parser = argparse.ArgumentParser(
        description="macOS system memory diagnostics application"
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=15,
        help="Collection interval in seconds (default: 15)",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=9108,
        help="Prometheus metrics port (default: 9108)",
    )

    args = parser.parse_args()

    if args.interval < 1:
        parser.error("Interval must be at least 1 second.")

    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535.")

    run_application(args.interval, args.port)


if __name__ == "__main__":
    main()



