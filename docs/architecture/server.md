# Server architecture

FastAPI owns the [HTTP contract](../interfaces/http-api.md). The custom runtime owns queueing and model execution. The managed vLLM runtime delegates both to a child process. Only the client produces experiment reports.

## Scheduler invariants

- Both custom schedulers preserve arrival order and use a monotonic clock. The processing loop wakes on new arrivals or the scheduler’s next deadline.
- The naive policy releases a full batch or waits until the oldest request reaches a fixed timeout in seconds.
- The dynamic policy chooses a target size and timeout from three queue-depth tiers. Thresholds satisfy `1 ≤ q1 < q2`. Size targets and timeouts are nondecreasing. The low-load target is at least two. The policy checks maximum wait, full batch and timeout in that order. Dynamic deadlines use milliseconds.
- A timeout can release a partial batch. It cannot interrupt an active model call. The oldest request may therefore wait longer than the configured threshold.

## From release to model call

The server records the release size before invoking the batch processor in a worker thread. The processor excludes cancelled or invalid requests, preserves result positions and groups consecutive requests by output limit. Limits of `[8, 8, 4, 8]` yield calls with `[2, 1, 1]` input rows.

Each group uses left padding and one greedy Transformers generation call. The streamer skips the prompt tensor, decodes generated rows separately and counts each row through its first EOS, excluding subsequent padding. JSON and streaming responses share this path. A cancelled stream stops delivering text while the active static batch finishes.

## What the server measures

Queue time runs from admission to release. Service time runs from release to generation group completion for each successful request. Token timing uses model callbacks. A row may finish generating before its terminal usage event is sent. HTTP accounting lasts through the last response body or disconnect.

The managed proxy streams the upstream body and closes it on completion or disconnect. Its HTTP metrics describe the gateway. Use the child’s registry for engine observations. See [telemetry](../data-models/telemetry-schema.md), [runtime options](../interfaces/server-cli-env.md) and the [end-to-end flow](end-to-end-flow.md).
