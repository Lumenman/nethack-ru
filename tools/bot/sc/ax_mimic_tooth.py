import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
def do(t, keys, q=0.4):
    K(keys, quiet=q); msgs.append(t + ' => ' + ' | '.join(x.strip() for x in b.screen().split('\n')[:2] if x.strip(' -|'))); M()
up, dn = W('3 blessed scrolls of enchant weapon'), W('3 cursed scrolls of enchant weapon')
one, two, st = W('blessed worm tooth'), W('3 blessed worm teeth'), W('stethoscope')
for t, x in (('зуб', one), ('зубы', two)):
    do('взять ' + t, 'w' + (x or '')); do(t + ': острее', 'r' + (up or '')); do(t + ': тупее', 'r' + (dn or ''))
for _ in range(3):                            # мимик рядом, стетоскоп во все стороны
    K('\x07', quiet=0.4); K('гигантская мимикрия' + CR, quiet=0.5); M()
S('мимики')
for d in 'hjklyubn':
    do('стетоскоп ' + d, 'a' + (st or '') + d)
    esc(1)
print('\n'.join(m for m in msgs if m.strip()))
