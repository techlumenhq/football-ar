# A refresh run that started before another run's commit regenerates its data files
# from an older checkout. Committing that file back would silently revert the newer
# copy - it happened on 19 Dec, when a later run undid a corrected Arabic name in
# cups.json and the file's own timestamp went backwards. Concurrency groups do not
# fully prevent it, so compare the timestamp each generated file carries and keep
# whichever copy is newer. Run after `git fetch origin main` and the mixed reset,
# before `git add`.
import json
import os
import subprocess

FILES = (
    ('cups.json', 'updated'),
    ('arab.json', 'updated'),
    ('hlt.json', 'updated'),
    ('data.json', 'generated'),
    ('arnames.json', '_updated'),
)


def stamp(path, key, from_origin=False):
    try:
        if from_origin:
            raw = subprocess.check_output(['git', 'show', 'origin/main:' + path],
                                          stderr=subprocess.DEVNULL)
            data = json.loads(raw)
        else:
            with open(path, encoding='utf-8') as fh:
                data = json.load(fh)
    except Exception:
        return None
    value = data.get(key)
    return value if isinstance(value, str) else None


def merge_arnames():
    # arnames.json is a source file, not generated output: a stale run must never be
    # able to drop a sourced name. Keep the union of both copies, newest check wins.
    path = 'arnames.json'
    try:
        with open(path, encoding='utf-8') as fh:
            ours = json.load(fh)
        theirs = json.loads(subprocess.check_output(['git', 'show', 'origin/main:' + path],
                                                    stderr=subprocess.DEVNULL))
    except Exception:
        return
    if not isinstance(ours, dict) or not isinstance(theirs, dict):
        return
    merged = dict(theirs)
    for key, val in ours.items():
        cur = merged.get(key)
        if cur is None:
            merged[key] = val
        elif isinstance(cur, dict) and isinstance(val, dict):
            if str(val.get('checked') or '') > str(cur.get('checked') or ''):
                merged[key] = val
    if merged != ours:
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(merged, fh, ensure_ascii=False, indent=1)
        print('merged arnames.json: %d entries (origin %d, ours %d)' % (len(merged), len(theirs), len(ours)))


def merge_news_list():
    # news/list.json drives the hub and carries no timestamp, so a stale run's copy
    # would drop the day's stories from the hub; keep the union instead.
    path = 'news/list.json'
    try:
        with open(path, encoding='utf-8') as fh:
            ours = json.load(fh)
        theirs = json.loads(subprocess.check_output(['git', 'show', 'origin/main:' + path],
                                                    stderr=subprocess.DEVNULL))
    except Exception:
        return
    if not isinstance(ours, dict) or not isinstance(theirs, dict):
        return
    merged = dict(ours)
    added = 0
    for key, val in theirs.items():
        cur = merged.get(key)
        if cur is None:
            merged[key] = val
            added += 1
        elif isinstance(cur, dict) and isinstance(val, dict):
            if str(val.get('date') or '') > str(cur.get('date') or ''):
                merged[key] = val
    if merged != ours:
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(merged, fh, ensure_ascii=False)
        print('merged news/list.json: %d entries, %d restored' % (len(merged), added))


def main():
    merge_arnames()
    merge_news_list()
    for path, key in FILES:
        if not os.path.exists(path):
            continue
        ours = stamp(path, key)
        theirs = stamp(path, key, from_origin=True)
        if ours and theirs and theirs > ours:
            subprocess.run(['git', 'checkout', 'origin/main', '--', path], check=True)
            print('kept origin %s (%s) over %s' % (path, theirs, ours))


if __name__ == '__main__':
    main()
