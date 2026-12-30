"""Editorial checks against explicit briefs. No external calls or inferred rankings."""
import csv
import re
from datetime import date
from urllib.parse import urljoin, urlsplit


def normalize(text):
    return ' '.join(re.findall(r'\w+', text.casefold()))


def inspect_page(doc, url, brief, year):
    body = doc.select_one('main') or doc.body or doc
    articles = body.select('article')
    if len(articles) == 1 and len(articles[0].get_text(strip=True)) > len(body.get_text(strip=True)) / 2:
        body = articles[0]
    title = doc.title.get_text(' ', strip=True) if doc.title else ''
    meta = doc.select_one('meta[name="description" i]')
    description = meta.get('content', '').strip() if meta else ''
    for node in body.select('script,style,noscript,nav,footer,aside,form,template,[hidden]'):
        node.decompose()
    headings = [x.get_text(' ', strip=True) for x in body.select('h1,h2,h3')]
    paragraphs = [x.get_text(' ', strip=True) for x in body.select('p') if x.get_text(strip=True)]
    words = normalize(body.get_text(' ', strip=True)).split()
    text = ' '+' '.join(words)+' '
    links = {urljoin(url, a['href']).split('#')[0] for a in body.select('a[href]')
             if urlsplit(urljoin(url, a['href'])).netloc == urlsplit(url).netloc}
    notes = []
    if not description:
        notes.append('Write a distinct description that states what readers will learn.')
    if len(body.select('h1')) != 1:
        notes.append('Check the main heading in the rendered page.')
    missing = [concept for concept in brief.get('concepts', [])
               if not any(' '+normalize(term)+' ' in text for term in concept.split('|'))]
    if missing:
        notes.append('Review possible gaps in the copy: '+', '.join(x.split('|')[0] for x in missing)+'.')
    target = brief.get('next')
    if target and urljoin(url, target) not in links:
        notes.append('Check whether a contextual link to '+target+' would help the reader.')
    dated = sorted({int(v) for v in re.findall(r'\b20\d\d\b', title+' '+' '.join(headings)) if int(v)<year})
    if dated:
        notes.append('Verify dated references before updating: '+', '.join(map(str,dated))+'.')
    return dict(title=title, description=description, headings=headings[:25],
                intro=' '.join(paragraphs[:2])[:350], words=len(words), links=len(links),
                missing_alt=len(body.select('img:not([alt])')), notes=notes, brief=brief)


def load_volume(path):
    if not path.exists():
        return {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.DictReader(f)
        required = {'keyword','monthly_searches','provider','market','language','period','as_of'}
        if not required.issubset(rows.fieldnames or []):
            raise ValueError('Check the keyword volume CSV template')
        results, scopes = {}, set()
        for row in rows:
            if not all((row.get(k) or '').strip() for k in required):
                raise ValueError('Incomplete keyword volume row')
            date.fromisoformat(row['as_of'])
            scopes.add(tuple(row[k] for k in ('provider','market','language','period','as_of')))
            key = row['keyword'].strip().casefold()
            if len(scopes)>1 or key in results:
                raise ValueError('Use one market, language, provider and date window with distinct keywords')
            volume = int(row['monthly_searches'].replace(',', ''))
            if volume < 0:
                raise ValueError('Negative keyword volume')
            results[key] = {k:row[k] for k in required}
            results[key]['monthly_searches'] = volume
        return results


def report(inputs, out, cfg, rows, queries):
    volumes = load_volume(inputs/'keywords'/'volume.csv')
    market = cfg.get('keyword_market', '')
    language = cfg.get('keyword_language', '')
    for item in volumes.values():
        if (market and item['market'] != market) or (language and item['language'] != language):
            raise ValueError('Keyword market or language differs from the site profile')
    terms = {}
    for path, brief in cfg.get('briefs', {}).items():
        for keyword in brief.get('keywords', []):
            terms.setdefault(keyword.strip().casefold(), []).append(path)
    stats = {r[0].strip().casefold():r[1:] for r in queries}
    keys = list(dict.fromkeys([*terms, *volumes, *stats]))
    data = [dict(term=k, targets=terms.get(k, []), gsc=stats.get(k), volume=volumes.get(k))
            for k in keys]
    with (out/'keyword-research.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['keyword','proposed_pages','gsc_clicks','gsc_impressions','monthly_searches','provider','market','language','period','as_of'])
        for r in data:
            def safe(x):
                return "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x
            w.writerow(map(safe,[r['term'],' | '.join(r['targets']),*(r['gsc'] or ['',''])[:2],
                                 *((r['volume'] or {'market':market,'language':language}).get(k,'') for k in ('monthly_searches','provider','market','language','period','as_of'))]))
    return {'pages':{p:r['content'] for p,r in rows.items() if 'content' in r},'keywords':data,
            'market':market, 'language':language}
