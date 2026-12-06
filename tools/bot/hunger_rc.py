"""Run tools/bot/sc/af_hunger.py with a hunger hilite rule added to
~/NetHack/.nethackrc for the run (the file is restored afterwards)."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RC = os.path.expanduser('~/NetHack/.nethackrc')
with open(RC, encoding='utf-8', newline='') as f:
    text = f.read()
eol = '\r\n' if '\r\n' in text else '\n'
try:
    with open(RC, 'w', encoding='utf-8', newline='') as f:
        f.write(text + eol + 'OPTIONS=statushilites:10,pettype:none' + eol
                + 'OPTIONS=hilite_status:hunger/hungry/red' + eol)
    subprocess.run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'run.py'),
                    os.path.join(HERE, 'sc', 'af_hunger.py')])
finally:
    with open(RC, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
