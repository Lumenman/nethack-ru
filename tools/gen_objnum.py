"""Generate include/objnum_ru.h: number forms of the head nouns of Russian
object names (gender and the case and number forms), used by objnam.c for
"3 золотых зелья" and "в вашем мешке".  Needs pymorphy3.
    python -X utf8 tools/gen_objnum.py"""
import re, os
import pymorphy3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADJ = ('ый', 'ий', 'ой', 'ая', 'яя', 'ое', 'ее', 'ые')
PREPS = {'с', 'со', 'из', 'в', 'во', 'без', 'под', 'на', 'для', 'от', 'к'}
# pymorphy has no or wrong forms: nom -> (gender, gen_sg, nom_pl, gen_pl,
# ins_sg) and MANUAL_OBL: nom -> (dat_sg, prep_sg, dat_pl, ins_pl, prep_pl)
MANUAL = {
    'юми': ('m', 'юми', 'юми', 'юми', 'юми'),
    'цуруги': ('m', 'цуруги', 'цуруги', 'цуруги', 'цуруги'),
    'крис-нож': ('m', 'крис-ножа', 'крис-ножи', 'крис-ножей', 'крис-ножом'),
    'шапочка-череп': ('f', 'шапочки-черепа', 'шапочки-черепа', 'шапочек-черепов', 'шапочкой-черепом'),
    'сабля': ('f', 'сабли', 'сабли', 'сабель', 'саблей'),
    'яйцо': ('n', 'яйца', 'яйца', 'яиц', 'яйцом'),
    'лембас': ('m', 'лембаса', 'лембасы', 'лембасов', 'лембасом'),
    'сюрикен': ('m', 'сюрикена', 'сюрикены', 'сюрикенов', 'сюрикеном'),
    'криснож': ('m', 'крисножа', 'крисножи', 'крисножей', 'крисножом'),
    'кержамес': ('m', 'кержамеса', 'кержамесы', 'кержамесов', 'кержамесом'),
    'вуж': ('m', 'вужа', 'вужи', 'вужей', 'вужем'),
    'фошар': ('m', 'фошара', 'фошары', 'фошаров', 'фошаром'),
    'спетум': ('m', 'спетума', 'спетумы', 'спетумов', 'спетумом'),
    'ронсар': ('m', 'ронсара', 'ронсары', 'ронсаров', 'ронсаром'),
    'корнуфаум': ('m', 'корнуфаума', 'корнуфаумы', 'корнуфаумов', 'корнуфаумом'),
    'бардиш': ('m', 'бардиша', 'бардиши', 'бардишей', 'бардишем'),
    'аклис': ('m', 'аклиса', 'аклисы', 'аклисов', 'аклисом'),
    'протазан': ('m', 'протазана', 'протазаны', 'протазанов', 'протазаном'),
    'биль-гизарма': ('f', 'биль-гизармы', 'биль-гизармы', 'биль-гизарм', 'биль-гизармой'),
    'бирюза': ('f', 'бирюзы', 'бирюзы', 'бирюз', 'бирюзой'),
    'золото': ('n', 'золота', 'золота', 'золот', 'золотом'),
    'нагината': ('f', 'нагинаты', 'нагинаты', 'нагинат', 'нагинатой'),
    'фрикаделька': ('f', 'фрикадельки', 'фрикадельки', 'фрикаделек', 'фрикаделькой'),
}

MANUAL_OBL = {
    'юми': ('юми',) * 5,
    'цуруги': ('цуруги',) * 5,
    'крис-нож': ('крис-ножу', 'крис-ноже', 'крис-ножам', 'крис-ножами', 'крис-ножах'),
    'шапочка-череп': ('шапочке-черепу', 'шапочке-черепе', 'шапочкам-черепам', 'шапочками-черепами', 'шапочках-черепах'),
    'сабля': ('сабле', 'сабле', 'саблям', 'саблями', 'саблях'),
    'биль-гизарма': ('биль-гизарме', 'биль-гизарме', 'биль-гизармам', 'биль-гизармами', 'биль-гизармах'),
    'бирюза': ('бирюзе', 'бирюзе', 'бирюзам', 'бирюзами', 'бирюзах'),
    'золото': ('золоту', 'золоте', 'золотам', 'золотами', 'золотах'),
    'кержамес': ('кержамесу', 'кержамесе', 'кержамесам', 'кержамесами', 'кержамесах'),
    'корнуфаум': ('корнуфауму', 'корнуфауме', 'корнуфаумам', 'корнуфаумами', 'корнуфаумах'),
    'вуж': ('вужу', 'вуже', 'вужам', 'вужами', 'вужах'),
}
# nouns with no singular: gender 'P' is counted in pairs ("2 пары
# перчаток"), 'p' plainly ("5 брызг яда"); every form is the plural one
PLURALE = {'ботинки': 'P', 'перчатки': 'P', 'рукавицы': 'P', 'линзы': 'P',
           'брызги': 'p'}
PLURALE_MANUAL = {  # nom -> gen, dat, ins, prep
    'ботинки-бутсы': ('P', 'ботинок-бутс', 'ботинкам-бутсам', 'ботинками-бутсами', 'ботинках-бутсах'),
}
# literals that look like nouns but are not item names: verbs, "2 пайка"
SKIP = {'колет', 'погиб', 'пайка'}
OBL = ({'datv', 'sing'}, {'loct', 'sing'}, {'datv', 'plur'}, {'ablt', 'plur'},
       {'loct', 'plur'})


def head(s):
    ws = s.split()
    for i, w in enumerate(ws):
        w = w.strip(',.;:()')
        if not w or w[0].isdigit() or w[0] in '+-':
            continue
        if w.lower() in PREPS:
            return None
        b = w[:-2] if len(w) >= 6 and w.endswith('ся') else w
        adj = len(b) >= 4 and b.endswith(ADJ)
        if len(b) >= 4 and b.endswith('ие'):
            adj = i + 1 < len(ws) and ws[i + 1][-1:] in ('ы', 'и')
        if not adj:
            return w
    return None


def morph(m, h):
    cand = [p for p in m.parse(h) if 'NOUN' in p.tag and 'nomn' in p.tag
            and 'sing' in p.tag and p.word == h]
    return cand[0] if cand else None


def lits(path):
    t = open(os.path.join(ROOT, path), 'rb').read().decode('cp1251')
    return re.findall(r'"([^"]*)"', t)


def main():
    m = pymorphy3.MorphAnalyzer()
    names = set()
    for f in ('include/objects.h', 'src/objnam.c'):
        for s in lits(f):
            if re.search('[а-яё]', s) and '%' not in s and chr(92) not in s:
                names.add(s.strip())
    heads, bad = {}, []
    G = {'masc': 'm', 'femn': 'f', 'neut': 'n'}
    for n in sorted(names):
        h = head(n)
        if not h or len(h) < 3 or not re.fullmatch('[а-яё-]+', h) or h in heads or h in SKIP:
            continue
        if h in MANUAL:
            obl = MANUAL_OBL.get(h) or tuple(
                f.word for f in (morph(m, h).inflect(s) for s in OBL))
            heads[h] = MANUAL[h] + obl
            continue
        p = morph(m, h)
        if not p:
            continue  # not a singular noun (verbs, genitive tails, plurals)
        gs, np_, gp, ins = (p.inflect({'gent', 'sing'}), p.inflect({'nomn', 'plur'}),
                            p.inflect({'gent', 'plur'}), p.inflect({'ablt', 'sing'}))
        obl = [p.inflect(s) for s in OBL]
        if not (gs and np_ and gp and ins and all(obl)) or p.tag.gender not in G:
            bad.append(h)
            continue
        heads[h] = (G[p.tag.gender], gs.word, np_.word, gp.word, ins.word) + tuple(
            f.word for f in obl)
    for h, g in PLURALE.items():
        p = [p for p in m.parse(h) if 'NOUN' in p.tag and 'nomn' in p.tag
             and 'plur' in p.tag and p.word == h][0]
        PLURALE_MANUAL[h] = (g,) + tuple(p.inflect({c, 'plur'}).word
                                         for c in ('gent', 'datv', 'ablt', 'loct'))
    for h, (g, gen, dat, ins, prep) in PLURALE_MANUAL.items():
        heads[h] = (g, gen, h, gen, ins, dat, prep, dat, ins, prep)
    out = ['/* objnum_ru.h: number forms of head nouns of object names:',
           ' * nominative, gender, genitive sg, nominative pl, genitive pl,',
           ' * instrumental sg; dative sg, prepositional sg, dative pl,',
           ' * instrumental pl, prepositional pl.  Gender p: no singular, P: the',
           ' * same counted in pairs; their singular fields hold plural forms.',
           ' * Generated by tools/gen_objnum.py (pymorphy3); do not edit.  CP1251. */',
           '', 'static const struct ru_num_name {',
           '    const char *nom;', '    char gend;',
           '    const char *gen_sg, *nom_pl, *gen_pl, *ins_sg;',
           '    const char *dat_sg, *prep_sg, *dat_pl, *ins_pl, *prep_pl;',
           '} ru_num_names[] = {']
    for h in sorted(heads):
        g, *f = heads[h]
        out.append('    { "%s", \'%s\', %s },' % (h, g, ', '.join('"%s"' % x for x in f)))
    out.append('};')
    open(os.path.join(ROOT, 'include/objnum_ru.h'), 'wb').write(
        ('\r\n'.join(out) + '\r\n').encode('cp1251'))
    print(len(heads), 'nouns; unresolved:', ' '.join(bad))


main()
