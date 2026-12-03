#!/usr/bin/env python3
"""12-03-2026: post-hoc formatting audit; never changes accepted forecasts."""
import collections
import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

E = Path(__file__).resolve().parents[1]
groups = collections.defaultdict(lambda: {
    'accepted': 0, 'pure_json_object': 0, 'exact_requested_keys': 0,
    'rationale_at_most_100_whitespace_words': 0, 'max_rationale_words': 0,
    'deviations': [],
})
for path in sorted((E / 'forecasts').glob('*.json')):
    record = json.loads(path.read_text())
    if record['status'] != 'ok':
        continue
    result = record['parsed']
    group = groups[record['model_key'] + '|' + record['mode']]
    raw = record['attempts'][-1]['raw_response']
    try:
        strict = json.loads(raw)
        pure = isinstance(strict, dict)
    except ValueError:
        pure = False
    exact = set(result) == {'p_defective', 'assessment_class', 'rationale'}
    words = len(result['rationale'].split())
    group['accepted'] += 1
    group['pure_json_object'] += pure
    group['exact_requested_keys'] += exact
    group['rationale_at_most_100_whitespace_words'] += words <= 100
    group['max_rationale_words'] = max(group['max_rationale_words'], words)
    if not pure or not exact or words > 100:
        group['deviations'].append({'id': record['id'], 'pure_json': pure,
                                    'exact_keys': exact, 'words': words})
out = {
    'date': '12-03-2026',
    'as_of': datetime.datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),
    'scope': 'Post-hoc diagnostic only; no rejections, retries, filtering or rescoring.',
    'word_definition': 'Python str.split whitespace-delimited units, not model tokens.',
    'conditions': dict(groups),
}
(E / 'results/response_format_audit_12-03-2026.json').write_text(
    json.dumps(out, indent=2) + '\n')
print({k: {n: v[n] for n in ['accepted', 'pure_json_object',
                             'exact_requested_keys',
                             'rationale_at_most_100_whitespace_words']}
       for k, v in groups.items()})
