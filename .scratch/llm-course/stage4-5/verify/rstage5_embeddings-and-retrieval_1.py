# -*- coding: utf-8 -*-
print('=== 实验 5-4：Embedding 概念与重排序的定量对比 ===\n')

import math
import re
from collections import Counter

# 说明：真实 Embedding 是神经网络生成的稠密向量；这里用「字符 2-gram 分布向量」
# 来模拟高维向量，目的不是精度，而是让你看懂「向量 → 相似度 → 排序」的机制。

DOCS = {
    'A': '猫是一种_common宠物，喜欢抓老鼠。',
    'B': '小狗是人类的好朋友，忠诚又活泼。',
    'C': '猫咪喜欢晒太阳和玩毛线球。',
    'D': '量子计算的原理基于叠加态和纠缠。',
}

def embed(text):
    # 把文本转成 2-gram 的「伪向量」（稀疏字典形式）
    clean = re.sub(r'[^\u4e00-\u9fff]', '', text)
    vec = Counter()
    for i in range(len(clean) - 1):
        vec[clean[i:i+2]] += 1
    # 模拟归一化（真实 embedding 通常做 L2 归一化）
    norm = math.sqrt(sum(v*v for v in vec.values())) or 1
    return {k: v/norm for k, v in vec.items()}

VECS = {k: embed(v) for k, v in DOCS.items()}

def cosine(a, b):
    return sum(a.get(t, 0) * b.get(t, 0) for t in set(a) | set(b))

query = '猫咪宠物'
qvec = embed(query)

print(f'--- 查询: "{query}" ---')
print('Embedding 相似度（模拟稠密向量 cosine）:')
ranked = sorted(((cosine(qvec, v), k) for k, v in VECS.items()), reverse=True)
for score, k in ranked:
    print(f'  {k}: {score:.4f} | {DOCS[k]}')

print('\n--- 重排序 Rerank 模拟 ---')
print('召回 top-2 后，用更精细的信号（关键词精确命中 + 长度惩罚）重排:')

def rerank(q, doc):
    exact = len(set(re.findall(r'[\u4e00-\u9fff]{2}', q)) & set(re.findall(r'[\u4e00-\u9fff]{2}', doc)))
    base = cosine(embed(q), embed(doc))
    length_penalty = 1.0 / (1 + abs(len(doc) - len(q)) / 100)
    return base + 0.3 * exact * length_penalty

candidates = [k for _, k in ranked[:2]]
for k in sorted(candidates, key=lambda x: -rerank(query, DOCS[x])):
    print(f'  {k}: rerank={rerank(query, DOCS[k]):.4f} | {DOCS[k]}')

print('\n=== 为什么需要重排序？ ===')
print('Embedding 召回快但粗（语义相似 ≠ 答案相关）；Rerank 精但慢，')
print('所以它只处理 top-N 候选——这是「召回 + 精排」的经典两段式架构。')
print('\n=== 评估指标速览 ===')
print(f'{"指标":<14}{"含义":<36}')
print('-' * 52)
print(f'{"Recall@K":<14}{"前K条中命中相关文档的比例":<36}')
print(f'{"MRR":<14}{"第一个相关结果排名的倒数均值":<36}')
print(f'{"NDCG":<14}{"考虑相关度分级与位置的排序质量":<36}')
print(f'{"Faithfulness":<14}{"答案是否忠实于检索到的上下文":<36}')
