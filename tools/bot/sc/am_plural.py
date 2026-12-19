import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 2.5: nouns with no singular ("перчатки", "линзы", "брызги яда"):
# cases ("с кожаными перчатками") and counts ("5 брызг яда").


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


M()
GL = W('uncursed leather gloves')
BO = W('uncursed high boots')
LE = W('uncursed lenses')
GP = W('uncursed gauntlets of power')
V2 = W('2 splashes of acid venom')
V5 = W('5 splashes of blinding venom')
V21 = W('21 splashes of blinding venom')
do('i', 'inventory'); esc(3)
for letter, what in ((GL, 'gloves'), (BO, 'boots'), (LE, 'lenses'), (GP, 'gauntlets'), (V2, 'venom')):
    do('i', 'inventory'); do(letter, 'item actions ' + what); esc(3)
do('W' + GL, 'wear gloves'); esc()
do('T' + GL, 'take off gloves'); esc()
