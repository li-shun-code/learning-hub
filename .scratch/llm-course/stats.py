# -*- coding: utf-8 -*-
import re, os
files = [
    r'E:\code\project\python-study\docs\llm\stage2\index.md',
    r'E:\code\project\python-study\docs\llm\stage2\token-and-context.md',
    r'E:\code\project\python-study\docs\llm\stage3\index.md',
    r'E:\code\project\python-study\docs\llm\stage3\streaming-and-multi-provider.md',
]
for p in files:
    t = open(p, encoding='utf-8').read()
    h1 = re.search(r'^# .+$', t, re.M).group(0)
    cjk = len(re.findall(r'[\u4e00-\u9fff]', t))
    runners = len(re.findall(r'<CodeRunner ', t))
    tips = len(re.findall(r'::: tip', t))
    warns = len(re.findall(r'::: warning', t))
    details = len(re.findall(r'<details>', t))
    print('%-42s CJK=%d runners=%d tip=%d warning=%d details=%d' % (
        os.path.basename(os.path.dirname(p)) + '/' + os.path.basename(p),
        cjk, runners, tips, warns, details))
    print('   H1:', h1)
