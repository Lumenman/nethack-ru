import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Sokoban prize: ^V to the top Sokoban level, find the prize with object
# detection, ^T onto it, pick it up, #chronicle; then a boulder pushed into a pit.

K('\x16'); K('?' + CR, quiet=0.8); K('>', quiet=0.8)
letter = None
for line in b.screen().split('\n'):
    m = re.match(r'\s*([a-zA-Z]) -\s+soko1:', line)
    if m:
        letter = m.group(1)
msgs.append('SOKO1 LETTER %s' % letter)
K(letter or '\x1b', 'soko1', quiet=1.0); M()

P = W('благословенное зелье обнаружения предметов')
xy = None
if P:
    K('q'); K(P, quiet=0.8); S('detected')
    rows = b.screen().split('\n')
    for y, r in enumerate(rows[1:22], 1):
        for x, c in enumerate(r):
            # the prize lies under a scroll in a closet left of a zoo door:
            # "?", the (empty) door, then the zoo's gold
            if c == '?' and ((r[x + 1:x + 2] == ' ' and '$' in r[x + 2:x + 8])
                             or (r[x - 1:x] == ' ' and '$' in r[max(0, x - 7):x - 1])):
                xy = (x, y)
    M()
K('\x1b'); M()
msgs.append('PRIZE AT %s' % (xy,))

K('\x14', quiet=0.6)
if 'Переопределить' in b.screen().split('\n')[0]:
    K('y', quiet=0.6)
if xy:  # the getpos cursor starts on the hero
    dx, dy = xy[0] - b.scr.cursor.x, xy[1] - b.scr.cursor.y
    K(('l' if dx > 0 else 'h') * abs(dx) + ('j' if dy > 0 else 'k') * abs(dy), quiet=0.6)
K('.', quiet=0.8); M(); S('on prize')
K(',', quiet=0.8); S('pickup menu')
if 'Что поднять' in b.screen():
    K('a', quiet=0.4); K('b', quiet=0.4); S('picked'); K(CR, quiet=0.8)
S('pickup')
for i in range(6):  # the cursed scroll turns to dust: skip naming it
    M()
    if 'Назовите' in b.screen().split('\n')[0]:
        K('\x1b', quiet=0.6)
    else:
        break
K('i', 'inventory'); M(); K('\x1b'); M()
K('#chronicle' + CR, quiet=0.8); S('chronicle')
for i in range(4):
    if 'Дальше' in b.screen() or '--More--' in b.screen():
        K(' ', 'chronicle %d' % i, quiet=0.6)
K('\x1b'); M()

# boulder into a pit: pit at P0, boulder at P1, hero at P2, push back
DIRS = {'l': (1, 0), 'h': (-1, 0), 'j': (0, 1), 'k': (0, -1)}
OPP = {'l': 'h', 'h': 'l', 'j': 'k', 'k': 'j'}


def at():
    rows = b.screen().split('\n')
    for y, r in enumerate(rows[1:22], 1):
        if '@' in r:
            return (r.index('@'), y)
    return None


def free_dir():
    rows = b.screen().split('\n')
    x, y = at()
    for d, (dx, dy) in DIRS.items():
        ok = True
        for n in (1, 2, 3):
            yy, xx = y + dy * n, x + dx * n
            if not (0 <= yy < len(rows) and 0 <= xx < len(rows[yy])
                    and rows[yy][xx] == '.'):
                ok = False
        if ok:
            return d
    return None


def step(d, tries=8):
    p = at()
    for _ in range(tries):
        K(d, quiet=0.4); M()
        if at() != p:
            return True
    return False


K('\x16'); K('1' + CR, quiet=1.0); M()  # level 1: a plain room for the pit
if 'Переопределить' in b.screen().split('\n')[0]:
    K('y', quiet=0.6); M()
d = None
for i in range(6):
    d = free_dir()
    if d:
        break
    step('hjkl'[i % 4])
msgs.append('PIT DIR %s at %s' % (d, at()))
if d:
    W('яма'); S('pit made'); M()
    step(d)
    W('валун'); S('boulder made'); M()
    step(d)
    K(OPP[d], quiet=0.8); S('push into pit'); M()
    K(OPP[d], quiet=0.8); S('walk over'); M()
K(':', 'look end'); M()
