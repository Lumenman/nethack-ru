import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 2.7: hallucinatory monster names in oblique cases ("кусает хиазма",
# "промахивается по Лорду Бритишу"), "ваша орфографическая пчела", and
# tins ("пахнет гномами", "съедаете протухшее мясо гнома").


def settle(yn='y'):
    for _ in range(25):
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


M()


def tins(n):  # opening may take turns and can be interrupted
    for _ in range(n):
        T_ = W('blessed tin')
        for _ in range(4):
            if not T_:
                break
            msgs.append('=== eat tin')
            K('e' + T_, quiet=0.8); settle(); esc(2)
            if any(w in m for m in msgs[-6:]
                   for w in ('съедаете', 'выбросить', 'пуста', 'нет этого')):
                break


tins(1)
H = W('uncursed potion of hallucination')
if H:
    K('q' + H, quiet=0.8); settle(); esc(3)
tins(3)
for _ in range(4):
    K('\x07'); K('hostile тритон' + CR, quiet=0.8); settle()
for _ in range(5):  # fights: "кусает хиазма", "Ваша ... ест труп"
    for d in 'hjklyubn':
        K('F' + d, quiet=0.5); settle()
    for _ in range(5):
        K('ms', quiet=0.4); settle()
