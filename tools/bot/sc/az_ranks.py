import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
# Rank titles in the status line, one level from each pair of ranks:
# NHGENDER=Fem|Mal python -X utf8 tools/bot/runroles.py tools/bot/sc/az_ranks.py Wiz
for lv in ('4', '12', '18', '30'):
    K('#levelchange' + CR, quiet=0.8); K(lv + CR, quiet=1.0); M(); esc(2); S('level ' + lv)
