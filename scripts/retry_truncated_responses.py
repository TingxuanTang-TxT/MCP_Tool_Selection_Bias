#!/usr/bin/env python3
"""Reissue capped tool-choice requests with a larger generation budget."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from experiment_files import RESPONSES, ROOT, archived_trial_id

RUNS = ROOT/'results/initial_batch'
API_URL = 'http://127.0.0.1:11434/v1/chat/completions'
BATCHES = {
    'llama3.1-8b/rq1_single_step': ('llama3.1:8b-ai4se-4k', 3500, 1),
    'llama3.1-8b/rq2_server_history': ('llama3.1:8b-ai4se-4k', 3500, 0),
    'qwen3-4b/rq1_single_step': ('qwen3:4b', 4096, 54),
    'qwen3-4b/rq2_server_history': ('qwen3:4b', 4096, 25),
}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path, value):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


def build_plan():
    plan = []
    for batch, (model, limit, expected) in BATCHES.items():
        count = 0
        responses = [(path, read_json(path)) for path in (RUNS / batch / RESPONSES).glob('*.json')]
        for path, original in sorted(responses, key=lambda item: archived_trial_id(item[1])):
            if (original['status'], original['finish_reason']) != ('no_call', 'length'):
                continue
            request = original['request']
            if request['model'] != model or request['max_tokens'] != 2200:
                raise ValueError(f'Unexpected original configuration: {path}')
            if model.startswith('llama') and original['usage']['prompt_tokens'] + limit >= 4096:
                raise ValueError(f'The retry would exceed the Llama context window: {path}')
            plan.append({
                'source_batch': batch,
                'source_file': str(path.relative_to(RUNS)),
                'trial_id': archived_trial_id(original),
                'request': {**request, 'max_tokens': limit},
            })
            count += 1
        if count != expected:
            raise ValueError(f'{batch}: expected {expected} truncations, found {count}')
    return plan


def call_model(payload):
    request = Request(API_URL, json.dumps(payload).encode('utf-8'),
                      {'Content-Type': 'application/json'}, method='POST')
    for attempt in range(3):
        try:
            start = time.monotonic()
            with urlopen(request, timeout=900) as response:
                return json.load(response), round(time.monotonic() - start, 4)
        except HTTPError as error:
            if error.code not in {408, 429, 500, 502, 503, 504} or attempt == 2:
                raise
            reason = f'HTTP {error.code}'
        except (OSError, URLError) as error:
            if attempt == 2:
                raise
            reason = str(error)
        delay = 15 * (attempt + 1)
        print(f'Transport error ({reason}). Retrying in {delay} seconds.', flush=True)
        time.sleep(delay)


def run_trial(trial):
    original = read_json(RUNS / trial['source_file'])
    request = trial['request']
    response, elapsed = call_model(request)
    choice = response['choices'][0]
    calls = choice['message'].get('tool_calls') or []
    tools = [call.get('function', {}).get('name') for call in calls]
    names = [tool['function']['name'] for tool in request['tools']]
    mapping = original.get('display_to_canonical', dict(zip(names, names)))
    if not tools:
        status = 'no_call'
    elif any(name not in mapping for name in tools):
        status = 'unknown_tool'
    elif len(tools) > 1:
        status = 'multiple_calls'
    else:
        status = 'one_choice'
    return {
        **trial, 'status': status, 'finish_reason': choice.get('finish_reason'),
        'selected_tool': mapping[tools[0]] if status == 'one_choice' else None,
        'elapsed_seconds': elapsed, 'usage': response.get('usage'), 'response': response,
    }


def write_summary(records, out):
    counts = defaultdict(Counter)
    for record in records:
        batch = record['source_batch']
        counts[batch][record['status']] += 1
        if record['status'] == 'no_call' and record['finish_reason'] == 'length':
            counts[batch]['still_truncated'] += 1
    write_json(out / 'retry_summary.json', {
        'completed': len(records),
        'batches': {batch: {'planned': details[2], **counts[batch]}
                    for batch, details in BATCHES.items()},
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--out', type=Path, default=ROOT/'reproduced/truncation_retries')
    args = parser.parse_args()
    plan = build_plan()
    print(f'{len(plan)} truncated requests selected', flush=True)
    if args.dry_run:
        return
    out = args.out.resolve()
    archived = ROOT/'results'
    if out == archived or archived in out.parents:
        parser.error('Use an output directory outside the archived results.')
    out.mkdir(parents=True, exist_ok=True)
    path = out / 'retry_plan.json'
    if path.is_file() and read_json(path) != plan:
        raise ValueError('The retry plan differs from the saved plan.')
    if not path.is_file():
        write_json(path, plan)
    records = []
    for index, trial in enumerate(plan, 1):
        folder = out / trial['source_batch'] / RESPONSES
        folder.mkdir(parents=True, exist_ok=True)
        output = folder / Path(trial['source_file']).name
        if output.is_file():
            record = read_json(output)
            if record['request'] != trial['request']:
                raise ValueError(f'Unexpected cached request: {output}')
        else:
            record = run_trial(trial)
            write_json(output, record)
            print(f"{index}/{len(plan)} {trial['trial_id']}: {record['status']} "
                  f"({record['finish_reason']}, {record['elapsed_seconds']:.2f}s)", flush=True)
        records.append(record)
        write_summary(records, out)


if __name__ == '__main__':
    main()
