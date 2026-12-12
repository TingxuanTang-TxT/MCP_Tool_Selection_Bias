"""Names and paths shared by the experiment runners and the archived results."""
from functools import lru_cache
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BATCH_DIRS = {'initial': 'initial_batch', 'extension': 'extension_batch'}
RQ_DIRS = {'rq1': 'rq1_single_step', 'rq2': 'rq2_server_history'}
TOOL_INVENTORY = ROOT / 'tasks/tool_inventory.json'
RUN_PLAN = 'request_plan.json'
RUN_SUMMARY = 'run_summary.json'
RESPONSES = 'responses'
FACTOR_NAMES = {
    'order': 'presentation_order',
    'description': 'description_specificity',
    'token-cost': 'output_token_estimate',
    'provider': 'provider_label',
    'code-quality': 'code_quality_label',
}


def task_dataset(batch, rq):
    return ROOT/'tasks'/BATCH_DIRS[batch]/f'{RQ_DIRS[rq]}_pairs.jsonl'


def run_directory(parent, batch, model, rq):
    return parent/BATCH_DIRS[batch]/model/RQ_DIRS[rq]


@lru_cache(maxsize=1)
def task_names():
    path = ROOT/'tasks/task_catalog.json'
    rows = json.loads(path.read_text(encoding='utf-8'))
    return {row['id']: row['short_name'] for row in rows}


def filename_segment(value):
    return re.sub(r'[^a-z0-9]+', '_', value.lower()).strip('_')


def response_filename(task_id, repeat, condition, *, factor=None, order=None):
    """Keep the task, pair, repeat, and experimental condition visible."""
    base, marker, pair = task_id.rpartition('-P')
    if not marker or not pair.isdigit():
        base, pair = task_id, None
    short_name = task_names().get(base, filename_segment(base))
    fields = [short_name]
    if pair is not None:
        fields.append(f'pair_{int(pair):02d}')
    fields.append(f'repeat_{repeat:02d}')
    if factor is not None:
        fields.append(FACTOR_NAMES.get(factor, filename_segment(factor)))
    fields.append(filename_segment(condition))
    if order is not None:
        fields.append(f'order_{order.lower()}')
    return '__'.join(fields)+'.json'


def archived_trial_id(record):
    """Identify a primary trial for the existing paired analysis."""
    prefix = f"{record['task_id']}-r{record['repeat']:02d}"
    if 'factor' in record:
        return f"{prefix}-{record['factor']}-{record['condition']}"
    return f"{prefix}-{record['condition']}-{record['order']}"


def archived_response_name(record):
    return response_filename(
        record['task_id'], record['repeat'], record['condition'],
        factor=record.get('factor'), order=record.get('order'),
    )
