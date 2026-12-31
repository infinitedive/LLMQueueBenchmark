# End-to-end flow

## From experiment to response

1. **Select the runtime.** The portfolio command launches the two custom policies in sequence. The matrix command targets one externally started mode per live invocation. Both verify [server identity and model](../interfaces/http-api.md#readiness) and record their commands in `experiment.json`.
2. **Prepare the workload.** The client renders chat turns once when selected and fingerprints the resulting pool. Before timing, managed workflows compare token IDs with the server and require visible text for each distinct input. Each sweep repeat uses the base seed plus its zero-based repeat index. Match corresponding repeats across modes.
3. **Schedule arrivals.** Poisson arrivals use absolute deadlines until the horizon or request budget. Closed-loop runs cycle through prompts, waiting for a slot when concurrency is full.
4. **Dispatch.** The client separates time waiting for a slot from the SDK call. It requests a streamed completion with usage. The [custom server](server.md) schedules and batches requests. The vLLM gateway forwards them to its child.
5. **Consume the stream.** The client marks the first non-whitespace text, accumulates output and reads usage even from a chunk without choices. It records completion or failure. Empty output is a failure. Missing token counts remain unknown.

## From measurements to evidence

The poller samples one Prometheus endpoint alongside the load and takes a final sample after outstanding work drains. Compare changes in cumulative counters within the run. Never subtract timestamps from independent client and server clocks.

The client writes [request records](../data-models/requestrecord.md), summaries and [run artifacts](../data-models/run-artifacts.md). Check failures, outstanding requests at the arrival cutoff and drain time before interpreting throughput. The [steady window](../principles/metrics-semantics.md#denominators) counts only successful completions inside its boundaries.

Sweeps aggregate repeats at each offered rate. The [report workflow](../operations/benchmark-recipes.md) validates the selected runs and compares policies. Inspect the actual request population, telemetry coverage and launch settings before making performance claims.
