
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
        "Pages occupied by compressor"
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
        "Pages occupied by compressor"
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

def diagnose_sustained_condition(history, required_samples=3):
    """
    Detect memory conditions that persist across consecutive samples.

    Both compressed memory and swap utilisation must exceed
    their experimental thresholds in every required sample.

    History must be ordered from oldest to newest.
    """

    if (
        not isinstance(required_samples, int)
        or isinstance(required_samples, bool)
        or required_samples < 1
    ):
        raise ValueError("required_samples must be a positive integer")

    if not isinstance(history, (list, tuple)):
        history = []

    # Only evaluate the most recent required number of samples.
    samples = history[-required_samples:]

    sample_conditions = []

    for metrics in samples:

        if not isinstance(metrics, dict):
            sample_conditions.append(False)
            continue

        vm_statistics = metrics.get("vm_statistics", {})
        swap = metrics.get("swap")

        if not isinstance(vm_statistics, dict):
            vm_statistics = {}

        if not isinstance(swap, dict):
            swap = {}

        physical_memory = metrics.get("physical_memory_bytes")
        page_size = metrics.get("page_size_bytes")

        compressed_pages = vm_statistics.get(
            "Pages occupied by compressor"
        )

        compressed_high = False
        swap_high = False

        # Check compressed memory.
        if (
            isinstance(physical_memory, (int, float))
            and isinstance(page_size, (int, float))
            and isinstance(compressed_pages, (int, float))
            and physical_memory > 0
            and page_size > 0
            and compressed_pages >= 0
        ):
            compressed_percentage = (
                compressed_pages * page_size / physical_memory
            ) * 100

            compressed_high = compressed_percentage >= 20

        # Check swap utilisation.
        total_bytes = swap.get("total_bytes")
        used_bytes = swap.get("used_bytes")

        if (
            isinstance(total_bytes, (int, float))
            and isinstance(used_bytes, (int, float))
            and total_bytes > 0
            and used_bytes >= 0
        ):
            swap_percentage = (used_bytes / total_bytes) * 100
            swap_high = swap_percentage >= 90

        # Both conditions must be true in this sample.
        sample_conditions.append(
            compressed_high and swap_high
        )

    # Calculate percentages for the most recent sample.
    latest_compressed_percentage = None
    latest_swap_percentage = None

    if samples and isinstance(samples[-1], dict):
        latest_metrics = samples[-1]
        latest_vm = latest_metrics.get("vm_statistics", {})
        latest_swap = latest_metrics.get("swap", {})

        if not isinstance(latest_vm, dict):
            latest_vm = {}

        if not isinstance(latest_swap, dict):
            latest_swap = {}

        physical_memory = latest_metrics.get(
            "physical_memory_bytes"
        )
        page_size = latest_metrics.get("page_size_bytes")
        compressed_pages = latest_vm.get(
            "Pages occupied by compressor"
        )

        if (
            isinstance(physical_memory, (int, float))
            and isinstance(page_size, (int, float))
            and isinstance(compressed_pages, (int, float))
            and physical_memory > 0
            and page_size > 0
            and compressed_pages >= 0
        ):
            latest_compressed_percentage = (
                compressed_pages * page_size / physical_memory
            ) * 100

        total_bytes = latest_swap.get("total_bytes")
        used_bytes = latest_swap.get("used_bytes")

        if (
            isinstance(total_bytes, (int, float))
            and isinstance(used_bytes, (int, float))
            and total_bytes > 0
            and used_bytes >= 0
        ):
            latest_swap_percentage = (
                used_bytes / total_bytes
            ) * 100

    qualifying_samples = sum(sample_conditions)

    sustained = (
        len(samples) == required_samples
        and len(history) >= required_samples
        and all(sample_conditions)
    )

    warnings = []

    if sustained:
        warnings.append(
            "Sustained memory pressure indicators detected"
        )

    return {
        "method": "sustained_condition",
        "warnings": warnings,
        "indicators": {
            "required_samples": required_samples,
            "evaluated_samples": len(samples),
            "qualifying_samples": qualifying_samples,
            "sample_conditions": sample_conditions,
            "sustained_condition_detected": sustained,
            "compressed_memory_percentage": latest_compressed_percentage,
            "swap_usage_percentage": latest_swap_percentage
        }
    }

