#!/usr/bin/env python3
"""12-03-2026: bounded final report rebuild after all owned judge jobs end.

Default is a read-only readiness check. --finalize rebuilds reports, never
scores new prompts, changes bank labels, commits, or pushes.
"""
import argparse
import datetime
import json
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

E = Path(__file__).resolve().parents[1]
TZ = ZoneInfo('America/Los_Angeles')
DEADLINE = datetime.datetime(2026, 12, 3, 15, 25, tzinfo=TZ)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--finalize', action='store_true')
    args = parser.parse_args()
    pending = []
    for model in ['carbon', 'opus', 'opus_cc_su']:
        path = E / 'results' / f'{model}_reset_12-03-2026.log'
        if not path.exists() or f'SCHEDULE_END {model}' not in path.read_text():
            pending.append(model)
    astra = E / 'results/astra_full_12-03-2026.log'
    if not astra.exists() or ' END ' not in astra.read_text():
        pending.append('astra')
    print(json.dumps({'date': '12-03-2026', 'pending': pending,
                      'ready': not pending}), flush=True)
    if pending:
        raise SystemExit(2)
    if not args.finalize:
        return
    now = datetime.datetime.now(TZ)
    if now >= DEADLINE:
        raise SystemExit('Final rebuild deadline reached; preserve checkpoint.')
    commands = [
        [sys.executable, str(E / 'scripts/analyze.py')],
        [sys.executable, str(E / 'scripts/verify.py'), '--reproduce'],
        [sys.executable, str(E / 'scripts/test_analysis.py')],
        [sys.executable, str(E / 'scripts/audit_response_format.py')],
        [sys.executable, str(E / 'scripts/report.py'), '--final'],
        [sys.executable, str(E / 'scripts/plot_scores.py')],
        [sys.executable, str(E / 'scripts/render_bank_and_tex.py'), '--final'],
        [sys.executable,
         str(Path.home() / '.codex/skills/mega-tech-report/build_mega_report.py'),
         '--latex-dir', str(E / 'latex')],
    ]
    record = {'date': '12-03-2026', 'started': now.isoformat(), 'steps': []}
    with (E / 'results/final_rebuild_12-03-2026.log').open('w') as log:
        log.write('12-03-2026: final deterministic report rebuild\n')
        for command in commands:
            remaining = (DEADLINE - datetime.datetime.now(TZ)).total_seconds()
            if remaining <= 0:
                raise SystemExit('Final rebuild deadline reached.')
            log.write('RUN ' + ' '.join(command) + '\n')
            log.flush()
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT,
                                    timeout=min(remaining, 180), check=True)
            record['steps'].append({'script': Path(command[1]).name,
                                    'returncode': result.returncode})
        log.write('PASS: all final rebuild steps completed\n')
    record['finished'] = datetime.datetime.now(TZ).isoformat()
    record['remaining_manual_checks'] = [
        'inspect final PDF and figures', 'update handoff and registry',
        'inspect exact staged diff and scan secrets',
        'commit, pull --rebase, push and verify main',
        'finish status and agent-sync log; remove owned temporary checkouts',
    ]
    (E / 'results/final_rebuild_12-03-2026.json').write_text(
        json.dumps(record, indent=2) + '\n')
    print('Final reports rebuilt; manual publication checks remain.', flush=True)


if __name__ == '__main__':
    main()
