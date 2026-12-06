import os, re, shutil
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Shops: a level of four shops (shoptest.lua, loaded by #wizloaddes):
#   map x 1-5 weapon shop, 7-11 general store, 13-17 armor shop,
#   19-23 scroll shop; doors at x 3, 9, 15, 21 on y 4; the hall is y 5.
GAME = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'binary', 'Release', 'x64')
LUA = os.path.join(GAME, 'shoptest.lua')
shutil.copy(os.path.join(os.path.dirname(__file__), 'shoptest.lua'), LUA)
try:
    M()
    ext('wizloaddes'); K('shoptest' + CR, quiet=1.5); M()
finally:
    os.remove(LUA)
K('\x06', quiet=0.6); M()  # map the level: origin() finds its top wall


def top():
    return b.screen().split('\n')[0]


def origin():
    """Screen (col, row) of the map's top left corner."""
    for r, line in enumerate(b.screen().split('\n')):
        c = line.find('-' * 25)
        if c >= 0:
            return c, r
    raise RuntimeError('no shop map on screen')


def tele(x, y):
    """Teleport to map square (x, y): move the getpos cursor there."""
    c0, r0 = origin()
    K('\x14', quiet=0.6)
    cx, cy = b.scr.cursor.x, b.scr.cursor.y
    dx, dy = c0 + x - cx, r0 + y - cy
    K(('l' if dx > 0 else 'h') * abs(dx) + ('j' if dy > 0 else 'k') * abs(dy), quiet=0.4)
    S('getpos %d,%d' % (x, y))
    K('.', quiet=0.8); M()
    if 'Переопределить' in top():
        K('y', quiet=0.6); M()


def step(d, title):
    K(d, quiet=0.8); S(title); M()


def pos():
    """The hero's map square: the cursor rests on the hero."""
    c0, r0 = origin()
    return b.scr.cursor.x - c0, b.scr.cursor.y - r0


def enter(x, name):
    """From the hall below the door at x into the shop, past the
    shopkeeper's square by the door (goods there are free)."""
    tele(x, 5)
    for i in range(12):
        if pos()[1] <= 2:
            break
        K('k', quiet=0.8)
        if '[yn' in top():  # "Really attack?" the shopkeeper in the way
            K('n', quiet=0.6)
        S('%s %d at %s' % (name, i, pos())); M()
        if pos()[1] == 3 and i > 6:  # the shopkeeper keeps blocking
            K('y' if pos()[0] > 1 else 'u', quiet=0.8); M()
    msgs.append('ENTER %s at %s' % (name, pos()))


def yes_more(title, n=6):
    """Answer y to questions, dismiss --More--."""
    for _ in range(n):
        t = top()
        if '[yn' in t:
            K('y', quiet=0.8); S(title + ' y')
        elif 'платить?' in b.screen():  # "За какие предметы платить?": all
            K('.', quiet=0.4); K(CR, quiet=0.8); S(title + ' menu')
        elif 'Дальше' in b.screen() or 'More' in b.screen():
            msgs.append(t)  # it may be "x - item" that pickup() looks for
            K(CR, quiet=0.6)
        else:
            break
    M()


def drop(keys, title):
    K('d', quiet=0.4); K(keys, quiet=0.8); S(title)
    yes_more(title)


def pickup(title, word=None, heading=None):
    """Pick up the item whose menu line has word (or the first one, or
    the first under the class heading); return its inventory letter."""
    n = len(msgs)
    K(',', quiet=0.8); S(title)
    scr = b.screen()
    if 'поднять' in scr:
        letter = None
        under = heading is None
        for line in scr.split('\n'):
            if heading and line.strip() == heading:
                under = True
            m = re.search(r'(?:^|\s)([a-zA-Z]) - ', line)
            if m and under and (word is None or word in line):
                letter = m.group(1)
                break
        if letter:
            K(letter, quiet=0.4)
        K(CR, quiet=0.8); S(title + ' menu')
    yes_more(title)
    for t in msgs[n:]:
        m = re.match(r'\s*([a-zA-Z]) - ', t)
        if m:
            return m.group(1)
    return None


def goto_glyph(ch, x0, x1, title):
    """Teleport onto a square of the shop x0..x1 (rows 1-2) showing ch."""
    c0, r0 = origin()
    rows = b.screen().split('\n')
    for y in (1, 2):
        for x in range(x0, x1 + 1):
            if rows[r0 + y][c0 + x:c0 + x + 1] == ch:
                tele(x, y)
                S(title)
                return True
    msgs.append('NO %r in %d..%d' % (ch, x0, x1))
    return False


def pay(title):
    K('p', quiet=0.8); S(title)
    yes_more(title)


def chat_shk(title):
    """#chat towards the nearest '@' around the hero."""
    for d in 'hjklyubn':
        ext('chat'); K(d, quiet=0.8)
        t = top()
        if 'никого' not in t and 'Никого' not in t and 'с кем' not in t:
            S(title); M()
            return
        M()


ext('levelchange'); K('30' + CR, quiet=0.6); M()  # Kops kill a level 1 hero
W('3000 gold pieces')
L_dag = W('3 uncursed daggers')
L_eld = W('uncursed elven dagger')
L_scr = W('uncursed scroll of light')
L_gem = W('worthless piece of red glass')

# --- weapon shop: greeting, prices, selling, buying, paying
enter(3, 'weapon')
K(':', quiet=0.8); S('look'); M()
drop(L_dag, 'sell daggers')
drop(L_eld, 'sell elven dagger')
drop(L_scr, 'drop scroll in weapon shop')
pickup('pick scroll back', 'свиток')
L_buy = pickup('pick merchandise')
K('$', quiet=0.6); S('gold'); M()
chat_shk('chat shk')
K('I', quiet=0.4); K('u', quiet=0.8); S('unpaid'); K('\x1b', quiet=0.4); M()
pay('pay weapon')

# --- general store: selling glass, credit for dropped gold
enter(9, 'general')
drop(L_gem, 'sell glass')
drop('100$', 'drop gold')
pickup('pick with credit')
pay('pay with credit')

# --- armor shop: wearing unpaid armor, leaving it
enter(15, 'armor')
goto_glyph('[', 13, 17, 'on armor')
L_arm = pickup('pick armor', heading='Доспехи')
if L_arm:
    K('W', quiet=0.4); K(L_arm, quiet=1.0); S('wear unpaid'); yes_more('wear')
    K('T', quiet=0.4); K(L_arm, quiet=1.0); S('take off'); yes_more('take off')
    drop(L_arm, 'put back')

# --- scroll shop: usage fee, leaving with unpaid goods, theft, Kops
enter(21, 'scroll')
goto_glyph('?', 19, 23, 'on scroll')
L_rd = pickup('pick scroll', heading='Свитки')
if L_rd:
    K('r', quiet=0.4); K(L_rd, quiet=1.0); S('read unpaid'); yes_more('read')
    if 'Назовите' in top():  # the scroll stays unidentified
        K('\x1b', quiet=0.6); M()
goto_glyph('?', 19, 23, 'on scroll 2')
pickup('pick second scroll', heading='Свитки')
tele(21, 2)  # the shopkeeper stands between the hero and the door
step('j', 'to door with unpaid')
if 'платить?' in b.screen():  # bumping into the shopkeeper offers to pay
    K(chr(27), quiet=0.6); M()
tele(17, 5)  # teleport out: theft
S('stolen')
for i in range(4):
    K('s', quiet=0.8); M()
S('kops')
tele(20, 2)  # back in: the angry shopkeeper
S('scroll again')
chat_shk('chat angry')
pay('pay angry')
S('end')
