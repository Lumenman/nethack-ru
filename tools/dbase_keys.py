"""Add Russian lookup keys to dat/data.base: python -X utf8 tools/dbase_keys.py [--check]
Keys stay English; the game maps Russian object/monster/artifact names to them
(pager.c checkfile()).  Everything else -- dungeon features, traps, places,
gods, ranks, concepts -- gets Russian keys here: the ALIAS table names an
English string the entry already answers to, the ranks come from the
translated rank tables.  Re-running is harmless (keys already there are kept).
--check only verifies that every Russian key finds its own entry."""
import re, sys
from fnmatch import fnmatchcase

PATH = 'dat/data.base'

# English string the entry answers to -> Russian keys (lowercase; * and ? wildcards)
ALIAS = {
    # dungeon features, as farlook names them ("алтарь (нейтральный)" -> "алтарь")
    'neutral altar': ['*алтарь', 'жертвоприношение', 'жертва'],
    'fountain': ['фонтан'],
    'throne': ['*трон'],
    'grave': ['могила'],
    'tree': ['дерево'],
    'door': ['*дверь', 'дверной проём'],
    'ice': ['лёд'],
    'lava': ['*лава', 'стена лавы'],
    'web': ['паутина'],
    'iron bars': ['железные прутья'],
    'stairs': ['лестница*', 'верёвочная лестница*'],
    'magic portal': ['*портал'],
    'pit': ['яма', 'яма с кольями'],
    'trap door': ['люк', 'дыра'],
    'fire trap': ['огненная ловушка'],
    'polymorph trap': ['ловушка полиморфии'],
    'squeaky board': ['скрипучая половица'],
    'cloud': ['облако', 'облачная зона', 'туман*', 'ядовитое облако'],
    'engraving': ['надпись'],
    'unreconnoitered': ['неисследовано', 'неисследованная область'],
    # places
    'sokoban': ['сокобан'],
    'gnomish mines': ['гномьи шахты', 'шахты'],
    'gehennom': ['геенна'],
    'hell': ['ад'],
    'delphi': ['дельфы'],
    'ankh-morpork': ['анк-морпорк'],
    'camelot': ['*камелот'],
    'valley of the dead': ['долина мёртвых'],
    'tower of darkness': ['башня тьмы'],
    'tower': ['*башня'],
    'temple of epidaurus': ['*эпидавр*'],
    'the quest': ['квест'],
    'dungeons of doom': ['подземелья судьбы', 'подземелье'],
    # gods (role.c), and other deities with entries
    'quetzalcoatl': ['кецалькоатль'], 'camaxtli': ['камаштли'],
    'huhetotl': ['уэуэтеотль'],
    'mitra': ['митра'], 'crom': ['кром'], 'set': ['сет'],
    'anu': ['ану'], 'ishtar': ['иштар'], 'anshar': ['аншар'],
    'athena': ['афина'], 'hermes': ['гермес'], 'poseidon': ['посейдон'],
    'lugh': ['луг'], 'brigit': ['бригитта'],
    'manannan mac lir': ['мананнан-мак-лир'],
    'shan lai ching': ['шан лай чин'], 'chih sung-tzu': ['чхи сун-цзу'],
    'huan ti': ['хуан-ди'],
    'issek': ['изек'], 'mog': ['мог'], 'kos': ['кос'],
    'mercury': ['меркурий'], 'venus': ['венера'], 'mars': ['марс'],
    'amaterasu omikami': ['аматэрасу омиками'], 'raijin': ['райдзин'],
    'susanowo': ['сусаноо'],
    'blind io': ['слепой ио'], 'the lady': ['леди'], 'offler': ['оффлер'],
    'tyr': ['тюр'], 'odin': ['один'], 'loki': ['локи'],
    'ptah': ['птах'], 'thoth': ['тот'], 'anhur': ['анхур'],
    'moloch': ['молох'], 'marduk': ['мардук'],
    'god': ['бог', 'богиня', 'боги'],
    'angry god': ['гнев бога', 'разгневанный бог'],
    # concepts
    'luck': ['удача'], 'bad luck': ['неудача'], 'lady luck': ['госпожа удача'],
    'prayer': ['молитва', 'молиться'],
    'curse': ['проклятие'],
    'elbereth': ['элберет'],
    'alchemy': ['алхимия'],
    'holy water': ['святая вода'],
    'polearm': ['древковое оружие'],
    'martial arts': ['боевые искусства', 'рукопашный бой'],
    'combat': ['бой', 'сражение'],
    'poison': ['яд', 'отравленный'],
    'weapon': ['оружие'],
    'armor': ['доспех*', 'броня'],
    'ac': ['класс брони'],
    'amulet': ['амулет'],
    'ring': ['кольцо'],
    'scroll': ['свиток'],
    'spellbook': ['книга заклинаний'],
    'potion': ['зелье'],
    'wand of wonder': ['жезл'],
    'gem': ['драгоценный камень', 'самоцвет'],
    'gold': ['золото'],
    'zorkmid': ['зоркмид*'],
    'lycanthrope': ['ликантроп*', 'оборотень'],
    'rider': ['всадник*', 'всадники апокалипсиса'],
    'demon': ['демон'],
    'fruit': ['фрукт'],
    'strange object': ['странный предмет'],
    'player': ['игрок'],
    'win': ['победа'],
    # everyday words that are nobody's full name in the game
    'unicorn': ['единорог'], 'dragon': ['дракон'], 'golem': ['голем'],
    'elemental': ['элементаль'], 'centaur': ['кентавр'], 'naga': ['нага'],
    'mummy': ['мумия'], 'zombie': ['зомби'], 'nymph': ['нимфа'],
    'mold': ['плесень'], 'fungus': ['гриб'], 'mimic': ['мимикрия'],
    'gargoyle': ['гаргулья'], 'rat': ['крыса'], 'spider': ['паук'],
    'worm': ['червь'], 'ant': ['муравей'], 'bee': ['пчела'],
    'beetle': ['жук'], 'cat': ['кошка'], 'prisoner': ['пленник'],
    'imp': ['бес'], 'gloves': ['перчатки'], 'boots': ['сапоги'],
    'shoes': ['ботинки'], 'shield': ['щит'], 'cloak': ['плащ'],
    'lantern': ['фонарь'], 'meat': ['мясо'],
    # monster classes as farlook explains them (defsym.h)
    'apelike creature': ['обезьяноподобное существо'],
    'bat or bird': ['летучая мышь или птица'],
    'feline': ['кошка или другое кошачье'],
    'canine': ['собака или другое псовое'],
    'imp or minor demon': ['бес или младший демон'],
    'insect': ['насекомое', 'муравей или другое насекомое'],
    'quadruped': ['четвероногое'],
    'rodent': ['грызун'],
    'rust monster or disenchanter': ['ржавник или разочарователь'],
    'trapper or lurker above': ['ловец или притаившийся сверху'],
    'humanoid': ['гуманоид'],
    'major demon': ['старший демон'],
    'eel': ['морское чудовище'],
    'vortices': ['вихрь'],
    'ooze': ['пудинг или слизь'],
}


def entries(lines):
    """[[first line index, key line indexes]] in file order"""
    out, cur = [], None
    for i, l in enumerate(lines):
        if l and l[0] not in '\t#':
            if cur is None:
                cur = [i, []]
                out.append(cur)
            cur[1].append(i)
        elif l.startswith('\t'):
            cur = None
    return out


def lookup(lines, ents, s):
    """index into ents of the entry the game would show for string s"""
    for n, (_, keys) in enumerate(ents):
        for k in keys:
            key = lines[k]
            neg = key.startswith('~')
            if fnmatchcase(s, key[1:] if neg else key):
                if neg:
                    break
                return n
    return None


def main():
    check = '--check' in sys.argv
    raw = open(PATH, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    lines = raw.decode('cp1251').replace('\r\n', '\n').split('\n')
    ents = entries(lines)
    add, bad = {}, 0   # entry index -> new keys
    for en, ru in ALIAS.items():
        n = lookup(lines, ents, en)
        if n is None:
            print('NO ENTRY for', en); bad += 1
            continue
        add.setdefault(n, []).extend(ru)
    aliased = {k for ru in ALIAS.values() for k in ru}  # an alias wins over a rank
    for n, (first, keys) in enumerate(ents):
        if lines[first].endswith(' ranks'):
            body = []
            j = keys[-1] + 1
            while j < len(lines) and lines[j].startswith('\t'):
                body.append(lines[j]); j += 1
            for l in body[2:]:   # title, column header
                name = re.sub(r'\s+\d.*$', '', l.strip()).rstrip(',').strip()
                if name and not name.startswith('[') and name.lower() not in aliased:
                    add.setdefault(n, []).append(name.lower())
    if not check:
        have = {lines[k] for _, ks in ents for k in ks}
        for n in sorted(add, reverse=True):
            new = [k for k in dict.fromkeys(add[n]) if k not in have]
            have.update(new)
            last = ents[n][1][-1]
            lines[last + 1:last + 1] = new
        open(PATH, 'wb').write(nl.join(lines).encode('cp1251'))
        ents = entries(lines)
    # every Russian key (wildcards stripped) must find the entry it belongs to
    for n, (first, keys) in enumerate(ents):
        for k in keys:
            key = lines[k]
            if key.startswith('~') or not re.search('[а-яё]', key):
                continue
            s = key.replace('*', '').replace('?', 'а')
            got = lookup(lines, ents, s)
            if got != n:
                print('KEY %r of %r finds %r' % (key, lines[first],
                      lines[ents[got][0]] if got is not None else None))
                bad += 1
            if key != key.lower():
                print('NOT LOWERCASE', key); bad += 1
    print('%d entries, %d problems' % (len(ents), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
