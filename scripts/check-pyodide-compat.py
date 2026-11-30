# -*- coding: utf-8 -*-
"""找出所有 CodeRunner 代码里 Pyodide 可能不支持的模块/调用。"""
import re, base64, glob, os

BAD = ['socket', 'subprocess', 'multiprocessing', 'threading', 'time.sleep', 'requests']
files = sorted(glob.glob(r'E:\code\project\python-study\docs\network\lessons\*.md'))
for f in files:
    t = open(f, encoding='utf-8').read()
    for m in re.finditer(r'<CodeRunner[^>]*encoded="true"[^>]*code="([A-Za-z0-9+/=]+)"', t):
        try:
            code = base64.b64decode(m.group(1)).decode('utf-8')
        except Exception:
            continue
        hits = [b for b in BAD if b in code]
        if hits:
            line = t[:m.start()].count('\n') + 1
            print(f'{os.path.basename(f)} line {line}: {hits}')
            for ln in code.split('\n'):
                if any(b in ln for b in hits):
                    print('   ', ln.strip()[:100])
