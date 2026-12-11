# Development and Performance Optimization of a System Memory Diagnostics Application

## 1. Project Overview

This project focuses on the development and performance optimization of a system memory diagnostics application for Apple Silicon macOS systems.

The application collects native macOS memory statistics, analyses memory conditions using multiple diagnostic algorithms, and exposes monitoring metrics through a Prometheus-compatible HTTP endpoint.

Prometheus is used to collect and store the exported metrics, while Grafana provides a visual dashboard for monitoring memory behaviour and diagnostic results.

The project investigates how different diagnostic approaches can identify potential memory pressure conditions while considering detection reliability and application performance.

## 2. Project Objectives

The main objectives are to:

- Investigate native macOS memory management and identify useful memory diagnostic metrics.
- Develop a Python-based memory collector using native macOS system utilities.
- Implement and compare fixed-threshold, multi-metric correlation, and sustained-condition diagnostic algorithms.
- Evaluate diagnostic behaviour using controlled simulated memory scenarios.
- Measure the application's CPU usage, memory consumption, and metrics endpoint response time.
- Integrate Prometheus and Grafana for monitoring and visualization.
- Evaluate the reliability, efficiency, and limitations of the resulting application.

## 3. System Architecture

The application follows a modular architecture consisting of four main components:

1. **Memory Collector:** Collects native macOS memory information using system utilities and Python libraries.

2. **Diagnostic Engine:** Analyses collected metrics using three diagnostic approaches:
   - Fixed-threshold detection.
   - Multi-metric correlation.
   - Sustained-condition detection.

3. **Metrics Exporter:** Exposes collected memory statistics and diagnostic results through an HTTP endpoint compatible with Prometheus.

4. **Monitoring and Visualization:** Prometheus scrapes and stores application metrics, while Grafana displays the information through a monitoring dashboard.

### Data Flow

```text
Apple Silicon macOS
        |
        v
Native Memory Collector
        |
        v
Diagnostic Engine
        |
        v
Metrics Exporter
        |
        v
Prometheus
        |
        v
Grafana Dashboard
```

## 4. Technologies and Tools

The project uses the following technologies:

| Technology | Purpose |
|---|---|
| Python 3.9 | Application development |
| psutil | Supplementary system and process monitoring |
| macOS system utilities | Native memory information collection |
| Prometheus | Metrics collection and storage |
| Grafana | Monitoring dashboard and visualisation |
| Docker Desktop | Containerised monitoring infrastructure |
| Git and GitHub | Version control and project management |
| Python unittest | Automated testing |

### Native macOS Data Sources

The memory collector uses the following system utilities:

- `vm_stat` — virtual memory statistics.
- `memory_pressure` — macOS memory pressure information.
- `sysctl vm.swapusage` — swap capacity and utilization.
- `sysctl -n hw.memsize` — physical memory capacity.
- `sysctl kern.memorystatus_vm_pressure_level` — raw kernel memory pressure value.

## 5. Diagnostic Algorithms

The application implements three diagnostic methods to evaluate potential memory pressure conditions.

### 5.1 Fixed-Threshold Detection

This method evaluates compressed memory and swap utilization independently.

The current experimental thresholds are:

- Compressed memory: 20% or higher.
- Swap utilization: 90% or higher.

A warning is generated when either threshold is exceeded.

### 5.2 Multi-Metric Correlation

This method evaluates compressed memory and swap utilization together.

A warning is generated only when both indicators exceed their configured thresholds:

- Compressed memory of 20% or higher.
- Swap utilization of 90% or higher.

This approach reduces warnings caused by isolated indicators.

### 5.3 Sustained-Condition Detection

This method evaluates whether both memory indicators remain above their thresholds across consecutive samples.

The current configuration requires:

- Three consecutive qualifying samples.
- A maximum permitted gap of 20 seconds between samples.
- Valid, chronological timestamps.

The algorithm is designed to distinguish persistent conditions from temporary spikes.

### 5.4 Diagnostic Comparison

The three methods provide different approaches to identifying potential memory pressure:

| Method | Detection approach |
|---|---|
| Fixed threshold | Either indicator exceeds its threshold |
| Multi-metric correlation | Both indicators exceed their thresholds |
| Sustained condition | Both indicators remain elevated across consecutive valid samples |

The thresholds used in this project are experimental settings and should not be interpreted as official Apple memory pressure limits.

## 6. Installation and Setup

### 6.1 Prerequisites

The following software is required:

- Apple Silicon Mac running macOS.
- Python 3.9 or later.
- Git.
- Docker Desktop.

### 6.2 Clone the Repository

```bash
git clone https://github.com/KolaJide/macos-system-memory-diagnostics.git

cd macos-system-memory-diagnostics
```

### 6.3 Create a Virtual Environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### 6.4 Install Dependencies

```bash
pip install -r requirements.txt
```

### 6.5 Start the Application

Run the application from the project root directory:

```bash
python -m app.main
```

The application collects memory metrics every 15 seconds by default and exposes them on port 9108.

Optional configuration:

```bash
python -m app.main --interval 15 --port 9108
```

To stop the application, press `Control + C`.

## 7. Prometheus and Grafana Setup

The project includes Docker Compose configuration for Prometheus and Grafana.

### 7.1 Start the Monitoring Services

From the project root directory, run:

```bash
docker compose up -d
```

### 7.2 Access Prometheus

Open:

http://localhost:9090

Check the application scrape target at:

http://localhost:9090/targets

The target should report an `UP` status when Prometheus is successfully collecting metrics.

### 7.3 Access Grafana

Open:

http://localhost:3000

Configure Prometheus as the Grafana data source using:

```text
http://prometheus:9090
```

The project dashboard is titled:

`macOS Memory Diagnostics`

It includes six panels covering diagnostic warnings, swap utilization, compressed memory, physical memory, sustained-condition detection, and qualifying samples.

### 7.4 Stop the Monitoring Services

To stop the containers, run:

```bash
docker compose down
```

This preserves named Docker volumes. To remove the monitoring data as well, use `docker compose down -v` only when you intentionally want to delete it.

## 8. Experimental Evaluation

### 8.1 Experimental Methodology

The diagnostic algorithms were evaluated using five simulated memory scenarios:

1. Normal memory conditions.
2. High compressed memory only.
3. High swap utilization only.
4. Transient memory pressure spike.
5. Sustained memory pressure condition.

The experiment evaluated 45 samples using a simulated sampling interval of 15 seconds.

Results were exported to:

`experiments/results/diagnostic-evaluation.csv`

### 8.2 Experimental Results

| Scenario | Fixed threshold | Multi-metric | Sustained condition |
|---|---|---|---|
| Normal | No alert | No alert | No alert |
| Compressor only | Alert | No alert | No alert |
| Swap only | Alert | No alert | No alert |
| Transient spike | Alert | Alert | No alert |
| Sustained condition | Alert | Alert | Alert at 30 seconds |

### 8.3 Interpretation

The fixed-threshold method detected individual high memory indicators but generated warnings for isolated conditions.

The multi-metric method required both indicators to exceed their thresholds, reducing warnings caused by isolated signals.

The sustained-condition method rejected the transient spike and detected the sustained simulated condition after three qualifying samples, corresponding to 30 seconds of simulated elapsed time.

These results demonstrate differences in algorithm behaviour under the defined simulated scenarios. They do not establish real-world diagnostic accuracy or measured false-positive rates.

## 9. Performance Evaluation

The application was benchmarked by monitoring its Python process and measuring metrics endpoint response times.

Two 60-second benchmark runs produced the following results:

| Measurement | Run 1 | Run 2 |
|---|---:|---:|
| Samples | 30 | 30 |
| Average CPU usage | 0.38% | 0.35% |
| Average memory usage (RSS) | 7.54 MB | 8.02 MB |
| Average endpoint response time | 11.11 ms | 10.97 ms |
| Maximum endpoint response time | 32.62 ms | 27.37 ms |

The measurements indicate low observed resource consumption during these short benchmark runs.

The benchmarks measured the Python application process and HTTP endpoint response time. They did not measure the resource consumption of the complete Docker monitoring stack or establish diagnostic accuracy under real memory pressure.

Detailed results are documented in:

- `docs/benchmark-results.md`
- `experiments/experiment-findings.md`

## 10. Limitations and Future Improvements

### 10.1 Limitations

The project has several limitations:

- **Experimental thresholds:** The compressed-memory and swap thresholds are configurable experimental values, not official Apple limits.
- **Simulated evaluation:** The diagnostic algorithms were evaluated using predefined simulated scenarios. These scenarios do not represent independently verified real-world conditions.
- **Hardware coverage:** Testing was conducted on one Apple Silicon Mac with 8 GB of physical memory. Results may differ on other hardware configurations.
- **Operating system compatibility:** The collector depends on macOS system utilities and output formats that may change between macOS versions.
- **Kernel pressure interpretation:** The application records the raw kernel memory pressure value but does not assign an unverified severity interpretation to it.
- **Benchmark scope:** Performance measurements were short tests under one operating condition. They do not establish performance across different workloads or hardware configurations.

### 10.2 Future Improvements

Potential future development includes:

- Testing on additional Apple Silicon hardware and memory configurations.
- Running longer performance benchmarks under different workloads.
- Calibrating diagnostic thresholds using a wider range of observed system behaviour.
- Expanding the experimental scenarios and validating them against real-world observations.
- Improving error handling and compatibility across macOS versions.
- Evaluating the resource overhead of the complete monitoring infrastructure.

## 11. Project Structure

The repository is organized into the following main directories and files:

```text
macos-system-memory-diagnostics/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── memory_collector.py
│   ├── diagnostics.py
│   └── metrics_exporter.py
├── benchmarks/
│   ├── benchmark.py
│   └── results/
├── docs/
│   ├── metric-investigation.md
│   └── benchmark-results.md
├── experiments/
│   ├── evaluate_diagnostics.py
│   ├── summarise_results.py
│   ├── experiment-findings.md
│   └── results/
├── prometheus/
│   └── prometheus.yml
├── tests/
│   ├── test_diagnostics.py
│   ├── test_memory_collector.py
│   └── test_metrics_exporter.py
├── docker-compose.yml
├── requirements.txt
├── LICENSE
├── .gitignore
└── README.md
```

The repository separates application code, automated tests, experimental evaluation, performance benchmarks, and monitoring configuration.

## 12. Automated Testing

The project includes automated unit tests covering the memory collector, diagnostic algorithms, and Prometheus metrics exporter.

Run the complete test suite from the project root directory.

### 12.1 Activate the Virtual Environment

```bash
source venv/bin/activate
```

### 12.2 Run All Tests

```bash
python -m unittest discover -s tests -v
```

The test suite verifies key application functionality, including:

- Memory metric collection and parsing.
- Fixed-threshold diagnostic behaviour.
- Multi-metric diagnostic behaviour.
- Sustained-condition detection.
- Timestamp validation and sample interval handling.
- Prometheus metrics generation and export.

The project test suite completed successfully with **31 passing tests** during final validation.

