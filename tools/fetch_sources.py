"""Fetch cited pages with Scrapling (run with the Scrapling venv).

    C:\\Users\\User\\tools\\scrapling-venv\\Scripts\\python.exe -I tools\\fetch_sources.py <urls.txt> <outdir>

Plain Fetcher first; DynamicFetcher (renders JavaScript) if the page comes back empty or not 200.
Pages that block automated readers are recorded as unreadable: no bot-check bypassing.
Writes <outdir>/<n>.txt (HTML text) or <n>.pdf (raw PDF) and <outdir>/index.json.
"""
import sys, json, re, pathlib, time
from scrapling.fetchers import Fetcher, DynamicFetcher

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
urls = [u.strip().lstrip('﻿') for u in open(sys.argv[1], encoding='utf-8-sig') if u.strip()]
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
index = []


def text_of(r):
    try:
        t = r.get_all_text(ignore_tags=('script', 'style', 'nav', 'footer', 'header'))
    except Exception:
        t = re.sub(r'<[^>]+>', ' ', r.body.decode('utf-8', 'replace') if isinstance(r.body, bytes) else str(r.body))
    return re.sub(r'\s+', ' ', str(t)).strip()


for i, url in enumerate(urls):
    u = re.sub(r'arxiv\.org/pdf/([^?#]+?)(\.pdf)?$', r'arxiv.org/abs/\1', url)  # abstract page reads better
    rec = {'n': i, 'url': url, 'fetched': u, 'status': None, 'kind': None, 'chars': 0, 'how': None}
    for how in ('plain', 'dynamic'):
        try:
            r = Fetcher.get(u, timeout=30) if how == 'plain' else DynamicFetcher.fetch(u, headless=True, network_idle=True, timeout=45000)
            rec['status'], rec['how'] = r.status, how
            body = r.body if isinstance(r.body, bytes) else str(r.body).encode('utf-8', 'replace')
            if body[:4] == b'%PDF':
                (out / ('%d.pdf' % i)).write_bytes(body)
                rec['kind'], rec['chars'] = 'pdf', len(body)
                break
            t = text_of(r)
            if r.status == 200 and len(t) > 800:
                (out / ('%d.txt' % i)).write_text(t, encoding='utf-8')
                rec['kind'], rec['chars'] = 'html', len(t)
                break
        except Exception as e:
            rec['error'] = str(e)[:200]
    index.append(rec)
    print(i, rec['status'], rec['kind'], rec['chars'], url[:90], flush=True)
    time.sleep(1.0)  # pace requests

(out / 'index.json').write_text(json.dumps(index, indent=1), encoding='utf-8')
