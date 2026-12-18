#!/usr/bin/env python3
"""Put the AdSense code on every page of the site, once.

Google's site-readiness check wants the AdSense code present on the pages it
reviews. Livekoora had none: no loader, no ca-pub, on any page. This script is
the single place the snippet lives, so every generator (seo.py, lk_news_build.py,
today_article.py, build_pages.py) and every hand-written page gets it without
each template carrying its own copy.

Publisher id: pub-5666061164447231, the account's own id. ads.txt in this repo
already authorises it for livekooraofficial.com, and the AdSense account lists
that site under the same id.

Auto ads only: the loader alone, no data-ad-slot. A manual unit needs a slot id
created inside the AdSense account, which is a change to the account and not
ours to make without the owner's say-so. The loader is the code Google asks for.

Idempotent: a page that already carries the loader is left alone.
Usage: python3 ads_inject.py [repo_dir]
"""
import os
import sys

PUB = 'pub-5666061164447231'
HEAD = (
    '<link rel="preconnect" href="https://pagead2.googlesyndication.com" crossorigin>'
    f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-{PUB}" crossorigin="anonymous"></script>'
)
MARK = 'adsbygoogle.js?client=ca-' + PUB

SKIP_DIRS = {'.git', 'node_modules', '__pycache__', 'assets', 'img', 'live'}


def inject(path):
    with open(path, encoding='utf-8', errors='ignore') as f:
        html = f.read()
    if MARK in html:
        return False
    if '</head>' not in html:
        return False
    html = html.replace('</head>', HEAD + '</head>', 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    return True


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    changed = 0
    total = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith('.html'):
                continue
            total += 1
            if inject(os.path.join(dirpath, fn)):
                changed += 1
    print(f'ads_inject: {changed} of {total} html files got the AdSense loader')


if __name__ == '__main__':
    main()
