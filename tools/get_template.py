#!/usr/bin/env python3
"""Download the newest REAPER language pack template from landoleet.org.

Usage:  python3 get_template.py            -> saves e.g. reaper786+dev1207.ReaperLangPack
        python3 get_template.py --url URL  -> download a specific file instead
Then send me the downloaded file (or merge it with merge_langpack.py first).
"""
import argparse, re, ssl, sys, urllib.request
from urllib.parse import urljoin, quote, unquote

BASE = 'https://www.landoleet.org/'


def fetch(url):
    ctx = ssl.create_default_context()
    try:
        import certifi  # optional, helps on some macOS Python installs
        ctx = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        pass
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (langpack-fetch)'})
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return r.read()


def newest_template(index_html):
    """Apache directory listing: rows look like <a href="NAME">NAME</a> 2026-12-07 20:24 1.2M"""
    rows = re.findall(r'<a href="([^"]+\.ReaperLangPack)"[^>]*>.*?</a>\s*(?:</td><td[^>]*>)?\s*(\d{4}-\d\d-\d\d \d\d:\d\d)?',
                      index_html, re.I | re.S)
    cands = [(date or '', href) for href, date in rows
             if 'diagnostic' not in unquote(href).lower()]
    if not cands:
        return None
    cands.sort()               # newest date last; falls back to name order
    return cands[-1][1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url')
    ap.add_argument('-o', '--output')
    a = ap.parse_args()
    try:
        if a.url:
            url = a.url
        else:
            html = fetch(BASE).decode('utf-8', 'replace')
            href = newest_template(html)
            if not href:
                sys.exit('Could not find a .ReaperLangPack link on ' + BASE +
                         '\nOpen it in a browser and rerun with --url <link>.')
            url = urljoin(BASE, quote(unquote(href), safe="/+:%"))
        name = a.output or unquote(url.rsplit('/', 1)[-1])
        print('Downloading', url)
        data = fetch(url)
    except Exception as e:
        sys.exit(f'Download failed: {e}\nTry opening {BASE} in a browser, saving the newest '
                 '*.ReaperLangPack file, and use that instead.')
    with open(name, 'wb') as f:
        f.write(data)
    print(f'Saved {name} ({len(data):,} bytes)')


if __name__ == '__main__':
    main()
