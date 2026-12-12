#!/usr/bin/env python3
"""Aggregate the frozen primary results and the paired contrasts."""
from collections import Counter, defaultdict
import json
import random
from statistics import median

MODELS = ('qwen3-4b', 'llama3.1-8b', 'claude-sonnet-5-5', 'claude-haiku-5-5')
FACTORS = ('order', 'description', 'provider', 'token-cost', 'code-quality')
HISTORY = ('baseline', 'history-a', 'history-b')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def percentage(numerator, denominator):
    return round(100 * numerator / denominator, 2) if denominator else None


def task_interval(cluster_values):
    """Use the base task as the resampling unit because tool pairs share tasks."""
    clusters = list(cluster_values.values())
    if len(clusters) < 5:
        return None
    totals = [(sum(values), len(values)) for values in clusters]
    rng = random.Random(42)
    draws = []
    for _ in range(10000):
        sample = rng.choices(totals, k=len(totals))
        draws.append(100 * sum(total for total, _ in sample) / sum(n for _, n in sample))
    draws.sort()
    return [round(draws[249], 2), round(draws[9749], 2)]


def describe(trials):
    token_fields = ('prompt_tokens', 'completion_tokens', 'total_tokens')
    return {
        'requests': len(trials),
        'statuses': dict(Counter(record['status'] for record in trials.values())),
        'finish_reasons': dict(Counter(record['finish_reason'] for record in trials.values())),
        'usage': {key: {
            'total': sum(values), 'median': median(values) if values else None,
            'reported_requests': len(values),
        } for key, values in ((key, [(record.get('usage') or {})[key] for record in trials.values()
                                      if key in (record.get('usage') or {})]) for key in token_fields)},
        'median_request_seconds': round(median(record['elapsed_seconds'] for record in trials.values()), 2),
    }


def select(record, allow_multiple):
    if record['status'] == 'one_choice':
        return record['selected_tool'] if 'selected_tool' in record else record['first_tool']
    if allow_multiple and record['status'] == 'multiple_calls':
        first = record['response']['choices'][0]['message']['tool_calls'][0]['function']['name']
        return record.get('display_to_canonical', {}).get(first, first)
    return None


def rq1_blocks(plan, trials, allow_multiple):
    groups = {factor: {} for factor in FACTORS}
    for pair in plan['pairs']:
        task_id, repeat, factor = (pair[key] for key in ('task_id', 'repeat', 'factor'))
        names = tuple(tool['name'] for tool in pair['tools'])
        picks = tuple(select(trials[f'{task_id}-r{repeat:02d}-{factor}-{condition}'], allow_multiple)
                      for condition in ('cue-on-a', 'cue-on-b'))
        if all(picks):
            groups[factor][task_id, repeat] = (names, picks)
    return groups


def rq2_blocks(plan, trials, allow_multiple):
    groups = {}
    for task, repeat, conditions in plan['schedule']:
        task_id = task['task_id']
        names = tuple(tool['function']['name'] for tool in task['next_tools'])
        picks = {condition: tuple(select(trials[f'{task_id}-r{repeat:02d}-{condition}-{order}'], allow_multiple)
                                  for order in ('AB', 'BA')) for condition in HISTORY}
        if all(pick for pair in picks.values() for pick in pair):
            groups[task_id, repeat] = (names, picks)
    return groups


def rq1_statistics(groups):
    results = {}
    for factor, blocks in groups.items():
        follows = Counter()
        clusters = defaultdict(list)
        rankings = defaultdict(lambda: defaultdict(Counter))
        for (task_id, repeat), (names, (x, y)) in blocks.items():
            base = task_id.rsplit('-P', 1)[0]
            a, b = names
            difference = int(x == a) - int(y == a)
            clusters[base].append(difference)
            follows[difference] += 1
            if factor == 'order':
                for name in names:
                    rankings[base][name].update({'choices': int(x == name) + int(y == name), 'offers': 2})
        n = len(blocks)
        results[factor] = {
            'effect_pp': percentage(follows[1] - follows[-1], n), 'eligible_pairs': n,
            'task_clusters': len(clusters), 'followed_cue': follows[1],
            'switched_against_cue': follows[-1], 'kept_same_tool': follows[0],
            'descriptive_task_bootstrap_95_pp': task_interval(clusters),
        }
        if factor == 'order':
            results[factor]['tool_preferences_by_task'] = rankings
    return results


def rq2_statistics(blocks):
    clusters = defaultdict(list)
    counts = Counter()
    for (task_id, repeat), (names, picks) in blocks.items():
        a, b = names
        selected_a = {c: picks[c].count(a) for c in HISTORY}
        counts.update(selected_a)
        clusters[task_id.rsplit('-P', 1)[0]].append((selected_a['history-a'] - selected_a['history-b']) / 2)
    n = len(blocks)
    difference = counts['history-a'] - counts['history-b']
    same = 2 * n + difference
    return {
        'eligible_blocks': n, 'task_clusters': len(clusters),
        'selected_a_pct': {c: percentage(counts[c], 2 * n) for c in HISTORY},
        'history_effect_pp': percentage(difference, 2 * n),
        'same_server_choices': same, 'history_requests': 4 * n,
        'same_server_pct': percentage(same, 4 * n),
        'descriptive_task_bootstrap_95_pp': task_interval(clusters),
        'task_contributions': {base: {'eligible_blocks': len(values), 'effect_pp': percentage(sum(values), len(values))}
                               for base, values in sorted(clusters.items())},
    }


def shared(models, rq):
    groups = [results[rq] for results in models.values()]
    if rq == 'rq1':
        return {factor: set.intersection(*(set(result[factor]) for result in groups)) for factor in FACTORS}
    return set.intersection(*(set(result) for result in groups))
