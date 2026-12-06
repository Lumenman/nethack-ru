"""Run a quest scenario for several roles:
python -X utf8 tools/bot/runroles.py <scenario.py> <role> [<role> ...]
Temporarily rewrites the role line in ~/NetHack/.nethackrc (restored afterwards)
and runs tools/bot/run.py with NHROLE set; logs go to logs/<scenario>_<role>.txt.
NHGENDER=Fem|Mas and NHQUICK=1 are passed through to the scenario."""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RC = os.path.expanduser('~/NetHack/.nethackrc')
LINE = 'OPTIONS=name:wizard,role:%s,race:Hum,gender:%s,align:%s'
ALIGN = {'Kni': 'Law', 'Sam': 'Law', 'Rog': 'Cha'}  # the others accept Neu (Ran too, in 5.0)

scen = sys.argv[1]
name = os.path.splitext(os.path.basename(scen))[0]
gender = os.environ.get('NHGENDER', 'Fem')
with open(RC, encoding='utf-8', newline='') as f:
    text = f.read()
m = re.search(r'^OPTIONS=name:wizard,role:[A-Za-z]+.*\n', text, re.M)
if not m:
    sys.exit('no role line in ' + RC)
eol = '\r\n' if m.group(0).endswith('\r\n') else '\n'
try:
    for role in sys.argv[2:]:
        with open(RC, 'w', encoding='utf-8', newline='') as f:
            f.write(text[:m.start()] + LINE % (role, gender, ALIGN.get(role, 'Neu'))
                    + eol + text[m.end():])
        env = dict(os.environ, NHROLE=role)
        print('=== %s ===' % role, flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'run.py'),
                        scen, '%s_%s' % (name, role)], env=env)
finally:
    with open(RC, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
print('done')
