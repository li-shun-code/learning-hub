# -*- coding: utf-8 -*-
import io, re
BASE = r'E:\code\project\python-study\.scratch\llm-course\stage4-5'
s = io.open(BASE + '\\expand.py', encoding='utf-8').read()
for i in range(1, 5):
    m = re.search(r"exp%d = r'''(.*?)'''" % i, s, re.S)
    assert m, i
    out = BASE + '\\exp_a%d.txt' % i
    io.open(out, 'w', encoding='utf-8').write(m.group(1))
    print(out, 'chars=', len(m.group(1)))
