# -*- coding: utf-8 -*-
import re
files = [
    r'E:\code\project\python-study\docs\llm\stage2\index.md',
    r'E:\code\project\python-study\docs\llm\stage2\token-and-context.md',
    r'E:\code\project\python-study\docs\llm\stage3\index.md',
    r'E:\code\project\python-study\docs\llm\stage3\streaming-and-multi-provider.md',
]
expected = [
    '# 阶段2 第1课 · 大模型基础认知：Token、上下文与能力边界',
    '# 阶段2 第2课 · Token 与上下文窗口：从输入到输出的完整旅程',
    '# 阶段3 第1课 · 大模型 API 开发：从 Hello World 到多轮对话',
    '# 阶段3 第2课 · 流式输出与多模型接入',
]
for p, exp in zip(files, expected):
    t = open(p, encoding='utf-8').read()
    h1 = re.search(r'^# .+$', t, re.M).group(0)
    ok = h1 == exp
    print(('OK  ' if ok else 'BAD ') + p + ' -> ' + h1)
    if not ok:
        print('   expected: ' + exp)
