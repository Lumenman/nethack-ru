"""Test ru_name_case() (src/objnam.c) on the phrases in tools/casetest.txt:
cuts the real functions out of objnam.c, compiles them with stubs (MSVC
via vcvars64) and compares each phrase's genitive, dative, accusative,
instrumental and prepositional with the expected ones.
    python -X utf8 tools/casetest.py"""
import os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VCVARS = (r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools'
          r'\VC\Auxiliary\Build\vcvars64.bat')
src = open(os.path.join(ROOT, 'src', 'objnam.c'), encoding='cp1251').read()


def block(pat, end='\n}\n'):
    i = re.search(pat, src, re.M).start()
    return src[i:src.index(end, i) + len(end)]


STUBS = r'''#include <stdio.h>
#include <string.h>
#define BUFSZ 256
#define SIZE(a) ((int) (sizeof (a) / sizeof (a)[0]))
#define staticfn static
#define boolean int
#define TRUE 1
#define FALSE 0
#define Strcat strcat
#define Sprintf sprintf
#define Snprintf snprintf
#define digit(c) ((c) >= '0' && (c) <= '9')
#define strncmpi _strnicmp
enum { BP_NOM, BP_GEN, BP_DAT, BP_ACC, BP_INS, BP_PREP };
static char obufs[8][BUFSZ];
static int oi;
static char *nextobuf(void) { return obufs[oi++ & 7]; }
static char *eos(char *s) { return s + strlen(s); }
static void copynchars(char *d, const char *s, int n) { strncpy(d, s, n); d[n] = 0; }
void ru_inan_acc(char *);
'''
rows = [l.rstrip('\n').split(' | ') for l in
        open(os.path.join(ROOT, 'tools', 'casetest.txt'), encoding='utf-8')
        if l.strip() and not l.startswith('#')]
main = ('int main(void) {\n  static const char *t[] = {'
        + ','.join('"%s"' % r[0] for r in rows) + '};\n'
        '  char b[BUFSZ]; int i, c;\n'
        '  for (i = 0; i < SIZE(t); i++) {\n    printf("%s", t[i]);\n'
        '    for (c = BP_GEN; c <= BP_PREP; c++) { strcpy(b, t[i]); printf(" | %s", ru_name_case(b, c)); }\n'
        '    printf("\\n");\n  }\n  return 0;\n}\n')
code = '\n'.join([STUBS, block(r'^static const char \*const ru_pron', '};\n'),
                  block(r'^staticfn const char \*\nru_head\('),
                  '#include "objnum_ru.h"',
                  block(r'^staticfn const struct ru_num_name \*\nru_num_lookup\('),
                  block(r'^staticfn const struct ru_num_name \*\nru_num_lookup_pl'),
                  block(r'^staticfn void\nru_word_case'),
                  block(r'^char \*\nru_name_case'),
                  block(r'^void\nru_inan_acc'), main])
d = tempfile.mkdtemp(prefix='casetest')
open(os.path.join(d, 'ct.c'), 'wb').write(code.encode('cp1251'))
# vcvars may change the directory and complain about vswhere: cd after it
r = subprocess.run('"%s" >nul 2>nul & cd /d "%s" && cl /nologo /D_CRT_SECURE_NO_WARNINGS'
                   ' /I "%s" ct.c >cl.log && .\\ct.exe > out.txt'
                   % (VCVARS, d, os.path.join(ROOT, 'include')), shell=True, cwd=d)
if r.returncode:
    sys.exit(open(os.path.join(d, 'cl.log'), encoding='cp866', errors='replace').read())
bad = 0
for want, got in zip(rows, open(os.path.join(d, 'out.txt'), encoding='cp1251').read().splitlines()):
    if ' | '.join(want) != got:
        bad += 1
        print('want:', ' | '.join(want)); print(' got:', got)
print('%d phrases, %d wrong' % (len(rows), bad))
sys.exit(1 if bad else 0)
