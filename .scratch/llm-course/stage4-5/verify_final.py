# -*- coding: utf-8 -*-
# 最终验证：从 4 个 markdown 里提取全部 CodeRunner base64，解码写到临时 .py，逐个用 subprocess 执行。
import base64
import os
import re
import subprocess
import sys

BASE = 'E:/code/project/python-study/docs/llm'
TMP = 'E:/code/project/python-study/.scratch/llm-course/stage4-5/verify'
os.makedirs(TMP, exist_ok=True)

FILES = [
    'stage4/index.md',
    'stage4/structured-output.md',
    'stage5/index.md',
    'stage5/embeddings-and-retrieval.md',
]

# 匹配 <CodeRunner label="..." encoded="true" code="BASE64" />
pat = re.compile(r'<CodeRunner\s+label="([^"]*)"\s+encoded="true"\s+code="([A-Za-z0-9+/=]+)"\s*/>')

count = 0
failures = []
for rel in FILES:
    path = os.path.join(BASE, rel)
    text = open(path, encoding='utf-8').read()
    # 结构检查
    checks = {
        'details_collapse': '<details>' in text and '</details>' in text,
        'tip': '::: tip' in text,
        'warning': '::: warning' in text,
        'visual': ('```mermaid' in text or ('┌' in text and '└' in text)
                   or len(re.findall(r'^\|[-: |]+\|$', text, re.M)) >= 1),
        'summary_section': '本课小结与自检' in text,
    }
    matches = pat.findall(text)
    print('=== %s ===' % rel)
    print('  CodeRunner count:', len(matches))
    print('  structure:', checks)
    if len(matches) < 2:
        failures.append(rel + ': fewer than 2 CodeRunner')
    for k, v in checks.items():
        if not v:
            failures.append(rel + ': missing ' + k)

    for i, (label, code) in enumerate(matches, 1):
        count += 1
        # base64 单行且无空白
        if any(ch.isspace() for ch in code):
            failures.append(rel + ' runner%d: base64 has whitespace' % i)
        try:
            raw = base64.b64decode(code, validate=True)
        except Exception as e:
            failures.append(rel + ' runner%d: base64 decode error %s' % (i, e))
            continue
        # 解码后应为合法 UTF-8 Python 源码
        try:
            raw.decode('utf-8')
        except Exception as e:
            failures.append(rel + ' runner%d: not utf-8 %s' % (i, e))
            continue
        name = 'r%s_%d.py' % (rel.replace('/', '_').replace('.md', ''), i)
        tmp_path = os.path.join(TMP, name)
        open(tmp_path, 'wb').write(raw)

        env = dict(os.environ)
        env['PYTHONIOENCODING'] = 'utf-8'
        p = subprocess.run([sys.executable, tmp_path], capture_output=True, timeout=30, env=env)
        out = p.stdout.decode('utf-8', errors='replace')
        err = p.stderr.decode('utf-8', errors='replace')
        ok = (p.returncode == 0 and len(out.strip()) > 0)
        print('  runner%d [%s]: rc=%d stdout=%d stderr=%d %s' %
              (i, label[:24], p.returncode, len(out), len(err), 'OK' if ok else 'FAIL'))
        if not ok:
            failures.append('%s runner%d: rc=%d out=%d err=%s' %
                            (rel, i, p.returncode, len(out), err[:200]))

print()
print('TOTAL CodeRunners:', count)
print('FAILURES:', len(failures))
for f in failures:
    print('  -', f)
sys.exit(1 if failures else 0)
