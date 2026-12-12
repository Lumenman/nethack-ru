"""Patch several CP1251 sources: mpatch.py SRCDIR EDITS.py
EDITS.py defines F = {'name': [(old, new[, count]), ...]} for SRCDIR/name.c.
All files are checked before any is written."""
import os, sys

src, edits = sys.argv[1], sys.argv[2]
ns = {}
exec(open(edits, encoding='utf-8').read(), ns)
out, bad = {}, 0
for name, E in ns['F'].items():
    path = os.path.join(src, name + '.c')
    raw = open(path, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    text = raw.decode('cp1251')
    for e in E:
        old, new, want = (tuple(e) + (1,))[:3]
        o, n = old.replace('\n', nl), new.replace('\n', nl)
        c = text.count(o)
        if c != want:
            print('%s COUNT %d: %r' % (name, c, old[:80]))
            bad += 1
            continue
        text = text.replace(o, n)
    out[path] = text
if bad:
    sys.exit('nothing written: %d edits failed' % bad)
for path, text in out.items():
    open(path, 'wb').write(text.encode('cp1251'))
print('ok: %d files, %d edits' % (len(out), sum(len(E) for E in ns['F'].values())))
