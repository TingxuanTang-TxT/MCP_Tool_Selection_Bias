#!/usr/bin/env python3
"""Verify the archived responses and recompute the reported tool-choice metrics."""
from collections import Counter
from hashlib import sha256

from . import metrics
from .experiment import (
    MODELS, ROOT, classify, filename, load_design, read_json, requests_for,
    trial_id, write_json,
)

BLOCKS = {"rq1": metrics.rq1_blocks, "rq2": metrics.rq2_blocks}
SCORE = {"rq1": metrics.rq1_statistics, "rq2": metrics.rq2_statistics}
ARCHIVE = ROOT / "results"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_response(path, payload, mapping):
    record = read_json(path)
    require(record["request"] == payload, f"Request mismatch: {path}")
    raw = record["response"]
    status, chosen = classify(raw, mapping)
    logged = record.get("selected_tool", record.get("first_tool"))
    require(record["status"] == status, f"Call status mismatch: {path}")
    if status == "one_choice":
        require(logged == chosen, f"Selected tool mismatch: {path}")
    require(record["finish_reason"] == raw["choices"][0].get("finish_reason"),
            f"Finish reason mismatch: {path}")
    require(record["usage"] == raw.get("usage"), f"Usage mismatch: {path}")
    if "display_to_canonical" in record:
        require(record["display_to_canonical"] == mapping, f"Tool mapping mismatch: {path}")
    if status == "multiple_calls":
        record["display_to_canonical"] = mapping
    return record


def collect(root, rq, model, design, names, cloud_ids, make_request):
    folder = root / rq / model
    trials, retries = {}, {}
    primary_files = set()
    retry_files = set()
    for spec, payload, mapping in requests_for(rq, design, model, make_request):
        key = trial_id(spec)
        path = folder / "responses" / filename(spec, names)
        record = load_response(path, payload, mapping)
        require(all(record[k] == v for k, v in spec.items()), f"Trial mismatch: {path}")
        require(key not in trials, f"Duplicate trial: {path}")
        if model.startswith("claude-"):
            raw = record["response"]
            require(raw["model"] == payload["model"], f"Returned model mismatch: {path}")
            require(raw["id"] not in cloud_ids, f"Duplicate Claude response: {path}")
            cloud_ids.add(raw["id"])
        trials[key] = record
        primary_files.add(path)
        retry_path = folder / "sensitivity_responses" / path.name
        if not retry_path.is_file():
            continue
        retry = read_json(retry_path)
        max_tokens = retry["request"]["max_tokens"]
        require(record["status"] == "no_call" and record["finish_reason"] == "length",
                f"Expected a capped response: {path}")
        require(max_tokens > payload["max_tokens"], f"Expected a higher budget: {retry_path}")
        retry = load_response(retry_path, {**payload, "max_tokens": max_tokens}, mapping)
        require(retry["trial_id"] == key and root / retry["source_file"] == path,
                f"Sensitivity source mismatch: {retry_path}")
        retries[key] = retry
        retry_files.add(retry_path)

    require(primary_files == set((folder / "responses").glob("*.json")),
            f"Unexpected primary files: {folder}")
    require(retry_files == set((folder / "sensitivity_responses").glob("*.json")),
            f"Unexpected sensitivity files: {folder}")
    return trials, retries


def summarize(root, rq, make_request):
    result = {"primary_requests": 0, "sensitivity_requests": 0, "models": {}}
    design, names = load_design(rq)
    eligible, cloud_ids = {}, set()
    for model in MODELS:
        trials, retries = collect(root, rq, model, design, names, cloud_ids, make_request)
        primary = BLOCKS[rq](design, trials, False)
        eligible[model] = {rq: primary}
        summary = {"coverage": metrics.describe(trials), "primary": SCORE[rq](primary)}
        multiple = [response for response in trials.values()
                    if response["status"] == "multiple_calls"]
        if multiple:
            summary["first_call_sensitivity"] = SCORE[rq](BLOCKS[rq](design, trials, True))
            if rq == "rq1":
                summary["multiple_calls_by_factor"] = Counter(row["factor"] for row in multiple)
        if retries:
            summary["retry_count"] = len(retries)
            summary["higher_budget_sensitivity"] = SCORE[rq](
                BLOCKS[rq](design, {**trials, **retries}, False))
        result["models"][model] = summary
        result["primary_requests"] += len(trials)
        result["sensitivity_requests"] += len(retries)

    common = metrics.shared(eligible, rq)
    for model, blocks in eligible.items():
        if rq == "rq1":
            filtered = {factor: {k: v for k, v in group.items() if k in common[factor]}
                        for factor, group in blocks[rq].items()}
        else:
            filtered = {k: v for k, v in blocks[rq].items() if k in common}
        result["models"][model]["common_support"] = SCORE[rq](filtered)
    return result


def verify(rq, make_request):
    for name, digest in read_json(ARCHIVE / "input_checksums.json").items():
        actual = sha256((ROOT / name).read_bytes()).hexdigest()
        require(actual == digest, f"Input checksum mismatch: {name}")
    result = summarize(ARCHIVE, rq, make_request)
    expected = {model: data[rq] for model, data in
                read_json(ARCHIVE / "summary.json")["models"].items()}
    require(result["models"] == expected, f"{rq.upper()} differs from the submitted summary.")
    print(f"Verified {rq.upper()}: {result['primary_requests']:,} primary responses, "
          f"{result['sensitivity_requests']} sensitivity responses, and the submitted metrics.")


def analyze(root, rq, make_request):
    if root == ARCHIVE or ARCHIVE in root.parents:
        raise ValueError("Choose a results directory outside the archive.")
    result = summarize(root, rq, make_request)
    output = root / rq / "summary.json"
    write_json(output, result)
    print(f"Wrote {output}")
