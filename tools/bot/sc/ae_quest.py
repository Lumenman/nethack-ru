import os, re
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Quest walkthrough: the leader's call at the portal, arrival texts, the leader
# (too low level, then unpure, then the assignment), a guard, the nemesis (first
# meeting, rematch, third speech), the artifact, returning to the leader, the
# Amulet, overview and chronicle.
# NHROLE (default Val) picks the role's quest levels in the ^V menu; the role
# itself is set in ~/NetHack/.nethackrc (runroles.py does both).
# NHQUICK=1 skips the portal level and the low-level meeting of the leader.
ROLE = os.environ.get('NHROLE', 'Val')
QUICK = os.environ.get('NHQUICK') == '1'
# English names shown in brackets when monsters are detected: leader, guard, nemesis
NAMES = {
    'Arc': ('Lord Carnarvon', 'student', 'Minion of Huhetotl'),
    'Bar': ('Pelias', 'chieftain', 'Thoth Amon'),
    'Cav': ('Shaman Karnov', 'neanderthal', 'Chromatic Dragon'),
    'Hea': ('Hippocrates', 'attendant', 'Cyclops'),
    'Kni': ('King Arthur', 'page', 'Ixoth'),
    'Mon': ('Grand Master', 'abbot', 'Master Kaen'),
    'Pri': ('Arch Priest', 'acolyte', 'Nalzok'),
    'Ran': ('Orion', 'hunter', 'Scorpius'),
    'Rog': ('Master of Thieves', 'thug', 'Master Assassin'),
    'Sam': ('Lord Sato', 'roshi', 'Ashikaga Takauji'),
    'Tou': ('Twoflower', 'guide', 'Master of Thieves'),
    'Val': ('Norn', 'warrior', 'Lord Surtur'),
    'Wiz': ('Neferet the Green', 'apprentice', 'Dark One'),
}
LEADER, GUARD, NEMESIS = ['[' + n + ']' for n in NAMES[ROLE]]
# The quest artifact by name, then by the description it has before it is known
ART = {
    'Arc': ('Сфера Обнаружения', 'шар'),
    'Bar': ('Сердце Ахримана', 'камень'),
    'Cav': ('Скипетр Мощи', 'булава'),
    'Hea': ('Посох Эскулапа', 'дубинк', 'цеп'),
    'Kni': ('Волшебное Зеркало Мерлина', 'зеркал'),
    'Mon': ('Очи Мира Иного', 'линз'),
    'Pri': ('Митра Святости', 'шлем', 'митр'),
    'Ran': ('Длинный Лук Дианы', 'лук'),
    'Rog': ('Главный Ключ Воровства', 'отмычк', 'ключ'),
    'Sam': ('Цуруги Мурамасы', 'цуруги'),
    'Tou': ('Платиновая Йендорианская Кредитка', 'кредитн'),
    'Val': ('Сфера Судьбы', 'шар'),
    'Wiz': ('Око Эфиопики', 'амулет', 'око'),
}
opp = {'h': 'l', 'l': 'h', 'j': 'k', 'k': 'j', 'y': 'n', 'n': 'y', 'u': 'b', 'b': 'u'}
MAPCHARS = set('.|-+#@{}<>^%*[]()!"$=?/\\_&`,;:aAHdfslSs')
# what autodescribe says about a square the hero can not teleport to
BLOCK = ('стен', 'лав', 'вод', 'двер', 'фонтан', 'алтар', 'ловуш', 'лестн', 'надгроб',
         'вход', 'выход', 'облак', 'воздух', 'камен', 'дерев', 'решётк', 'трон',
         'скал', 'пропаст', 'ущель', 'мост')


def en_names(fname):
    """English names shown in brackets on the map, from a generated header."""
    try:
        text = open(os.path.join(INC, fname), encoding='cp1251').read()
    except OSError:
        return set()
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    return set(m.group(1).lower() for m in re.finditer(r'"([A-Za-z][^"]*)"', text))


INC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..',
                   'include')
OBJ_EN = en_names('objnames_en.h')


def monster_here(top):
    """Does an autodescribe line describe a monster (and not an item)?"""
    words = [w.strip().lower() for w in re.findall(r'\[([^\]]*)\]', top)]
    return bool(words) and any(w not in OBJ_EN for w in words)


def open_prompt(s):
    """Is a text window (or another keypress prompt) waiting on screen?"""
    return (is_pause(s) or '--More--' in s or 'Дальше' in s.split('\n')[0]
            or '(конец)' in s or '(end)' in s)


def looks_like_map(line):
    return bool(line) and 2 * sum(c in MAPCHARS for c in line) >= len(line)


def pagemsg(title):
    """Dismiss text windows / --More--, logging every top line and text page."""
    for _ in range(40):
        s = b.screen()
        lines = s.split('\n')
        msgs.append(lines[0])
        if 'Умереть? [yn]' in s:  # wizard mode keeps the hero alive on Enter
            S(title + ' *'); K(CR, quiet=0.7)
        elif '--More--' in s or 'Дальше' in lines[0] or '(конец)' in s or '(end)' in s:
            for ln in lines[1:]:  # a page of a text window
                t = ln.strip()
                if t and not looks_like_map(ln) and 'St:' not in ln and '$:' not in ln:
                    msgs.append('  | ' + t)
            S(title + ' *'); K(CR, quiet=0.7)
        elif open_prompt(s):
            S(title + ' *'); K(CR, quiet=0.7)
        else:
            return s
    return b.screen()


def unstick():
    """Answer prompts the scenario did not ask for."""
    for _ in range(6):
        lines = b.screen().split('\n')
        if lines[0].startswith('Назовите'):
            msgs.append('UNSTICK ' + lines[0]); K('\x1b', quiet=0.5)
        elif 'Умереть? [yn]' in b.screen():
            msgs.append('UNSTICK Умереть?'); K(CR, quiet=0.7)
        elif 'Чего вы желаете' in lines[0]:
            msgs.append('UNSTICK ' + lines[0]); K('5000 gold pieces' + CR, quiet=0.8); M()
        else:
            return


def settle(title='settle'):
    """Nothing is waiting for a key any more."""
    for _ in range(3):
        unstick()
        pagemsg(title)
        s = b.screen()
        if not open_prompt(s) and 'Умереть? [yn]' not in s:
            return


def changed(pred, timeout=3.0):
    """Wait until the whole screen satisfies pred; return whether it did."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        if pred(b.screen()):
            return True
        time.sleep(0.1)
    return False


def hungry():
    """The status line shows hunger (weak or fainting heroes teleport at random)."""
    return any(h in b.screen() for h in ('Слаб', 'Падает', 'Лежит', 'Голод'))


def depth():
    """The level name from the status line, e.g. 'Ур.:12' or 'Дом 1'."""
    for line in b.screen().split('\n'):
        m = re.match(r'(Ур\.:\d+|\S+ \d+) [\*$]:\d+ HP', line)
        if m:
            return m.group(1)
    return '?'


def goto(tag, title=None):
    """Level-teleport to the level shown as '<letter> - <tag>: N' (tag is a regexp)."""
    settle()
    title = title or tag
    K('\x16', quiet=0.6)
    for _ in range(3):  # "Вы прекращаете есть паёк.  Куда …?--More--": '?' would go to --More--
        if 'More' not in b.screen().split('\n')[0]:
            break
        K(CR, quiet=0.6)
    K('?' + CR, quiet=0.8)
    menu_line = re.compile(r'\s*[a-zA-Z] -\s+\S')
    changed(lambda s: any(menu_line.match(ln) for ln in s.split('\n')))
    letter = None
    for page in range(8):  # the menu can have 3 pages and more
        s = b.screen()
        for line in s.split('\n'):
            m = re.match(r'\s*([a-zA-Z]) -\s+' + tag + ':', line)
            if m:
                letter = m.group(1)
                break
        if letter:
            break
        K('>', quiet=0.5)
        if not changed(lambda t: t != s):
            break  # the last page
    if not letter:
        S('NO LEVEL ' + tag); K('\x1b', quiet=0.5)
        return False
    msgs.append('GOTO %s %s' % (tag, letter))
    K(letter, quiet=2.0)
    for _ in range(10):  # wait until the level menu is gone and the hero has arrived
        s = b.screen()
        if 'телепортироваться' in s:
            K(letter, quiet=1.5)  # the letter was swallowed by a pending prompt
        elif 'материализуетесь' in s or depth() != '?':
            break
        K(CR, quiet=1.0)
    settle(title)
    msgs.append('AT ' + depth())
    return True


def detect():
    settle()
    status = ''.join(b.screen().split('\n')[-3:])
    if 'Слеп' in status or 'Глух' in status:
        # blind, detected monsters stay where they were: #chat would hit an
        # empty square; deaf, no quest text is shown at all
        P = W('blessed potion of healing')  # cures both
        if P:
            K('q'); K(P); M()
        K('\x1b'); M(); settle('cure blindness')
    P = W('blessed potion of monster detection')
    if P:
        K('q'); K(P); M()
    K('\x1b'); M(); settle('detect')


def cycle(key, keys, log=False, tries=100):
    """In a getpos prompt, press key until the description contains one of keys.

    Return the description, or None after `tries` attempts (the cursor stays there)."""
    if isinstance(keys, str):
        keys = [keys]
    for i in range(tries):
        top = K(key, quiet=0.12).split('\n')[0]
        if log:
            msgs.append('    see ' + top)
        if any(k in top for k in keys):
            return top
        if not top.strip():
            return None  # no prompt at all
    return None


def land(key, keys, title='land', dist=(1,), log=False, xy=None):
    """^T: put the cursor on the nearest target described with one of keys and
    teleport the hero to a free square at one of the distances `dist` (straight
    lines in 8 directions, nearest first).

    xy: the target is the screen square (column, row) instead.

    Return the direction from the hero to the target (distance 1), else None."""
    settle()
    if hungry():
        eat(title + ' (hungry)')
    if isinstance(keys, str):
        keys = [keys]
    if isinstance(dist, int):
        dist = (dist,)
    for attempt in range(4):
        n0 = len(msgs)
        K('\x14', quiet=0.6)
        if 'Переопределить?' in b.screen().split('\n')[0]:
            K('y', quiet=0.6)  # disoriented by the Amulet: wizard-mode override
        if 'материализуетесь' in b.screen().split('\n')[0]:
            # no choice of place (fainted or unconscious): already teleported at random
            msgs.append('RANDOM TELEPORT ' + b.screen().split('\n')[0])
            settle(title)
            if hungry():
                eat(title + ' (fainted)')
            continue
        if xy:  # the getpos cursor starts on the hero
            dx, dy = xy[0] - b.scr.cursor.x, xy[1] - b.scr.cursor.y
            K(('l' if dx > 0 else 'h') * abs(dx) + ('j' if dy > 0 else 'k') * abs(dy),
              quiet=0.6)
            found = 'XY %d,%d %s' % (xy[0], xy[1], b.screen().split('\n')[0])
        else:
            found = cycle(key, keys, log)
        refused = False
        if found:
            msgs.append('TARGET ' + found)
            for n in dist:
                for d in 'hjklyubn':
                    top = K(d * n, quiet=0.25 * n + 0.1).split('\n')[0]
                    if log:
                        msgs.append('    spot %s%d %s' % (d, n, top))
                    if any(k in top for k in BLOCK) or monster_here(top):
                        K(opp[d] * n, quiet=0.25 * n + 0.1)  # taken: back to the target
                        continue
                    K('.', quiet=0.8)
                    pagemsg(title)
                    if '?' not in b.screen().split('\n')[0]:
                        # a getpos left open would eat every later key (but
                        # Esc must not answer a question, e.g. "Подправить?")
                        K('\x1b', quiet=0.3)
                    S('%s %s%d' % (title, d, n))
                    if any('Извините' in m for m in msgs[n0:]):
                        refused = True  # the hero was teleported somewhere at random
                        break
                    # the hero stands at target + d: the target is the other way
                    return opp[d] if n == 1 else None
                if refused:
                    break
        K('\x1b', quiet=0.4)  # close the prompt: no target, or nothing free nearby
        settle(title)
    return None


def wait_text(n, title='wait'):
    """Rest up to n turns ('.' = wait) until a text window (a speech) is shown."""
    for _ in range(n):
        settle()
        n0 = len(msgs)
        K('m', quiet=0.15)  # plain '.' and 's' are refused next to a hostile
        K('.', quiet=0.6)
        pagemsg(title)
        S(title)
        if any(m.startswith('  | ') and len(m) > 35 for m in msgs[n0:]):
            return True
    return False


def scan(key, title='scan'):
    """^T: list what key cycles through (the descriptions), then cancel."""
    settle()
    K('\x14')
    seen = []
    for _ in range(60):
        top = K(key, quiet=0.12).split('\n')[0]
        if not top.strip() or (seen and top == seen[0]):
            break  # back at the start (two things may look the same)
        if top not in seen:
            seen.append(top)
            msgs.append('    scan ' + top)
    K('\x1b', quiet=0.4)
    pagemsg(title)
    return seen


def step(keys, title='step'):
    """Move in the given directions (autopickup takes what lies there)."""
    settle()
    K(keys, title, quiet=0.8)
    if 'Подобрать' in b.screen():  # a menu of several items
        K('a', quiet=0.4); K(CR, quiet=0.8)
    settle(title)


def take(d, words, title='take'):
    """Step from next to the thing onto it and pick up the item described with
    one of words (balls and gems are not picked up automatically)."""
    step(d, title + ' (step)')
    K(',', title, quiet=0.8)
    s = b.screen()
    if 'Подобрать' in s or 'Что поднять' in s:  # a menu: the wanted line(s) only
        for page in range(6):
            for ln in s.split('\n'):
                # drawn over the map: the line may start with map symbols
                m = re.search(r'(?:^|\s)([a-zA-Z]) - (.*)', ln)
                if m and any(w in m.group(2) for w in words):
                    K(m.group(1), quiet=0.3)
            s = b.screen()
            K('>', quiet=0.5)  # next page; nothing happens on the last one
            if not changed(lambda t: t != s, 1.0):
                break
            s = b.screen()
        K(CR, title + ' (menu)', quiet=0.8)
    settle(title)


def eat(title='eat'):
    """Wish for a food ration and eat it."""
    settle()
    F = W('food ration')
    if not F:
        return
    K('e', quiet=0.6); S(title + ' prompt')
    for _ in range(5):  # each food item on the floor is offered first: not those
        if '[yn' not in b.screen().split('\n')[0]:
            break
        K('n', quiet=0.6)
    K(F, title, quiet=0.8)
    pagemsg(title)
    for _ in range(6):
        s = b.screen()
        if '[yn' in s or 'дальше' in s.lower():
            K('y', quiet=0.6)
        elif open_prompt(s):
            K(CR, quiet=0.6)
        else:
            break
        pagemsg(title)


def fixalign(answer, title='align fix'):
    """Wizard mode: the leader offers to raise the alignment record."""
    if 'Подправить?' in b.screen().split('\n')[0]:
        msgs.append('ALIGN PROMPT -> ' + answer)
        K(answer, title, quiet=0.6)
        pagemsg(title)


def chat(d, title):
    settle()
    if not d:
        S('NO MONSTER ' + title)
        return None
    ext('chat')
    S(title + ' prompt')
    s = K(d, title, quiet=0.8)
    pagemsg(title)
    settle(title)
    return s


def talk(keys, title, tries=3, window=False):
    """Teleport next to the monster and #chat; a monster that walks about
    (the leader after the assignment) steps away during the teleport turn,
    so #chat the other directions too (an empty square costs no turn), then
    teleport again.  window: only a text window counts as the answer (the
    leader's), not a guard's quoted line."""
    for i in range(tries):
        d = land('m', keys, '%s near %d' % (title, i + 1))
        if not d:
            continue
        for dd in [d] + [x for x in 'hjklyubn' if x != d]:
            n0 = len(msgs)
            chat(dd, title)
            if any(m.startswith('  | ') or (not window and m.startswith('"'))
                   for m in msgs[n0:]):
                return dd
    S('NO MONSTER ' + title)
    return None


SLAIN = []  # screen squares of the monsters #wizkill'ed


def slay(keys, title='slay'):
    """#wizkill the monsters described with one of keys (a lifesaved one twice)."""
    settle()
    ext('wizkill'); S(title + ' prompt')
    killed = 0
    for i in range(4):
        pagemsg(title)
        found = cycle('m', keys, tries=(100 if i == 0 else 16))
        if not found:
            K('\x1b', quiet=0.4)
            break
        msgs.append('SLAY ' + found)
        SLAIN.append((b.scr.cursor.x, b.scr.cursor.y))  # it dies on this square
        K('.', quiet=1.0)
        killed += 1
        pagemsg(title); S(title)
    settle(title)
    return killed


# 0. the leader's call, heard at the quest portal in the dungeon
if not QUICK:
    goto(r'Портал к Квесту?', 'portal level')

# 1. first visit: the leader speaks first and sends the hero away (low level)
if not QUICK:
    goto(ROLE + '-strt', 'strt 1')
    detect()
    land('m', LEADER, 'leader near 1')
    settle('leader speaks 1')

# 2. grow up, come back; the leader now objects to the alignment record
ext('levelchange'); K('30' + CR, quiet=0.6); pagemsg('levelchange')
goto(ROLE + '-strt', 'strt 2')
detect()
land('m', LEADER, 'leader near 2')
settle('leader speaks 2')
fixalign('n', 'badalign')
if depth().startswith('Дом'):  # not expelled after all
    fixalign('y', 'align fix 2')

# 3. back again: the quest is assigned
goto(ROLE + '-strt', 'strt 3')
detect()
land('m', LEADER, 'leader near 3')
settle('leader speaks 3')
fixalign('y')
if depth().startswith('Дом'):
    talk(LEADER, 'leader (encourage)')

# 4. a guard
talk(GUARD, 'guard (before)')

# 5. the locate level, then the goal level; the nemesis comes and speaks
goto(ROLE + '-loca', 'loca')
goto(ROLE + '-goal', 'goal')
detect()
land('m', NEMESIS, 'nemesis near', dist=(3, 2), log=True)
wait_text(8, 'nemesis comes')

# 6. away and back: the nemesis repeats his challenge
goto(ROLE + '-loca', 'loca again')
goto(ROLE + '-goal', 'goal again')
detect()
land('m', NEMESIS, 'nemesis near 2', dist=(3, 2))
wait_text(8, 'nemesis comes again')
talk(NEMESIS, 'nemesis (discourage)', tries=2)

# 7. third arrival: another speech
goto(ROLE + '-loca', 'loca third')
goto(ROLE + '-goal', 'goal third')
detect()
land('m', NEMESIS, 'nemesis near 3', dist=(3, 2))
wait_text(8, 'nemesis comes third')

# 8. the nemesis dies next to the hero; the artifact is taken
def got_artifact(n0):
    """An inventory line with the artifact appeared on the top line since
    msgs[n0] (lines of text windows and menus start with '  | ')."""
    return any(not m.startswith('  | ') and re.match(r'\s*[a-zA-Z] - ', m)
               and any(k in m for k in ART[ROLE]) for m in msgs[n0:])


d = land('m', NEMESIS, 'nemesis adjacent')
slay(NEMESIS, 'slay nemesis')
settle('after slay')
n0 = len(msgs)
# what the nemesis carried lies where it died (maybe under a boulder); it may
# have been knocked about since `d` was taken, so go to the square of the kill
if SLAIN:
    d = land('m', None, 'artifact at the body', xy=SLAIN[-1])
if d:
    take(d, ART[ROLE], 'pick artifact at the body')
if not got_artifact(n0):  # the hero was knocked away before the kill
    P = W('blessed potion of object detection')  # shows it wherever it lies
    if P:
        K('q'); K(P); M()
    K('\x1b'); M(); settle('object detection')
    seen = scan('o', 'objects')
    # ^T 'o' sees only the top item of a pile: the artifact itself, or a
    # boulder (the nemesis picks them up) or a corpse lying on it
    cands = [s for s in seen if any(k in s for k in ART[ROLE])]
    cands += [s for s in seen if ('валун' in s or 'труп' in s) and s not in cands]
    for c in cands[:5]:
        a = land('o', c, 'artifact near')
        if a:
            take(a, ART[ROLE], 'pick artifact')  # a boulder rolls away
        settle('artifact')  # picking it up shows the "gotit" text
        if got_artifact(n0):
            break
    if not got_artifact(n0):
        msgs.append('NO ARTIFACT among ' + ' / '.join(seen))

# 9. back to the leader with the artifact
eat()
goto(ROLE + '-strt', 'strt 4')
detect()
talk(LEADER, 'leader (after)', window=True)  # offeredit, quest_complete...
fixalign('y', 'align fix 4')
talk(GUARD, 'guard (after)')
talk(LEADER, 'leader (thanked)', window=True)  # posthanks

# 10. the real Amulet (it grants a wish when it is created)
settle()
A = W('Amulet of Yendor')
unstick(); unstick(); settle('amulet wish')
if A:
    K('P'); S('wear amulet prompt'); K(A, 'wear amulet', quiet=0.8); pagemsg('wear amulet')
settle('amulet')
talk(LEADER, 'leader (amulet)', window=True)  # hasamulet

# 11. overview and chronicle
ext('overview'); pagemsg('overview')
ext('chronicle'); pagemsg('chronicle')
