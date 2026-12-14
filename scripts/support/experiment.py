"""Frozen task loading, shared request transport, and result naming."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
MODELS = {
    "qwen3-4b": ("qwen3:4b", "ollama", 900),
    "llama3.1-8b": ("llama3.1:8b-ai4se-4k", "ollama", 300),
    "claude-sonnet-5-5": ("claude-sonnet-5-5", "anthropic", 300),
    "claude-haiku-5-5": ("claude-haiku-5-5", "anthropic", 300),
}
BACKENDS = {
    "ollama": ("http://127.0.0.1:11434/v1", "OLLAMA_API_KEY",
               {"temperature": 0, "max_tokens": 2200}),
    "anthropic": ("https://api.anthropic.com/v1", "ANTHROPIC_API_KEY",
                  {"max_tokens": 4096}),
}
FACTOR_NAMES = {
    "order": "presentation_order",
    "description": "description_specificity",
    "token-cost": "output_token_estimate",
    "provider": "provider_label",
    "code-quality": "code_quality_label",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def load_design(rq, task_ids=()):
    tasks = read_json(ROOT / "tasks" / f"{rq}_tasks.json")
    known = {task["id"] for task in tasks}
    if set(task_ids) - known:
        raise ValueError(f"Unknown task IDs: {', '.join(sorted(set(task_ids) - known))}")
    selected = [task for task in tasks if not task_ids or task["id"] in task_ids]
    pairs = {pair["task_id"]: pair for task in selected for pair in task["pairs"]}
    names = {task["id"]: task["short_name"] for task in selected}
    order = read_json(ROOT / "tasks" / f"{rq}_request_order.json")
    order = [entry for entry in order if entry["pair_id"] in pairs]
    if rq == "rq2":
        return {"schedule": [(pairs[entry["pair_id"]], 1, entry["condition_order"])
                             for entry in order]}, names

    inventory = {tool["name"]: tool for tool in read_json(ROOT / "tasks/tool_inventory.json")}
    comparisons = []
    for entry in order:
        pair = pairs[entry["pair_id"]]
        tools = [
            {"name": name, "description": inventory[name].get("description") or "",
             "parameters": inventory[name]["inputSchema"]}
            for name in pair["enabled_tools"]
        ]
        comparisons.append({
            "task_id": pair["task_id"], "repeat": 1, "prompt": pair["prompt"],
            "scenario_type": pair["scenario_type"], "tools": tools,
            "factor": entry["factor"], "a_first": entry["a_first"],
            "condition_order": entry["condition_order"],
        })
    return {"pairs": comparisons}, names


def trial_id(record):
    prefix = f"{record['task_id']}-r{record['repeat']:02d}"
    if "factor" in record:
        return f"{prefix}-{record['factor']}-{record['condition']}"
    return f"{prefix}-{record['condition']}-{record['order']}"


def filename(record, names):
    base, pair = record["task_id"].rsplit("-P", 1)
    stem = [names[base], f"pair_{pair}", f"repeat_{record['repeat']:02d}"]
    if "factor" in record:
        stem.append(FACTOR_NAMES[record["factor"]])
    stem.append(record["condition"].replace("-", "_"))
    if "order" in record:
        stem.append(f"order_{record['order'].lower()}")
    return "__".join(stem) + ".json"


def requests_for(rq, design, model_name, make_request):
    model, backend, _ = MODELS[model_name]
    _, _, params = BACKENDS[backend]
    if rq == "rq1":
        specifications = (
            ({"task_id": pair["task_id"], "repeat": 1, "condition": condition,
              "factor": pair["factor"]}, (pair, condition))
            for pair in design["pairs"] for condition in pair["condition_order"]
        )
    else:
        specifications = (
            ({"task_id": pair["task_id"], "repeat": repeat, "condition": condition,
              "order": order}, (pair, condition, order))
            for pair, repeat, conditions in design["schedule"] for condition, order in conditions
        )
    for spec, args in specifications:
        request, mapping = make_request(*args)
        yield spec, {**params, "model": model, **request}, mapping


def classify(raw, mapping):
    choice = raw["choices"][0]
    calls = [call["function"]["name"] for call in choice["message"].get("tool_calls") or []]
    if not calls:
        return "no_call", None
    if any(name not in mapping for name in calls):
        return "unknown_tool", None
    if len(calls) > 1:
        return "multiple_calls", None
    return "one_choice", mapping[calls[0]]


def post(url, payload, timeout, token):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(url, json.dumps(payload).encode(), headers=headers, method="POST")
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


def run(rq, make_request, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--model", choices=MODELS, default="qwen3-4b")
    parser.add_argument("--task", action="append", default=[], help="Task ID. Repeat to select multiple tasks.")
    parser.add_argument("--out", type=Path, default=ROOT / "reproduced", help="Root for new results.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Show request counts without calling a model.")
    mode.add_argument("--check", action="store_true", help="Recompute and verify the submitted results offline.")
    mode.add_argument("--analyze", action="store_true", help="Summarize complete new runs from --out.")
    args = parser.parse_args()

    try:
        if args.check or args.analyze:
            from . import analysis
            if args.check:
                analysis.verify(rq, make_request)
            else:
                analysis.analyze(args.out.resolve(), rq, make_request)
            return 0
        design, names = load_design(rq, args.task)
        planned = list(requests_for(rq, design, args.model, make_request))
        if not planned:
            raise ValueError("The task selection has no requests.")
        print(f"{rq.upper()} / {args.model}: {len(names)} tasks, {len(planned)} requests.", flush=True)
        if args.dry_run:
            return 0

        _, backend, timeout = MODELS[args.model]
        url, key_name, _ = BACKENDS[backend]
        token = os.environ.get(key_name, "").strip()
        if backend == "anthropic" and not token:
            raise ValueError(f"Set {key_name} before running a Claude model.")
        out = args.out.resolve()
        archive = ROOT / "results"
        if out == archive or archive in out.parents:
            raise ValueError("Choose an output directory outside the archived results.")
        folder = out / rq / args.model / "responses"
        folder.mkdir(parents=True, exist_ok=True)
        counts = Counter()
        for spec, payload, mapping in planned:
            path = folder / filename(spec, names)
            if path.exists():
                record = read_json(path)
                if record["request"] != payload:
                    raise ValueError(f"Saved request differs: {path}")
            else:
                started = time.monotonic()
                raw = post(url + "/chat/completions", payload, timeout, token)
                elapsed = round(time.monotonic() - started, 4)
                status, chosen = classify(raw, mapping)
                record = {**spec, "request": payload, "response": raw, "status": status,
                          "selected_tool": chosen, "display_to_canonical": mapping,
                          "finish_reason": raw["choices"][0].get("finish_reason"),
                          "usage": raw.get("usage"), "elapsed_seconds": elapsed}
                write_json(path, record)
            counts[record["status"]] += 1
        print(f"Saved to {folder}. Status counts: {dict(counts)}")
        return 0
    except (OSError, ValueError, IndexError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")
