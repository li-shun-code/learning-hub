# -*- coding: utf-8 -*-
"""Diagnose just the 3-2 f-string repair without importing the main script."""
import importlib.util
spec = importlib.util.spec_from_file_location('r', r'E:\code\project\python-study\scripts\repair-coderunner.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
f = r'E:\code\project\python-study\docs\network\lessons\03.md'
text = open(f, encoding='utf-8').read()
for start, end, label, raw in m.extract(text):
    if '3-2' in label:
        fixed = m.repair_source(raw, label)
        for i, line in enumerate(fixed.split('\n')[:12], 1):
            print(i, repr(line))
        break
