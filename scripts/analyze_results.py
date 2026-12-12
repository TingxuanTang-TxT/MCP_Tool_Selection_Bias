#!/usr/bin/env python3
"""Validate and aggregate the 20+20 tool-choice study without executing tools."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import compute_metrics as stats
import run_rq1_single_step as rq1_runner
import run_rq2_server_history as rq2_runner

from experiment_files import (
    RESPONSES, ROOT, RQ_DIRS, RUN_PLAN, archived_response_name,
    archived_trial_id, run_directory,
)
MODELS = ('qwen3-4b', 'llama3.1-8b', 'claude-sonnet-5-5', 'claude-haiku-5-5')
RQS = ('rq1', 'rq2')
COUNT = {'rq1': 300, 'rq2': 180}
SCHEDULE_KEY = {'rq1': 'pairs', 'rq2': 'schedule'}


def load_json(path):
    return json.loads(path.read_bytes())


def read_batch(folder):
    trials = {}
    for file in (folder / RESPONSES).glob('*.json'):
        record = load_json(file)
        key = archived_trial_id(record)
        assert file.name == archived_response_name(record) and key not in trials, file
        trials[key] = record
    return load_json(folder / RUN_PLAN), trials


def read_retries(root, model, rq):
    trials = {}
    folder = root/'results/truncation_retries'/model/RQ_DIRS[rq]/RESPONSES
    for file in folder.glob('*.json'):
        retry = load_json(file)
        key = retry['trial_id']
        source = root/'results/initial_batch'/retry['source_file']
        assert source.name == file.name and source.is_file() and key not in trials, file
        trials[key] = retry
    return trials


def requests_for(plan, rq):
    """Rebuild the expected API payloads from the archived run plan."""
    if rq == 'rq1':
        return {f"{p['task_id']}-r{p['repeat']:02d}-{p['factor']}-{c}":
                rq1_runner.make_request(p, c, plan['model'], plan['llm_params'])
                for p in plan['pairs'] for c in p['condition_order']}
    return {f"{t['task_id']}-r{r:02d}-{c}-{o}":
            (rq2_runner.request_for(t, c, o, plan['model'], plan['params']), None)
            for t, r, variants in plan['schedule'] for c, o in variants}


def comparable(plan):
    process_fields = {'model', 'api_base', 'inventory', 'params', 'llm_params'}
    return {key: value for key, value in plan.items() if key not in process_fields}


def status_for(names, offered):
    if not names:
        return 'no_call'
    if any(n not in offered for n in names):
        return 'unknown_tool'
    return 'one_choice' if len(names) == 1 else 'multiple_calls'


def validate(plan, trials, expected, batch_name, cloud_response_ids):
    """Check request identity and recompute the call status from the raw response."""
    assert trials.keys() == expected.keys(), batch_name
    for key, (request, mapping) in expected.items():
        record = trials[key]
        assert record['request'] == request, (batch_name, key, 'payload')
        raw = record['response']
        completion = raw['choices'][0]
        calls = [c['function']['name']
                 for c in completion['message'].get('tool_calls') or []]
        offered = {tool['function']['name'] for tool in request['tools']}
        assert len(offered) == 2, (batch_name, key, 'menu size')
        assert record['status'] == status_for(calls, offered), (batch_name, key, 'status')
        assert record['finish_reason'] == completion.get('finish_reason'), (batch_name, key, 'finish reason')
        assert record['usage'] == raw['usage'], (batch_name, key, 'usage')
        if mapping is not None:
            assert record['display_to_canonical'] == mapping, (batch_name, key, 'tool mapping')
            assert record['first_tool'] == (mapping.get(calls[0]) if calls else None), (batch_name, key)
        elif record['status'] == 'one_choice':
            assert record['selected_tool'] == calls[0], (batch_name, key)
        if plan['model'].startswith('claude-'):
            assert raw['model'] == plan['model'], (batch_name, key, 'returned model')
            assert raw['id'] not in cloud_response_ids, (batch_name, key, 'duplicate response')
            cloud_response_ids.add(raw['id'])


def score(rq, plan, trials, first_call=False):
    """Compute the paired contrasts using the chosen call inclusion rule."""
    if rq == 'rq1':
        return stats.rq1_statistics(stats.rq1_blocks(plan, trials, first_call))
    return stats.rq2_statistics(stats.rq2_blocks(plan, trials, first_call))


def collect(root):
    """Load both batches and check the shared schedule for all four models."""
    results = root / 'results'
    reference_model = MODELS[0]
    references = {
        (batch, rq): load_json(run_directory(results,batch,reference_model,rq)/RUN_PLAN)
        for batch in ('initial','extension') for rq in RQS
    }
    cloud_response_ids = set()
    records = {}
    for model in MODELS:
        records[model] = {}
        for rq in RQS:
            initial_plan, initial_trials = read_batch(run_directory(results, 'initial', model, rq))
            extension_plan, extension_trials = read_batch(run_directory(results, 'extension', model, rq))
            assert initial_plan['model'] == extension_plan['model']
            assert initial_plan['api_base'] == extension_plan['api_base']
            parameter_key = 'llm_params' if rq == 'rq1' else 'params'
            assert initial_plan[parameter_key] == extension_plan[parameter_key]
            batches = {
                'initial': (initial_plan, initial_trials),
                'extension': (extension_plan, extension_trials),
            }
            for batch, (plan, trials) in batches.items():
                expected = requests_for(plan, rq)
                assert len(expected) == COUNT[rq]
                assert comparable(plan) == comparable(references[batch, rq]), (model, rq, batch)
                validate(plan, trials, expected, (model, rq, batch), cloud_response_ids)
            assert not initial_trials.keys() & extension_trials.keys()
            schedule = SCHEDULE_KEY[rq]
            pooled_plan = {**initial_plan, schedule: initial_plan[schedule] + extension_plan[schedule]}
            pooled_trials = {**initial_trials, **extension_trials}
            records[model][rq] = {**batches, 'pooled': (pooled_plan, pooled_trials)}
    return records


def summarize(records, root):
    """Compute primary, common-support, and sensitivity estimates."""
    results = {}
    eligible = {}
    for model, rqs in records.items():
        results[model] = {}
        eligible[model] = {}
        for rq, batches in rqs.items():
            results[model][rq] = {
                batch: {
                    'coverage': stats.describe(trials),
                    'primary': score(rq, plan, trials),
                } for batch, (plan, trials) in batches.items()
            }
            plan, trials = batches['pooled']
            build = stats.rq1_blocks if rq == 'rq1' else stats.rq2_blocks
            eligible[model][rq] = build(plan, trials, False)
            pooled = results[model][rq]['pooled']
            if any(record['status'] == 'multiple_calls' for record in trials.values()):
                pooled['first_call_sensitivity'] = score(rq, plan, trials, first_call=True)
                if rq == 'rq1':
                    pooled['multiple_calls_by_factor'] = Counter(
                        r['factor'] for r in trials.values() if r['status']=='multiple_calls')
            retries = read_retries(root, model, rq)
            if retries:
                for key, retry in retries.items():
                    source = trials[key]
                    assert (source['status'], source['finish_reason']) == ('no_call', 'length')
                    assert {**source['request'],'max_tokens':retry['request']['max_tokens']} == retry['request']
                pooled['initial_higher_budget_sensitivity'] = score(rq, plan, {**trials, **retries})
                pooled['retry_count'] = len(retries)
    common_rq1 = stats.shared(eligible, 'rq1')
    common_rq2 = stats.shared(eligible, 'rq2')
    for model, model_blocks in eligible.items():
        rq1 = {factor: {key: value for key,value in blocks.items() if key in common_rq1[factor]}
               for factor,blocks in model_blocks['rq1'].items()}
        rq2 = {key: value for key,value in model_blocks['rq2'].items() if key in common_rq2}
        results[model]['rq1']['pooled']['common_support'] = stats.rq1_statistics(rq1)
        results[model]['rq2']['pooled']['common_support'] = stats.rq2_statistics(rq2)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true',
                        help='Compare with the archived aggregate instead of writing new output')
    parser.add_argument('--out', type=Path, default=ROOT/'reproduced/combined_results.json')
    args = parser.parse_args()

    provenance = load_json(ROOT/'results/data_provenance.json')
    for name, digest in provenance['task_files'].items():
        assert sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    records = collect(ROOT)
    results = summarize(records, ROOT)
    count = sum(group['pooled']['coverage']['requests']
                for model in results.values() for group in model.values())
    retries = sum(group['pooled'].get('retry_count', 0)
                  for model in results.values() for group in model.values())
    assert count == provenance['primary_requests'] == 3840
    assert retries == provenance['retry_requests'] == 80
    payload = {'primary_requests':count, 'original_retries':retries,
               'partner_archive_sha256':provenance['partner_archive_sha256'], 'models':results}
    if args.check:
        assert payload == load_json(ROOT/'results/combined_results.json')
        print('Verified 3,840 primary responses, 80 retries, and the archived aggregate.')
    else:
        out = args.out.resolve()
        archived = ROOT/'results'
        if out == archived or archived in out.parents:
            parser.error('Use an output path outside the archived results.')
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload,sort_keys=True,indent=2)+'\n', encoding='utf-8')
        print(f'Wrote {out}')


if __name__ == '__main__':
    main()
