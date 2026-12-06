"""Find printf-style calls whose arguments do not fit the format: a string
literal (or a ?: of string literals) passed for %d/%ld/%c, or a wrong
argument count.  Catches translations that reordered a format but not its
arguments (shk.c donate_gold() crashed so).
usage: python -X utf8 tools/fmtcheck.py [src/*.c]"""
import glob, re, sys

FUNCS = (r'pline|You|Your|You_hear|You_feel|You_see|You_cant|There|verbalize'
         r'|Norep|custompline|livelog_printf|impossible|panic|Sprintf|Snprintf'
         r'|raw_printf|putmesg|urgent_pline|pline_The|pline_mon|com_pager')
CALL = re.compile(r'\b(' + FUNCS + r')\s*\(')
SPEC = re.compile(r'%[-+ #0]*(\*|\d+)?(\.(\*|\d+))?(hh|h|ll|l|z|j|t|L)?([diouxXcsfgeEp%])')


def args_of(text, i):
    """Split the call's arguments starting after '(' at i; return (args, end)."""
    depth, cur, out, j, n = 0, [], [], i, len(text)
    while j < n:
        c = text[j]
        if c in '"\'':
            q = c
            k = j + 1
            while k < n and text[k] != q:
                k += 2 if text[k] == '\\' else 1
            cur.append(text[j:k + 1])
            j = k + 1
            continue
        if c == '/' and text[j:j + 2] == '/*':
            j = text.index('*/', j) + 2
            continue
        if c in '([{':
            depth += 1
        elif c in ')]}':
            if depth == 0:
                out.append(''.join(cur).strip())
                return out, j
            depth -= 1
        elif c == ',' and depth == 0:
            out.append(''.join(cur).strip())
            cur = []
            j += 1
            continue
        cur.append(c)
        j += 1
    return None, n


def literal(a):
    """The text of a string literal (adjacent pieces joined), else None."""
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', a)
    if parts and re.fullmatch(r'(\s*"(?:[^"\\]|\\.)*"\s*)+', a):
        return ''.join(parts)
    return None


STRFN = re.compile(r'(\w*(nam|name|Name|Nam|_case)|doname\w*|xname|an|An|the|The'
                   r'|currency|body_part|mhis|mhim|mhe|noit_\w+|plur|s_suffix'
                   r'|vtense|otense|aobjnam|yobjnam|Tobjnam|Yobjnam2|ordin)\s*\(')


def strlike(a):
    """A string literal, a ?: whose branches are string literals, or a
    call of a function that returns a string."""
    if literal(a) is not None or STRFN.match(a):
        return True
    m = re.fullmatch(r'.*\?\s*("(?:[^"\\]|\\.)*")\s*:\s*("(?:[^"\\]|\\.)*")\s*', a, re.S)
    return bool(m)


def check(path):
    text = open(path, 'rb').read().decode('cp1251')
    for m in CALL.finditer(text):
        args, end = args_of(text, m.end())
        if not args:
            continue
        name = m.group(1)
        skip = {'Sprintf': 1, 'Snprintf': 2, 'custompline': 1, 'livelog_printf': 1,
                'putmesg': 0, 'pline_mon': 1}.get(name, 0)
        if len(args) <= skip:
            continue
        fmt = literal(args[skip])
        if fmt is None:
            continue
        rest = args[skip + 1:]
        specs = []
        for s in SPEC.finditer(fmt):
            if s.group(5) == '%':
                continue
            if s.group(1) == '*':
                specs.append('*')
            if s.group(3) == '*':
                specs.append('*')
            specs.append(s.group(5))
        line = text.count('\n', 0, m.start()) + 1
        if len(specs) != len(rest):
            print('%s:%d: %s: %d specs, %d args' % (path, line, name, len(specs), len(rest)))
            continue
        for sp, a in zip(specs, rest):
            if sp in 'diouxXc*' and strlike(a):
                print('%s:%d: %s: %%%s gets %s' % (path, line, name, sp, a[:50]))
            elif sp == 's' and re.fullmatch(r'-?\d+L?', a):
                print('%s:%d: %s: %%s gets %s' % (path, line, name, a))


for f in sys.argv[1:] or sorted(glob.glob('src/*.c')):
    check(f)
