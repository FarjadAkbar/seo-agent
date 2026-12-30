"""Run from the repository root with a trusted local site profile."""
import argparse
import json
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

from analytics import load, render
from dashboard import write_dashboard
from gsc import search_report
from content_audit import inspect_page

ROOT = Path(__file__).resolve().parents[1]

AGENT = 'SEOAudit'


def profile(path):
    raw = path.read_text(encoding='utf8')
    if path.suffix == '.md':
        raw = raw.split('```json', 1)[1].split('```', 1)[0]
    cfg = json.loads(raw)
    if not re.fullmatch(r'[a-z0-9-]+', cfg['id']):
        raise ValueError('Use a simple site id')
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+', cfg['origin']):
        raise ValueError('Use an HTTPS origin without trailing slash')
    cfg['paths'] = list(dict.fromkeys([*cfg['paths'], *cfg.get('retired_links', {}), *cfg.get('briefs', {})]))
    if not 1 <= len(cfg['paths']) <= 50:
        raise ValueError('Choose 1 to 50 public paths')
    return cfg


def crawl(cfg):
    base = cfg['origin']
    session = requests.Session()
    session.headers['User-Agent'] = AGENT + '/1.0'
    robots = RobotFileParser()
    delay = 0.5

    def fetch(path, policy=False):
        url = urljoin(base+'/', path)
        chain = []
        for _ in range(6):
            parts = urlsplit(url)
            if (parts.scheme+'://'+parts.netloc != base or parts.query or
                    '\\' in url or (not policy and not robots.can_fetch(AGENT, url))):
                raise ValueError('Off-site, parameterized or disallowed URL')
            time.sleep(delay)
            with session.get(url, timeout=12, stream=True, allow_redirects=False) as r:
                chain.append([r.status_code, url])
                if r.is_redirect:
                    url = urljoin(url, r.headers['Location'])
                    continue
                body = bytearray()
                for chunk in r.iter_content(65536):
                    body.extend(chunk)
                    if len(body) > 5000000:
                        raise ValueError('Response exceeds limit')
                return chain, bytes(body), r.headers.get('X-Robots-Tag', '')
        raise ValueError('Redirect limit reached')

    chain, body, _ = fetch('/robots.txt', True)
    status = chain[-1][0]
    if status not in (200, 404, 410):
        raise ValueError(f'Robots unavailable ({status})')
    robots.parse(body.decode('utf8', 'replace').splitlines() if status == 200 else [])
    delay = max(delay, robots.crawl_delay(AGENT) or 0)
    maps = cfg.get('sitemaps') or robots.site_maps() or ['/sitemap.xml']
    listed, warnings, rows = set(), [], {}
    for path in maps[:10]:
        try:
            chain, body, _ = fetch(path)
            root = ElementTree.fromstring(body)
            if chain[-1][0] != 200 or root.tag.split('}')[-1] != 'urlset':
                raise ValueError('Provide a URL sitemap, not an index')
            listed.update(e.text for e in root.findall('{*}url/{*}loc'))
        except (requests.RequestException, ValueError, ElementTree.ParseError) as exc:
            warnings.append(f'Sitemap unavailable or index needs child paths ({type(exc).__name__})')
    for path in cfg['paths']:
        try:
            chain, body, header = fetch(path)
            status, final = chain[-1]
            doc = BeautifulSoup(body, 'html.parser', from_encoding='utf-8')
            canonical = [urljoin(final, x['href']) for x in doc.select('link[rel~=canonical][href]')]
            directives = ' '.join([header]+[x.get('content','') for x in doc.select('meta[name=robots i],meta[name=googlebot i]')]).lower()
            blocked = bool(re.search(r'\b(noindex|none)\b', directives))
            flags = []
            if status != 200:
                flags.append(f'HTTP {status}')
            if canonical != [final]:
                flags.append('review canonical')
            expected = cfg.get('redirects', {}).get(path, path)
            if final != urljoin(base+'/', expected) or len(chain) > 2:
                flags.append('unexpected destination or chain')
            excluded = path in cfg.get('noindex', [])
            if blocked != excluded:
                flags.append('review index directive')
            if listed and ((base+path in listed) != (not excluded and expected == path)):
                flags.append('review sitemap')
            if not doc.title or not doc.title.get_text(strip=True):
                flags.append('missing title')
            if not doc.h1 or not doc.h1.get_text(strip=True):
                flags.append('missing or empty H1')
            links = {urljoin(final, a['href']) for a in doc.select('a[href]')}
            for target in cfg.get('retired_links', {}).get(path, []):
                if urljoin(final, target) in links:
                    flags.append('recheck previously broken link '+target)
            for target in cfg.get('links', {}).get(path, []):
                if urljoin(final, target) not in links or (target.startswith('#') and not doc.find(id=target[1:])):
                    flags.append('missing link '+target)
            rows[path] = dict(chain=chain, canonical=canonical, directives=directives,
                              listed=base+path in listed if listed else None, flags=flags)
            if status == 200 and len(chain) == 1:
                rows[path]['content'] = inspect_page(doc, final, cfg.get('briefs', {}).get(path, {}), datetime.now().year)
        except (requests.RequestException, ValueError) as exc:
            warnings.append(f'{path} unchecked ({type(exc).__name__})')
    return rows, warnings


def compare(rows, prior):
    lines = []
    for path, row in rows.items():
        if path in prior and row != prior[path]:
            changed = ', '.join(k for k in row if (k != 'content' or k in prior[path])
                                and row[k] != prior[path].get(k))
            if changed:
                lines.append(f'- **Changed** {path} · {changed}')
        if row['flags']:
            lines.append(f"- **Review** {path} · {', '.join(row['flags'])}")
    return lines


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('profile', type=Path)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    cfg = profile(args.profile)
    now = datetime.now().astimezone()
    root = ROOT / 'reports' / cfg['id'] / 'daily'
    out = root / now.strftime('%Y-%m-%d') / now.strftime('%H%M%S-%f')
    history = sorted(root.glob('*/*/crawl.json'))
    prior = json.loads(history[-1].read_text(encoding='utf8')) if history else {}
    inputs = ROOT / 'data' / cfg['id']
    exports, warnings = load(inputs, cfg.get('property'), now.date())
    rows = {}
    if not args.offline:
        try:
            rows, issues = crawl(cfg)
            warnings.extend(issues)
        except (ValueError, requests.RequestException) as exc:
            warnings.append(f'Crawl stopped at robots check ({type(exc).__name__})')
    else:
        warnings.append('Offline mode. No fresh HTTP checks.')
    if not exports:
        warnings.append('No matching GA4 exports. Traffic is unknown.')
    out.mkdir(parents=True)
    if rows:
        (out/'crawl.json').write_text(json.dumps(rows, indent=2), encoding='utf8')
    lines = [f"# Daily SEO review · {cfg['origin']}", '', now.isoformat(),
             f"\n{len(rows)}/{len(cfg['paths'])} paths checked. Raw HTML only. Google index status unverified.",
             f'\nPrevious crawl: {history[-1]}' if history else '\nFirst crawl baseline.',
             '\n## Checks and changes', '']
    lines += ['- '+w for w in warnings]
    lines += compare(rows, prior) or ['- No flags among completed checks.' if rows else '- Live state unknown.']
    lines += ['', *render(exports, cfg, now.date())]
    lines += ['\n## Follow-up', *['- '+x for x in cfg.get('review', [])]]
    report = out/'daily.md'
    ga = None
    if exports:
        ga = write_dashboard(out, exports, cfg, now)
        lines.insert(2, '[Open interactive GA4 comparison](dashboard.html)\n')
    if cfg.get('gsc') and any(inputs.glob('*.xlsx')):
        try:
            search_report(inputs, root.parent, out, cfg, now, ga, rows)
            lines.insert(2, '[Open search performance and decisions](index.html)\n')
        except Exception as exc:
            warnings.append('Search report failed')
            lines.append(f'GSC unavailable · {type(exc).__name__} · {exc}')
    report.write_text('\n'.join(lines)+'\n', encoding='utf8')
    print(report)
    if not args.offline and (len(rows) != len(cfg['paths']) or warnings):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
