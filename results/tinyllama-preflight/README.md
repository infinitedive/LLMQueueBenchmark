# Eight prompts that exposed an early stop

The [historical audit](../historical-v1/README.md) found 37,601 empty responses in 59,259 custom requests. Five prompts accounted for every blank, across both policies and all loads. The remaining three always produced visible text.

We ran the original eight demo strings through the revised client and server on CPU. With raw prompts, the same five inputs still failed on both schedulers. Each produced a single end-of-sequence (EOS) token, a stop reason and no text. With the model’s chat template **all eight returned visible text under each scheduler**.

## Results

Each row summarizes one HTTP request per combination of format and policy. Both policies returned the same token counts and finish reasons. Input and output counts below refer to the chat run. The raw control used a 16-token cap and the chat check used 128. The earlier 128-token raw replay also showed immediate EOS. Increasing an output cap cannot change the first greedy token here.

| Prompt topic | Raw control | Chat input IDs | Generated IDs | Chat finish |
|---|---|---:|---:|---|
| Quantum entanglement | Empty | 26 | 128 | Length |
| Greeting | Visible | 24 | 8 | Stop |
| Repeat a sentence | Visible | 34 | 13 | Stop |
| Moby Dick summary | Empty | 30 | 106 | Stop |
| Knight story | Empty | 32 | 128 | Length |
| Capital of France | Visible | 21 | 8 | Stop |
| Question about vLLM | Empty | 37 | 128 | Length |
| CNN overview | Empty | 36 | 128 | Length |

The client checked the serving tokenizer's IDs against its own and confirmed reported prompt usage. We matched the original demo strings against the archive and the rendered inputs against the tokenizer's chat-template output. The client treats a stream with no visible text as `EmptyCompletion` and leaves time to first visible text unset.

These are functional checks. Four answers reached the chat output limit. Visibility does not establish answer quality, completeness, production capacity or a latency improvement. The historical vLLM arm had 7,019 empty and 21 whitespace-only replies. Its finish reasons were unavailable. The gateway was tested with a mock upstream. A live vLLM replay remains open.

## Reproduce

Use the [reviewed checkouts](../../README.md#set-up-the-workspace) and [separate environments](../../docs/operations/local-dev.md#install-the-two-environments). The test used TinyLlama Chat v1.0 on CPU in float32, PyTorch 2.9.0+cu128, Transformers 4.57.3 and six OpenMP and MKL threads. The [client](https://github.com/Mentiforce-013/llm-benchmark-client/blob/590be5a81fe40c178492b18418ca37a21c4ffda4/src/llm_bench/loadgen/preflight.py) uses temperature zero and renders the user turn and assistant cue once. It disables extra special tokens for the rendered text. The [server](https://github.com/Mentiforce-013/llm-scheduler-server/blob/f2bc60de44728c51550265c9c74cd2dba29c81f2/batching_scheduler/engine/batch_processor.py) honors that choice during generation.

In the server environment, run the following from `llm-scheduler-server/`. On the first run the model may download. Stop the server after checking both formats, change `POLICY` to `dynamic`, and repeat.

```bash
POLICY=naive
REV=fe8a4ea1ffedaf415f4da2f062534de366a451e6
OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 python -m batching_scheduler \
  --runtime custom --scheduler "$POLICY" --device cpu --host 127.0.0.1 --port 8000 \
  --model-name TinyLlama/TinyLlama-1.1B-Chat-v1.0 --model-revision "$REV" --tokenizer-revision "$REV" \
  --max-batch-size 8 --batch-timeout 0.1 --dynamic-bs-min 2 --dynamic-bs-mid 4 \
  --dynamic-bs-max 8 --dynamic-q1 2 --dynamic-q2 6
```

In a second terminal, with the client environment active in `llm-benchmark-client/`, set `POLICY` to the current server policy. The default model and `auto` mode select chat. The first command should succeed. The second is a negative control and should exit with a preflight error.

```bash
POLICY=naive
REV=fe8a4ea1ffedaf415f4da2f062534de366a451e6
python -m llm_bench --workload demo --num-prompts 8 --max-concurrent 8 --max-tokens 128 \
  --tokenizer-revision "$REV" --verify-token-ids --preflight-only \
  --outdir "../report_runs/check-$POLICY-chat"
python -m llm_bench --workload demo --num-prompts 8 --max-concurrent 8 --max-tokens 16 \
  --tokenizer-revision "$REV" --verify-token-ids --preflight-only --prompt-format raw \
  --outdir "../report_runs/check-$POLICY-raw"
```

Read `preflight.json` in each output directory. Check `checked`, `failed` and each input’s `ids_verified`, `error_type`, usage and finish reason. No benchmark metrics or raw text are written by preflight-only mode. Keep the local metadata private. See [experiment recipes](../../docs/operations/benchmark-recipes.md) for measured runs.
