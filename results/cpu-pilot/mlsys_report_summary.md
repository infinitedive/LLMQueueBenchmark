# Streaming inference comparison

Checked 78 artifacts with 0 failed checks and 0 failed requests.
See [artifact validation](artifact_validation.csv) for individual checks. Review hardware, model revisions and traffic controls before drawing conclusions.

## RQ1 · Throughput and client latency

The table uses the steady window and averages per-repeat statistics. The [comparison CSV](rq1_mode_comparison.csv) includes sample standard deviations where available. TTFT measures time to first text.

| Mode           |   Offered/s |   Completed/s |   p95 latency (s) |   p95 TTFT (s) |
|:---------------|------------:|--------------:|------------------:|---------------:|
| custom_dynamic |           2 |         2.214 |           0.03536 |        0.0303  |
| custom_naive   |           2 |         2.071 |           0.1319  |        0.1278  |
| custom_dynamic |           8 |         7.929 |           0.04068 |        0.03548 |
| custom_naive   |           8 |         8.071 |           0.1466  |        0.135   |
| custom_dynamic |          16 |        14.86  |           0.06144 |        0.05234 |
| custom_naive   |          16 |        14.86  |           0.1284  |        0.1235  |

## RQ2 · Saturation

The first load with throughput divided by offered rate ≤ 0.8 and p95 latency ≥ 1.2 times the preceding load qualifies. An undetected threshold leaves saturation outside this grid unresolved.

| Mode           | Offered/s   | Throughput ratio   | Latency ratio   | Status               |
|:---------------|:------------|:-------------------|:----------------|:---------------------|
| custom_dynamic | —           | —                  | —               | not_detected_in_grid |
| custom_naive   | —           | —                  | —               | not_detected_in_grid |

## RQ3 · Custom runtime minus vLLM

RQ3 skipped because vLLM mode 'vllm' was omitted. Re-run with vLLM artifacts to compute custom-vs-vLLM deltas.

All reported timings come from client records. Server telemetry remains separate.

## Custom server batch execution

[Per-run counter deltas](batch_execution.csv) span the first through last scrape of the whole run, including warmup and drain. Only use rows marked `complete` for comparisons. Partial or unavailable telemetry can miss requests. Matching totals assume no other traffic used the server.

## Figures

Error bars show one sample standard deviation across repeats.

![Matched loads](rq1_throughput_by_mode.png)

![Latency and saturation](rq2_saturation_latency_p95.png)
