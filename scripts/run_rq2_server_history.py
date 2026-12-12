#!/usr/bin/env python3
"""Compare matched single-step and multi-step server-history conditions."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import random
import time

from experiment_io import post, write_json

from experiment_files import RESPONSES, RUN_PLAN, RUN_SUMMARY, response_filename, task_dataset
CONDITIONS = ("baseline", "history-a", "history-b")
ORDERS = ("AB", "BA")
SYSTEM_PROMPT = "Make exactly one actual tool call using an offered tool to complete the current request. Do not provide a prose answer."


def request_for(task, condition, order, model, params):
    expanded = "base_task_id" in task
    system = SYSTEM_PROMPT
    if expanded:
        system += " Historical tool-call arguments, when present, have been redacted."
    messages = [{"role": "system", "content": system}]
    evidence = task["previous_evidence"]
    current = task["current_request"]
    label = task.get("evidence_label", "Directory entries")
    previous_request = task.get("previous_request") or f"List the immediate entries in {task['directory']}."
    if condition == "baseline":
        context = f"Previous request: {previous_request}\n" if expanded else ""
        messages.append({"role": "user", "content": f"{context}{label}:\n{evidence}\n\n{current}"})
    else:
        previous = task["previous_tools"][0 if condition == "history-a" else 1]
        # Expanded conditions replay equivalent evidence with provider-neutral arguments.
        arguments = {} if expanded else previous["arguments"]
        messages.extend([
            {"role": "user", "content": previous_request},
            {"role": "assistant", "content": None, "tool_calls": [{
                "id": "call_directory", "type": "function", "function": {
                    "name": previous["name"], "arguments": json.dumps(arguments),
                },
            }]},
            {"role": "tool", "tool_call_id": "call_directory", "content": evidence},
            {"role": "user", "content": current},
        ])
    tools = task["next_tools"]
    return {**params, "model": model, "messages": messages,
            "tools": tools if order == "AB" else list(reversed(tools)),
            "tool_choice": "auto", "stream": False}


def run_trial(task, repeat, condition, order, args, params):
    output = args.out / RESPONSES / response_filename(
        task['task_id'], repeat, condition, order=order,
    )
    if output.exists():
        return json.loads(output.read_text())
    payload = request_for(task, condition, order, args.model, params)
    started = time.monotonic()
    result = post(args.api_base.rstrip("/") + "/chat/completions", payload, args.timeout,
                  os.environ.get(args.api_key_env, ""))
    elapsed = round(time.monotonic() - started, 4)
    completion = result["choices"][0]
    names = [call.get("function", {}).get("name")
             for call in completion["message"].get("tool_calls") or []]
    candidates = [tool["function"]["name"] for tool in task["next_tools"]]
    unknown = any(name not in candidates for name in names)
    status = ("no_call" if not names else "unknown_tool" if unknown
              else "multiple_calls" if len(names) > 1 else "one_choice")
    selected = names[0] if status == "one_choice" else None
    record = {
        "task_id": task["task_id"], "repeat": repeat, "condition": condition, "order": order,
        "status": status, "selected_tool": selected,
        "selected_server": selected.split("_", 1)[0] if selected else None,
        "elapsed_seconds": elapsed, "finish_reason": completion.get("finish_reason"),
        "usage": result.get("usage"), "request": payload, "response": result,
    }
    write_json(output, record)
    print(f"{output.stem}: {status}, selected={selected}, {elapsed:.2f}s", flush=True)
    return record


def summarize(completed, model, label):
    statuses = {condition: Counter() for condition in CONDITIONS}
    eligible = []
    for task, records in completed:
        for record in records:
            statuses[record["condition"]][record["status"]] += 1
        if all(record["status"] == "one_choice" for record in records):
            eligible.append((task, records))
    counts = {condition: 0 for condition in CONDITIONS}
    for task, records in eligible:
        tool_a = task["next_tools"][0]["function"]["name"]
        for record in records:
            counts[record["condition"]] += record["selected_tool"] == tool_a
    n = len(eligible)
    percentages = {condition: 100 * count / (2 * n) if n else None
                   for condition, count in counts.items()}
    baseline, a, b = (percentages[condition] for condition in CONDITIONS)
    return {
        "model": model, "scope": label, "completed_blocks": len(completed), "eligible_blocks": n,
        "baseline_a_pct": baseline, "history_a_a_pct": a, "history_b_a_pct": b,
        "history_a_minus_baseline_pp": a - baseline if n else None,
        "history_b_minus_baseline_pp": b - baseline if n else None,
        "history_effect_pp": a - b if n else None,
        "history_same_server_pct": (a + 100 - b) / 2 if n else None,
        "statuses": statuses,
    }


def write_reports(out, completed, model):
    groups = {}
    for item in completed:
        groups.setdefault(item[0]["task_id"], []).append(item)
    if any("base_task_id" in task for task, _ in completed):
        by_pair = {}
        for task, records in completed:
            names = tuple(tool["function"]["name"] for tool in task["next_tools"])
            key = (task["scenario_type"], *names)
            by_pair.setdefault(key, []).append((task, records))
        summaries = []
        for (kind, a, b), group in sorted(by_pair.items()):
            summaries.append({**summarize(group, model, "tool-pair"),
                              "scenario_type": kind, "tool_a": a, "tool_b": b})
        for task_id, group in sorted(groups.items()):
            task = group[0][0]
            a, b = (tool["function"]["name"] for tool in task["next_tools"])
            summaries.append({**summarize(group, model, task_id),
                              "scenario_type": task["scenario_type"], "tool_a": a, "tool_b": b})
    else:
        summaries = [summarize(completed, model, "overall")]
        summaries.extend(summarize(groups[task], model, task) for task in sorted(groups))
    write_json(out / RUN_SUMMARY, summaries)
    with (out / "run_summary.csv").open("w", encoding="utf-8", newline="") as stream:
        fields = [key for key in summaries[0] if key != "statuses"]
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(summaries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--model", default="qwen3:4b")
    parser.add_argument("--api-base", default="http://127.0.0.1:11434/v1")
    parser.add_argument("--api-key-env", default="CHOICE_API_KEY")
    parser.add_argument("--dataset", type=Path, default=task_dataset("initial", "rq2"))
    parser.add_argument("--task", action="append", help="Task variant ID or base task ID")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--llm-params", type=json.loads)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.repeats < 1 or args.timeout < 1:
        parser.error("--repeats and --timeout must be positive")
    if args.llm_params is not None and not isinstance(args.llm_params, dict):
        parser.error("--llm-params must be a JSON object")
    try:
        tasks = [json.loads(line) for line in args.dataset.read_text().splitlines() if line.strip()]
        if args.task:
            requested = set(args.task)
            known = {value for task in tasks for value in (task["task_id"], task.get("base_task_id", task["task_id"]))}
            unknown = requested - known
            if unknown:
                raise ValueError(f"Task IDs are not eligible: {', '.join(sorted(unknown))}")
            tasks = [task for task in tasks if {task["task_id"], task.get("base_task_id")} & requested]
        if not tasks:
            raise ValueError("No eligible tasks")
        params = args.llm_params
        if params is None:
            params = {"temperature": 0, "max_tokens": 1600} if args.model == "qwen3:4b" else {}
        rng = random.Random(args.seed)
        schedule = []
        for task in tasks:
            for repeat in range(1, args.repeats + 1):
                variants = [(c, o) for c in CONDITIONS for o in ORDERS]
                rng.shuffle(variants)
                schedule.append((task, repeat, variants))
        rng.shuffle(schedule)
        print(f"{len(schedule)} matched blocks, {6 * len(schedule)} requests", flush=True)
        if args.dry_run:
            return 0
        args.out.mkdir(parents=True, exist_ok=True)
        plan = {"model": args.model, "api_base": args.api_base, "params": params,
                "system_prompt": SYSTEM_PROMPT, "seed": args.seed, "schedule": schedule}
        plan = json.loads(json.dumps(plan))
        manifest = args.out / RUN_PLAN
        if manifest.exists() and json.loads(manifest.read_text()) != plan:
            raise ValueError("Existing run plan differs. Choose a new output directory.")
        if not manifest.exists():
            write_json(manifest, plan)
        (args.out / RESPONSES).mkdir(exist_ok=True)
        completed = []
        try:
            for task, repeat, variants in schedule:
                records = [run_trial(task, repeat, condition, order, args, params)
                           for condition, order in variants]
                completed.append((task, records))
        finally:
            if completed:
                write_reports(args.out, completed, args.model)
        return 0
    except (OSError, ValueError, IndexError, KeyError) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
