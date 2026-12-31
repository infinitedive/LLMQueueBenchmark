# Streaming inference experiment

Use this outline with the [comparison checklist](ml-sys-comparison-validity-checklist.md) and [example report](../../results/cpu-pilot/README.md).

## Question and result

Describe the decision the experiment informs. Give one observed tradeoff with units, load, uncertainty and scope. Identify what remains unresolved.

## Setup

| Control | Record |
|---|---|
| Code and platform | Client and server commits, model and tokenizer revisions, device, software, dtype, network path |
| Serving | Runtime, scheduler thresholds and timeouts, vLLM configuration where applicable, policy order |
| Workload | Prompt source, verified size and length distribution, token limits, sampling, seeds and truncation |
| Traffic | Arrival process, offered rates, horizon, concurrency, warmup, cooldown, repeats and any request budget |
| Validation | Preflight, visible output checks, failures, telemetry coverage and artifact validation |

## Results

1. Compare steady completions/s and p95 time to first visible text at matched offered rates. Include repeat dispersion, client waiting, outstanding requests and drain. Use `rq1_mode_comparison.csv` and the individual sweep rows.
2. Show requests per release and tensor rows per call from complete `batch_execution.csv` rows. Explain differences between whole-run and steady windows.
3. Report the saturation rule and grid resolution alongside `rq2_saturation_points.csv`. Explain any missing threshold.
4. When both runtimes were measured, report matched-load whole-run deltas from `rq3_custom_vs_vllm_deltas.csv`. Identify configuration differences.

## Limitations and reproduction

Discuss sample size, output quality, bottlenecks, measurement gaps and transfer to other workloads. Link the sanitized spec, commands, [metric definitions](../principles/metrics-semantics.md), plots, aggregate tables, `artifact_validation.csv` and verification procedure. Keep private logs separate.
