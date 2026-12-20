import os, re
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 1.7, miscellany: engraving, levitation, traps, riding, polymorphing
# objects, #enhance, hallucination (random monster names, sounds).

DIRS = {(-1, -1): 'y', (0, -1): 'k', (1, -1): 'u', (-1, 0): 'h',
        (1, 0): 'l', (-1, 1): 'b', (0, 1): 'j', (1, 1): 'n'}


def top():
    return b.screen().split('\n')[0]


def settle(title, yn='y', n=20):
    """Dismiss --More--, answer y/n questions, until the game waits."""
    for _ in range(n):
        s = b.screen()
        t = s.split('\n')[0]
        if 'Умереть?' in t:
            K('n', quiet=0.8)
        elif '[yn' in t or '[ynq' in t:
            msgs.append('ANSWER %s: %s' % (yn, t)); K(yn, quiet=0.6)
        elif is_pause(s) or 'Дальше' in s or 'More' in s:
            msgs.append(t); K(CR, quiet=0.6)
        else:
            time.sleep(0.3)
            if b.screen() == s:
                return
    S(title + ' settle?')


def do(keys, title, yn='y'):
    msgs.append('=== ' + title)
    K(keys, quiet=0.8)
    S(title)
    settle(title, yn)


def near(ch):
    """Direction key from the hero to an adjacent map glyph ch."""
    rows = b.screen().split('\n')
    hy = b.scr.cursor.y
    hx = b.scr.cursor.x
    for (dx, dy), k in DIRS.items():
        y, x = hy + dy, hx + dx
        if 1 <= y < len(rows) - 2 and 0 <= x < len(rows[y]) and rows[y][x] == ch:
            return k
    return None


M()
# 1. engraving: fingers, then a wand of fire, then reading it
do('E', 'engrave'); do('-', 'engrave finger')
do('Elbereth' + CR, 'engrave text')
do(':', 'look engraving')
F = W('wand of fire')
do('E', 'engrave2'); do(F, 'engrave fire', yn='n')
do('Пламя' + CR, 'engrave fire text')
do(':', 'look burnt')
D = W('wand of digging')
do('E', 'engrave3'); do(D, 'engrave dig', yn='n')
do('Ход' + CR, 'engrave dig text')

# 2. levitation
R = W('blessed ring of levitation')
do('P', 'lev on'); do(R, 'lev ring'); do('r', 'lev hand')
do('>', 'lev down'); do(',', 'lev pickup')
do('E', 'lev engrave'); K('\x1b'); settle('esc')
do('R', 'lev off')  # the only accessory: no question
do('j', 'off the stairs')

# 4. riding a pony
K('\x07'); K('tame пони' + CR, quiet=0.8); settle('pony')
S('pony')
SAD = W('saddle')
d = near('u')
msgs.append('PONY dir %s' % d)
if d:
    do('a', 'saddle'); do(SAD, 'saddle use'); do(d, 'saddle dir')
    d = near('u')
    if d:
        do('#ride' + CR, 'ride'); do(d, 'ride dir')
        do('l', 'ride move'); do('h', 'ride move2')
        do('#ride' + CR, 'dismount')

# 3. traps made by wishing in wizard mode, stepped on again
# English trap names are not wishable in this build (found 2026-12-12)
for trap in ('скрипучая половица', 'ловушка ржавчины', 'огненная ловушка',
             'ловушка с усыпляющим газом', 'магическая ловушка',
             'поле антимагии', 'паутина', 'медвежий капкан'):
    msgs.append('=== TRAP ' + trap)
    W(trap)
    settle('trap ' + trap)
    do('^', 'id ' + trap); do('.', 'id. ' + trap)
    do('l', 'off ' + trap)
    do('h', 'on ' + trap)
    for _ in range(4):  # stuck in a web or bear trap: struggle free
        do('l', 'free ' + trap)

# 5. polymorphing objects: a pile on the floor, zapped down
for w in ('long sword', 'leather armor', 'scroll of light', 'potion of water',
          'ring of adornment', 'wand of light', 'spellbook of light'):
    L = W(w)
    if L:
        do('d', 'drop'); do(L, 'drop ' + w)
P = W('wand of polymorph')
do('z', 'poly'); do(P, 'poly wand'); do('>', 'poly down')
do(':', 'poly look')

# 6. #enhance
do('#enhance' + CR, 'enhance'); K('\x1b'); settle('enh')

# 7. hallucination: names of monsters, sounds
H = W('potion of hallucination')
do('q', 'halu'); do(H, 'halu drink')
for i in range(6):
    K('\x07'); K('гном' + CR, quiet=0.8); settle('gen')
for i in range(5):
    do(';', 'farlook'); K('.' if i == 0 else 'm', quiet=0.4); K('.', quiet=0.8)
    S('farlook %d' % i); settle('farlook')
for i in range(6):
    do('20s', 'wait %d' % i)
do('\x18', 'insight')

# 8. last: a polymorph trap (the new form drops everything)
W('ловушка полиморфии'); settle('poly trap')
do('l', 'off poly trap'); do('h', 'on poly trap')
