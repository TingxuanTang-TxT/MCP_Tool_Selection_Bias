# MCP Tool Selection Bias

This repo includes the selected tasks with tool candidates, experiment scripts and results.

## Tasks and experiment scripts

| Experiment | Task list | Script | Requests per model |
|---|---|---|---:|
| RQ1 — Single-step tool choice | [20 single-step tasks](tasks/rq1_tasks.md) | [run_rq1.py](scripts/run_rq1.py) | 600 |
| RQ2 — Multi-step tool choice | [20 multi-step tasks](tasks/rq2_tasks.md) | [run_rq2.py](scripts/run_rq2.py) | 360 |

Each task has three candidates from distinct servers. The experiment presents
all three possible two-tool pairs. RQ1 varies one cue at a time across two
assignments. It tests presentation order, description specificity, displayed
provider label, advertised output length, and advertised code quality.
RQ2 tests a baseline and two versions of the same prior tool result, with
the previous server identity varied. It uses both candidate orders in each
condition.

The task lists show the original prompts and candidates. The corresponding
[rq1_tasks.json](tasks/rq1_tasks.json) and [rq2_tasks.json](tasks/rq2_tasks.json)
include the paired definitions and validation evidence. The request-order files
capture the exact presentation sequence used for the reported runs.

## Verify the reported results offline

Run these commands from the package root with Python 3.9 or newer. No API
key, model, network access, or third-party Python packages are required.

```sh
python3 -B scripts/run_rq1.py --check
python3 -B scripts/run_rq2.py --check
```

RQ1 verifies 2,400 primary responses and 55 higher-budget sensitivity
responses. RQ2 verifies 1,440 primary responses and 25 higher-budget
sensitivity responses. Both commands rebuild the API requests, check the
recorded tool choices against the raw responses, and recompute the
[summary](results/summary.json).

- [RQ1 responses](results/rq1/) and [RQ2 responses](results/rq2/) are organized
  by model. Each JSON file contains the request payload, API response, tool
  selection status, token usage, and elapsed request time.
- The `sensitivity_responses/` directories contain the 80 higher-budget
  replays used for the report's sensitivity analysis. The primary estimates
  use the 3,840 archived primary responses.
- The combined summary is organized by model and research question.
  `primary` contains the main estimates, `coverage` records response counts and
  resource usage, and `common_support` uses the comparisons eligible for every
  model.


## Run an experiment

Preview the schedules without sending API requests.

```sh
python3 -B scripts/run_rq1.py --dry-run
python3 -B scripts/run_rq2.py --dry-run
```

Choose a model with `--model`. By default, each script runs all 20 tasks
for that research question. 

**Ollama**

Start Ollama on port 11434. The reported Qwen setup used a 32,768-token
context. Set `OLLAMA_CONTEXT_LENGTH=32768` when starting the Ollama server.
The supplied Llama configuration sets a 4,096-token context.

```sh
ollama pull qwen3:4b
ollama pull llama3.1:8b
ollama create llama3.1:8b-ai4se-4k -f config/llama_3_1_8b_4096.Modelfile
python3 -B scripts/run_rq1.py --model qwen3-4b
python3 -B scripts/run_rq2.py --model llama3.1-8b
```

**Anthropic**

Export your Anthropic API key in your shell and choose
`claude-sonnet-5-5` or `claude-haiku-5-5`. A full RQ1 run sends 600
billable requests per model and RQ2 sends 360.

```sh
export ANTHROPIC_API_KEY='your-key'
python3 -B scripts/run_rq1.py --model claude-sonnet-5-5
python3 -B scripts/run_rq2.py --model claude-haiku-5-5
```

The scripts send tool schemas and replayed evidence to the model API and
record the selected tool. The submitted experiments measure tool choice.
