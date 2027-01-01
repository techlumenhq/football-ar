"""Unit tests for the pure helpers the build is made of.

Every test here names, in its docstring, the production change that would make
it fail. A test that cannot name one is not in this file.
"""
import datetime as dt
import importlib.util
import json
import os
import shutil
import subprocess
import sys

import pytest

from conftest import FIXTURES, REPO, frozen_data, main_text, word_count

sys.path.insert(0, REPO)
import tzutil  # noqa: E402  (needs REPO on the path first)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- tzutil

def test_morocco_is_utc_plus_one_in_winter():
    """Fails if the written-out +1 rule goes away and Morocco falls back to UTC."""
    t = dt.datetime(2026, 12, 16, 17, 30, tzinfo=dt.timezone.utc)
    assert tzutil.fmt(t, 'ma') == '18:30'
    assert tzutil.local(t, 'ma').hour == 18


def test_morocco_drops_to_utc_inside_the_ramadan_window():
    """Fails if _MA_RAMADAN's window moves, or if the window check is dropped."""
    inside = dt.datetime(2027, 2, 20, 12, 0, tzinfo=dt.timezone.utc)
    assert tzutil.local(inside, 'ma').hour == 12


@pytest.mark.parametrize('moment,expected', [
    # one minute before the window opens: still UTC+1
    (dt.datetime(2027, 2, 7, 5, 59, tzinfo=dt.timezone.utc), '06:59'),
    # the boundary itself: UTC+0
    (dt.datetime(2027, 2, 7, 6, 0, tzinfo=dt.timezone.utc), '06:00'),
    # one minute before it closes: still UTC+0
    (dt.datetime(2027, 3, 14, 5, 59, tzinfo=dt.timezone.utc), '05:59'),
    # the closing boundary: back to UTC+1
    (dt.datetime(2027, 3, 14, 6, 0, tzinfo=dt.timezone.utc), '07:00'),
])
def test_kickoff_on_the_morocco_dst_boundary(moment, expected):
    """Fails if the window comparison turns <= / < or the window bounds move."""
    assert tzutil.fmt(moment, 'ma') == expected


def test_fmt_marks_the_day_rollover_for_every_zone():
    """Fails if the +1/-1 suffix in fmt() is dropped, which hides a next-day kickoff."""
    late = dt.datetime(2027, 1, 8, 23, 30, tzinfo=dt.timezone.utc)  # outside Ramadan
    assert tzutil.fmt(late, 'ma') == '00:30+1'   # UTC+1, next day
    assert tzutil.fmt(dt.datetime(2027, 2, 8, 21, 0, tzinfo=dt.timezone.utc), 'sa') == '00:00+1'


def test_the_other_zones_come_from_their_own_iana_zone():
    """Fails if CN loses a country or a zone key is pointed at the wrong zone."""
    t = dt.datetime(2026, 12, 16, 17, 30, tzinfo=dt.timezone.utc)
    assert {k: tzutil.fmt(t, k) for k in ('sa', 'eg', 'dz', 'ae')} == {
        'sa': '20:30', 'eg': '19:30', 'dz': '18:30', 'ae': '21:30'}


def test_check_passes_on_a_correct_database():
    """Fails if check() starts raising for a database that agrees with _EXPECTED."""
    assert tzutil.check() is None


# ---------------------------------------------------------------- seo helpers

def test_mb_uses_the_dual_and_the_3_to_10_plural(seo_mod):
    """Fails if the 3..10 branch of mb() moves (Arabic takes the singular above ten)."""
    assert seo_mod.mb(1) == 'مباراة واحدة'
    assert seo_mod.mb(2) == 'مباراتان'
    assert seo_mod.mb(3) == '3 مباريات'
    assert seo_mod.mb(10) == '10 مباريات'
    assert seo_mod.mb(11) == '11 مباراة'
    assert seo_mod.mb(200) == '200 مباراة'


def test_gl_uses_the_dual_and_the_3_to_10_plural(seo_mod):
    """Fails if gl() (goals) drifts from the same plural rule as mb()."""
    assert seo_mod.gl(1) == 'هدف واحد'
    assert seo_mod.gl(2) == 'هدفان'
    assert seo_mod.gl(3) == '3 أهداف'
    assert seo_mod.gl(11) == '11 هدفا'


def test_dn_writes_the_weekday_and_the_moroccan_month(seo_mod):
    """Fails if the weekday table shifts or a month name is swapped (1 Jan 2027 is a Friday)."""
    assert seo_mod.dn('2027-01-01') == 'الجمعة 1 يناير 2027'
    assert seo_mod.dn('2027-08-09') == 'الاثنين 9 غشت 2027'


def test_sc_hides_the_score_before_kickoff(seo_mod):
    """Fails if the state=='pre' branch of sc() is dropped and a 0-0 score is invented."""
    assert seo_mod.sc({'state': 'pre'}) == '-'
    played = seo_mod.sc({'state': 'post', 'homeScore': '3', 'awayScore': '1'})
    assert '<b>3</b>' in played and '<b>1</b>' in played


def test_row_prints_gmt_and_never_the_word_none(seo_mod):
    """Fails if row() starts printing a field the feed does not always have."""
    row = seo_mod.row({'id': '1', 'state': 'post', 'homeAr': 'أرسنال', 'awayAr': 'تشيلسي',
                       'homeScore': '2', 'awayScore': '1', 'date': '2027-02-07T05:30:00Z'})
    assert 'أرسنال' in row and 'تشيلسي' in row
    assert '2027-02-07 05:30 GMT' in row
    assert 'None' not in row


def test_a_match_without_a_channel_is_not_given_one(seo_mod):
    """Fails if a missing 'tv' becomes the string 'None' in a row or a page."""
    no_tv = {'id': '2', 'state': 'pre', 'homeAr': 'إيفرتون', 'awayAr': 'فولهام',
             'homeScore': None, 'awayScore': None, 'date': '2027-02-07T06:30:00Z',
             'tv': ''}
    assert 'None' not in seo_mod.row(no_tv)


# ---------------------------------------------------------------- keep_newer

def test_stamp_reads_the_timestamp_and_refuses_anything_else(tmp_path):
    """Fails if stamp() stops validating that the value is a string."""
    good = tmp_path / 'data.json'
    good.write_text(json.dumps({'generated': '2027-02-07T06:00:00Z'}), encoding='utf-8')
    bad = tmp_path / 'bad.json'
    bad.write_text(json.dumps({'generated': 17}), encoding='utf-8')
    keep_newer = _load('keep_newer', os.path.join(REPO, 'tools', 'keep_newer.py'))
    assert keep_newer.stamp(str(good), 'generated') == '2027-02-07T06:00:00Z'
    assert keep_newer.stamp(str(bad), 'generated') is None
    assert keep_newer.stamp(str(tmp_path / 'missing.json'), 'generated') is None


@pytest.mark.skipif(not shutil.which('git'), reason='needs git')
def test_keep_newer_restores_the_origin_copy_when_ours_is_older(tmp_path):
    """Fails if main() stops comparing timestamps, or compares them backwards."""
    keep_newer = _load('keep_newer', os.path.join(REPO, 'tools', 'keep_newer.py'))

    def git(*args):
        subprocess.run(['git'] + list(args), cwd=str(tmp_path), check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    git('init', '-q')
    git('config', 'user.email', 'test@example.invalid')
    git('config', 'user.name', 'test')
    (tmp_path / 'cups.json').write_text(json.dumps({'updated': '2027-02-07T06:00:00Z'}),
                                        encoding='utf-8')
    git('add', 'cups.json')
    git('commit', '-qm', 'newer copy')
    git('branch', 'origin/main')          # what the run would fetch
    (tmp_path / 'cups.json').write_text(json.dumps({'updated': '2027-02-06T06:00:00Z'}),
                                        encoding='utf-8')
    git('add', 'cups.json')
    git('commit', '-qm', 'stale copy from a run that started earlier')

    here = os.getcwd()
    os.chdir(str(tmp_path))
    try:
        keep_newer.main()
    finally:
        os.chdir(here)
    restored = json.loads((tmp_path / 'cups.json').read_text(encoding='utf-8'))
    assert restored['updated'] == '2027-02-07T06:00:00Z'


# ---------------------------------------------------------------- noindex_pass

def _noindex(tmp_path, cfg):
    module = _load('noindex_pass', os.path.join(REPO, 'tools', 'noindex_pass.py'))
    module.ROOT = str(tmp_path)
    cfg_path = tmp_path / 'noindex.json'
    cfg_path.write_text(json.dumps(cfg), encoding='utf-8')
    module.CFG = str(cfg_path)
    return module


def test_apply_noindex_tags_a_page_once(tmp_path):
    """Fails if the already-tagged check is dropped and a page gets two robots tags."""
    page = tmp_path / 'thin.html'
    page.write_text('<!doctype html><html><head><meta charset="utf-8"><title>x</title></head>'
                    '<body>p</body></html>', encoding='utf-8')
    module = _noindex(tmp_path, {'families': [], 'pages': ['thin.html']})
    added, already = module.apply_noindex(module.load_cfg())
    assert (added, already) == (1, 0)
    added, already = module.apply_noindex(module.load_cfg())
    assert (added, already) == (0, 1)
    assert page.read_text(encoding='utf-8').count('noindex,follow') == 1


def test_filter_sitemap_drops_a_listed_family_and_keeps_the_rest(tmp_path):
    """Fails if the prefix match widens or narrows and a page drops out of the sitemap."""
    sitemap = tmp_path / 'sitemap.xml'
    sitemap.write_text('<urlset>'
                       '<url><loc>https://livekooraofficial.com/match/1/</loc></url>'
                       '<url><loc>https://livekooraofficial.com/league/pl/</loc></url>'
                       '</urlset>', encoding='utf-8')
    module = _noindex(tmp_path, {'families': [], 'pages': []})
    dropped = module.filter_sitemap(str(sitemap), ['/match/'])
    assert dropped == 1
    left = sitemap.read_text(encoding='utf-8')
    assert '/match/1/' not in left and '/league/pl/' in left


def test_strip_untracked_news_leaves_the_listed_pages_tagged(tmp_path):
    """Fails if the keep-list in strip_untracked_news() is ignored."""
    tagged = '<head><meta charset="utf-8"><meta name="robots" content="noindex,follow"></head>'
    kept = tmp_path / 'news' / '2027-03-01'
    dropped = tmp_path / 'news' / '2027-03-02'
    for folder in (kept, dropped):
        os.makedirs(folder)
        (folder / 'index.html').write_text('<!doctype html><html>' + tagged + '<body>x</body></html>',
                                           encoding='utf-8')
    module = _noindex(tmp_path, {'families': [], 'pages': ['news/2027-03-01/index.html']})
    assert module.strip_untracked_news(module.load_cfg()) == 1
    assert 'noindex,follow' in (kept / 'index.html').read_text(encoding='utf-8')
    assert 'noindex,follow' not in (dropped / 'index.html').read_text(encoding='utf-8')


# ---------------------------------------------------------------- daily post

def _daily():
    return _load('lk_daily_post', os.path.join(REPO, 'tools', 'lk_daily_post.py'))


def test_build_groups_by_league_earliest_first_and_labels_tomorrow():
    """Fails if build() stops sorting leagues by their first kickoff or drops the غدا block."""
    msg = _daily().build(frozen_data())
    assert msg.startswith('⚽️ مباريات اليوم')
    assert '🏆 الدوري الإنجليزي الممتاز' in msg
    assert '🏆 البطولة الاحترافية المغربية' in msg      # tomorrow's only league
    assert 'غدا' in msg
    assert msg.index('الدوري الإنجليزي الممتاز') < msg.index('الدوري السعودي للمحترفين')


def test_build_leaves_no_trailing_separator_when_a_match_has_no_channel():
    """Fails if the tv check is removed and a line ends in a bare '·'."""
    msg = _daily().build(frozen_data())
    assert 'إيفرتون × فولهام' in msg
    for line in msg.splitlines():
        assert not line.rstrip().endswith('·')


def test_build_returns_none_when_nothing_is_scheduled():
    """Fails if build() starts posting an empty header instead of skipping."""
    assert _daily().build({'today': '2027-02-07', 'matches': []}) is None


def test_build_prints_morocco_time_from_the_site_rule():
    """Fails if the Morocco hook goes back to echoing the UTC feed time.

    The two fixture kickoffs sit on either side of the Ramadan window on the same
    day: 05:30Z is 06:30 in Morocco (UTC+1), 06:30Z is 06:30 there too (UTC+0).
    Echoing the feed would print 05:30 for the first one.
    """
    msg = _daily().build(frozen_data())
    assert '06:30 · أرسنال × تشيلسي' in msg
    assert '05:30' not in msg
    assert '06:30 · إيفرتون × فولهام' in msg


def test_build_prints_tomorrows_block_as_well_as_todays():
    """Fails if build() returns inside its day loop again, dropping tomorrow."""
    msg = _daily().build(frozen_data())
    assert 'مباريات اليوم' in msg and 'مباريات غدا' in msg
    assert 'الوداد × الرجاء' in msg
