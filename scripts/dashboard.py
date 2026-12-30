"""Produce a portable, offline comparison from validated GA4 periods."""
import json
import re
from collections import Counter
from pathlib import Path


def write_dashboard(out, exports, cfg, now):
    def identity(x):
        return x['kind'], x['start'], x['end']

    counts = Counter(map(identity, exports))
    payload = dict(site=cfg['origin'], date=str(now.date()), periods=[],
                   focus=cfg.get('analytics_focus', []),
                   excluded=cfg.get('diagnostic_path'), skipped=0)
    for x in sorted(exports, key=lambda item: (item['end'], item['start'])):
        if counts[identity(x)] != 1:
            payload['skipped'] += 1
            continue
        item = {k: x[k] for k in ('kind', 'start', 'end', 'days', 'ambiguous', 'file')}
        item['rows'] = [
            [key, metrics] for key, metrics in x['values'].items()
            if x['kind'] != 'pages' or (
                key.startswith('/') and not re.search(r'[?#@<>]|[A-Za-z0-9]{26,}|[0-9a-fA-F-]{36}', key))
        ]
        item['hidden'] = len(x['values']) - len(item['rows'])
        payload['periods'].append(item)
    template = Path(__file__).with_name('dashboard.html').read_text(encoding='utf8')
    data = json.dumps(payload, allow_nan=False).replace('<', r'\u003c')
    (out/'dashboard.html').write_text(template.replace('__DATA__', data), encoding='utf8')
    return payload
