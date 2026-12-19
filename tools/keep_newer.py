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


def main():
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
