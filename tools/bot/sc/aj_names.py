import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 2.2: a pet's given name in oblique cases: swap places ("с Шариком"),
# leash on and off ("к Шарику", "от Шарика").
DIRS = {(-1, -1): 'y', (0, -1): 'k', (1, -1): 'u', (-1, 0): 'h',
        (1, 0): 'l', (-1, 1): 'b', (0, 1): 'j', (1, 1): 'n'}


def settle(title, yn='y'):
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
                return


def do(keys, title):
    msgs.append('=== ' + title)
    K(keys, quiet=0.8); S(title); settle(title)


def pet_dir():
    rows = b.screen().split('\n')
    hx, hy = b.scr.cursor.x, b.scr.cursor.y
    for (dx, dy), k in DIRS.items():
        y, x = hy + dy, hx + dx
        if 1 <= y < len(rows) - 2 and 0 <= x < len(rows[y]) and rows[y][x] in 'fd':
            return k
    return None


M()
LEASH = W('leash')
for name in ('Шарик', 'Мурка', 'Фидо', 'Игорь', 'Fido'):
    for _ in range(10):  # wait for the pet to come next to the hero
        if pet_dir():
            break
        K('s', quiet=0.5); settle('wait')
    d = pet_dir()
    msgs.append('=== NAME %s dir %s' % (name, d))
    if not d:
        continue
    ext('name'); S('name menu')
    K('m', quiet=0.6); S('name getpos')
    K(d, quiet=0.4); K('.', quiet=0.8); S('name prompt')
    K(name + CR, quiet=0.8); settle('named')
    d = pet_dir()
    if d:
        do(d, 'swap ' + name)
    d = pet_dir()
    if d:
        do('a', 'leash'); do(LEASH, 'leash ' + name); do(d, 'leash on ' + name)
        do('a', 'unleash'); do(LEASH, 'unleash ' + name)
        d2 = pet_dir()
        if d2:
            do(d2, 'leash off ' + name)
    do(':', 'look')
