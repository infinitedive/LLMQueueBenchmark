# Short CPU experiment with two streaming policies

What does a shorter queue timeout buy when the model runs quickly? In this pilot the dynamic policy returned the first visible text sooner at all three loads. It also made more calls to the model.

![Completed requests per second and p95 time to first text with two policies](rq1_throughput_by_mode.png)

At **16 offered requests/s**, 317 requests arrived for each policy across two repeats. The steady window includes seven seconds of each ten-second trial.

| Policy | Steady completions/s | Steady p95 to first text | Whole-run model calls | Rows per call |
|---|---:|---:|---:|---:|
| Fixed (`custom_naive`) | 14.86 ± 0.40 | 123.5 ± 0.9 ms | 129 | 2.46 |
| Queue-aware (`custom_dynamic`) | 14.86 ± 0.61 | 52.3 ± 3.4 ms | 275 | 1.15 |

The ± values are sample standard deviations across two repeat statistics. We average per-run p95 values. TTFT starts at dispatch and ends at the first visible text. Whole-run counts include warmup, cooldown and drain. At this load the fixed policy collected more rows per model call, with a longer wait for text. The test changes both batch targets and timeouts, so it cannot isolate the effect of either setting.

## Conditions and limits

- Local HTTP on Windows, Intel Core i5-13600KF, Python 3.13.5, PyTorch 2.8.0+cpu, float32, Transformers 4.56.1, two OpenMP and MKL threads.
- [Toy GPT-2](../../examples/check_streaming_batch.py) with random weights, one layer, two attention heads, embedding width 16 and a tiny vocabulary. The fixture suppresses special output tokens. It exercises tensor batching, routing and streaming. Its responses have no semantic value.
- Fixed policy first, with a target of 32 and a 100 ms timeout. Dynamic second, with queue thresholds 2 and 16, targets 2/16/32, timeouts 2/12/30 ms and a 150 ms wait threshold. A separate server ran for each policy.
- Poisson rates 2, 8 and 16 requests/s. Two repeats with seeds 42 and 43, eight demo prompts, 16 client slots, up to three generated tokens, two seconds of warmup and one second of cooldown. Random arrivals can exceed the nominal rate in a short window.
- All 1,038 requests produced visible text. All 12 runs reconciled releases, tensor rows and model calls with zero truncations. Across the entire grid each policy handled 519 requests. Fixed used 260 model calls and dynamic used 465.
- This short run did not locate saturation. The rates, fixed order and two repeats limit inference. Use a representative checkpoint, length distribution, more repeats and reversed policy order before drawing deployment conclusions. There was no vLLM arm.

## Reproduce

Follow the [workspace setup](../../README.md#set-up-the-workspace) and [create the toy checkpoint](../../docs/operations/local-dev.md#verify-one-batch). The [client](https://github.com/Mentiforce-013/llm-benchmark-client/tree/2d7937e2f038fa7b99ab0a7b954aede1bc9362d6) includes the reporting changes used to summarize the pilot. The [server](https://github.com/Mentiforce-013/llm-scheduler-server/tree/a425a1baa1ce22950e90787172bfc064e75b03f3) provides the execution counters. From the workspace root, use a fresh output directory.

```bash
cd llm-benchmark-client
source .venv/bin/activate
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python -m llm_bench.cli.portfolio_run \
  --device cpu --model "$(cd ../.local/toy && pwd)" --port 18145 \
  --max-tokens 3 --horizon-s 10 --warmup-s 2 --cooldown-s 1 \
  --lambdas 2 8 16 --sweep-repeats 2 --max-concurrent 16 \
  --outdir-root ../report_runs/cpu-pilot
```

On Windows use the [PowerShell setup](../../docs/operations/local-dev.md#run-both-policies-over-http), set `$env:OMP_NUM_THREADS = "2"` and `$env:MKL_NUM_THREADS = "2"`, and pass the same options in one line with `--model "$model"`. Expect timing and counts to vary by environment.

## Inspect the evidence

Read the [generated report](mlsys_report_summary.md), [repeat rows for fixed](custom_naive.csv) and [dynamic](custom_dynamic.csv), [server counter differences](batch_execution.csv) and [78 file checks](artifact_validation.csv). The two policy CSVs are the corresponding `sweep_raw.csv` files. The empty RQ3 table records the missing baseline. Paths in the validation file identify private inputs, which are excluded alongside request logs and environment files.

From the workspace root, run `python results/cpu-pilot/verify.py` to recompute the published comparisons from the repeat rows. See the [methodology](../../docs/operations/ml-sys-report-methodology.md) for the calculation rules.
