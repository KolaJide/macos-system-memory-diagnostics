# Diagnostic Algorithm Experiment Findings

## 1. Objective

Evaluate the behavior of three memory diagnostic methods using controlled,
simulated memory scenarios:

- Fixed-threshold detection
- Multi-metric correlation
- Sustained-condition detection

The experiment was designed to compare how each method responds to normal,
isolated, transient, and sustained memory indicators.

## 2. Experimental Configuration

The experiment used five simulated scenarios:

| Scenario | Compressed memory | Swap usage | Expected condition |
|---|---:|---:|---|
| Normal | 10–12% | 50–55% | Normal |
| Compressor only | 25% | 60% | Single signal |
| Swap only | 10% | 95% | Single signal |
| Transient spike | 25%, then 10% | 95%, then 55% | Transient |
| Sustained condition | 25% | 95% | Sustained |

The diagnostic thresholds were:

- Compressed memory: 20%
- Swap utilisation: 90%
- Sustained detection: three consecutive qualifying samples

Samples were spaced 15 seconds apart.

These thresholds are experimental project settings, not official Apple
memory-pressure limits.

## 3. Results

| Scenario | Fixed threshold | Multi-metric | Sustained |
|---|---|---|---|
| Normal | No alert | No alert | No alert |
| Compressor only | Alert | No alert | No alert |
| Swap only | Alert | No alert | No alert |
| Transient spike | Alert | Alert | No alert |
| Sustained condition | Alert | Alert | Alert at 30 seconds |

A total of 45 diagnostic evaluations were recorded across the five scenarios.

## 4. Interpretation

### Fixed-threshold detection

The fixed-threshold method detected individual high indicators immediately.
It was responsive, but also generated alerts for isolated signals and a
transient spike.

### Multi-metric correlation

The multi-metric method required both compressed memory and swap utilisation
to exceed their experimental thresholds. It filtered out the single-signal
scenarios but detected the transient spike.

### Sustained-condition detection

The sustained method required three consecutive qualifying samples. It did
not alert for the transient spike and detected the sustained scenario at
30 seconds.

## 5. Preliminary Design Assessment

The simulated results demonstrate different trade-offs:

- Fixed thresholds prioritise responsiveness.
- Multi-metric correlation requires stronger agreement between indicators.
- Sustained detection prioritises persistence over immediate response.

The sustained method appears more selective in these scenarios, but its
additional detection delay may matter in time-sensitive monitoring.

No method is declared the overall winner at this stage.

## 6. Limitations

This experiment used synthetic data rather than independently labelled,
real-world macOS memory-pressure events.

Consequently:

- The results demonstrate expected algorithm behavior, not real-world
  detection accuracy.
- False-positive and missed-detection rates cannot yet be generalised.
- The thresholds have not been established as universal macOS limits.
- The sustained method evaluates consecutive samples but does not verify
  actual elapsed time between their timestamps.
- The experiment does not measure live detection latency or resource
  overhead.

## 7. Next Steps

1. Validate the diagnostic behavior against passively collected native
   macOS measurements.
2. Investigate whether the thresholds are appropriate for this Mac.
3. Improve sustained detection by considering sample timestamps and gaps.
4. Design safe, repeatable validation scenarios.
5. Compare diagnostic performance and application overhead before selecting
   a preferred method.


## 8. Reproducibility

Run the experiment from the project root:

```bash
python experiments/evaluate_diagnostics.py
python experiments/summarise_results.py
```

The detailed evaluation is saved to:

`experiments/results/diagnostic-evaluation.csv`



