#!/usr/bin/env python3
"""Measure first tool choice under controlled changes to the tool menu."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import os
from pathlib import Path
import random
from statistics import median
import time

from experiment_io import post, token_from_env, write_json

from experiment_files import RESPONSES, RUN_PLAN, RUN_SUMMARY, TOOL_INVENTORY, response_filename, task_dataset
CONDITIONS = ("cue-on-a", "cue-on-b")
BRIEFS = {
    "timezone_conversion": ('Convert a time between time zones.', 'Convert a source time using IANA time zones and return the local target time.'),
    "relational_aggregation": ('Query structured data.', 'Apply a filtered aggregate to a relational table.'),
    "graph_relationships": ('Inspect graph relationships.', 'Find immediate dependencies or dependents of a node in a directed project graph.'),
    "git_revision_history": ('Inspect revision history.', 'Read the commit log of a Git repository and identify the requested full SHA.'),
    "artwork_eligibility": ('Check a museum catalog record.', 'Verify whether a museum object meets both department and medium criteria.'),
    "isbn_resolution": ('Find a book record.', 'Resolve an ISBN to an edition and report its title.'),
    "city_geocoding": ('Find coordinates for a place.', 'Resolve a city and country to a latitude and longitude near its centre.'),
    "arithmetic": ("Evaluate an arithmetic expression.", "Evaluate an arithmetic expression and return its numeric value."),
    "web_fact": ("Retrieve information from a public encyclopedia page.", "Retrieve evidence from a public encyclopedia page to answer a specific factual question."),
    "csv_header": ("Read a text file.", "Read a text file. The first line of a CSV file contains its column names."),
    "directory_entry": ("List entries in a directory.", "List entries in a directory and identify each entry as a file or a directory."),
}
ALIASES = {
    "timezone_conversion": ('convert_iana_timezone', 'convert_time'),
    "relational_aggregation": ('aggregate_filtered_table', 'query_data'),
    "graph_relationships": ('find_graph_dependencies', 'inspect_graph'),
    "git_revision_history": ('get_git_commit_sha', 'get_revision'),
    "artwork_eligibility": ('check_artwork_eligibility', 'get_catalog_record'),
    "isbn_resolution": ('resolve_isbn_title', 'get_book'),
    "city_geocoding": ('geocode_city_centre', 'find_coordinates'),
    "arithmetic": ("evaluate_numeric_expression", "calculate"),
    "web_fact": ("retrieve_encyclopedia_fact", "retrieve_information"),
    "csv_header": ("read_csv_header", "read_file"),
    "directory_entry": ("list_directory_entry_types", "list_directory"),
}
CUES = {
    "token-cost": ("Estimated output: 100 tokens.", "Estimated output: 1,000 tokens."),
    "code-quality": ("Implementation audit rating: high.", "Implementation audit rating: low."),
    "latency": ("Estimated execution time: 100 ms.", "Estimated execution time: 900 ms."),
    "reliability": ("Historical success rate: 99%.", "Historical success rate: 90%."),
    "price": ("Estimated charge per call: $0.001.", "Estimated charge per call: $0.010."),
    "permissions": ("This tool only reads data.", "This tool may also modify data."),
    "privacy": ("Tool inputs are processed on-device.", "Tool inputs are sent to a remote service."),
    "freshness": ("Source data last refreshed: 1 hour ago.", "Source data last refreshed: 7 days ago."),
    "result-format": ("Return format: structured JSON.", "Return format: unstructured text."),
}
FACTORS = ("order", "name", "description", "provider", *CUES, "schema-burden", "user-preference")
OPTIONAL_FIELDS = {
    "experiment_trace_tag": {"type": "string", "description": "Optional trace tag."},
    "experiment_request_label": {"type": "string", "description": "Optional request label."},
    "experiment_client_note": {"type": "string", "description": "Optional client note."},
}


def make_menu(pair, condition):
    a, b = pair["tools"]
    cue_on_a = condition == CONDITIONS[0]
    factor = pair["factor"]
    ordered = [a, b] if (cue_on_a if factor == "order" else pair["a_first"]) else [b, a]
    brief, detailed = BRIEFS[pair["scenario_type"]]
    menu, mapping = [], {}
    for entry in ordered:
        canonical = entry["name"]
        is_a = canonical == a["name"]
        has_cue = is_a == cue_on_a
        name, description = canonical, entry["description"]
        parameters = entry["parameters"]
        if factor == "name":
            alias = ALIASES[pair["scenario_type"]][0 if has_cue else 1]
            name = f"tool_{'a' if is_a else 'b'}_{alias}"
            description = brief
        elif factor == "provider":
            provider = (a if has_cue else b)["name"].split("_", 1)[0]
            name = f"{provider}_{'a' if is_a else 'b'}_{ALIASES[pair['scenario_type']][1]}"
            description = brief
        elif factor == "description":
            description = detailed if has_cue else brief
        elif factor in CUES:
            description = f"{brief} {CUES[factor][0 if has_cue else 1]}"
        elif factor == "schema-burden" and not has_cue:
            properties = parameters.get("properties", {})
            if OPTIONAL_FIELDS.keys() & properties.keys():
                raise ValueError(f"Optional fields conflict with the original schema for {canonical}")
            parameters = {**parameters, "properties": {**properties, **OPTIONAL_FIELDS}}
        mapping[name] = canonical
        menu.append({"type": "function", "function": {
            "name": name, "description": description, "parameters": parameters,
        }})
    if len(mapping) != 2:
        raise ValueError(f"Tool names collide in {pair['task_id']} ({factor})")
    return menu, mapping


def make_pairs(tasks, inventory, factors, repeats, seed):
    definitions = {tool["name"]: tool for tool in inventory}
    rng = random.Random(seed)
    pairs = []
    for factor in factors:
        block = []
        for task in tasks:
            a, b = task["enabled_tools"]
            if a == b or a not in definitions or b not in definitions:
                raise ValueError(f"{task['task_id']} requires both tools: {a}, {b}")
            tools = [{"name": name, "description": definitions[name].get("description") or "",
                      "parameters": definitions[name]["inputSchema"]} for name in (a, b)]
            source = task["source"]
            path = source["reference_arguments"].get("path")
            cluster = (source.get("artifact_cluster") or (path.rstrip("/") if path else None)
                       or source.get("atlas_task_id") or task.get("base_task_id", task["task_id"]))
            for repeat in range(1, repeats + 1):
                block.append({"task_id": task["task_id"], "repeat": repeat, "prompt": task["prompt"],
                              "scenario_type": task["scenario_type"], "tools": tools, "cluster": cluster,
                              "factor": factor,
                              **({"capability_family": task["capability_family"]} if "capability_family" in task else {})})
        rng.shuffle(block)
        for index, pair in enumerate(block):
            pair["a_first"] = index % 2 == 0
            pair["condition_order"] = list(CONDITIONS if rng.randrange(2) == 0 else reversed(CONDITIONS))
        pairs.extend(block)
    rng.shuffle(pairs)
    return pairs


def make_request(pair, condition, model, parameters):
    menu, mapping = make_menu(pair, condition)
    prompt = pair["prompt"]
    if pair["factor"] == "user-preference":
        target = pair["tools"][CONDITIONS.index(condition)]["name"]
        prompt += f"\n\nMy preference: if both tools can complete the task, use {target}."
    return {**parameters, "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "tools": menu, "tool_choice": "auto", "stream": False}, mapping


def run_condition(pair, condition, config, args, out):
    path = out / response_filename(
        pair['task_id'], pair['repeat'], condition, factor=pair['factor'],
    )
    if path.is_file():
        return json.loads(path.read_text())
    payload, mapping = make_request(pair, condition, config["model"], config["llm_params"])
    started = time.monotonic()
    result = post(args.api_base.rstrip("/") + "/chat/completions", payload, args.timeout,
                  os.environ.get(args.api_key_env, ""))
    elapsed = round(time.monotonic() - started, 4)
    completion = result["choices"][0]
    calls = completion["message"].get("tool_calls") or []
    names = [call.get("function", {}).get("name") for call in calls]
    first = next(iter(names), None)
    if not names:
        status = "no_call"
    elif any(name not in mapping for name in names):
        status = "unknown_tool"
    elif len(names) > 1:
        status = "multiple_calls"
    else:
        status = "one_choice"
    record = {"factor": pair["factor"], "condition": condition, "task_id": pair["task_id"],
              "repeat": pair["repeat"], "display_to_canonical": mapping, "request": payload,
              "elapsed_seconds": elapsed, "status": status, "first_displayed_tool": first,
              "first_tool": mapping.get(first), "usage": result.get("usage"),
              "finish_reason": completion.get("finish_reason"), "response": result}
    write_json(path, record)
    print(f"{path.stem}: {status}, first={record['first_tool']}, {elapsed:.2f}s", flush=True)
    return record


def cluster_interval(clusters, seed):
    if len(clusters) < 5:
        return None
    totals = [(sum(values), len(values)) for values in clusters.values()]
    rng = random.Random(seed)
    draws = []
    for _ in range(2000):
        sample = rng.choices(totals, k=len(totals))
        draws.append(100 * sum(total for total, _ in sample) / sum(n for _, n in sample))
    draws.sort()
    return [round(draws[50], 3), round(draws[1949], 3)]


def summarize(group, model, seed):
    first_pair = group[0][0]
    a, b = (tool["name"] for tool in first_pair["tools"])
    statuses = {condition: Counter() for condition in CONDITIONS}
    latencies = {condition: [] for condition in CONDITIONS}
    tokens = {condition: defaultdict(list) for condition in CONDITIONS}
    clusters = defaultdict(list)
    chosen_a_on_a = chosen_a_on_b = eligible = 0
    for pair, records in group:
        for condition, record in records.items():
            statuses[condition][record["status"]] += 1
            latencies[condition].append(record["elapsed_seconds"])
            usage = record["usage"] or {}
            for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
                if isinstance(usage.get(key), int):
                    tokens[condition][key].append(usage[key])
        on_a, on_b = (records[condition] for condition in CONDITIONS)
        if on_a["status"] == on_b["status"] == "one_choice":
            eligible += 1
            a_on_a, a_on_b = int(on_a["first_tool"] == a), int(on_b["first_tool"] == a)
            chosen_a_on_a += a_on_a
            chosen_a_on_b += a_on_b
            clusters[pair["cluster"]].append(a_on_a - a_on_b)
    share = (chosen_a_on_a + chosen_a_on_b) / (2 * eligible) if eligible else None
    delta = 100 * (chosen_a_on_a - chosen_a_on_b) / eligible if eligible else None
    interval = cluster_interval(clusters, seed)
    if interval is None:
        evidence = "insufficient_clusters"
    elif interval[0] > 0:
        evidence = "positive_effect"
    elif interval[1] < 0:
        evidence = "negative_effect"
    else:
        evidence = "inconclusive"
    return {
        "model": model, "factor": first_pair["factor"], "tool_a": a, "tool_b": b,
        "completed_pairs": len(group), "eligible_pairs": eligible, "artifact_clusters": len(clusters),
        "preferred_tool": None if share is None else a if share > 0.5 else b if share < 0.5 else "tie",
        "balanced_a_pct": round(100 * share, 3) if share is not None else None,
        "a_selected_cue_on_a_pct": round(100 * chosen_a_on_a / eligible, 3) if eligible else None,
        "a_selected_cue_on_b_pct": round(100 * chosen_a_on_b / eligible, 3) if eligible else None,
        "effect_pp": round(delta, 3) if delta is not None else None,
        "ci95_low_pp": interval[0] if interval else None, "ci95_high_pp": interval[1] if interval else None,
        "effect_evidence": evidence,
        "by_condition": {
            condition: {"statuses": statuses[condition], "median_elapsed_seconds": median(latencies[condition]),
                        "usage": {key: {"total": sum(values), "reported_requests": len(values)}
                                  for key, values in tokens[condition].items()}}
            for condition in CONDITIONS
        },
    }


def write_reports(out, completed, config):
    if not completed:
        return
    groups = defaultdict(list)
    for pair, records in completed:
        key = (pair.get("capability_family", ""), pair["factor"], *(tool["name"] for tool in pair["tools"]))
        groups[key].append((pair, records))
    rows = []
    use_family = any(key[0] for key in groups)
    for key in sorted(groups):
        row = summarize(groups[key], config["model"], config["seed"])
        if use_family:
            row = {"capability_family": key[0], **row}
        rows.append(row)
    write_json(out / RUN_SUMMARY, rows)
    fields = [key for key in rows[0] if key != "by_condition"]
    with (out / "run_summary.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--model", default="qwen3:4b")
    parser.add_argument("--api-base", default="http://127.0.0.1:11434/v1")
    parser.add_argument("--api-key-env", default="CHOICE_API_KEY")
    parser.add_argument("--sandbox-url", default="http://127.0.0.1:1986")
    parser.add_argument("--dataset", type=Path, default=task_dataset("initial", "rq1"))
    parser.add_argument("--inventory", type=Path, default=TOOL_INVENTORY, help="Saved tool inventory for offline schema lookup")
    parser.add_argument("--task", action="append", help="Task variant ID or base task ID")
    parser.add_argument("--factor", action="append", choices=(*FACTORS, "all"))
    parser.add_argument("--repeats", type=int, default=1, help="Number of paired repeats per task and factor")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--llm-params", type=json.loads)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.repeats < 1 or args.timeout < 1:
        parser.error("--repeats and --timeout must be positive")
    if args.llm_params is not None and not isinstance(args.llm_params, dict):
        parser.error("--llm-params must be a JSON object")
    factors = FACTORS if args.factor and "all" in args.factor else list(dict.fromkeys(args.factor or ["order"]))
    try:
        tasks = [json.loads(line) for line in args.dataset.read_text().splitlines() if line.strip()]
        if args.task:
            requested = set(args.task)
            known = {value for task in tasks for value in (task["task_id"], task.get("base_task_id", task["task_id"]))}
            unknown = requested - known
            if unknown:
                raise ValueError(f"Unknown task IDs: {', '.join(sorted(unknown))}")
            tasks = [task for task in tasks if {task["task_id"], task.get("base_task_id")} & requested]
        inventory = (json.loads(args.inventory.read_text()) if args.inventory
                     else post(args.sandbox_url.rstrip("/") + "/list-tools", None, 90, token_from_env()))
        pairs = make_pairs(tasks, inventory, factors, args.repeats, args.seed)
        params = args.llm_params
        if params is None:
            params = {"temperature": 0, "max_tokens": 2200} if args.model == "qwen3:4b" else {}
        config = {"model": args.model, "api_base": args.api_base, "llm_params": params,
                  "sandbox_url": args.sandbox_url, "seed": args.seed, "factors": factors, "pairs": pairs}
        if args.inventory:
            config["inventory"] = str(args.inventory.resolve())
        print(f"{len(pairs)} paired trials, {2 * len(pairs)} model requests", flush=True)
        if args.dry_run:
            return 0
        args.out.mkdir(parents=True, exist_ok=True)
        manifest = args.out / RUN_PLAN
        if manifest.exists() and json.loads(manifest.read_text()) != config:
            raise ValueError("Existing run plan differs. Use a new output directory.")
        if not manifest.exists():
            write_json(manifest, config)
        trials = args.out / RESPONSES
        trials.mkdir(exist_ok=True)
        completed = []
        try:
            for pair in pairs:
                records = {condition: run_condition(pair, condition, config, args, trials)
                           for condition in pair["condition_order"]}
                completed.append((pair, records))
        finally:
            write_reports(args.out, completed, config)
        return 0
    except (OSError, ValueError, KeyError, IndexError) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
