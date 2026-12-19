import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 2.4: item names in the genitive, dative, instrumental and
# prepositional ("на вашей флейте", "со стрел", "к канделябру", "по яйцу").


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
FL = W('wooden flute')
BU = W('bugle')
do('a' + FL, 'flute')
esc(); do('a' + BU, 'bugle'); esc()

AR = W('10 uncursed arrows')
PS = W('2 uncursed potions of sickness')
WA = W('uncursed potion of water')
ext('dip'); do(AR, 'dip arrows', yn='n'); do(PS, 'into sickness')
ext('dip'); do(AR, 'dip arrows 2', yn='n'); do(WA, 'into water')
esc()

do('i', 'inventory'); do(AR, 'item actions arrows'); esc(3)
do('i', 'inventory'); do(FL, 'item actions flute'); esc(3)

CA = W('Candelabrum of Invocation')
CN = W('2 wax candles')
do('a' + CA, 'apply empty candelabrum'); esc()
do('a' + CN, 'attach candles'); esc()
do('a' + CA, 'light candelabrum'); esc()
do('i', 'inventory'); do(CA, 'item actions candelabrum'); esc(3)

RJ = W('lump of royal jelly')
EG = W('uncursed egg')
do('a' + RJ, 'rub jelly'); do(EG, 'rub on egg'); esc()

DG = W('3 uncursed daggers')
do('E', 'engrave'); do(DG, 'engrave with daggers', yn='n')
K('Elbereth Elbereth Elbereth Elbereth' + CR, quiet=1.0); S('engraved'); settle()
esc()

PU = W('uncursed scroll of punishment')
do('r' + PU, 'punishment')
do('\x18', 'attributes ^X'); esc(3)
do(';', 'farlook'); do('.', 'farlook self'); esc()
