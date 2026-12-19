"""Lint the bot logs: collect the unique Russian texts from tools/bot/logs
(top lines and menus of every screen, the MESSAGE TOPLINES section) and
report likely translation errors:

  latin   - Latin letters in Russian text ("дубиныing", "X have пуст")
  vy      - "Вы" with a verb not in the 2nd person plural ("Вы выбросить",
            "Вы падает", "Вы умерла")
  prep    - a preposition with a monster or item name in the nominative
            ("по гном", "из стрела", "к Один")
  space   - two spaces not after the end of a sentence, a space before
            punctuation, a word repeated ("в в")
  fmt     - leftover format specifiers ("%s", "%d")

Usage: python -X utf8 tools/loglint.py [-v] [rule ...] [--logs DIR] [--selftest]
  -v shows every log a text was seen in (default: the first one).
  Accepted texts go into tools/loglint_ok.txt ("rule<TAB>text" per line).
"""
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CYR = re.compile('[А-Яа-яЁё]')
WORD = r'[А-Яа-яЁё-]+'


def rd(rel, enc='cp1251'):
    with open(os.path.join(ROOT, rel), encoding=enc) as f:
        return f.read()


# ---------------------------------------------------------------- texts

# lines the bot scenarios add: "=== title", "STATUS ...", "    see X"
BOT_NOTE = re.compile(r'===|[A-Z][A-Z0-9_]+[ :\[]|\s+[a-z]+[ :]')


def texts(logdir):
    """{text: [log names]} for every Russian piece of text in the logs,
    and the set of texts that are messages (MESSAGE TOPLINES)"""
    seen = defaultdict(list)
    msgs = set()
    for fn in sorted(os.listdir(logdir)):
        if not fn.endswith('.txt'):
            continue
        with open(os.path.join(logdir, fn), encoding='utf-8',
                  errors='replace') as f:
            lines = f.read().split('\n')
        tops = False
        for ln in lines:
            if ln.startswith('===== '):
                tops = ln.startswith('===== MESSAGE TOPLINES')
                continue
            if tops:
                ln = re.sub(r'^(ANSWER \w+: |WISH\[[^]]*\] -> )', '', ln)
                if BOT_NOTE.match(ln) or ln.lstrip().startswith('|'):
                    continue  # bot notes, dumped screens
                parts = [ln.strip()]
            else:  # a menu over the map: columns apart by 3+ spaces
                parts = re.split(r'\s{3,}', ln.strip())
            for p in parts:
                p = re.sub(r'(--More--|--Дальше--)$', '', p).rstrip()
                if CYR.search(p) and (fn not in seen[p]):
                    seen[p].append(fn)
                if tops:
                    msgs.add(p)
    return seen, msgs


# ---------------------------------------------------------------- rules

LATIN_OK = {'NetHack', 'Elbereth', 'wizard', 'Wizard', 'ynq', 'yn', 'ynaq',
            'Xp', 'HP', 'Pw', 'AC', 'St', 'Dx', 'Co', 'In', 'Wi', 'Ch',
            'T', 'ESC', 'Enter', 'Ctrl', 'Shift'}


ENGLISH = {'The', 'A', 'An', 'Any', 'You', 'Your', 'It', 'Its', 'This',
           'That', 'There', 'What', 'Some', 'No', 'Not', 'Is', 'Are'}


def r_latin(t):
    t = re.sub(r'\[[^]]*\]|\([^)]*\)|«[^»]*»|"[^"]*"', ' ', t)  # keys, quotes
    for m in re.finditer(r'[A-Za-zА-Яа-яЁё]+', t):
        w = m.group(0)
        if not re.search('[A-Za-z]', w):
            continue
        if CYR.search(w):
            return w  # "дубиныing", "свечейs"
        a, z = t[m.start() - 1:m.start()], t[m.end():m.end() + 1]
        if (a and a not in ' —(') or (z and z not in ' ,.!?:;»)…'):
            continue  # map ("@Dr.D"), "#sit", "wizard-Val-Hum"
        if w in LATIN_OK or len(w) < 2 or w.isupper():
            continue  # inventory letters, scroll labels "LEP GEX"
        if w[0].isupper() and w not in ENGLISH:
            continue  # names: shopkeepers "Inishbofin", books "Snuff"
        return w
    return None


VY_SKIP = {'не', 'уже', 'снова', 'ещё', 'еще', 'больше', 'тоже', 'также',
           'всё', 'все', 'наконец', 'вдруг', 'сейчас', 'теперь', 'опять',
           'лишь', 'только', 'почти', 'едва', 'же', 'и', 'сами', 'себя',
           'точно', 'никак', 'всегда', 'никогда', 'по-прежнему', 'слишком',
           'очень', 'немного', 'чуть', 'хорошо', 'плохо', 'легко', 'с',
           'успешно', 'внезапно', 'медленно', 'быстро', 'безвредно'}
VY_BAD = re.compile(r'(?:[^т]ет|ёт|[^т]ит|ут|ют|[ая]т|ется|ится|утся|ются|'
                    r'атся|ятся|ть|ться|чь|[^ыи]л|ла|ло)$')
VY_OK = {'были', 'было', 'стали', 'хотите', 'бы', 'должны', 'уверены',
         'сыты', 'голодны', 'слепы', 'глухи', 'мертвы', 'свободны', 'целы',
         'вот-вот', 'здесь', 'там', 'тут', 'внутри', 'снаружи', 'один',
         'одна', 'сейчас', 'пока', 'тоже', 'ведь', 'наверно', 'наверное',
         'кажется', 'видимо', 'похоже', 'действительно', 'вообще', 'вновь',
         'уже', 'сюда', 'туда', 'так', 'как', 'где', 'что', 'кто', 'чем',
         'нет', 'да', 'бы', 'ли', 'отсюда', 'оттуда', 'зачем', 'почему',
         'можете', 'стали', 'всем', 'целиком', 'над', 'под', 'на', 'в', 'во',
         'из', 'от', 'до', 'к', 'по', 'за', 'для', 'при', 'со', 'без', 'о'}


def r_vy(t):
    for m in re.finditer(r'(?:^|[\s.!?,—])([Вв]ы) ((?:' + WORD + r'[ .!?]?){1,4})',
                         t):
        if re.search(r'(?:ли|хотите|можете|должны)\s*$', t[:m.start(1)]):
            continue  # "Хотите ли вы получить": an infinitive is right
        ws = re.findall(WORD, m.group(2))
        while ws and ws[0].lower() in VY_SKIP:
            ws.pop(0)
        if not ws:
            continue
        w = ws[0].lower()
        if w in VY_OK or w.endswith(('ете', 'ёте', 'ите', 'ели', 'али',
                                     'или', 'ыли', 'яли', 'ули', 'оли')):
            continue
        if VY_BAD.search(w):
            return m.group(1) + ' ' + ' '.join(ws[:2])
    return None


def paradigms():
    """[(nominatives, {case: forms})] of monsters (do_name.c, moncase_ru.h)
    and items (objnum_ru.h); cases g d a i p"""
    out = []
    src = rd('src/do_name.c') + rd('include/moncase_ru.h')
    for m in re.finditer(r'\{\s*"([^"]+)",\s*\{([^}]*)\},\s*\{([^}]*)\}\s*\}',
                         src):
        s = re.findall(r'"([^"]*)"|NULL', m.group(2))
        p = re.findall(r'"([^"]*)"|NULL', m.group(3))
        if len(s) != 6 or len(p) != 6:
            continue
        noms = {x for x in (s[0], p[0]) if x}
        cases = {c: {x for x in (s[i], p[i]) if x}
                 for i, c in enumerate('ngdaip')}
        out.append((noms, cases))
    for m in re.finditer(r'\{ "([^"]+)", \'(.)\', ((?:"[^"]*", ){9}"[^"]*") \}',
                         rd('include/objnum_ru.h')):
        nom, g = m.group(1), m.group(2)
        f = re.findall(r'"([^"]*)"', m.group(3))
        gen_sg, nom_pl, gen_pl, ins_sg, dat_sg, prep_sg, dat_pl, ins_pl, prep_pl = f
        if not CYR.search(nom) or len(set(nom)) < 3:
            continue
        acc = {nom, nom_pl}  # inanimate; feminine -а/-я: -у/-ю
        if g == 'f' and nom[-1] in 'ая':
            acc = {nom[:-1] + ('у' if nom[-1] == 'а' else 'ю'), nom_pl}
        out.append(({nom, nom_pl}, {
            'n': {nom, nom_pl}, 'g': {gen_sg, gen_pl}, 'd': {dat_sg, dat_pl},
            'a': acc, 'i': {ins_sg, ins_pl}, 'p': {prep_sg, prep_pl}}))
    return out


PREP = {}
for p_, c_ in (('по к ко', 'd'),
               ('из от до у для без около вокруг вместо внутри против '
                'из-за из-под кроме среди после мимо возле напротив изо ото '
                'посреди позади вдоль', 'g'),
               ('с со', 'gia'), ('в во на', 'ap'), ('о об обо при', 'p'),
               ('над под перед за между надо подо', 'ia')):
    for w_ in p_.split():
        PREP[w_] = c_
ADJ_NOM = re.compile(r'(?:ый|ий|ой|ая|яя|ое|ее|ые|ие|ваш|ваша|ваше|ваши|'
                     r'этот|эта|это|эти|свой|своя|своё|свои|мой|моя)$')
_index = None


def r_prep(t):
    global _index
    if _index is None:
        _index = defaultdict(list)
        for noms, cases in paradigms():
            for n in noms:
                _index[n.split(' ')[0].lower()].append((n.lower(), noms, cases))
    words = re.findall(WORD + r'|\S', t)
    low = [w.lower() for w in words]
    for i, w in enumerate(low):
        if w not in PREP:
            continue
        j = i + 1
        while j < len(low) and j - i <= 3 and ADJ_NOM.search(low[j]) \
                and low[j] not in _index:
            j += 1
        if j >= len(low):
            continue
        rest = ' '.join(low[j:j + 6])
        for name, noms, cases in sorted(_index.get(low[j], ()),
                                        key=lambda e: -len(e[0])):
            if not (rest == name or rest.startswith(name + ' ')):
                continue
            ok = set()
            for c in PREP[w]:
                ok |= {x.lower() for x in cases[c]}
            if name not in ok:
                return ' '.join(words[i:j + len(name.split(' '))])
            break
    return None


def r_space(t):
    """messages only: the screens are columns of text over the map"""
    m = re.search(r'(?<=[А-Яа-яЁё,])  +(?=[А-Яа-яЁё])', t)
    if m:
        return t[max(0, m.start() - 15):m.end() + 10]
    m = re.search(r'\S [,.!?;:](?:\s|$)', t)
    if m and not re.search(r'\.\.\.| - |\(.\)', t[m.start():m.end() + 2]):
        return t[max(0, m.start() - 15):m.end() + 5]
    m = re.search(r'\b(' + WORD + r') \1\b', t)
    if m and not m.group(1).isdigit() and m.group(1) not in ('ха', 'тук'):
        return m.group(0)
    return None


def r_fmt(t):
    m = re.search(r'%[-+0-9.]*[sdcluxi]', t)
    return m.group(0) if m else None


RULES = {'latin': r_latin, 'vy': r_vy, 'prep': r_prep, 'space': r_space,
         'fmt': r_fmt}


def selftest():
    bad = {'latin': ['Вы начинаете дубиныing монстров.', 'Котёнок yowls!'],
           'vy': ['Вы извергает обратно!', 'Вы выбросить банку.',
                  'Вы умерла.'],
           'prep': ['Койот превращается в бешеная крыса!',
                    'Вы меняетесь местами с ваш котёнок.'],
           'space': ['Великан рвётся через  паутину!'],
           'fmt': ['Вы видите %s.']}
    good = ['Ух ты!  Всё выглядит так космично!', 'Вы не можете двигаться.',
            'Хотите ли вы получить отчёт? [ynq] (n)', 'Вы умерли.',
            'Вы промахиваетесь по бешеной крысе.', 'a - свиток LEP GEX.',
            'Вы бьёте Инишбофина.', 'Используйте команду #sit.',
            'Койот превращается в бешеную крысу!']
    for r, ts in bad.items():
        for s in ts:
            assert RULES[r](s), (r, s)
    for s in good:
        for r, f in RULES.items():
            assert not f(s), (r, s, f(s))
    print('selftest ok')


def main():
    args = sys.argv[1:]
    if '--selftest' in args:
        return selftest()
    verbose = '-v' in args
    logdir = os.path.join(ROOT, 'tools', 'bot', 'logs')
    if '--logs' in args:
        logdir = args[args.index('--logs') + 1]
    rules = [a for a in args if a in RULES] or list(RULES)
    ok = set()
    okf = os.path.join(ROOT, 'tools', 'loglint_ok.txt')
    if os.path.exists(okf):
        with open(okf, encoding='utf-8') as f:
            for ln in f:
                if '\t' in ln and not ln.startswith('#'):
                    ok.add(tuple(ln.rstrip('\r\n').split('\t', 1)))
    seen, msgs = texts(logdir)
    total = 0
    for r in rules:
        hits = []
        for t, logs in seen.items():
            if (r, t) in ok or (r == 'space' and t not in msgs):
                continue
            what = RULES[r](t)
            if what:
                hits.append((what, t, logs))
        print('== %s: %d' % (r, len(hits)))
        for what, t, logs in sorted(hits):
            print('  [%s] %s   <%s>' % (what, t, ', '.join(logs) if verbose
                                       else logs[0]))
        total += len(hits)
    print('%d texts, %d hits' % (len(seen), total))


if __name__ == '__main__':
    main()
