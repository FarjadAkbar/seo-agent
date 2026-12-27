"""Read GA4 English CSV exports. Never infer attribution from separate tables."""
import csv
import re
from datetime import datetime
from itertools import dropwhile

DIMENSIONS = {
    'Session default channel group': 'channels',
    'Landing page': 'pages',
    'Event name': 'events',
}


def parse(path):
    meta = {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        def preamble(line):
            if line.startswith('#'):
                key, _, value = line[1:].partition(':')
                meta[key.strip()] = value.strip()
                return True
            return not line.strip()

        rows = csv.DictReader(dropwhile(preamble, f))
        dimension = rows.fieldnames[0]
        kind = DIMENSIONS[dimension]
        start, end = [datetime.strptime(meta[k], '%Y%m%d').date()
                      for k in ('Start date', 'End date')]
        if end < start or not meta['Property']:
            raise ValueError('Invalid date range or property')
        values = {}
        duplicates = set()
        metrics = ['Event count'] if kind == 'events' else ['Sessions', 'Key events']
        if kind == 'channels':
            metrics += ['Engagement rate', 'Session key event rate']
        for row in rows:
            key = row[dimension]
            if key in values:
                duplicates.add(key)
            values[key] = {m: float(row[m].replace(',', '')) for m in metrics}
        for key in duplicates:
            del values[key]
        return dict(file=path.name, property=meta['Property'], kind=kind,
                    start=str(start), end=str(end), days=(end-start).days+1,
                    values=values, ambiguous=len(duplicates))


def load(folder, prop, today):
    exports, warnings = [], []
    for path in sorted(folder.glob('*.csv')):
        try:
            x = parse(path)
            if x['property'] != prop or x['end'] > str(today):
                raise ValueError('unexpected property or future dates')
            exports.append(x)
        except (KeyError, ValueError, TypeError, AttributeError, IndexError, csv.Error) as err:
            warnings.append(f'{path.name} skipped ({type(err).__name__}). Check headers, property and dates.')
    return exports, warnings


def daily_change(old, new, key, metric):
    if not old or key not in old['values'] or key not in new['values']:
        return '—'
    before = old['values'][key][metric] / old['days']
    after = new['values'][key][metric] / new['days']
    return f'{(after/before-1):+.1%}' if before else '—'


def render(exports, config, today):
    lines = ['## Analytics', '', 'Export dates are inclusive. Daily changes compare non-overlapping windows. '
             'Missing rows are unknown. Landing pages cover all channels unless filtered upstream. '
             'Event totals cannot establish unique conversions.']
    for kind in ('channels', 'pages', 'events'):
        group = sorted((x for x in exports if x['kind'] == kind),
                       key=lambda x: (x['end'], x['start']), reverse=True)
        if not group:
            lines.append(f'\nNo usable {kind} export.')
            continue
        new = group[0]
        old = next((x for x in group if x['end'] < new['start']), None)
        if any(sum((x['start'], x['end']) == (y['start'], y['end']) for y in group) > 1
               for x in (new, old) if x):
            lines.append(f'\nDuplicate {kind} windows. Resolve before comparing.')
            continue
        age = (today - datetime.fromisoformat(new['end']).date()).days
        lines += [f'\n### {kind.title()} · latest export ends {age} days before run date']
        for x in (new, old):
            if x:
                lines.append(f"- {x['start']} to {x['end']} ({x['days']} days) · "
                             f"{x['file']} · {x['ambiguous']} ambiguous labels excluded")
        if kind == 'events':
            keys = config.get('events') or sorted(new['values'], key=lambda k: -new['values'][k]['Event count'])[:10]
            metrics = ['Event count']
        else:
            keys = config['paths'] if kind == 'pages' else ['Organic Search', 'Direct']
            metrics = ['Sessions', 'Key events']
            if kind == 'channels':
                metrics += ['Engagement rate', 'Session key event rate']
        lines += ['', '| Dimension | Metric | Previous | Latest | Change per day or points |',
                  '|---|---|---:|---:|---:|']
        for key in keys:
            a = old['values'].get(key, {}) if old else {}
            b = new['values'].get(key, {})
            if not (a or b):
                continue
            label = re.sub(r'[|\r\n<>]', ' ', key)
            for m in metrics:
                rate = m.endswith('rate')
                fmt = '.2%' if rate else 'g'
                before = format(a[m], fmt) if a else '—'
                after = format(b[m], fmt) if b else '—'
                change = daily_change(old, new, key, m)
                if rate and a and b:
                    change = f'{100*(b[m]-a[m]):+.2f} pp'
                lines.append(f'| {label} | {m} | {before} | {after} | {change} |')
        if kind == 'channels' and old:
            k = 'Organic Search'
            if all(k in x['values'] for x in (old, new)):
                delta = new['values'][k]['Sessions']/new['days'] - old['values'][k]['Sessions']/old['days']
                if delta < 0:
                    lines.append('\n**Investigate organic decline.** Compare GSC clicks and impressions by page, query and device over matched weekdays before changing content.')
    return lines
