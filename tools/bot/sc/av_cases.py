import os
exec(open(os.path.join(os.path.dirname(__file__), 'common.py'), encoding='utf-8').read())
def do(t, keys):
    esc(1); K(keys, quiet=0.5); msgs.append(t + ' => ' + ' | '.join(x.strip() for x in b.screen().split('\n')[:3] if x.strip())); M()
sh = W('Hawaiian shirt'); pm = W('blessed plate mail'); cl = W('blessed elven cloak'); cl2 = W('blessed robe')
hm = W('blessed helmet'); hm2 = W('blessed fedora'); sw = W('blessed two-handed sword'); shd = W('small shield')
ls = W('leash'); bx = W('sack'); wh = W('potion of oil')
do('снять броню', 'T' ); 
for n, x in (('рубаха', sh), ('латы', pm), ('плащ', cl), ('мантия на плащ', cl2), ('шлем', hm), ('шляпа на шлем', hm2)):
    if x: do('надеть ' + n, 'W' + x)
do('снять рубаху под плащом', 'T' + (sh or ''))
do('взять меч', 'w' + (sw or '')); do('щит', 'W' + (shd or ''))
do('поводок', 'a' + (ls or '') + 'l')
do('прочесть рубаху', 'r' + (sh or ''))
do('масло', '#dip' + CR + (wh or '') + (wh or ''))
do('писать', 'E-'); do('писать2', 'n')
print('\n'.join(m for m in msgs if m.strip()))
