#!/usr/bin/env python3
"""Run the frozen MCP tool-choice batches using the reported model settings."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from experiment_files import ROOT, TOOL_INVENTORY, run_directory, task_dataset
MODELS = {
    'qwen3-4b': ('qwen3:4b', 'local', 900),
    'llama3.1-8b': ('llama3.1:8b-ai4se-4k', 'local', 300),
    'claude-sonnet-5-5': ('claude-sonnet-5-5', 'claude', 300),
    'claude-haiku-5-5': ('claude-haiku-5-5', 'claude', 300),
}
DEPLOYMENTS = {
    'local': ('http://127.0.0.1:11434/v1', 'OLLAMA_API_KEY',
              {'temperature':0, 'max_tokens':2200}),
    'claude': ('https://api.anthropic.com/v1', 'ANTHROPIC_API_KEY',
               {'max_tokens':4096}),
}
RUNNERS = {'rq1':'run_rq1_single_step.py', 'rq2':'run_rq2_server_history.py'}
FACTORS = ('order', 'description', 'token-cost', 'provider', 'code-quality')
BATCHES = ('initial', 'extension')


def command_for(batch, name, rq, out):
    model, deployment, timeout = MODELS[name]
    api, key_env, params = DEPLOYMENTS[deployment]
    cmd = [
        sys.executable, '-B', str(ROOT / 'scripts' / RUNNERS[rq]),
        '--dataset', str(task_dataset(batch, rq)),
        '--out', str(run_directory(out, batch, name, rq)),
        '--model', model, '--api-base', api, '--api-key-env', key_env,
        '--llm-params', json.dumps(params), '--seed', '42', '--repeats', '1',
        '--timeout', str(timeout),
    ]
    if rq == 'rq1':
        cmd.extend(('--inventory', str(TOOL_INVENTORY)))
        for factor in FACTORS:
            cmd.extend(('--factor', factor))
    return cmd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', choices=('all', *MODELS), default='all')
    parser.add_argument('--batch', choices=('both', *BATCHES), default='both')
    parser.add_argument('--rq', choices=('both', *RUNNERS), default='both')
    parser.add_argument('--out', type=Path, default=ROOT/'reproduced/primary_runs')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()

    models = tuple(MODELS) if args.model == 'all' else (args.model,)
    batches = BATCHES if args.batch == 'both' else (args.batch,)
    rqs = tuple(RUNNERS) if args.rq == 'both' else (args.rq,)
    out = args.out.resolve()
    archived = ROOT/'results'
    if not args.dry_run:
        if out == archived or archived in out.parents:
            parser.error('Use an output directory outside the archived results.')
        if any(MODELS[name][1] == 'claude' for name in models):
            if not os.environ.get('ANTHROPIC_API_KEY', '').strip():
                parser.error('Set ANTHROPIC_API_KEY to run the Claude models.')
    for batch in batches:
        for model in models:
            for rq in rqs:
                print(f'{batch} / {model} / {rq}', flush=True)
                command = command_for(batch, model, rq, out)
                if args.dry_run:
                    command.append('--dry-run')
                result = subprocess.run(command)
                if result.returncode:
                    return result.returncode
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
