# -*- coding: utf-8 -*-
"""从构建 HTML 的 <textarea class="cr-code"> 里抽取代码并实跑，验证传递链。"""
import re, html, subprocess, tempfile, os, sys, glob

files = sorted(glob.glob(r'E:\code\project\python-study\docs\.vitepress\dist\network\lessons\*.html'))
ok = fail = 0
for f in files:
    h = open(f, encoding='utf-8').read()
    codes = re.findall(r'<textarea class="cr-code"[^>]*>(.*?)</textarea>', h, re.S)
    if not codes:
        print('NO TEXTAREA', os.path.basename(f)); fail += 1; continue
    for j, raw in enumerate(codes):
        code = html.unescape(raw)
        path = os.path.join(tempfile.gettempdir(), f'v_{os.path.basename(f)}_{j}.py')
        open(path, 'w', encoding='utf-8').write(code)
        try:
            r = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=20, encoding='utf-8', errors='replace')
            if r.returncode == 0: ok += 1; status = 'OK'
            else: fail += 1; status = 'FAIL'
            print(f'{os.path.basename(f)}#{j} {status} out={r.stdout.strip()[:60]!r} err={r.stderr.strip()[-400:]!r}')
        except subprocess.TimeoutExpired:
            print(f'{os.path.basename(f)}#{j} TIMEOUT'); fail += 1
print(f'RESULT ok={ok} fail={fail}')

