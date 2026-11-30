# -*- coding: utf-8 -*-
"""Verify the delivered lesson files: extract every CodeRunner base64 attribute,
decode it as UTF-8, run it with Python 3, and require rc=0 with non-empty stdout.
"""
import base64, glob, os, re, subprocess, sys

DIR = r'E:\code\project\python-study\docs\network\lessons'
files = sorted(glob.glob(os.path.join(DIR, '*.md')))
assert len(files) == 12, files

ATTR_RE = re.compile(
    r'<CodeRunner\b(?=[^>]*\bencoded="true")(?=[^>]*\bcode="([^"]+)")[^>]*?/>',
    re.S,
)

total = ok = 0
for path in files:
    text = open(path, encoding='utf-8').read()
    codes = ATTR_RE.findall(text)
    # Also assert every CodeRunner is encoded (no tag left behind).
    all_tags = text.count('<CodeRunner')
    if len(codes) != all_tags:
        print('MISSING encoded/code:', os.path.basename(path), all_tags, len(codes))
        sys.exit(1)
    for i, value in enumerate(codes, 1):
        total += 1
        try:
            src = base64.b64decode(value, validate=True).decode('utf-8')
        except Exception as exc:
            print('DECODE FAIL', os.path.basename(path), i, exc)
            sys.exit(1)
        try:
            r = subprocess.run(
                [sys.executable, '-c', src],
                capture_output=True, text=True, timeout=30,
                encoding='utf-8', errors='replace',
            )
        except subprocess.TimeoutExpired:
            print('TIMEOUT', os.path.basename(path), i)
            sys.exit(1)
        if r.returncode != 0 or not r.stdout.strip():
            print('RUN FAIL', os.path.basename(path), i, 'rc=', r.returncode,
                  'stderr=', r.stderr[-500:])
            sys.exit(1)
        ok += 1
        first = r.stdout.strip().splitlines()[0] if r.stdout.strip() else ''
        print(f'OK {os.path.basename(path)} #{i}: {first[:64]}')

print(f'RESULT files={len(files)} codeRunners={total} passed={ok} failed={total - ok}')
