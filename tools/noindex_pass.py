#!/usr/bin/env python3
"""Keep low-value pages out of the index, out of band from the build scripts.

Why this exists: another tool edits seo.py on its own branch. A pass that lives
only inside seo.py can be reverted by a merge without anyone noticing. So the
list lives in noindex.json at the repo root and this script applies it after the
build, from the workflow, which that tool does not touch.

It does three things, all idempotent:
  1. adds <meta name="robots" content="noindex,follow"> to every page named by
     the families and the explicit page list in noindex.json, if the page has no
     robots meta yet;
  2. drops those URL families from sitemap.xml and news-sitemap.xml;
  3. prints what it changed so the run log shows the state.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, 'noindex.json')
TAG = '<meta name="robots" content="noindex,follow">'
CHARSET = '<meta charset="utf-8">'


def load_cfg():
    with open(CFG, encoding='utf-8') as fh:
        return json.load(fh)


def pages(cfg):
    out = []
    for pat in cfg.get('families', []):
        out.extend(sorted(glob.glob(os.path.join(ROOT, pat))))
    for p in cfg.get('pages', []) + cfg.get('archive_thin', []):
        full = os.path.join(ROOT, p)
        if os.path.exists(full):
            out.append(full)
        else:
            print('noindex: missing page %s (skipped)' % p)
    return list(dict.fromkeys(out))


def apply_noindex(cfg):
    added = already = 0
    for path in pages(cfg):
        with open(path, encoding='utf-8') as fh:
            html = fh.read()
        if re.search(r'<meta[^>]+name=["\']robots["\']', html):
            already += 1
            continue
        if CHARSET in html:
            html = html.replace(CHARSET, CHARSET + TAG, 1)
        elif '<head>' in html:
            html = html.replace('<head>', '<head>' + TAG, 1)
        else:
            print('noindex: no head in %s, skipped' % path)
            continue
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(html)
        added += 1
    return added, already


def filter_sitemap(path, prefixes, exact=()):
    if not os.path.exists(path):
        return 0
    with open(path, encoding='utf-8') as fh:
        xml = fh.read()
    locs = re.findall(r'<loc>(.*?)</loc>', xml)
    drop = [u for u in locs if any(p in u for p in prefixes) or u.rstrip('/') in exact]
    if not drop:
        return 0
    for url in drop:
        xml = re.sub(r'<url>\s*<loc>%s</loc>.*?</url>' % re.escape(url), '', xml, flags=re.S)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(xml)
    return len(drop)


def undo(cfg):
    stripped = 0
    for path in pages(cfg):
        with open(path, encoding='utf-8') as fh:
            html = fh.read()
        if TAG in html:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(html.replace(TAG, '', 1))
            stripped += 1
    print('noindex undo: %d pages untagged' % stripped)


def strip_untracked_news(cfg):
    """Remove the auto noindex tag from news article pages the config does not list.

    Article pages are written by more than one tool during a refresh, so a tag
    removed by hand can come back on the next run. Pages named by the configured
    families, pages and archive_thin lists keep their tag; every other news page
    that still carries it has it removed here, at the end of the run.
    """
    keep = set(p.replace(chr(92), '/') for p in cfg.get('pages', []) + cfg.get('archive_thin', []))
    for pat in cfg.get('families', []):
        keep.update(p.replace(chr(92), '/') for p in glob.glob(os.path.join(ROOT, pat)))
    stripped = 0
    for path in glob.glob(os.path.join(ROOT, 'news', '**', 'index.html'), recursive=True):
        rel = os.path.relpath(path, ROOT).replace(chr(92), '/')
        if rel in keep:
            continue
        with open(path, encoding='utf-8') as fh:
            html = fh.read()
        if TAG not in html:
            continue
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(html.replace(TAG, '', 1))
        stripped += 1
    print('noindex strip: %d untracked news pages untagged' % stripped)
    return stripped


def main():
    cfg = load_cfg()
    if '--undo' in sys.argv:
        undo(cfg)
        return 0
    added, already = apply_noindex(cfg)
    strip_untracked_news(cfg)
    prefixes = cfg.get('url_prefixes', [])
    base = 'https://livekooraofficial.com/'
    exact = {base + p.replace('/index.html', '').rstrip('/')
             for p in cfg.get('pages', []) + cfg.get('archive_thin', [])}
    dropped = filter_sitemap(os.path.join(ROOT, 'sitemap.xml'), prefixes, exact)
    dropped += filter_sitemap(os.path.join(ROOT, 'news-sitemap.xml'), prefixes, exact)
    total = len(pages(cfg))
    print('noindex pass: %d pages tracked, %d tagged now, %d already tagged, %d sitemap urls dropped'
          % (total, added, already, dropped))
    return 0


if __name__ == '__main__':
    sys.exit(main())
