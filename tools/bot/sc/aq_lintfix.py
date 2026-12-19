import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 4.1: errors the log linter found ("превращается в бешеную крысу"),
# polymorphing monsters with a wand.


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


def do(keys, title, yn='y'):
    msgs.append('=== ' + title)
    K(keys, quiet=0.8); S(title); settle(yn)


WP = W('wand of polymorph (0:30)')
for _ in range(3):
    K('\x07'); K('hostile тритон' + CR, quiet=0.8); settle()
for d in 'hjklyubn':
    do('z' + WP + d, 'zap ' + d, yn='n'); esc(2)
for d in 'hjklyubn':
    do('z' + WP + d, 'zap again ' + d, yn='n'); esc(2)
