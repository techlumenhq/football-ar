"""Single source of truth for every timezone the site prints.

All times in data.json are UTC (the `date` field ends in Z). Anything we show
a reader as local time must come from here, so that one wrong zone cannot
drift away from the others.

We deliberately do NOT call zoneinfo.reset_tzpath(): on a runner whose
tzdata is missing or stale that silently produces pre-2018 rules (Morocco
came out as UTC+0 in December, an hour early for the whole audience).
Instead we check the rules we depend on at build time and fail loudly.
"""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

UTC = timezone.utc

# key -> (Arabic label, IANA zone)
CN = {
    'ma': ('المغرب', 'Africa/Casablanca'),
    'sa': ('السعودية', 'Asia/Riyadh'),
    'eg': ('مصر', 'Africa/Cairo'),
    'dz': ('الجزائر', 'Africa/Algiers'),
    'ae': ('الإمارات', 'Asia/Dubai'),
}

# One fixed instant and the answer every zone must give for it.
# 2026-12-16T17:30Z is a winter evening. Morocco is UTC+0 in winter under the
# legal-time decree of 25 June 2026; IANA tzdata 2026.6 and later carry that
# rule. The Gulf is UTC+3/+4, Egypt UTC+2, Algeria UTC+1.
_CHECK_INSTANT = datetime(2026, 12, 16, 17, 30, tzinfo=UTC)
_EXPECTED = {'ma': '17:30', 'sa': '20:30', 'eg': '19:30', 'dz': '18:30', 'ae': '21:30'}


def zone(key):
    return ZoneInfo(CN[key][1])


def local(t, key):
    """Convert an aware UTC datetime into that country's local datetime."""
    return t.astimezone(zone(key))


def fmt(t, key):
    """'HH:MM' in that country, plus +1/-1 when the local date differs from UTC."""
    lt = local(t, key)
    if lt.date() == t.date():
        return lt.strftime('%H:%M')
    return lt.strftime('%H:%M') + ('+1' if lt.date() > t.date() else '-1')


def _rules_ok():
    for k in CN:
        if fmt(_CHECK_INSTANT, k) != _EXPECTED[k]:
            return False
    return True


def _prefer_bundled_tzdata():
    """If the system tz database is stale, switch to the pip tzdata package.

    A stale /usr/share/zoneinfo is what made Morocco print an hour early.
    The pip package is installed and pinned in the workflow, so prefer its
    zoneinfo tree when the system one disagrees with known rules.
    """
    try:
        import os
        import tzdata
        cand = os.path.join(os.path.dirname(tzdata.__file__), 'zoneinfo')
        if not os.path.isdir(cand):
            return False
        import zoneinfo
        zoneinfo.reset_tzpath(to=[cand])
        zoneinfo.ZoneInfo.clear_cache()   # drop zones built from the stale database
        return True
    except Exception:
        return False


def check():
    """Raise if this machine's tz rules disagree with reality. Called by every build step."""
    if not _rules_ok() and _prefer_bundled_tzdata():
        pass  # rules re-read below from the bundled package
    bad = []
    for k in CN:
        got = fmt(_CHECK_INSTANT, k)
        if got != _EXPECTED[k]:
            bad.append('%s (%s): got %s, expected %s' % (k, CN[k][1], got, _EXPECTED[k]))
    if bad:
        raise SystemExit(
            'tzutil: timezone rules on this machine are wrong or stale, refusing to build.\n  '
            + '\n  '.join(bad)
            + '\nFix: pip install --upgrade "tzdata==2026.6" (or the current release) and rerun.'
        )


if __name__ == '__main__':
    check()
    print('tzutil: all zones agree with known rules')
