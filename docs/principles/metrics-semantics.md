# Metric definitions · schema 2.0

## Client timing

All client timestamps use one monotonic clock, in seconds. Record arrival when the client schedules the request, dispatch after acquiring the concurrency slot, first text on the first non-whitespace streamed text, and completion when the stream ends or fails.

| Field | Computation |
|---|---|
| `client_wait_s` | `sent_ts − arrival_ts` |
| `ttft_s` | `first_token_ts − sent_ts` |
| `total_latency_s` | `completion_ts − sent_ts` |
| `arrival_latency_s` | `completion_ts − arrival_ts` |
| `tpot_s` | `(completion_ts − first_token_ts) / (completion_tokens − 1)` when at least two tokens and both times are known |

Dispatch means entry to the SDK call. HTTP connection setup, transport and any configured retries are included. Client TTFT measures visible text, which can lag the first model token. Client TPOT includes stream termination and potential buffering. [Server histograms](../data-models/telemetry-schema.md) use their own clock and measure different events. Never subtract timestamps across machines.

## Success and coverage

A stream with no visible text is an `EmptyCompletion` failure. Keep failed requests in the raw logs and report their count. Use successful requests for latency percentiles. Only server-reported usage populates token counts. Missing counts stay null. A full-run token rate is unavailable if successful completions lack output usage.

## Denominators

- `throughput_req_per_s` divides successes by full elapsed time, including outstanding work after new arrivals stop.
- `steady_req_per_s` divides successful completions in `[start + warmup, arrival_cutoff − cooldown)` by the duration of that interval. Latency percentiles with a `steady_` prefix use the same completion cohort. The contributing requests might have arrived earlier.
- `outstanding_at_cutoff` counts requests still incomplete at the arrival boundary. `drain_s` measures the remaining time to completion. A request budget can stop arrivals before the horizon. Closed-loop measurements use the end of the run as the cutoff.

A sweep reports means and sample standard deviations across repeats. An average of per-repeat p95s is different from a pooled p95. Inspect the per-repeat request counts and use sufficient samples before interpreting tail statistics.

## Migrating from 1.x

Earlier clients timestamped requests before admission, accepted the first chunk regardless of content and could substitute word counts for token counts. Retain the historical schema with its original results. Neither missing dispatch timestamps nor model batching can be reconstructed reliably from those client records.

[Request record](../data-models/requestrecord.md) · [Run artifacts](../data-models/run-artifacts.md) · [Comparison protocol](../operations/ml-sys-report-methodology.md)
