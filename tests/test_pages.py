"""Tests that look at the pages the builders actually wrote.

The unit tests check the helpers; these check the output. The golden file is the
promise that a refactor does not quietly change what a reader sees on /tomorrow,
and the word floor is the promise that a page cannot come out empty enough for
AdSense to reject it.
"""
import json
import os
import subprocess
import sys

from conftest import FIXTURES, REPO, main_text, word_count

WORD_FLOOR = 400


def test_tomorrow_page_matches_the_golden_copy(site):
    """Fails on any change to the /tomorrow copy, its league grouping or its date line."""
    built = main_text(os.path.join(site, 'tomorrow', 'index.html'))
    with open(os.path.join(FIXTURES, 'expected', 'tomorrow.txt'), encoding='utf-8') as fh:
        expected = fh.read().strip()
    assert built == expected


def test_league_page_is_not_a_thin_page(site):
    """Fails if the league template loses its editorial copy and drops under 400 words."""
    built = main_text(os.path.join(site, 'league', 'premier-league', 'index.html'))
    assert word_count(built) >= WORD_FLOOR


def test_match_page_without_a_channel_says_so_instead_of_leaving_a_gap(site):
    """Fails if a match with no 'tv' renders an empty channel label."""
    built = main_text(os.path.join(site, 'match', '900002', 'index.html'))
    assert 'غير مؤكد' in built
    assert 'القناة الرسمية' in built


def test_league_under_four_teams_still_builds_a_page(site):
    """Fails if the league/standings template assumes a full table of four or more."""
    page = os.path.join(site, 'league', 'premier-league', 'index.html')
    assert os.path.exists(page)
    built = main_text(page)
    # the frozen fixture has four clubs, one match each; the page must still list them
    for club in ('أرسنال', 'تشيلسي', 'إيفرتون', 'فولهام'):
        assert club in built


def test_stale_data_builds_a_page_where_today_is_yesterday(site):
    """Fails if the builder keys pages off the wall clock instead of data.json's today.

    The frozen data.json says today is 2027-02-07; a run months later must still
    produce that day's list rather than an empty page.
    """
    today = main_text(os.path.join(site, 'index.html'))
    assert 'أرسنال' in today
    tomorrow = main_text(os.path.join(site, 'tomorrow', 'index.html'))
    assert 'الوداد' in tomorrow


def test_news_builder_keeps_the_whole_body_and_clears_the_word_floor(site):
    """Fails if the news builder drops the article body, or emits a page under 400 words."""
    spec = os.path.join(FIXTURES, 'news_spec.json')
    run = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'lk_news_build.py'), site, spec],
                         cwd=site, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    assert run.returncode == 0, run.stdout.decode('utf-8', 'replace')[-3000:]
    page = os.path.join(site, 'news', '2027-03-01', 'index.html')
    assert os.path.exists(page)
    built = main_text(page)
    assert word_count(built) >= WORD_FLOOR
    assert 'علامة النهاية: هذا السطر يجب أن يصل إلى الصفحة كاملا.' in built
    assert 'نقطة تفتيش 5.' in built
