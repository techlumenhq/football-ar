"""Shared fixtures for the Livekoora build tests.

Two ideas hold this suite together:

* `site` builds the real generator once, in a throwaway copy of the repo, from a
  frozen data.json. Every page test then reads the pages that build produced, so
  the tests exercise the builder and not a mock of it.
* `main_text` is the one way a test looks at a page: the <main> block with
  scripts, styles, svg and tags stripped. That keeps a test about the copy from
  breaking every time the chrome or an asset version changes.
"""
import html as H
import importlib
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(REPO, 'tests', 'fixtures')

# Everything seo.py and the news builder read, minus the images and the git history.
INPUTS = (
    'theme.py', 'tzutil.py', 'localize.py', 'seo.py', 'live_page.html',
    'photos.json', 'arab.json', 'hl.json', 'hlt.json', 'cups.json',
    'arnames.json', 'press.json', 'standings.json', 'scorers.json',
    'noindex.json', 'kickoff_overrides.json', 'results_ledger.json', 'index.html',
)


def main_text(path):
    """The page's own copy: inside <main>, without scripts, styles, svg or tags."""
    with open(path, encoding='utf-8') as fh:
        source = fh.read()
    block = re.search(r'<main[^>]*>(.*?)</main>', source, re.S)
    body = block.group(1) if block else source
    for pattern in (r'<script.*?</script>', r'<style.*?</style>', r'<svg.*?</svg>', r'<!--.*?-->'):
        body = re.sub(pattern, ' ', body, flags=re.S)
    body = re.sub(r'<[^>]+>', ' ', body)
    return re.sub(r'\s+', ' ', H.unescape(body)).strip()


def word_count(text):
    return len([w for w in text.split(' ') if w])


def frozen_data():
    with open(os.path.join(FIXTURES, 'data.json'), encoding='utf-8') as fh:
        return json.load(fh)


@pytest.fixture(scope='session')
def site(tmp_path_factory):
    """A throwaway copy of the repo, built once from the frozen data.json."""
    root = tmp_path_factory.mktemp('site')
    for name in INPUTS:
        src = os.path.join(REPO, name)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(root, name))
    os.makedirs(os.path.join(root, 'news'), exist_ok=True)
    shutil.copy(os.path.join(REPO, 'news', 'list.json'), os.path.join(root, 'news', 'list.json'))
    shutil.copy(os.path.join(FIXTURES, 'data.json'), os.path.join(root, 'data.json'))
    run = subprocess.run([sys.executable, 'seo.py'], cwd=str(root),
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    assert run.returncode == 0, run.stdout.decode('utf-8', 'replace')[-3000:]
    return str(root)


@pytest.fixture(scope='session')
def seo_mod(site):
    """seo.py as a module. Importing it runs the build, so this happens once."""
    sys.path.insert(0, site)
    here = os.getcwd()
    os.chdir(site)
    try:
        module = importlib.import_module('seo')
    finally:
        os.chdir(here)
        sys.path.remove(site)
    return module
