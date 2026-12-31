# Artifact contract

The benchmark client owns the [run, sweep and report files](../data-models/run-artifacts.md). Preserve the raw run directories and derive tables, plots and narrative summaries from the same measurements.

## Check a run

- Require `requests_total = requests_ok + requests_failed`. JSONL and CSV must contain the same ordered, unique request IDs. Preserve failures and calculate latency percentiles over successful requests.
- Report the [observation window](metrics-semantics.md), outstanding requests and drain alongside throughput. Keep missing token usage and unavailable server observations distinct from zero.
- Keep raw prompts, outputs, errors, paths and endpoints private until reviewed for publication.

## Check a comparison

Run `python -m llm_bench.analysis.mlsys_report` with `--require-clean-validation` and the matching `--spec` for a matrix. Inspect `artifact_validation.csv` even if the report stops early. A standalone run can succeed without prompt counts or plots. The comparison validator requires `per_bin_summary.csv` for every run, at least one successful request per run and `capacity_curve.png` for each sweep. Keep sweep plots enabled and use an endpoint that supplies prompt usage.

When preflight is enabled each run also requires a consistent `preflight.json`. The strict flag rejects measured failures. Compare prompt format, template digest, decoding temperature, special-token policy and input IDs across modes. Use the same tokenizer revision and repeat seeds. Do not mix old and new input contracts.

Match load grids and repeat controls across modes. Check the prompt digest, seed, model, request limits and measurement windows. Document hardware and server revisions separately. See the [comparison checklist](../operations/ml-sys-comparison-validity-checklist.md).

For `batch_execution.csv`, `complete` requires zero failures, request totals matching both released requests and tensor rows, consistent release and call counters, and a plausible truncation count. The reader rejects counter decreases and detected restarts. `partial` indicates insufficient or inconsistent evidence. `unavailable` means no readable matching counters. Report these gaps even when client measurements are valid.

## Change a schema

Prefer additive changes. Keep names in `analysis.schema` and request columns in `loadgen.records`. Version incompatible changes and document their migration. Update writers, readers, validation tests, [artifact definitions](../data-models/run-artifacts.md) and [recipes](../operations/benchmark-recipes.md) together. Keep [historical measurements](metrics-semantics.md#migrating-from-1x) separate when timing definitions differ.
