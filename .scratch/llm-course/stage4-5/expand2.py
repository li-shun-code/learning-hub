# -*- coding: utf-8 -*-
# 把 4 段扩充文本插入到 gen_docs.py；用带上下文的唯一锚点定位。
import io

P = r'E:\code\project\python-study\.scratch\llm-course\stage4-5\gen_docs.py'
src = io.open(P, encoding='utf-8').read()

PART = 'E:/code/project/python-study/.scratch/llm-course/stage4-5/'
exp1 = io.open(PART + 'exp_a1.txt', encoding='utf-8').read()
exp2 = io.open(PART + 'exp_a2.txt', encoding='utf-8').read()
exp3 = io.open(PART + 'exp_a3.txt', encoding='utf-8').read()
exp4 = io.open(PART + 'exp_a4.txt', encoding='utf-8').read()

anchors = [
    ('\n## 7. 把四层结构串成一条流水线\n', exp1),
    ('\n## 6. 把结构化输出与上下文串起来\n', exp2),
    ('\n## 7. 本课小结与自检\n\n你现在应该能回答：\n\n1. RAG 解决模型的哪两个先天局限？', exp3),
    ('\n## 8. 本课小结与自检\n\n你现在应该能回答：\n\n1. TF-IDF 和 Embedding 向量有什么区别？', exp4),
]

for anchor, expansion in anchors:
    count = src.count(anchor)
    assert count == 1, 'anchor count=%d for %r' % (count, anchor[:40])
    src = src.replace(anchor, '\n' + expansion + anchor, 1)

io.open(P, 'w', encoding='utf-8').write(src)
print('expanded, new length=', len(src))
