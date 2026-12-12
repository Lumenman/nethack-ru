import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Plan 2.3: the possessive with a count: "Ваша 21 стрела светится", "Ваши 5 стрел"
M()
for n in ('21 uncursed +0 arrows', '5 uncursed +0 elven arrows', '2 uncursed +0 orcish arrows', '11 uncursed +0 ya'):
    A = W(n)
    K('w'); K(A, quiet=0.8); M()
    E = W('uncursed scroll of enchant weapon')
    K('r'); K(E, 'read ' + n, quiet=1.0); M(); K('\x1b', quiet=0.5); M()
