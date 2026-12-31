# Comparison checklist

Run these checks before interpreting the [comparison report](../data-models/run-artifacts.md). A successful file check alone missed the [historical empty completions](../../results/historical-v1/README.md).

## Before the first run

- [ ] Record client and server revisions, effective launch commands, model and tokenizer revisions, dtype, hardware, driver versions, host separation and competing load.
- [ ] Verify the runtime, scheduler and served model against `/health` and `/v1/models`. For vLLM record memory utilization and launch flags.
- [ ] Check the actual prompt pool size, digest and token lengths. Use the same inputs, output limits and sampling settings in each arm. Inspect actual outputs and token usage.
- [ ] Match the arrival protocol, rates, seed schedule, repeats, concurrency cap, horizon, warmup, cooldown and window sizes. Keep closed-loop controls separate.
- [ ] Isolate the server, check telemetry before and after a pilot and record the policy order.

## After collection

- [ ] Use `--require-clean-validation` and the matching matrix spec. Check `artifact_validation.csv`, request counts and IDs, failures, usable samples per window and unexpected truncations. Investigate blank outputs before making performance claims.
- [ ] Compare outstanding requests at cutoff, drain time, client wait and dispatch latency. Repeat with more client slots if the cap could constrain throughput.
- [ ] Check `batch_execution.csv` for complete coverage before comparing release sizes or tensor rows. Missing telemetry leaves those mechanisms unverified. Use client timings for user-visible latency and keep the two clocks separate.
- [ ] Report the window and denominator for each metric, per-repeat values and dispersion. Investigate mode-specific errors, retry settings, thermal changes and other confounders.

## Decide what the evidence supports

| Question | Required evidence | Limit |
|---|---|---|
| How do policies differ? | Same custom executor, paired workloads, matched rates and verified policy settings | Changing timeouts and batch sizes together measures their combined effect |
| Where is saturation? | Sustained fixed-time runs, adequate samples, documented thresholds and neighboring load points | A smoke test or an undetected threshold leaves capacity unresolved |
| How does vLLM compare? | Both serving runtimes, disclosed configuration and paired loads | Whole-run deltas compare complete serving systems |

Reject comparisons with unmatched conditions or invalid measurements. Narrow claims to the data that passed the checks and disclose limitations. Before publishing, remove raw requests, outputs, machine paths, host details and credentials.

[Methodology](ml-sys-report-methodology.md) · [Recipes](benchmark-recipes.md) · [Metric definitions](../principles/metrics-semantics.md) · [Artifact contract](../principles/artifact-contract.md)
