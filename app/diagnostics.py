
"""
Memory diagnostic engine.

Provides an initial fixed-threshold diagnostic method
for investigating macOS memory pressure.
"""


def diagnose_fixed_threshold(metrics):
    """
    Evaluate memory measurements using fixed thresholds.

    This is an initial experimental diagnostic method.
    Thresholds will be calibrated through controlled tests.
    """

    warnings = []
    indicators = {}

    vm_statistics = metrics.get("vm_statistics", {})
    swap = metrics.get("swap")

    # Calculate the proportion of physical memory occupied
    # by pages stored in the memory compressor.
    physical_memory = metrics.get("physical_memory_bytes")
    page_size = metrics.get("page_size_bytes")

    compressed_pages = vm_statistics.get(
        "Pages stored in compressor"
    )

    if (
        physical_memory
        and page_size
        and compressed_pages is not None
        and physical_memory > 0
    ):
        compressed_bytes = compressed_pages * page_size

        compressed_percentage = (
            compressed_bytes / physical_memory
        ) * 100

        indicators["compressed_memory_percentage"] = (
            round(compressed_percentage, 2)
        )

        if compressed_percentage >= 20:
            warnings.append(
                "High compressed memory percentage"
            )

    # Calculate swap utilisation.
    if swap and swap.get("total_bytes", 0) > 0:
        swap_percentage = (
            swap["used_bytes"] / swap["total_bytes"]
        ) * 100

        indicators["swap_usage_percentage"] = (
            round(swap_percentage, 2)
        )

        if swap_percentage >= 90:
            warnings.append(
                "High swap utilisation"
            )

    # Record the kernel pressure value without assuming
    # an undocumented mapping to pressure categories.
    kernel_pressure = metrics.get("kernel_pressure_level")

    indicators["kernel_pressure_level"] = kernel_pressure

    return {
        "method": "fixed_threshold",
        "warnings": warnings,
        "indicators": indicators
    }

def diagnose_multi_metric(metrics):
    """
    Evaluate memory conditions using multiple correlated signals.

    This experimental method reports a warning only when both
    compressed memory and swap utilisation exceed their thresholds.
    """

    indicators = {}
    signals = []

    vm_statistics = metrics.get("vm_statistics", {})
    swap = metrics.get("swap")

    physical_memory = metrics.get("physical_memory_bytes")
    page_size = metrics.get("page_size_bytes")

    compressed_pages = vm_statistics.get(
        "Pages stored in compressor"
    )

    # Check compressed memory percentage.
    if (
        physical_memory
        and page_size
        and physical_memory > 0
        and compressed_pages is not None
    ):
        compressed_percentage = (
            compressed_pages * page_size / physical_memory
        ) * 100

        indicators["compressed_memory_percentage"] = round(
            compressed_percentage, 2
        )

        compressed_high = compressed_percentage >= 20
        indicators["compressed_memory_high"] = compressed_high

        if compressed_high:
            signals.append("high_compressed_memory")

    # Check swap utilisation.
    if (
        swap
        and swap.get("total_bytes", 0) > 0
        and swap.get("used_bytes") is not None
    ):
        swap_percentage = (
            swap["used_bytes"] / swap["total_bytes"]
        ) * 100

        indicators["swap_usage_percentage"] = round(
            swap_percentage, 2
        )

        swap_high = swap_percentage >= 90
        indicators["swap_usage_high"] = swap_high

        if swap_high:
            signals.append("high_swap_utilisation")

    # Require both signals before reporting a warning.
    warnings = []

    if len(signals) == 2:
        warnings.append(
            "Multiple memory pressure indicators detected"
        )

    indicators["signals_detected"] = signals

    return {
        "method": "multi_metric_correlation",
        "warnings": warnings,
        "indicators": indicators
    }
