# Understanding Tool Selection Bias Among Functionally Equivalent MCP Tools in Large Language Models


This project tests how four language models choose between functionally
equivalent MCP tools. RQ1 tests how changing one visible cue affects a
single-step choice. RQ2 tests whether the server in a preceding call
affects the next choice when the preceding result is held fixed.

## Start here

Use Python 3.9 or later. The scripts use the Python standard library.
Browse the [40-task list](tasks/task_list.md) for the prompts and the
[task catalog](tasks/task_catalog.json) for task IDs and tool names.

This package contains the experiment and analysis code, frozen inputs,
and local model configuration. The historical response archive used by
`analyze_results.py` and `retry_truncated_responses.py` is distributed
in the full grader submission.

## Read the code

| Script | Role |
|---|---|
| [`run_experiments.py`](scripts/run_experiments.py) | Entry point for all models and batches. It passes the recorded model settings to the two experiment runners. |
| [`run_rq1_single_step.py`](scripts/run_rq1_single_step.py) | Builds the paired cue conditions and records the model's tool choice. |
| [`run_rq2_server_history.py`](scripts/run_rq2_server_history.py) | Builds the fixed-evidence histories, varies presentation order, and records the next choice. |
| [`retry_truncated_responses.py`](scripts/retry_truncated_responses.py) | Replays the 80 initial-batch responses selected for a higher generation limit. |
| [`analyze_results.py`](scripts/analyze_results.py) and [`compute_metrics.py`](scripts/compute_metrics.py) | Validate archived requests against plans and calculate the report metrics. |

`experiment_files.py` defines the shared file naming convention.
`experiment_io.py` handles API requests and JSON output.

## Optional live replication

Preview the full schedule without making requests:

```sh
python3 -B scripts/run_experiments.py --dry-run
```

The runners send the frozen tool definitions and replayed results to
the model. Tool execution is outside this experiment.

**Ollama.** Start the server on port 11434, then prepare the local models:

```sh
ollama pull qwen3:4b
ollama pull llama3.1:8b
ollama create llama3.1:8b-ai4se-4k -f config/llama_3_1_8b_4096.Modelfile
python3 -B scripts/run_experiments.py --model qwen3-4b
python3 -B scripts/run_experiments.py --model llama3.1-8b
```

The original Qwen run used a 32,768-token context. Set
`OLLAMA_CONTEXT_LENGTH=32768` for the Ollama server if needed. The Llama
Modelfile specifies a 4,096-token context. Both local models use
temperature zero and a 2,200-token generation limit.

**Anthropic.** Set your own key and select a model:

```sh
export ANTHROPIC_API_KEY='your-key'
python3 -B scripts/run_experiments.py --model claude-sonnet-5-5
python3 -B scripts/run_experiments.py --model claude-haiku-5-5
```

Claude requests use a 4,096-token generation limit and
provider-default sampling. Each command above schedules 960 billable
requests. Add `--batch initial --rq rq1` to run a smaller subset.
Live reruns write to `reproduced/`. Repeating the same command resumes
a partial run after the runner checks its saved request plan.
