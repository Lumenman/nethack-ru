import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 2.6: Russian verbs agree with the subject's number in vtense() and
# otense(): "перчатки светятся", "свитки меркнут", "зелья разжижаются".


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
                return


def do(keys, title, yn='y'):
    msgs.append('=== ' + title)
    K(keys, quiet=0.8); S(title); settle(yn)
    msgs.append(b.screen().split('\n')[0])


M()
GL = W('uncursed leather gloves')
do('W' + GL, 'wear gloves'); esc()
for _ in range(2):
    EA = W('uncursed scroll of enchant armor')
    do('r' + EA, 'enchant armor'); esc()

for what in ('3 uncursed scrolls of light', 'uncursed scroll of light',
             '2 uncursed diluted potions of sleeping', 'uncursed diluted potion of sleeping'):
    X = W(what)
    WA = W('uncursed potion of water')
    ext('dip'); do(X, 'dip ' + what, yn='n'); do(WA, 'into water ' + what)
    esc()
