import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 3.4: English verbs passed to Tobjnam/Yobjnam2/aobjnam ("Банка смазки
# пуста", "Сундук заперт", "Ваш кинжал слишком туп", "приварен к руке").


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


M()
GR = W('uncursed can of grease (0:0)')
do('a' + GR, 'empty grease'); esc()

DG = W('uncursed -3 dagger')
do('E', 'engrave'); do(DG, 'engrave dull dagger', yn='n'); esc(3)

CH = W('locked chest')
do('d' + CH, 'drop chest'); esc()
do('#loot' + CR, 'loot locked chest'); esc(3)

SW = W('cursed -1 long sword')
do('w' + SW, 'wield cursed')
do('w-', 'unwield welded'); esc()
