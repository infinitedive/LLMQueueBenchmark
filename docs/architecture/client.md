# Client architecture

The `llm_bench` package generates traffic, observes the [HTTP API](../interfaces/http-api.md) and writes benchmark artifacts. Scheduling and model execution stay in the server.

## One run

1. `cli.runner` loads the prompt pool through `loadgen.workload`, creates a shared concurrency semaphore and starts `telemetry.poller`.
2. `loadgen.arrival_patterns` generates arrivals. In Poisson mode, the runner schedules arrivals independently of available slots. Closed-loop mode waits for a slot to become free before scheduling more work.
3. `loadgen.client` records arrival and dispatch on either side of the semaphore, then streams `/v1/completions`. The first non-whitespace text sets the first-text timestamp. Each call produces a [RequestRecord](../data-models/requestrecord.md), including on failure.
4. The runner stops new arrivals and drains outstanding work. The poller takes a final [Prometheus sample](../data-models/telemetry-schema.md) before analysis. Client and server clocks remain independent.
5. `analysis.reports` saves request rows. The runner separates failures, computes full-run and steady metrics and uses `analysis.metrics`, `analysis.plots` and `analysis.reports` to produce [tables and summaries](../data-models/run-artifacts.md).

## Sweeps and reports

`cli.sweep` reuses the run path for each rate and repeat, then aggregates the saved summaries. `cli.portfolio_run` manages local server processes for two scheduling policies. `cli.report_matrix` checks a separately managed server and runs the selected mode from a specification.

`analysis.mlsys_report` works offline from sweep directories. It validates run records, compares matched trials and derives `batch_execution.csv` from server counter changes. Only server telemetry establishes how scheduler releases split into model calls.

Keep collection code independent of analysis and reporting. Add workload and arrival options in `loadgen` and expose them through `cli`. Keep new artifact names in `analysis.schema` and update the [artifact contract](../principles/artifact-contract.md) when changing outputs.

[CLI reference](../interfaces/client-cli.md) · [End-to-end flow](end-to-end-flow.md) · [Client and server responsibilities](../principles/client-server-separation.md)
