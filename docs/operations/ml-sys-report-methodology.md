# Comparing serving policies

**Question.** With the same model and offered traffic, how does changing the queue policy affect the delay to first visible text and the number of requests completed per second?

Start with the [CPU example](../../results/cpu-pilot/README.md). Use the [commands](benchmark-recipes.md) to plan a longer experiment. The [original study](../../results/historical-v1/README.md) uses earlier timing definitions. Keep it separate from new measurements.

## Conditions

| Mode | What changes | What the comparison can establish |
|---|---|---|
| `custom_naive` | Fixed target of 32 and timeout of 100 ms | Reference for the custom executor |
| `custom_dynamic` | Queue thresholds 2 and 16, targets 2/16/32, timeouts 2/12/30 ms, maximum wait threshold 150 ms | Effect of changing the queue policy, including its timeouts |
| `vllm` | Managed serving runtime with its own engine and scheduling | Whole-system comparison under a matched workload |

Both custom modes use static batching, a shared greedy generation implementation and a 512-token input cap. Release thresholds cannot preempt an active model call. All comparisons should disclose model and tokenizer revisions, dtype, launch command, GPU and driver or CPU details, network path, software versions and competing load.

## Traffic

The [standard spec](ml-sys-report-spec.json) uses arrivals at 1, 2, 4, 8, 12, 16 and 24 requests/s, a 90-second horizon, five repeats and 64 client slots. The [development spec](ml-sys-report-spec.dev.json) uses four loads, 30 seconds and two repeats. Both use eight short demo prompts, a maximum of 128 output tokens and an initial seed of 42. The demo is a convenience workload. Token filtering is active only for file and dataset sources. Use representative prompts with a validated token-length distribution for generalization claims.

The [TinyLlama check](../../results/tinyllama-preflight/README.md) explains why the specs select chat formatting and temperature zero. All modes use identical rendered strings and token IDs. Run the preflight against each serving runtime. It warms the model, so these sweeps measure a warmed service.

For each rate the client adds the zero-based repeat index to the seed. Compare corresponding repeats across modes. Verify the recorded prompt pool digest, actual prompt count and observed arrivals. A matched random seed does not guarantee identical dispatch times. Repeat with a higher concurrency limit to check sensitivity to the load generator. Rotate the order of policies across independent experiments to check for warm caches and background effects.

Use closed-loop runs to check fixed-iteration behavior separately. The automated portfolio workflow runs naive first and dynamic second. Report the order. Each managed mode writes `experiment.json`. Record the exact server command separately for externally started processes.

## Measurement and validation

1. Check `/health` and `/v1/models` and inspect representative visible responses. Run a short pilot. Record server release and tensor counters over the same interval. Stop if output is consistently empty or the model is wrong.
2. Confirm the [request schema](../data-models/requestrecord.md), active arrival interval, warmup, cooldown, seed and token sources. Check the count of completed requests remaining in each window before interpreting percentiles.
3. Run `mlsys_report` with `--require-clean-validation` and the matching `--spec` for a matrix. It checks required files, request counts and IDs, load grids and observed controls. Also perform the [comparison checklist](ml-sys-comparison-validity-checklist.md). Hardware, revisions, output quality and network parity require independent evidence.
4. Report completion rate and dispatch-to-first-visible-text p95 by offered load. Present per-repeat values and dispersion. Include failures, local wait, outstanding work and drain duration. Large waiting times can censor the set of observations completed during a steady window.
5. Compare response latency against both queue policy and actual tensor sizes. Use changes in cumulative histogram counts and sums. Check for restarts and missing samples. The [metric definitions](../principles/metrics-semantics.md) explain the two clock domains.

## Reading the report

- **RQ1** reports means and sample standard deviations of per-repeat metrics, with a two-panel load chart. Steady throughput counts successful completions in the fixed observation window.
- **RQ2** flags the first tested rate where the ratio of mean steady throughput to offered load is at most 0.8 and the ratio of mean steady p95 dispatch latency to that at the preceding rate is at least 1.2. The first point has no predecessor. `not_detected_in_grid` leaves the capacity boundary unresolved. Failure, missing steady data or a smoke-test status blocks a positive capacity claim. Legacy tables use the full run.
- **RQ3** compares the dynamic runtime with vLLM at matching rates. Review the column names and the reported time basis. Skip it for a policy-only comparison.

Keep the spec, resolved commands, environment metadata, raw runs and validation output together privately. Publish sanitized aggregates with the tested revisions and limitations. Individual prompts, generated outputs, machine paths and endpoints need separate review.
