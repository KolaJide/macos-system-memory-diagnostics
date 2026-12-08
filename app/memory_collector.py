
"""
Native macOS memory metrics collector.

Collects memory statistics using macOS command-line utilities.
Designed for Apple Silicon and Intel macOS systems.
"""

import platform
import re
import subprocess
from datetime import datetime, timezone


def run_command(command):
    """Run a system command and return its output safely."""
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5,
            check=True
        )
        return result.stdout.strip()
    except (
        subprocess.SubprocessError,
        FileNotFoundError,
        OSError
    ):
        return None


def get_physical_memory():
    """Return installed physical memory in bytes."""
    output = run_command(["sysctl", "-n", "hw.memsize"])

    if output is None:
        return None

    try:
        return int(output)
    except ValueError:
        return None


def get_vm_page_size():
    """Read the VM page size from vm_stat output."""
    output = run_command(["vm_stat"])

    if output is None:
        return None

    match = re.search(r"page size of (\d+) bytes", output)

    if not match:
        return None

    return int(match.group(1))


def get_vm_statistics():
    """Collect and parse page statistics from vm_stat."""
    output = run_command(["vm_stat"])

    if output is None:
        return {}

    statistics = {}

    for line in output.splitlines():
        match = re.match(r"([^:]+):\s+([\d,]+)\.?", line)

        if match:
            name = match.group(1).strip().strip('"')
            value = int(match.group(2).replace(",", ""))
            statistics[name] = value

    return statistics


def get_swap_usage():
    """Return total, used and free swap in bytes."""
    output = run_command(["sysctl", "vm.swapusage"])

    if output is None:
        return None

    match = re.search(
        r"total = ([\d.]+)M\s+used = ([\d.]+)M\s+free = ([\d.]+)M",
        output
    )

    if not match:
        return None

    total, used, free = map(float, match.groups())

    return {
        "total_bytes": int(total * 1024 * 1024),
        "used_bytes": int(used * 1024 * 1024),
        "free_bytes": int(free * 1024 * 1024)
    }


def get_kernel_pressure_level():
    """Return the raw kernel memory-pressure value if available."""
    output = run_command([
        "sysctl",
        "-n",
        "kern.memorystatus_vm_pressure_level"
    ])

    if output is None:
        return None

    try:
        return int(output)
    except ValueError:
        return None


def collect_memory_metrics():
    """Collect all available native macOS memory measurements."""
    page_size = get_vm_page_size()
    vm_statistics = get_vm_statistics()

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "physical_memory_bytes": get_physical_memory(),
        "page_size_bytes": page_size,
        "vm_statistics": vm_statistics,
        "swap": get_swap_usage(),
        "kernel_pressure_level": get_kernel_pressure_level()
    }


if __name__ == "__main__":
    import json

    metrics = collect_memory_metrics()

    print(json.dumps(metrics, indent=4))
