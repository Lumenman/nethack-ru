import os, re
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Prayer in trouble (low HP, strangled, stoned, slimed, sick + blind/stun/
# confused/hallucinating, weak with hunger), then the angry god: praying
# again too soon with the wizard's "force the gods" answered n.


def top():
    return b.screen().split('\n')[0]


def status():
    return ' '.join(b.screen().split('\n')[-2:])


def settle(force, title, n=20):
    """Answer the prompts a prayer brings until the game waits for a command."""
    for _ in range(n):
        s = b.screen()
        t = s.split('\n')[0]
        if 'Заставить' in t:
            K(force, quiet=0.6)
        elif 'Умереть?' in t:
            S(title + ' die'); K('n', quiet=0.8)
        elif 'уверены' in t:
            K('y', quiet=0.6)
        elif '[yn' in t:
            msgs.append('ANSWER n: ' + t); K('n', quiet=0.6)
        elif is_pause(s) or 'Дальше' in s or 'More' in s:
            msgs.append(t); K(CR, quiet=0.6)
        else:
            time.sleep(0.4)
            if b.screen() == s:
                return


def pray(title, force='y'):
    msgs.append('=== PRAY ' + title)
    ext('pray', )
    settle(force, title)
    S(title + ' done')
    msgs.append('STATUS ' + status())


def use(cmd, L, title=None):
    K(cmd); K(L, quiet=0.8)
    if title:
        S(title)
    settle('y', title or cmd)


def clear_monsters():
    """#wizkill every monster in view (summoned minions)."""
    ext('wizkill')
    for _ in range(8):
        t = K('m', quiet=0.3).split('\n')[0]
        if not t.strip() or 'wizard' in t or 'Выберите' in t or 'Следующий' in t:
            break
        msgs.append('KILL ' + t)
        if 'ручн' in t:  # keep the pet: next monster
            continue
        K('.', quiet=0.8); settle('n', 'kill')
    K('\x1b', quiet=0.4); M()


M()
# 1. low HP: potions of sickness until HP <= 5
L = W('8 uncursed potions of sickness')
for i in range(10):
    m = re.search(r'HP:(\d+)\((\d+)\)', status())
    if not m or int(m.group(1)) <= 5 or 7 * int(m.group(1)) <= int(m.group(2)):
        break
    use('q', L)
msgs.append('LOW HP ' + status())
pray('lowhp')

# 2. strangled
L = W('cursed amulet of strangulation')
use('P', L, 'strangled')
pray('strangled')

# 3. stoned: a cockatrice egg
L = W('яйцо василиска')
use('e', L, 'egg')
pray('stoned')

# 4. slimed
L = W('glob of green slime')
use('e', L, 'slime')
pray('slimed')

# 5. a cursed unicorn horn: sick, blind, stunned, confused, hallucinating, deaf
L = W('cursed unicorn horn')
for i in range(10):
    use('a', L)
S('unihorn')
msgs.append('UNIHORN ' + status())
pray('unihorn')

# 6. weak with hunger
def ring(L, hand):
    K('P'); K(L, quiet=0.8)
    if '[rl' in top():  # the second ring goes on the free hand unasked
        K(hand, quiet=0.6)
    settle('n', 'ring')


R1 = W('uncursed ring of hunger'); ring(R1, 'r')
R2 = W('uncursed ring of regeneration'); ring(R2, 'l')
for i in range(60):
    K('50s', quiet=1.0); settle('n', 'search')
    if 'прекращаете' in ' '.join(msgs[-4:]):
        clear_monsters()
    if 'Слаб' in status():
        break
S('weak')
pray('weak')
use('R', R1); use('R', R2)

# 7. the angry god: too soon, again and again
for i in range(14):
    pray('angry%d' % i, force='n')
    clear_monsters()
K('\x18', 'insight'); M()
