"""Test ru_name_case() (src/objnam.c) on the phrases in tools/casetest.txt:
cuts the real functions out of objnam.c, compiles them with stubs (MSVC
via vcvars64) and compares each phrase's genitive, dative, accusative,
instrumental and prepositional with the expected ones.  Lines
"@subject | verb | expected" test the verb agreement of vtense():
ru_subj_plural() with ru_verb_plural()/ru_verb_singular().
    python -X utf8 tools/casetest.py"""
import os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VCVARS = (r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools'
          r'\VC\Auxiliary\Build\vcvars64.bat')
src = open(os.path.join(ROOT, 'src', 'objnam.c'), encoding='cp1251').read()
poly = open(os.path.join(ROOT, 'src', 'polyself.c'), encoding='cp1251').read()


def block(pat, end='\n}\n', text=None):
    text = text or src
    i = re.search(pat, text, re.M).start()
    return text[i:text.index(end, i) + len(end)]


STUBS = r'''#include <stdio.h>
#include <string.h>
#define BUFSZ 256
#define SIZE(a) ((int) (sizeof (a) / sizeof (a)[0]))
#define staticfn static
#define boolean int
#define TRUE 1
#define FALSE 0
#define Strcat strcat
#define Strcpy strcpy
#define Sprintf sprintf
#define Snprintf snprintf
#define digit(c) ((c) >= '0' && (c) <= '9')
#define strncmpi _strnicmp
#include <stdlib.h>
enum { BP_NOM, BP_GEN, BP_DAT, BP_ACC, BP_INS, BP_PREP };
static char obufs[8][BUFSZ];
static int oi;
static char *nextobuf(void) { return obufs[oi++ & 7]; }
static char *eos(char *s) { return s + strlen(s); }
static void copynchars(char *d, const char *s, int n) { strncpy(d, s, n); d[n] = 0; }
void ru_inan_acc(char *);
'''
lines = [l.rstrip('\n') for l in
         open(os.path.join(ROOT, 'tools', 'casetest.txt'), encoding='utf-8')
         if l.strip() and not l.startswith('#')]
rows = [l.split(' | ') for l in lines if not l.startswith('@')]
verbs = [l[1:].split(' | ') for l in lines if l.startswith('@')]
main = ('int main(void) {\n  static const char *t[] = {'
        + ','.join('"%s"' % r[0] for r in rows) + '};\n'
        '  char b[BUFSZ]; int i, c;\n'
        '  for (i = 0; i < SIZE(t); i++) {\n    printf("%s", t[i]);\n'
        '    for (c = BP_GEN; c <= BP_PREP; c++) { strcpy(b, t[i]); printf(" | %s", ru_name_case(b, c)); }\n'
        '    printf("\\n");\n  }\n'
        '  {\n    static const char *v[][2] = {'
        + ','.join('{"%s", "%s"}' % (s, v) for s, v, _ in verbs) + '};\n'
        '    for (i = 0; i < SIZE(v); i++)\n'
        '      printf("@%s | %s | %s\\n", v[i][0], v[i][1], ru_subj_plural(v[i][0])'
        ' ? ru_verb_plural(v[i][1]) : ru_verb_singular(v[i][1]));\n  }\n'
        '  return 0;\n}\n')
code = '\n'.join([STUBS, block(r'^static const char \*const ru_pron', '};\n'),
                  block(r'^staticfn const char \*\nru_head\('),
                  '#include "objnum_ru.h"',
                  block(r'^staticfn const struct ru_num_name \*\nru_num_lookup\('),
                  block(r'^staticfn const struct ru_num_name \*\nru_num_lookup_pl'),
                  block(r'^staticfn void\nru_word_case'),
                  block(r'^char \*\nru_name_case'),
                  block(r'^void\nru_inan_acc'),
                  block(r'^struct bp_paradigm \{', '};\n', poly),
                  block(r'^static const struct bp_paradigm bp_paradigms', '};\n', poly),
                  block(r'^boolean\nru_bp_plural', text=poly),
                  block(r'^char \*\nru_verb_singular'),
                  block(r'^boolean\nru_subj_plural'),
                  block(r'^char \*\nru_verb_plural'), main])
d = tempfile.mkdtemp(prefix='casetest')
open(os.path.join(d, 'ct.c'), 'wb').write(code.encode('cp1251'))
# vcvars may change the directory and complain about vswhere: cd after it
r = subprocess.run('"%s" >nul 2>nul & cd /d "%s" && cl /nologo /D_CRT_SECURE_NO_WARNINGS'
                   ' /I "%s" ct.c >cl.log && .\\ct.exe > out.txt'
                   % (VCVARS, d, os.path.join(ROOT, 'include')), shell=True, cwd=d)
if r.returncode:
    sys.exit(open(os.path.join(d, 'cl.log'), encoding='cp866', errors='replace').read())
bad = 0
for want, got in zip(rows + [['@' + v[0]] + v[1:] for v in verbs], open(os.path.join(d, 'out.txt'), encoding='cp1251').read().splitlines()):
    if ' | '.join(want) != got:
        bad += 1
        print('want:', ' | '.join(want)); print(' got:', got)
print('%d phrases, %d verbs, %d wrong' % (len(rows), len(verbs), bad))
sys.exit(1 if bad else 0)
