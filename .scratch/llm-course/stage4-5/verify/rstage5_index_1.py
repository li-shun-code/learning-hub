# -*- coding: utf-8 -*-
print('=== 实验 5-3：RAG 端到端流程模拟——从文档到带引用的答案 ===\n')

import re
from collections import Counter
import math

# 模拟知识库：3 篇分片文档
KB = {
    'doc1#p0': '公司差旅报销标准：一线城市住宿每晚上限 500 元，其他城市 350 元。',
    'doc1#p1': '交通费：高铁二等座全额报销，一等座需主管审批。机票经济舱全额报销。',
    'doc2#p0': '报销流程：员工在月末提交报销单，附上发票，部门经理审批后财务打款。',
    'doc2#p1': '打款周期：审批通过后 5 个工作日内到账。',
    'doc3#p0': '常见问题：发票遗失需提供电子版或说明。紧急出差可先行借款。',
}

def tokenize(text):
    return [w.lower() for w in re.findall(r'[a-zA-Z0-9]+|[\u4e00-\u9fff]{2}', text)]

def build_index(kb):
    dfs = Counter()
    tok = {}
    for k, v in kb.items():
        tok[k] = tokenize(v)
        dfs.update(set(tok[k]))
    return tok, dfs

TOK, DFS = build_index(KB)
N = len(KB)

def vec(tokens):
    tf = Counter(tokens)
    return {t: (1 + math.log(c)) * (math.log((N+1)/(DFS.get(t,0)+1)) + 1) for t, c in tf.items()}

def cos(a, b):
    common = set(a) & set(b)
    num = sum(a[t]*b[t] for t in common)
    da = math.sqrt(sum(v*v for v in a.values()))
    db = math.sqrt(sum(v*v for v in b.values()))
    return num/(da*db) if da and db else 0.0

# RAG 五步流程
query = '一线城市住宿每晚最多报多少？'
print(f'用户问题: {query}\n')

print('步骤1 [索引] 文档已切块并建立 TF-IDF 向量库')
print(f'  索引分片数: {N}')

qv = vec(tokenize(query))
ranked = sorted(((cos(qv, vec(t)), k) for k, t in TOK.items()), reverse=True)
top3 = ranked[:3]
print('\n步骤2 [检索] 召回最相关的 3 个分片')
for score, k in top3:
    print(f'  {score:.4f}  {k}: {KB[k][:36]}')

context = '\n'.join(f'[{k}] {KB[k]}' for _, k in top3)
print('\n步骤3 [增强] 拼装上下文（供模型阅读）')
print('  ' + context[:160].replace('\n', '\n  ') + ' ...')

# 模拟模型基于上下文作答（模板抽取答案）
def mock_generate(q, ctx):
    if '住宿' in ctx and '一线城市' in ctx:
        return '一线城市住宿每晚上限 500 元。[来源: doc1#p0]'
    return '根据资料未找到明确答案。'

answer = mock_generate(query, context)
print('\n步骤4 [生成] 模型基于上下文输出答案')
print(f'  {answer}')

print('\n步骤5 [溯源] 答案标注来源分片，可点击回查原文')
ref = re.search(r'\[来源: ([^\]]+)\]', answer)
print(f'  引用分片: {ref.group(1) if ref else "无"}')
print(f'  原文: {KB.get(ref.group(1), "N/A")}')

print('\n=== 要点 ===')
print('RAG = 索引 → 检索 → 增强 → 生成 → 溯源。模型的知识来自外部文档，而非参数记忆。')
