# Client CLI

After [setup](../operations/local-dev.md), `llm-bench` and `python -m llm_bench` run the same client. Use `python -m llm_bench --help` for all flags. A single run targets an already running [streaming completion endpoint](http-api.md).

## Run controls

| Option | Behavior |
|---|---|
| `--api-url`, `--model`, `--api-key` | OpenAI-compatible base URL, model identifier and API key. The default base is `http://127.0.0.1:8000/v1` |
| `--metrics-url`, `--metrics-interval` | Poll `http://127.0.0.1:8000/metrics` every 0.5 seconds by default. Configure this separately for remote servers |
| `--arrival poisson` | Default open-loop traffic at `--lambda-rps 5`. Stop at the first active limit, `--horizon-s 60` or `--request-budget 0`. Zero disables a limit. Keep at least one positive |
| `--arrival closed` | Run `--iterations 10` per prompt by default under the concurrency cap |
| `--max-concurrent`, `--max-tokens` | Defaults of 32 concurrent client calls and up to 128 generated tokens per request |
| `--retry-attempts` | Total SDK attempts, default 1. The SDK controls delays and ignores the legacy `--retry-backoff-s` |
| `--warmup-s`, `--cooldown-s`, `--window-s` | Trim the [steady observation interval](../principles/metrics-semantics.md) at either end, then group completions into windows. Defaults are 0, 0 and 1 second |
| `--outdir`, `--no-plots` | Choose an output directory and optionally suppress run and sweep plots. Keep plots enabled for sweeps used in comparisons |

## Prompt checks

- `--prompt-format auto` uses chat for the named TinyLlama Chat demo and raw text otherwise. Select `chat` explicitly for a local chat checkpoint or `raw` for plain continuation. Chat requires a tokenizer template. Use `--tokenizer` and `--tokenizer-revision` to select it.
- `--preflight-only` checks a single pool and exits. `--preflight` checks before a single timed run. Sweeps always check each new distinct prompt before measuring it. `--verify-token-ids` also checks the [serving tokenizer](http-api.md#tokenization-and-decoding) and prompt usage. Matrix and portfolio commands enable this automatically.
- The portfolio accepts `--prompt-format` and `--revision`. The latter pins the server model and both tokenizers. All client requests use temperature zero.

[Reproduce the eight-prompt check](../../results/tinyllama-preflight/README.md)

## Workloads and repeats

`--workload demo` supplies eight prompts. Other built-ins are `short`, `long` and `mixed`. Use `file` with a newline-delimited `--workload-file` or select `wikitext` or `lambada` with `--dataset-split`. The default token limits (`--min-prompt-toks 128 --max-prompt-toks 2048`) apply only to file and dataset inputs. Check `actual_num_prompts` against the requested `--num-prompts` (default 20).

`--sweep` requires Poisson arrivals. Provide distinct positive rates with `--sweep-lambdas` or use the single `--lambda-rps` value. Each rate gets `--sweep-repeats 3` by default. Repeat `r` uses `--seed` (default 42) plus the zero-based repeat index `r` at every rate.

## Multi-mode workflows

Run these modules with `python -m`. The [experiment recipes](../operations/benchmark-recipes.md) include dry runs and complete commands.

- `llm_bench.cli.portfolio_run` starts local naive and dynamic servers in sequence and produces a policy comparison.
- `llm_bench.cli.report_matrix` reads `--spec`. Preview all commands with `--phase all --dry-run`. Select one `--mode-id` per live run against an externally started server.
- `llm_bench.analysis.mlsys_report` compares existing sweeps. Pass `--mode ID=DIR` per mode, a fresh `--outdir` and `--require-clean-validation`. Supply the matching `--spec` for a matrix. Use `--allow-missing-vllm` for a policy-only report.

[Run artifacts](../data-models/run-artifacts.md) · [Client architecture](../architecture/client.md)
