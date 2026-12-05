"""Check the identifiers used by the level scripts in dat/*.lua against the
tables the game compares them with (all lookups are exact string matches):

  des.object({ id = "..." }) / des.object("...") / obj.new({ id = "..." })
        -> include/objects.h names (after an optional class prefix, as in
           find_objtype() in src/sp_lev.c); otherwise "Unknown object id"
           aborts the level script
  des.monster({ id = "..." })  -> monster names (include/monsters.h, English
           ones from include/monnames_en.h are accepted too)
  montype = "..." of corpses, statues, tins, eggs -> exact monster name
  appear_as = "obj:..." -> exact object name; "ter:..." -> Russian explanation
           of include/defsym.h (defsyms[].explanation); "mon:..." -> monster

Trap names (des.trap("spiked pit")), shop types and feature names are English
keywords compared inside the C code and must stay English.

usage: python -X utf8 tools/check_lua_ids.py [repo root]
"""
import glob
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..')


def read(path):
    return open(os.path.join(ROOT, path), encoding='cp1251').read()


# ---- objects.h: the first one or two string literals of every entry
obj = read('include/objects.h')
OBJ_NAMES = set(m.group(1).strip().lower() for m in
                re.finditer(r'\b[A-Z]+\(\s*(?:OBJ\(\s*)?"([^"]*)"', obj))
OBJ_NAMES_EXACT = set(m.group(1) for m in
                      re.finditer(r'\b[A-Z]+\(\s*(?:OBJ\(\s*)?"([^"]*)"', obj))
OBJ_DESCR = set(m.group(2).strip().lower() for m in
                re.finditer(r'\b[A-Z]+\(\s*(?:OBJ\(\s*)?"([^"]*)"\s*,\s*"([^"]*)"', obj))
# the same list as class_prefixes[] in src/sp_lev.c
PREFIXES = ["ring of ", "potion of ", "scroll of ", "spellbook of ", "wand of ",
            "кольцо ", "зелье ", "свиток ", "книга заклинаний: ", "волшебная палочка "]

# ---- monsters.h: NAM("name") / NAMS("male", "female", "neutral")
mon = read('include/monsters.h')
MON_NAMES = set(m.strip().lower() for m in re.findall(r'\bMON\(\s*NAM\w*\(\s*"([^"]*)"', mon))
for m in re.finditer(r'\bMON\(\s*NAMS\(([^)]*)\)', mon):
    MON_NAMES |= set(x.strip().lower() for x in re.findall(r'"([^"]*)"', m.group(1)))
MON_NAMES |= set(m.strip().lower() for m in
                 re.findall(r'"([^"]*)"', read('include/monnames_en.h')))

# ---- defsym.h: explanations (the Russian string of every PCHAR entry)
FURNITURE = set()
for entry in re.findall(r'\bPCHAR2?\((.*?)\)', read('include/defsym.h'), re.S):
    strs = re.findall(r'"([^"]*)"', entry)
    if strs:
        FURNITURE.add(strs[-1])


def obj_ok(s):
    if len(s) <= 1:                          # a class letter
        return True
    low = s.lower()
    for p in PREFIXES:
        if low.startswith(p):
            s = s[len(p):]
            break
    return s.strip().lower() in OBJ_NAMES or s.strip().lower() in OBJ_DESCR


def mon_ok(s):
    return len(s) <= 1 or s.strip().lower() in MON_NAMES


bad = 0


def report(path, what, s, line):
    global bad
    bad += 1
    print('%-18s %d: %s %r' % (os.path.basename(path), line, what, s))


for path in sorted(glob.glob(os.path.join(ROOT, 'dat', '*.lua'))):
    lines = read(os.path.relpath(path, ROOT)).split('\n')
    # comment lines are blanked out, not removed, so that match positions keep
    # their line numbers
    code = '\n'.join('' if l.strip().startswith('--') else l for l in lines)

    def where(m):
        return code.count('\n', 0, m.start()) + 1

    for m in re.finditer(r'des\.object\(\s*"([^"]*)"', code):
        if not obj_ok(m.group(1)):
            report(path, 'object id', m.group(1), where(m))
    used = set()
    for m in re.finditer(r'(?:des\.object|obj\.new)\(\s*\{(.*?)\}\s*\)', code, re.S):
        for s in re.findall(r'\bid\s*=\s*"([^"]*)"', m.group(1)):
            if not obj_ok(s):
                report(path, 'object id', s, where(m))
        used |= set(re.findall(r'\bid\s*=\s*([A-Za-z_]\w*)\s*[,}]', m.group(1)))
    used |= set(re.findall(r'des\.object\(\s*([A-Za-z_]\w*)\s*[\[,)]', code))
    for name in sorted(used):                 # local list = { "id", ... }
        for m in re.finditer(r'\b' + re.escape(name) + r'\s*=\s*\{(.*?)\}', code, re.S):
            for s in re.findall(r'"([^"]*)"', m.group(1)):
                if not obj_ok(s):
                    report(path, 'object id (%s)' % name, s, where(m))
    for m in re.finditer(r'\bdes\.monster\(\s*\{[^}]*?\bid\s*=\s*"([^"]*)"', code):
        if not mon_ok(m.group(1)):
            report(path, 'monster id', m.group(1), where(m))
    for m in re.finditer(r'\bdes\.monster\(\s*"([^"]*)"', code):
        if not mon_ok(m.group(1)):
            report(path, 'monster id', m.group(1), where(m))
    for m in re.finditer(r'\bmontype\s*=\s*"([^"]*)"', code):
        if m.group(1) not in ('spinach', 'empty') and not mon_ok(m.group(1)):
            report(path, 'montype', m.group(1), where(m))
    for m in re.finditer(r'appear_as\s*=\s*"([a-z]+):([^"]*)"', code):
        kind, s = m.group(1), m.group(2)
        if (kind == 'obj' and s not in OBJ_NAMES_EXACT) \
           or (kind == 'mon' and not mon_ok(s) and s != 'random') \
           or (kind == 'ter' and s not in FURNITURE) or kind not in ('obj', 'mon', 'ter'):
            report(path, 'appear_as', m.group(0), where(m))

# obj.new("...") goes through the wish parser (readobjnam) and takes English too
print('objects: %d names, monsters: %d, furniture: %d; bad ids: %d'
      % (len(OBJ_NAMES), len(MON_NAMES), len(FURNITURE), bad))
sys.exit(1 if bad else 0)
