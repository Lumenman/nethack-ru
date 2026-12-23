import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 3.1: the translated encyclopedia. Look things up by a typed Russian
# name and log every page of the entry.


def show(tag):
    for i in range(10):
        s = b.screen(); top = s.split('\n')[0]
        if 'Подробнее' in top or '[yn' in top:
            msgs.append(top); K('y', quiet=1.2)
        elif '--More--' in s or 'Дальше' in s or '(конец)' in s or '(end)' in s:
            S('%s %d' % (tag, i)); K(' ', quiet=0.8)
        else:
            S('%s end' % tag)
            break
    esc(3)


for name in ('длинный меч', 'тритон', 'Экскалибур', 'дварф', 'василиск',
             'Амулет Йендора', 'котёнок', 'лембас', 'валун', 'кержамес', 'экскалибур', 'Сфера Судьбы', 'Посох Эскулапа'):
    K('/', quiet=0.6); K('?', quiet=0.8); K(name + CR, quiet=1.2)
    show(name)

# Russian keys (tools/dbase_keys.py): typed names and a dungeon feature on the map
for name in ('алтарь', 'Сокобан', 'Один', 'Леди', 'Юница', 'удача', 'Элберет',
             'гуманоид', 'долина мёртвых', 'молитва', 'рыцарь', 'единорог',
             'голем', 'щит'):
    K('/', quiet=0.6); K('?', quiet=0.8); K(name + CR, quiet=1.2)
    show(name)
for d in 'lljj':
    K(d, quiet=0.5); M()
K('/', quiet=0.6); K('/', quiet=0.6); M(); K('<', quiet=0.6); K('.', quiet=1.2); show('farlook stairs')
