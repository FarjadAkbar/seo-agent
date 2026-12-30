"""Read standard Search Console performance XLSX exports without running formulas."""
import csv
import json
from datetime import date, timedelta
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET


def sheets(path):
    with ZipFile(path) as book:
        def xml(name):
            return ET.fromstring(book.read('xl/' + name))
        strings = [''.join(t.itertext()) for t in xml('sharedStrings.xml')]
        data = {}
        for i, s in enumerate(xml('workbook.xml').findall('{*}sheets/{*}sheet'), 1):
            rows = []
            for row in xml(f'worksheets/sheet{i}.xml').findall('{*}sheetData/{*}row'):
                values = []
                for cell in row.findall('{*}c'):
                    v = cell.findtext('{*}v')
                    if v is not None:
                        if cell.get('t') == 's':
                            v = strings[int(v)]
                        elif cell.get('t','n') == 'n':
                            v = float(v)
                    values.append(v)
                rows.append(values)
            data[s.get('name')] = rows
        return data



def summary(rows):
    clicks = sum(r[1] for r in rows)
    views = sum(r[2] for r in rows)
    pos = sum(r[2]*r[4] for r in rows)
    return [int(clicks), int(views), clicks/views if views else None, pos/views if views else None]


def search_report(inputs, site, out, cfg, now, ga=None, crawl_rows=None):
    from content_audit import report
    from collections import defaultdict
    from shutil import copyfile
    settings = cfg['gsc']
    prefix = cfg['origin'] + settings.get('prefix', '/')
    sources, days = [], {}
    for path in sorted(inputs.glob('*.xlsx')):
        if path.name.startswith('~$'):
            continue
        book = sheets(path)
        if not {'Chart','Pages','Queries','Filters'} <= set(book):
            continue
        if not all(row[0].startswith(prefix) for row in book['Pages'][1:]):
            raise ValueError('Page scope differs from profile')
        chart = book['Chart'][1:]
        dates = [date.fromisoformat(row[0]) for row in chart]
        if not dates or dates != [dates[0]+timedelta(days=i) for i in range(len(dates))]:
            raise ValueError('Expected continuous daily chart rows')
        for row in chart:
            if days.setdefault(row[0],row) != row:
                raise ValueError('Conflicting daily data across exports')
        filters = sorted(r for r in book['Filters'][1:] if r[0] != 'Date')
        sources.append(dict(file=path.name,start=chart[0][0],end=chart[-1][0],
                            days=len(chart),filters=filters,totals=summary(chart),
                            **{k:book[k][1:] for k in ('Pages','Queries','Countries','Devices')}))
    if not sources or any(s['filters'] != sources[0]['filters'] for s in sources):
        raise ValueError('Check GSC files and filters')
    pairs = [(x,y) for x in sources for y in sources if x['end'] < y['start']]
    if not pairs:
        raise ValueError('Supply two non-overlapping GSC exports')
    prior, latest = max(pairs,key=lambda p:(p[1]['end'],p[0]['end']))
    long = max(sources,key=lambda s:s['days'])
    months = defaultdict(list)
    for k in sorted(days):
        months[k[:7]].append(days[k])
    monthly = [[m,len(rows),*summary(rows),rows[0][0],rows[-1][0]] for m,rows in months.items()]
    last = date.fromisoformat(max(days))
    prev = last.replace(day=1)-timedelta(days=1)
    n = min(last.day,prev.day)
    matched = []
    for d in [prev,last]:
        rows = [days.get(d.replace(day=i).isoformat()) for i in range(1,n+1)]
        if None not in rows:
            matched.append([rows[0][0],rows[-1][0],*summary(rows)])
    decisions = []
    if settings.get('decisions'):
        src = (site/settings['decisions']).resolve()
        if not src.is_relative_to(site.resolve()):
            raise ValueError('Invalid decision path')
        with src.open(encoding='utf-8-sig',newline='') as f:
            decisions = list(csv.DictReader(f))
    periods = [prior,latest,long]
    maps = [{r[0]:r[1:] for r in s['Pages']} for s in periods]
    for row in decisions:
        u = row['url']
        a,b,h = [m.get(u) for m in maps]
        for key,s,vals in zip(('gsc_previous','gsc','gsc_history'),periods,(a,b,h)):
            row[key+'_period'] = s['start']+' to '+s['end']
            for field,v in zip(('clicks','impressions','ctr','position'), vals or ['']*4):
                row[key+'_'+field] = v
        row['gsc_reviewed'] = now.date().isoformat()
        row['gsc_match'] = 'Latest' if b else 'Earlier only' if a else 'History only' if h else 'Absent from exports'
        row['gsc_daily_click_change'] = round(b[0]/latest['days']-a[0]/prior['days'],5) if a and b else ''
        row['gsc_daily_impression_change'] = round(b[1]/latest['days']-a[1]/prior['days'],4) if a and b else ''
        row['decision_basis'] = 'Crawl, editorial review and exact URL match in GSC. CTR is a fraction. Missing metrics are unknown.'
        if not b:
            reason = 'Check URL Inspection and canonical variants. No latest row. Preserve until verified.'
        elif b[0] == 0 and b[1] >= 100:
            reason = 'Impressions without clicks. Check page-specific queries and intent before refreshing title and copy.'
            row['proposed_decision'] = 'update'
        elif a and a[1]>=100 and row['gsc_daily_impression_change'] < -0.3*a[1]/prior['days']:
            reason = 'Daily visibility fell by over 30%. Inspect lost queries, rankings and competing URLs.'
        elif b[0] > 0:
            reason = 'Preserve the URL and matching content. Check which queries delivered clicks before editing.'
        else:
            reason = 'Limited evidence. Check indexing and page-level queries before changing content.'
        row['gsc_action'] = reason
        row['next_check'] = reason+' Verify backlinks and GA4 coverage before structural changes.'
        row['rationale'] = row['recommended_action']+' '+reason
    if decisions:
        first = ['url','proposed_decision','priority','gsc_match','gsc_previous_clicks','gsc_clicks',
                 'gsc_previous_impressions','gsc_impressions','gsc_ctr','gsc_position','gsc_action','recommended_action']
        with (out/'url-decisions.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(first+list(decisions[0]))))
            w.writeheader()
            w.writerows(decisions)
        copyfile(out/'url-decisions.csv',site/'url-decisions.csv')
    research = report(inputs, out, cfg, crawl_rows or {}, latest['Queries'])
    copyfile(out/'keyword-research.csv',site/'keyword-research.csv')
    payload = dict(research=research,scope=prefix,run=now.date().isoformat(),monthly=monthly,matched=matched,
                   periods=periods,decisions=decisions,ga=ga)
    template=Path(__file__).with_name('search.html').read_text(encoding='utf8')
    page=template.replace('__SEARCH_DATA__',json.dumps(payload,allow_nan=False).replace('<',r'\u003c'))
    (out/'index.html').write_text(page,encoding='utf8')
    copyfile(out/'index.html',site/'index.html')
