# -*- coding: utf-8 -*-
print('=== 实验 5-2：混合检索 + 重排序 + 引用溯源 + 评估指标 ===\n')

import math
import re
from collections import Counter

DOCS = {
    'D1': 'RAG 先检索再生成，能减少模型幻觉。',
    'D2': '余弦相似度用向量夹角衡量文本相关性。',
    'D3': '重排序 Rerank 用更精细的模型对候选文档重新打分。',
    'D4': '向量检索适合语义匹配，关键词检索适合精确匹配。',
    'D5': '引用溯源要求在答案中标注来源文档编号。',
}
QUERY = 'RAG 检索如何减少幻觉'

# ---- 1. 词法检索（BM25 简化版：词频 + 逆文档频率）----
def tokenize(text):
    return [w.lower() for w in re.findall(r'[a-zA-Z]{2,}|[\u4e00-\u9fff]{2}', text)]

def lexical_score(query, doc):
    q = tokenize(query)
    d = tokenize(doc)
    tf = Counter(d)
    score = 0.0
    for t in set(q):
        if t in tf:
            score += (1 + math.log(tf[t]))  # 简化的词频贡献
    return score / (len(d) ** 0.5) if d else 0.0

# ---- 2. 语义检索（用字符集合模拟向量相似度）----
def semantic_score(query, doc):
    a, b = set(tokenize(query)), set(tokenize(doc))
    common = a & b
    return len(common) / (math.sqrt(len(a) * len(b)) + 1e-9)

# ---- 3. 混合检索：加权融合 ----
print('--- 混合检索打分 (0.5*词法 + 0.5*语义) ---')
hybrid = []
for doc_id, text in DOCS.items():
    lx = lexical_score(QUERY, text)
    sm = semantic_score(QUERY, text)
    mix = 0.5 * lx + 0.5 * sm
    hybrid.append((doc_id, lx, sm, mix))

for did, lx, sm, mix in sorted(hybrid, key=lambda x: -x[3]):
    print(f'  {did}: 词法={lx:.3f} 语义={sm:.3f} 混合={mix:.3f}  | {DOCS[did][:24]}')

# 取 top-3 候选
candidates = [x[0] for x in sorted(hybrid, key=lambda x: -x[3])[:3]]
print(f'  候选集: {candidates}')

# ---- 4. 重排序 Rerank：用「查询词覆盖率 + 关键词位置」精细打分 ----
def rerank_score(query, doc):
    q_terms = set(tokenize(query))
    d_terms = set(tokenize(doc))
    coverage = len(q_terms & d_terms) / (len(q_terms) + 1e-9)
    # 命中词出现在文档前 20 字内的加分（位置权重）
    early = sum(1 for w in q_terms if w in doc[:20]) / (len(q_terms) + 1e-9)
    return 0.7 * coverage + 0.3 * early

reranked = sorted(candidates, key=lambda d: -rerank_score(QUERY, DOCS[d]))
print('\n--- 重排序后 ---')
for did in reranked:
    print(f'  {did}: rerank分={rerank_score(QUERY, DOCS[did]):.3f} | {DOCS[did]}')

# ---- 5. 生成带引用溯源的答案 ----
TOP1 = reranked[0]
answer = f'RAG 通过先检索相关文档再让模型生成，从而减少幻觉。[来源: {TOP1}]'
print(f'\n--- 带引用的答案 ---\n{answer}')

# ---- 6. 评估指标 ----
print('\n--- 检索评估指标 ---')
RELEVANT = {'D1', 'D5'}          # 人工标注的相关文档
retrieved_top3 = set(candidates)
hit = len(retrieved_top3 & RELEVANT)
precision = hit / len(retrieved_top3)
recall = hit / len(RELEVANT)
mrr = 0.0
ranked_all = [x[0] for x in sorted(hybrid, key=lambda x: -x[3])]
for rank, did in enumerate(ranked_all, 1):
    if did in RELEVANT:
        mrr = 1.0 / rank
        break
print(f'  人工标注相关文档: {RELEVANT}')
print(f'  Precision@3 = {precision:.3f}  ({hit}/{len(retrieved_top3)})')
print(f'  Recall@3    = {recall:.3f}  ({hit}/{len(RELEVANT)})')
print(f'  MRR         = {mrr:.3f}  (第一个相关结果排第 {1/mrr if mrr else 0:.0f} 位)')

print()
print('=== 要点 ===')
print('1. 混合检索 = 词法（精确）+ 语义（模糊），互补短板。')
print('2. Rerank 在召回之后精排，把最相关的放到最前面。')
print('3. 引用溯源让答案可核查；Precision/Recall/MRR 量化检索质量。')
