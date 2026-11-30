# -*- coding: utf-8 -*-
import re, os
BASE = 'E:/code/project/python-study/docs/llm'
files = [
    BASE + '/stage4/index.md',
    BASE + '/stage4/structured-output.md',
    BASE + '/stage5/index.md',
    BASE + '/stage5/embeddings-and-retrieval.md',
]
for p in files:
    t = open(p, encoding='utf-8').read()
    t2 = re.sub(r'code="[A-Za-z0-9+/=]+"', 'code=""', t)
    han = len(re.findall(r'[\u4e00-\u9fff]', t2))
    print(os.path.basename(os.path.dirname(p)) + '/' + os.path.basename(p),
          'han=', han, 'in_range=', 4000 <= han <= 6500)
