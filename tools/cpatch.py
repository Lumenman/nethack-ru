"""Byte-safe patch of a CP1251 source: cpatch.py FILE EDITS.py
EDITS.py defines E = [(old, new), ...] in UTF-8 with \n line ends; each old
must occur exactly once. Line ends of the file (CRLF or LF) are kept."""
import sys

path, edits = sys.argv[1], sys.argv[2]
ns = {}
exec(open(edits, encoding='utf-8').read(), ns)
raw = open(path, 'rb').read()
nl = '\r\n' if b'\r\n' in raw else '\n'
text = raw.decode('cp1251')
bad = 0
for e in ns['E']:
    old, new, want = (e + (1,))[:3]  # (old, new[, expected count])
    o, n = old.replace('\n', nl), new.replace('\n', nl)
    c = text.count(o)
    if c != want:
        print('COUNT %d: %r' % (c, old[:70]))
        bad += 1
        continue
    text = text.replace(o, n)
if bad:
    sys.exit('not written: %d edits failed' % bad)
open(path, 'wb').write(text.encode('cp1251'))
print('ok: %d edits' % len(ns['E']))
