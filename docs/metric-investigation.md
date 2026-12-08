
# Native macOS Memory Metrics Investigation

## 1. Test Environment

- Architecture: Apple Silicon (arm64)
- Physical memory: 8 GiB
- Physical memory in bytes: 8589934592
- VM page size: 16384 bytes (16 KiB)

## 2. Native Data Sources

| Command | Measurement |
|---|---|
| uname -m | Processor architecture |
| sysctl -n hw.memsize | Physical memory |
| vm_stat | Virtual memory page statistics |
| memory_pressure | Memory pressure-related statistics |
| sysctl vm.swapusage | Swap capacity and usage |
| sysctl kern.memorystatus_vm_pressure_level | Raw kernel pressure-level value |

## 3. Initial Measurements

- Free pages: 4512
- Active pages: 71810
- Inactive pages: 67147
- Wired pages: 156580
- Pages stored in compressor: 410315
- Pages occupied by compressor: 184015
- Initial swap used: 9327.31 MiB
- Initial swap free: 912.69 MiB
- Free percentage reported by memory_pressure: 26%
- Kernel pressure-level value: 2

## 4. Subsequent Measurements

- Kernel pressure-level value: 2
- Subsequent swap used: 9668.94 MiB
- Subsequent swap free: 571.06 MiB
- Swap usage increase: 341.63 MiB

## 5. Activity Monitor Validation

- Memory Pressure graph colour: Yellow
- Interpretation: Increased memory pressure.
- Swap usage increased between observations.
- Further repeated measurements are needed to confirm sustained pressure.

## 6. Initial Technical Findings

1. macOS provides native memory statistics through vm_stat.
2. VM page size must be detected rather than hardcoded.
3. Swap usage can change over time and should be monitored.
4. High swap usage alone does not establish current memory pressure.
5. Kernel pressure-level values require platform-specific interpretation.
6. Repeated measurements are necessary to identify memory activity trends.

## 7. Outstanding Investigation

- Verify kernel pressure-level interpretation for this macOS version.
- Validate memory_pressure output and available fields.
- Compare native command measurements with Python collector output.
- Investigate how memory pressure changes over time.

## 8. Design Decision

The initial collector will use native macOS commands as its primary
data sources. It will retain raw measurements, timestamps and units,
and handle unavailable metrics without crashing.
