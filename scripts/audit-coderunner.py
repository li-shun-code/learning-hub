# -*- coding: utf-8 -*-
"""Audit current CodeRunner code attributes: reconstruct literal \n and compile."""
import glob, re, os, sys

files = sorted(glob.glob(r'E:\code\project\python-study\docs\network\lessons\*.md'))
total = ok = 0
for f in files:
    text = open(f, encoding='utf-8').read()
    pos = 0
    while True:
        start = text.find('<CodeRunner', pos)
        if start < 0:
            break
        code_start = text.find(' code="', start)
        tag_end = text.find('/>', start)
        if code_start < 0 or tag_end < code_start:
            print(os.path.basename(f), 'MALFORMED TAG'); pos = start + 11; continue
        val_start = code_start + 7
        # The code attribute ends at the last quote before the standalone '/>'
        # (component tags here are exactly: label="..." code="..." />)
        close = tag_end
        while close > val_start and text[close - 1] in ' \t\r\n':
            close -= 1
        if close <= val_start or text[close - 1] != '"':
            print(os.path.basename(f), 'NO CLOSING QUOTE'); pos = start + 11; continue
        end_quote = close - 1
        raw = text[val_start:end_quote]
        src = raw.replace('\\n', '\n')
        idx = src.count('\n') + 1
        total += 1
        lm = re.search(r'\blabel="(.*?)"', text[start:code_start])
        label = lm.group(1) if lm else '?'
        try:
            compile(src, '<string>', 'exec')
            print(f'OK   {os.path.basename(f)}:{idx} {label[:34]}')
            ok += 1
        except SyntaxError as e:
            print(f'FAIL {os.path.basename(f)}:{idx} {label[:34]} line={e.lineno} msg={e.msg}')
            lines = src.split('\n')
            ln = e.lineno or 1
            for k in range(max(0, ln - 2), min(len(lines), ln + 1)):
                print(f'    {k + 1:3d}| {lines[k]}')
        pos = tag_end + 2
print(f'TOTAL={total} COMPILE_OK={ok} FAIL={total - ok}')
