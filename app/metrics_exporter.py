"""
Prometheus metrics exporter for macOS memory diagnostics.

Exports native memory measurements and diagnostic results
through a local HTTP metrics endpoint.
"""

from prometheus_client import Gauge, start_http_server


# --------------------------------------------------
# Native macOS memory metrics
# --------------------------------------------------

physical_memory = Gauge(
    "macos_physical_memory_bytes",
    "Total physical memory in bytes."
)

page_size = Gauge(
    "macos_vm_page_size_bytes",
    "Virtual memory page size in bytes."
)

swap_total = Gauge(
    "macos_swap_total_bytes",
    "Total swap capacity in bytes."
)

swap_used = Gauge(
    "macos_swap_used_bytes",
    "Currently used swap space in bytes."
)

swap_free = Gauge(
    "macos_swap_free_bytes",
    "Currently free swap space in bytes."
)

kernel_pressure = Gauge(
    "macos_kernel_pressure_level",
    "Raw macOS kernel memory pressure value."
)


# --------------------------------------------------
# VM statistics
# --------------------------------------------------

vm_pages = Gauge(
    "macos_vm_pages",
    "Number of pages in a macOS VM statistic.",
    ["page_type"]
)

vm_events = Gauge(
    "macos_vm_cumulative_event_value",
    "Raw cumulative value reported by vm_stat.",
    ["event"]
)

PAGE_STATISTICS = [
    "Pages free",
    "Pages active",
    "Pages inactive",
    "Pages speculative",
    "Pages throttled",
    "Pages wired down",
    "Pages purgeable",
    "File-backed pages",
    "Anonymous pages",
    "Pages stored in compressor",
    "Pages occupied by compressor",
]

EVENT_STATISTICS = [
    "Translation faults",
    "Pages copy-on-write",
    "Pages zero filled",
    "Pages reactivated",
    "Pages purged",
    "Decompressions",
    "Compressions",
    "Pageins",
    "Pageouts",
    "Swapins",
    "Swapouts",
]


# --------------------------------------------------
# Diagnostic result metrics
# --------------------------------------------------

diagnostic_warning = Gauge(
    "macos_memory_diagnostic_warning",
    "Whether a diagnostic method reported a warning (1=yes, 0=no).",
    ["method"]
)

compressed_percentage = Gauge(
    "macos_memory_compressed_percentage",
    "Compressed memory percentage calculated by a diagnostic method.",
    ["method"]
)

swap_percentage = Gauge(
    "macos_memory_swap_usage_percentage",
    "Swap utilisation percentage calculated by a diagnostic method.",
    ["method"]
)

sustained_detected = Gauge(
    "macos_memory_sustained_condition_detected",
    "Whether sustained memory conditions were detected."
)

sustained_samples = Gauge(
    "macos_memory_sustained_qualifying_samples",
    "Number of qualifying samples in the sustained-condition check."
)


# --------------------------------------------------
# Update metrics
# --------------------------------------------------

def set_gauge(gauge, value):
    """Set a gauge to a numeric value or NaN if unavailable."""

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        gauge.set(value)
    else:
        gauge.set(float("nan"))


def update_metrics(metrics, diagnostic_results=None):
    """
    Update Prometheus metrics from native measurements
    and diagnostic results.
    """

    if not isinstance(metrics, dict):
        raise ValueError("metrics must be a dictionary")

    diagnostic_results = diagnostic_results or {}

    # Physical memory and page size.
    set_gauge(
        physical_memory,
        metrics.get("physical_memory_bytes")
    )

    set_gauge(
        page_size,
        metrics.get("page_size_bytes")
    )

    # Swap measurements.
    swap = metrics.get("swap")

    if isinstance(swap, dict):
        set_gauge(swap_total, swap.get("total_bytes"))
        set_gauge(swap_used, swap.get("used_bytes"))
        set_gauge(swap_free, swap.get("free_bytes"))
    else:
        set_gauge(swap_total, None)
        set_gauge(swap_used, None)
        set_gauge(swap_free, None)

    # Raw kernel pressure value.
    set_gauge(
        kernel_pressure,
        metrics.get("kernel_pressure_level")
    )

    # Reset known VM statistics to unavailable before updating.
    for name in PAGE_STATISTICS:
        vm_pages.labels(page_type=name).set(float("nan"))

    for name in EVENT_STATISTICS:
        vm_events.labels(event=name).set(float("nan"))

    vm_statistics = metrics.get("vm_statistics", {})

    if isinstance(vm_statistics, dict):

        for name in PAGE_STATISTICS:
            value = vm_statistics.get(name)

            if value is not None:
                set_gauge(
                    vm_pages.labels(page_type=name),
                    value
                )

        for name in EVENT_STATISTICS:
            value = vm_statistics.get(name)

            if value is not None:
                set_gauge(
                    vm_events.labels(event=name),
                    value
                )

    # Diagnostic results.
    methods = [
        "fixed_threshold",
        "multi_metric_correlation",
        "sustained_condition",
    ]

    for method in methods:
        result = diagnostic_results.get(method, {})

        warnings = result.get("warnings", [])

        diagnostic_warning.labels(method=method).set(
            1 if warnings else 0
        )

        indicators = result.get("indicators", {})

        set_gauge(
            compressed_percentage.labels(method=method),
            indicators.get("compressed_memory_percentage")
        )

        set_gauge(
            swap_percentage.labels(method=method),
            indicators.get("swap_usage_percentage")
        )

    # Sustained-condition results.
    sustained_result = diagnostic_results.get(
        "sustained_condition",
        {}
    )

    sustained_indicators = sustained_result.get(
        "indicators",
        {}
    )

    sustained_value = sustained_indicators.get(
        "sustained_condition_detected"
    )

    if isinstance(sustained_value, bool):
        sustained_detected.set(1 if sustained_value else 0)
    else:
        set_gauge(sustained_detected, sustained_value)

    set_gauge(
        sustained_samples,
        sustained_indicators.get(
            "qualifying_samples"
        )
    )


# --------------------------------------------------
# Start HTTP metrics endpoint
# --------------------------------------------------

def start_metrics_server(port=9108):
    """
    Start the Prometheus metrics endpoint on localhost.
    """

    return start_http_server(
        port=port,
        addr="127.0.0.1"
    )

