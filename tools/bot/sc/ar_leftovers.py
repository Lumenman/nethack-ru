import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Leftovers after the bot re-run: monster class names in farlook ("ящерица"),
# chronicle lines without "его" (polypile, genocide, killed pet), wizard-mode
# enlightenment "из-за <предмета>".

DIRS = {(-1, 0): 'h', (1, 0): 'l', (0, -1): 'k', (0, 1): 'j',
        (-1, -1): 'y', (1, -1): 'u', (-1, 1): 'b', (1, 1): 'n'}


def settle(yn='y'):
    for _ in range(15):
        s = b.screen()
        t = s.split('\n')[0]
        if '[yn' in t:
            msgs.append('ANSWER %s: %s' % (yn, t)); K(yn, quiet=0.6)
        elif is_pause(s) or 'Дальше' in s or 'More' in s:
            msgs.append(t); K(CR, quiet=0.6)
        else:
            time.sleep(0.3)
            if b.screen() == s:
                msgs.append(t)
                return


def pages(title):
    """Log every page of a text window."""
    for i in range(12):
        S('%s %d' % (title, i))
        s = b.screen()
        if '--More--' in s or 'Дальше' in s or '(' in s.split('\n')[-1] or 'конец' in s:
            K(' ', quiet=0.8)
        else:
            break
    esc(2)


def adjacent(ch):
    rows = b.screen().split('\n')
    at = [(x, y) for y, r in enumerate(rows[1:22], 1) for x, c in enumerate(r) if c == '@']
    if not at:
        return None
    ax, ay = at[0]
    for (dx, dy), d in DIRS.items():
        y, x = ay + dy, ax + dx
        if 0 < y < len(rows) and 0 <= x < len(rows[y]) and rows[y][x] in ch:
            return d
    return None


# 1. farlook at a newt: class description of ':'
K('\x07'); K('hostile тритон' + CR, quiet=0.8); settle()
for i in (1, 2, 3):
    K(';', quiet=0.5); K('m' * i, quiet=0.5); K('.', quiet=0.8); S('farlook %d' % i); settle()

# 2. polypile by dipping: "впервые превратил предмет"
dag = W('кинжал')
pot = W('зелье превращения')
if dag and pot:
    ext('dip'); K(dag, quiet=0.6); S('dip what'); settle('n'); K(pot, quiet=0.8)
    S('dip result'); settle()

# 3. class genocide: "совершил первый геноцид (класс j)"
sc = W('благословенный свиток геноцида')
if sc:
    K('r' + sc, quiet=0.8); M()
    wait_top(lambda t: 'истребить' in t); S('genocide prompt'); K('j' + CR, quiet=0.8)
    S('genocide done'); settle()

# 4. enlightenment with a ring: "из-за вашего кольца ..."
rg = W('кольцо регенерации')
if rg:
    K('P' + rg, quiet=0.6); settle(); K('r', quiet=0.6); settle()
    K('\x18', quiet=1.0); pages('enlightenment')

# 5. kill the kitten: chronicle "убил своего верного котёнка"
for _ in range(25):
    d = adjacent('fd')
    if d:
        K('F' + d, quiet=0.6); settle('y')
        if 'убиваете' in ' '.join(msgs[-4:]):
            break
    else:
        K('m' + 's', quiet=0.4); settle()
S('after pet')

ext('chronicle'); pages('chronicle')
