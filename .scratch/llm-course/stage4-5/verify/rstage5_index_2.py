# -*- coding: utf-8 -*-
print('=== 实验 5-1：纯 Python 文本切块 + TF-IDF + 余弦相似度检索 ===\n')

import re
from collections import Counter
import math

# 模拟原始文档（含脏数据：多余空白、页眉页码、重复符号）
RAW = '''
  【产品手册·第1页】  向量数据库使用指南
   向量数据库 用于 存储 高维 向量 ，支持 相似度 检索 。

  【产品手册·第2页】
   相似度 检索 常用 余弦相似度 。RAG 系统 先 检索 再 生成 。
   余弦相似度 计算 两个 向量 的 夹角 。

  【第3页】 页脚：内部资料
''' * 1

def clean(text):
    text = re.sub(r'【[^】]*第\d+页[^】]*】', '', text)  # 去页眉
    text = re.sub(r'页脚[:：].*', '', text)              # 去页脚
    text = re.sub(r'\s+', ' ', text).strip()             # 合并空白
    return text

CLEAN = clean(RAW)
print('--- 清洗后文本 ---')
print(CLEAN[:160], '...\n')

# ---- 1. 切块：按句子切，带重叠（overlap）----
def split_sentences(text):
    return [s.strip() for s in re.split(r'[。！？\n]', text) if s.strip()]

def chunk(text, size=2, overlap=1):
    sents = split_sentences(text)
    chunks = []
    i = 0
    while i < len(sents):
        part = sents[i:i + size]
        chunks.append(' '.join(part))
        if i + size >= len(sents):
            break
        i += size - overlap
    return chunks

CHUNKS = chunk(CLEAN, size=2, overlap=1)
print('--- 切块结果（size=2, overlap=1）---')
for i, c in enumerate(CHUNKS):
    print(f'  [{i}] {c}')
print()

# ---- 2. TF-IDF 向量化 ----
def tokenize(text):
    # 中文按 2-gram 切分，英文/数字按单词；纯标准库
    tokens = []
    for seg in re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z0-9]+', text):
        if '\u4e00' <= seg[0] <= '\u9fff':
            tokens += [seg[i:i+2] for i in range(len(seg)-1)] or [seg]
        else:
            tokens.append(seg.lower())
    return tokens

DOCS = [tokenize(c) for c in CHUNKS]
df = Counter()
for d in DOCS:
    df.update(set(d))
N = len(DOCS)

def tfidf(tokens):
    tf = Counter(tokens)
    vec = {}
    for t, cnt in tf.items():
        idf = math.log((N + 1) / (df.get(t, 0) + 1)) + 1
        vec[t] = (1 + math.log(cnt)) * idf
    return vec

VECs = [tfidf(d) for d in DOCS]

def cosine(a, b):
    common = set(a) & set(b)
    num = sum(a[t] * b[t] for t in common)
    da = math.sqrt(sum(v*v for v in a.values()))
    db = math.sqrt(sum(v*v for v in b.values()))
    return num / (da * db) if da and db else 0.0

# ---- 3. 检索 ----
QUERY = '什么是余弦相似度'
qv = tfidf(tokenize(QUERY))
scores = [(i, cosine(qv, v)) for i, v in enumerate(VECs)]
scores.sort(key=lambda x: -x[1])
print(f'--- 查询: {QUERY} ---')
for i, s in scores:
    print(f'  相似度={s:.4f}  块[{i}]: {CHUNKS[i][:50]}')

print()
print('=== 要点 ===')
print('1. 清洗去掉页眉页脚和多余空白，避免噪声进入向量。')
print('2. 切块用重叠窗口，防止语义被切断。')
print('3. TF-IDF + 余弦相似度是理解 Embedding 检索的最小可运行模型。')
