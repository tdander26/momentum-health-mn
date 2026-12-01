#!/usr/bin/env python3
"""Build /assets/search-index.json for the site search page (/search/).

Run from the repo root after adding or editing a page:

    python3 tools/build_search_index.py

tools/sync_chrome.py runs this for you at the end. Every indexable page is
included automatically. Pages with <meta name="robots" content="noindex">,
404.html and the search page itself are skipped. To help a page show up for
words that aren't on it, add <meta name="keywords" content="..."> to it.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'search-index.json'
SKIP_DIRS = {'partials', '.git', 'node_modules', 'tools', 'assets'}
SKIP = {'404.html', 'search/index.html'}

def text(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()

def meta(s, name):
    m = re.search(rf'<meta\s+name="{name}"\s+content="([^"]*)"', s, re.I)
    return html.unescape(m.group(1)).strip() if m else ''

def url_for(rel):
    if rel == 'index.html': return '/'
    if rel.endswith('/index.html'): return '/' + rel[:-len('index.html')]
    return '/' + rel[:-5] if rel.endswith('.html') else '/' + rel

def page(rel):
    s = (ROOT / rel).read_text(encoding='utf8')
    if 'noindex' in meta(s, 'robots').lower(): return None
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = text(t.group(1)) if t else rel
    title = re.sub(r'\s*\|\s*Momentum Health.*$', '', title)
    body = s
    body = re.sub(r'<!-- site-header -->.*?<!-- /site-header -->', ' ', body, flags=re.S)
    body = re.sub(r'<!-- site-footer -->.*?<!-- /site-footer -->', ' ', body, flags=re.S)
    body = re.sub(r'<(script|style|svg|head)\b.*?</\1>', ' ', body, flags=re.S | re.I)
    heads = [text(h) for h in re.findall(r'<h[1-3]\b[^>]*>(.*?)</h[1-3]>', body, re.S | re.I)]
    return {
        'u': url_for(rel), 't': title, 'd': meta(s, 'description'),
        'k': meta(s, 'keywords'), 'h': ' | '.join(h for h in heads if h)[:600],
        'b': text(body)[:6000],
    }

def main():
    rels = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.html')
                  if not SKIP_DIRS & set(p.relative_to(ROOT).parts))
    items = [x for x in (page(r) for r in rels if r not in SKIP) if x]
    OUT.write_text(json.dumps(items, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    print(f'search index: {len(items)} pages -> {OUT.relative_to(ROOT)}')

if __name__ == '__main__':
    main()
