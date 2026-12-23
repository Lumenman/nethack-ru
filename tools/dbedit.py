"""Proofreading edits of dat/data.base (CP1251): dbedit.py EDITS.py [--dry] | --selftest
EDITS.py defines E = [(key, old, new), ...]: in the entry whose keys include
`key`, `old` must occur once (any line breaks inside it are ignored).  The
prose after the edit is refilled; an edit whose `new` contains a line break is
taken literally (verse).  Nothing is written if any edit fails."""
import re, sys

PATH, WIDTH = 'dat/data.base', 68

def refill(lines, i, j):
    """Refill lines[i:j] and go on until the old line breaks fit again."""
    n = j
    ends = lambda k: (k >= len(lines) or not lines[k][:1].isspace() or not lines[k].strip()
                      or lines[k][1:2].isspace()
                      or lines[k].lstrip().startswith(('[', '«'))
                      or len(lines[k - 1].strip()) < 46)
    words = ' '.join(l.strip() for l in lines[i:j]).split(' ')
    out, cur = [], ''
    while words:
        w = words.pop(0)
        # keep a dash on the line of the word before it
        if cur and len(cur) + 1 + len(w) > WIDTH - 2 * (words[:1] == ['—']):
            out.append('\t' + cur)
            cur = ''
        cur = (cur + ' ' + w).strip()
        if not words and not ends(n):
            nxt = lines[n].strip()
            if len(cur) + 1 + len(nxt.split(' ')[0]) > WIDTH - 2 or len(cur) >= 56:
                break  # the next old line starts a new line as before
            words = nxt.split(' ')
            n += 1
    return out + (['\t' + cur] if cur else []), n

def apply(text, edits):
    lines, bad = text.split('\n'), 0
    for key, old, new in edits:
        ks = [i for i, l in enumerate(lines) if l == key]
        a = ks[0] if len(ks) == 1 else None
        if a is None:
            print('KEY', key, len(ks)); bad += 1; continue
        while not lines[a].startswith('\t'):
            a += 1
        b = a
        while b < len(lines) and (not lines[b] or lines[b][0].isspace()):
            b += 1
        body = '\n'.join(lines[a:b])
        m = list(re.finditer(r'\s+'.join(map(re.escape, old.split())), body))
        if len(m) != 1:
            print('COUNT %d %s: %r' % (len(m), key, old[:60])); bad += 1; continue
        m = m[0]
        i, j = a + body[:m.start()].count('\n'), a + body[:m.end()].count('\n') + 1
        seg = '\n'.join(lines[i:j])
        off = m.start() - (body.rfind('\n', 0, m.start()) + 1)
        seg = seg[:off] + new.replace('\n', '\n\t') + seg[off + m.end() - m.start():]
        if '\n' in new or '\n' not in m.group(0) and len(seg.strip()) <= WIDTH:
            lines[i:j] = seg.split('\n')
        else:
            out, n = refill(lines[:i] + seg.split('\n') + lines[j:], i, i + seg.count('\n') + 1)
            lines[i:n - (seg.count('\n') + 1) + (j - i)] = out
    return '\n'.join(lines), bad

def selftest():
    src = 'k\n\t' + ' '.join(['слово'] * 11) + '\n\tдва три.\n\t\t[ Цитата ]\nv\n\tстрока раз\n\tстрока два'
    got, bad = apply(src, [('k', 'слово два', 'словечко два')] )
    assert bad == 0 and 'словечко два три.' in ' '.join(got.split()) and '\t\t[ Цитата ]' in got
    assert all(len(l) <= WIDTH + 1 for l in got.split('\n'))
    got, bad = apply(src, [('v', 'раз строка', 'РАЗ\nстрока')])
    assert bad == 0 and got.endswith('\tстрока РАЗ\n\tстрока два')
    got, _ = apply('k\n\t[ ' + 'Слово ' * 10 + ']\nv\n\tтекст', [('k', 'Слово ]', 'Слово и ещё одно длинное ]')])
    assert '\nv\n' in got  # the next entry's key stays on its own line
    assert apply(src, [('v', 'нет такого', '')])[1] == 1
    print('selftest ok')

if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        sys.exit(selftest())
    ns = {}
    exec(open(sys.argv[1], encoding='utf-8').read(), ns)
    raw = open(PATH, 'rb').read().decode('cp1251')
    nl = '\r\n' if '\r\n' in raw else '\n'
    new, bad = apply(raw.replace('\r\n', '\n'), ns['E'])
    if bad:
        sys.exit('nothing written: %d edits failed' % bad)
    new.encode('cp1251')
    if '--dry' not in sys.argv:
        open(PATH, 'wb').write(new.replace('\n', nl).encode('cp1251'))
    print('ok: %d edits' % len(ns['E']))
