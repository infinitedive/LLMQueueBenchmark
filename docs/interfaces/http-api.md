# HTTP API contract

Use a base API URL ending in `/v1`. Health and metrics endpoints sit at the server root. The [matrix and portfolio commands](../operations/benchmark-recipes.md) verify the server identity before sending benchmark requests.

## Readiness

| Endpoint | Expected response |
|---|---|
| `GET /health` | Require `status: "ok"` and the expected `runtime` and `scheduler`. A successful HTTP status alone is insufficient. |
| `GET /v1/models` | The requested model must appear in `data[].id`. Verify the revision separately. |

The custom runtime returns `runtime: "custom"`, `scheduler: "naive"` or `"dynamic"`, and `model_loaded`. The managed proxy returns `runtime: "vllm"` and `scheduler: null`. It probes the child’s model list. An unhealthy child can return `degraded` or HTTP 503 with `unavailable`.

## POST /v1/completions

The benchmark client requests streamed completions with usage, as in this example.

```json
{
  "model": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
  "prompt": "The capital of France is",
  "max_tokens": 16,
  "temperature": 0,
  "add_special_tokens": true,
  "stream": true,
  "stream_options": {"include_usage": true}
}
```

The custom server accepts one text prompt and a positive integer `max_tokens` (default 50). Invalid input returns HTTP 400. The configured model serves the request. Inputs are capped at 512 tokens.

- With `stream=false`, the server returns JSON with `choices` and `usage`.
- With `stream=true`, the server sends `text/event-stream` chunks. Text appears in `choices[0].text`. The final custom chunk contains usage and a finish reason of `stop` or `length`, followed by `data: [DONE]`. A generation failure can arrive as an error event after streaming starts.
- The vLLM proxy forwards the child’s status and response stream. Usage can arrive in a separate chunk with empty `choices`. Missing usage remains null. A stream ending without visible text fails the client’s success check.

## Tokenization and decoding

`POST /v1/tokenize` takes a prompt, model and boolean `add_special_tokens`. The custom server returns the full token list and count before clipping. The vLLM gateway forwards this to the child’s `/tokenize` route. The client compares the returned IDs against local encoding and checks the actual prompt usage from the completion stream. Managed checks reject inputs longer than 512 IDs.

Custom inference is greedy. The client sends `temperature=0` to both runtimes. A nonzero temperature returns HTTP 400 on the custom server. Raw strings use the default special tokens. Rendered chat templates use `add_special_tokens=false`. The custom executor groups only consecutive requests with the same limit and special-token setting. EOS counts as a generated ID even when decoded text is empty.

## Observability

The client polls `GET /metrics` for Prometheus text. The proxy and child have separate registries. Use the child’s endpoint for vLLM internals. See the [telemetry schema](../data-models/telemetry-schema.md) for label handling and availability flags.

Diagnostic exports under `/metrics/` include `json`, `csv`, `summary`, `throughput-latency` and `history?window=300`. History returns HTTP 501 in proxy mode or when disabled. Coordinate endpoint or payload changes with the client parser and [metric definitions](../principles/metrics-semantics.md).
