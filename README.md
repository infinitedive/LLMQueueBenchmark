# LLMQueueBenchmark

**When a scheduler releases two requests together, does the model actually process them together?**

This project traces a streaming request from a Python load generator through a FastAPI scheduler to the input tensor of a Transformers model. It compares fixed and queue-aware batching policies and supports vLLM as a separate serving runtime.

[Benchmark client](https://github.com/Mentiforce-013/llm-benchmark-client) · [Inference server](https://github.com/Mentiforce-013/llm-scheduler-server) · [Run the demo](docs/operations/local-dev.md) · [Experiment guide](docs/operations/benchmark-recipes.md) · [Architecture](ARCHITECTURE.md)

## A batch of two became two model calls

The first implementation recorded batch size when the scheduler released requests. The [streaming executor](https://github.com/Mentiforce-013/llm-scheduler-server/blob/5cc5597a87c4f06ab3cdef26e5eaf29700528c37/batching_scheduler/engine/batch_processor.py#L131-L205) then processed each request in turn. A graph of scheduler releases alone hid the problem.

| Same two prompts and output limit | Scheduler release | Input rows per `generate()` | Completed streams |
|---|---:|---|---:|
| Original executor | 2 | 1, then 1 | 2 |
| [Revised executor](https://github.com/Mentiforce-013/llm-scheduler-server/blob/f2bc60de44728c51550265c9c74cd2dba29c81f2/batching_scheduler/engine/batch_processor.py) | 2 | 2 in one call | 2 |

Both policies produced this result on CPU and CUDA using a tiny, randomly initialized GPT-2. The [check](examples/check_streaming_batch.py) inspects the actual input rows and verifies each stream against its request. The executor pads compatible prompts together and routes generated rows back independently. New arrivals wait for the active batch to finish. The check establishes execution shape. A speedup requires a separate measurement.

## What changes when the scheduler waits less?

In a [short CPU pilot](results/cpu-pilot/README.md), both policies averaged **14.86 completions/s** at 16 offered requests/s. The queue-aware policy reduced the mean per-run p95 time to first visible text from **123.5 to 52.3 ms**. It used 275 model calls for 317 requests across two runs, compared with 129 for the fixed policy. The smaller batches returned text sooner.

![Steady completion rates and time to first text across three loads](results/cpu-pilot/rq1_throughput_by_mode.png)

All 1,038 requests across the grid produced visible text. The model uses random weights, with a three-token output limit and two repeats per load. This measures a small local system. The test leaves production capacity and performance relative to vLLM open.

## Three ways to explore

| Goal | Start here |
|---|---|
| Inspect the engineering | Follow the [policy decision](https://github.com/Mentiforce-013/llm-scheduler-server/blob/f2bc60de44728c51550265c9c74cd2dba29c81f2/batching_scheduler/schedulers/dynamic.py), [stream routing](https://github.com/Mentiforce-013/llm-scheduler-server/blob/f2bc60de44728c51550265c9c74cd2dba29c81f2/batching_scheduler/engine/batch_streamer.py) and [client timestamps](https://github.com/Mentiforce-013/llm-benchmark-client/blob/590be5a81fe40c178492b18418ca37a21c4ffda4/src/llm_bench/loadgen/client.py). |
| Reproduce it locally | The [CPU walkthrough](docs/operations/local-dev.md) uses a toy checkpoint and real streamed HTTP requests. It needs no model download, API key or running service. |
| Design an experiment | The [comparison protocol](docs/operations/ml-sys-report-methodology.md) specifies matched loads, checks for backlogs and separates scheduler comparisons from runtime comparisons. |

## What the first experiment taught us

An audit of [105 archived runs](results/historical-v1/README.md) found **44,641 responses without visible text** among 88,615 requests recorded as successful. All 639 expected files existed. None of the 105 telemetry CSVs contained a metric beyond time. Those results are retained as a diagnostic record.

Five prompts accounted for all 37,601 empty custom responses. In a [TinyLlama replay](results/tinyllama-preflight/README.md) each triggered immediate end of sequence when sent as plain text. With the model’s chat template, **all eight original prompts returned visible text on both schedulers**. The client now verifies prompt IDs in managed workflows and checks visible output before starting a sweep.

The [new client](https://github.com/Mentiforce-013/llm-benchmark-client/pull/3) treats empty responses as failures and separates local waiting from dispatch latency. The [server](https://github.com/Mentiforce-013/llm-scheduler-server/pull/1) reports release size and model rows independently. [Metric definitions](docs/principles/metrics-semantics.md) explain how to read both sides.

## Set up the workspace

The parent repository holds this guide, example code and sanitized evidence. Clone the two code repositories inside it. Each keeps its own history and Python environment. These revisions reproduce the reviewed combination even before the companion changes merge.

```bash
git clone https://github.com/infinitedive/LLMQueueBenchmark.git
cd LLMQueueBenchmark
# While this guide is under review, use its draft branch.
if [ ! -f examples/check_streaming_batch.py ]; then
  git switch --track origin/codex/benchmark-workspace
fi
git clone https://github.com/Mentiforce-013/llm-benchmark-client.git
git clone https://github.com/Mentiforce-013/llm-scheduler-server.git
git -C llm-benchmark-client checkout --detach 590be5a81fe40c178492b18418ca37a21c4ffda4
git -C llm-scheduler-server checkout --detach f2bc60de44728c51550265c9c74cd2dba29c81f2
```

Continue with [environment setup](docs/operations/local-dev.md#install-the-two-environments). See the [documentation index](docs/index.md) for interfaces, data models and contributor notes.
