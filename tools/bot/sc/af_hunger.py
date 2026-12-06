import os, re
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Hunger status by the hero's gender: "Сыта", "Голодна", "Слаба" on the status
# line, "Вы сыты/голодны/слабы…" in ^X, and a hilite rule given in English
# ("hunger/hungry/red", set by tools/bot/hunger_rc.py) matching "Голодна".


def status():
    return ' '.join(b.screen().split('\n')[-2:])


def hunger_color(word):
    """Foreground color of the first letter of word on the status lines."""
    for y in (b.rows - 2, b.rows - 1):
        line = ''.join(b.scr.buffer[y][x].data for x in range(b.cols))
        x = line.find(word)
        if x >= 0:
            return b.scr.buffer[y][x].fg
    return None


def insight(title):
    K('\x18', title + ' ^X')
    for i in range(6):
        if 'голод' in b.screen() or 'сыты' in b.screen():
            S(title + ' ^X hunger')
            break
        K(' ', quiet=0.4)
    K('\x1b'); M()


def clear_monsters():
    """#wizkill every monster in view: they interrupt the search."""
    ext('wizkill')
    for _ in range(8):
        top = K('m', quiet=0.3).split('\n')[0]
        if not top.strip() or 'wizard' in top or 'Выберите' in top or 'Следующий' in top:
            break  # no monster: the cursor stays on the hero
        msgs.append('KILL ' + top)
        K('.', quiet=0.8); M()
    K('\x1b', quiet=0.4); M()


M()
ext('levelchange'); K('30' + CR, quiet=0.6); M()
for n in range(2):  # 900 + 800 nutrition: satiated (a third one chokes)
    L = W('food ration')
    if L:
        K('e'); K(L, quiet=1.5); M()
        if 'Продолжить' in b.screen().split('\n')[0]:  # satiated: "Продолжить есть?"
            K('n', quiet=0.6); M()
S('satiated')
msgs.append('STATUS ' + status())
insight('satiated')

L = W('ring of hunger')
if L:
    K('P'); K(L, quiet=0.6); M()
    K('r', quiet=0.6); M()  # which hand
L = W('ring of regeneration')  # hungry faster still
if L:
    K('P'); K(L, quiet=0.6); M()
    K('l', quiet=0.6); M()
seen = set()
for i in range(200):  # monsters interrupt the search
    K('100s', 'search' if i < 2 else None, quiet=1.0); M()
    if 'прекращаете' in ' '.join(msgs[-4:]):
        clear_monsters()
    st = status()
    for w in ('Сыт', 'Голод', 'Слаб', 'Падает', 'Лежит'):
        m = re.search(w + r'\S*', st)
        if m and m.group(0) not in seen:
            seen.add(m.group(0))
            msgs.append('STATUS %s color=%s' % (m.group(0), hunger_color(m.group(0))))
            S('state ' + m.group(0))
            if w in ('Голод', 'Слаб'):
                insight(m.group(0))
    if 'Слаб' in st:
        break
K('\x1b')
