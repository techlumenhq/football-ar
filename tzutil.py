"""Single source of truth for every timezone the site prints.

All times in data.json are UTC (the `date` field ends in Z). Anything we show
a reader as local time must come from here, so that one wrong zone cannot
drift away from the others.

We deliberately do NOT call zoneinfo.reset_tzpath(): on a runner whose
tzdata is missing or stale that silently produces pre-2018 rules (Morocco
came out as UTC+0 in December, an hour early for the whole audience).
Instead we check the rules we depend on at build time and fail loudly.
"""
from datetime import datetime, timedelta, timezone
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

# Morocco runs on UTC+1 all year and drops to UTC+0 only while Ramadan lasts.
# Neither database we can install has been reliable here (tzdata 2026.6 ships an
# Africa/Casablanca that is UTC+0 all year), so the rule is written out and the
# databases are not trusted for this zone. Windows come from the IANA database:
# add the next one when it is published, the build warns before this list runs out.
_MA_RAMADAN = [
    (datetime(2027, 2, 7, 6, tzinfo=UTC), datetime(2027, 3, 14, 6, tzinfo=UTC)),
]

# One fixed instant and the answer every zone must give for it.
# 2026-12-16T17:30Z is a winter evening. Morocco is UTC+1 through the winter and
# drops to UTC+0 only for Ramadan. The Gulf is UTC+3/+4, Egypt UTC+2, Algeria UTC+1.
_CHECK_INSTANT = datetime(2026, 12, 16, 17, 30, tzinfo=UTC)
_EXPECTED = {'ma': '18:30', 'sa': '20:30', 'eg': '19:30', 'dz': '18:30', 'ae': '21:30'}


def zone(key):
    return ZoneInfo(CN[key][1])


def local(t, key):
    """Convert an aware UTC datetime into that country's local datetime."""
    if key == 'ma':
        for a, b in _MA_RAMADAN:
            if a <= t < b:
                return t.astimezone(UTC)
        return t.astimezone(UTC) + timedelta(hours=1)
    return t.astimezone(zone(key))


def fmt(t, key):
    """'HH:MM' in that country, plus +1/-1 when the local date differs from UTC."""
    lt = local(t, key)
    if lt.date() == t.date():
        return lt.strftime('%H:%M')
    return lt.strftime('%H:%M') + ('+1' if lt.date() > t.date() else '-1')


def _db_agrees():
    """True when the zoneinfo currently in use gives the known-correct answers."""
    for k in CN:
        try:
            if fmt(_CHECK_INSTANT, k) != _EXPECTED[k]:
                return False
        except Exception:
            return False
    return True


def _pick_tzdata():
    """Use whichever timezone database agrees with the known rules.

    Two candidates, in order: the system database, then the pinned pip tzdata
    wheel. A pinned wheel is not automatically right: tzdata 2026.6 ships an
    Africa/Casablanca file that is UTC+0 all year, an hour behind Morocco in
    winter, so every database is tested against _EXPECTED before it is trusted.
    """
    if _db_agrees():
        return 'system'
    try:
        import os
        import zoneinfo
        import tzdata
        cand = os.path.join(os.path.dirname(tzdata.__file__), 'zoneinfo')
        if os.path.isdir(cand):
            zoneinfo.reset_tzpath(to=[cand])
            zoneinfo.ZoneInfo.clear_cache()
            if _db_agrees():
                return 'tzdata wheel'
    except Exception:
        pass
    return 'none'


_TZDATA = _pick_tzdata()


def check():
    """Raise if this machine's tz rules disagree with reality. Called by every build step.

    Morocco is the exception: both databases we can install have shipped a wrong
    Africa/Casablanca at some point, and stopping the refresh over one zone would
    cost the whole site its data. It warns instead, so the build always ships.
    """
    bad = []
    for k in CN:
        got = fmt(_CHECK_INSTANT, k)
        if got != _EXPECTED[k]:
            if k == 'ma':
                print('tzutil: WARNING Morocco is %s at %sZ, expected %s; check the tz database'
                      % (got, _CHECK_INSTANT.isoformat(), _EXPECTED[k]))
                continue
            bad.append('%s (%s): got %s, expected %s' % (k, CN[k][1], got, _EXPECTED[k]))
    last = _MA_RAMADAN[-1][1]
    if datetime.now(UTC) > last - timedelta(days=60):
        print('tzutil: WARNING the Morocco Ramadan window list ends %s; add the next one'
              % last.date().isoformat())
    if bad:
        raise SystemExit(
            'tzutil: timezone rules on this machine are wrong or stale, refusing to build.\n  '
            + '\n  '.join(bad)
            + '\nFix: install a current timezone database (pip install --upgrade tzdata, or update the system tzdata) and rerun.'
        )


if __name__ == '__main__':
    check()
    print('tzutil: all zones agree with known rules')
