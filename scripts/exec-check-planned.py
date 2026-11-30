# -*- coding: utf-8 -*-
"""Dry-run repair, then execute every repaired Python source."""
import importlib.util, subprocess, sys, os, tempfile
spec = importlib.util.spec_from_file_location('r', r'E:\code\project\python-study\scripts\repair-coderunner.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

ok = fail = 0
for path in sorted(m.glob.glob(m.os.path.join(m.DIR, '*.md'))):
    text = open(path, encoding='utf-8').read()
    for start, end, label, raw in m.extract(text):
        src = m.normalize_general(raw)
        if label in m.FIXES:
            src = m.FIXES[label](src)
        try:
            r = subprocess.run([sys.executable, '-c', src], capture_output=True, text=True,
                               timeout=30, encoding='utf-8', errors='replace')
        except subprocess.TimeoutExpired:
            print('TIMEOUT', os.path.basename(path), label)
            fail += 1
            continue
        if r.returncode == 0 and r.stdout.strip():
            ok += 1
        else:
            fail += 1
            print('FAIL', os.path.basename(path), label, 'rc=', r.returncode)
            print(' stderr=', r.stderr[-800:])
            print(' stdout=', repr(r.stdout[:300]))
print(f'EXEC_TOTAL={ok+fail} OK={ok} FAIL={fail}')
