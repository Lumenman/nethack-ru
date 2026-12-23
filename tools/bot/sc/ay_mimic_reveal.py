import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
def do(t, keys, q=0.4):
    while 'Умереть?' in b.screen(): K('n'); M()     # иначе направление "y" ответит "да"
    K(keys, quiet=q); msgs.append(t + ' => ' + ' | '.join(x.strip() for x in b.screen().split('\n')[:2] if x.strip(' -|'))); M()
cam = W('blessed expensive camera')
for _ in range(7):
    K('\x07', quiet=0.3); K('гигантская мимикрия' + CR, quiet=0.4); M()
S('мимики')
for d in 'hjklyubn':                          # вспышка раскрывает только притворившихся обстановкой
    do('вспышка ' + d, 'a' + (cam or '') + d); esc(1)
for d in 'hjklyubn':
    do('толчок ' + d, d); esc(1)
print('\n'.join(m for m in msgs if 'на самом деле' in m or 'Это ' in m or 'Подождите' in m or '=>' in m))
