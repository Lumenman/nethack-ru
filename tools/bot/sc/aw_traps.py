import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
def do(t, keys, q=0.4):
    K(keys, quiet=q); msgs.append(t + ' => ' + ' | '.join(x.strip() for x in b.screen().split('\n')[:2] if x.strip(' -|'))); M()
K('l'); M()
for t in ('яма', 'огненная ловушка'):
    W(t); K('\x06'); M()                      # ^F: карта показывает ловушки
    do(t, ':'); do('#untrap', '#untrap' + CR + '.'); do('сидеть', '#sit' + CR, 0.8); do('ещё сидеть', '#sit' + CR, 0.8); esc(1)
    K('\x18', quiet=0.4); s = b.screen(); K('>', quiet=0.4); s += b.screen(); K('>', quiet=0.4); s += b.screen()
    msgs.append('  ^X: ' + ' / '.join(sorted({x.strip() for x in s.split('\n') if 'ловушк' in x or ' яме' in x}))); esc(2)
    K('hh', quiet=0.4); M()
print('\n'.join(m for m in msgs if m.strip()))
