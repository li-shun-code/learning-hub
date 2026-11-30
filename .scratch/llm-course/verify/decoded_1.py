# -*- coding: utf-8 -*-
# 实验 2-1：从字符到 token —— 一个迷你分词器，理解 BPE 合并思想
VOCAB = {
    '<unk>': 0, '<pad>': 1,
    '我': 10, '们': 11, '爱': 12, '学': 13, '习': 14, '大': 15, '模': 16, '型': 17,
    '学习': 20, '大模型': 21, '我们': 22,
    'Hello': 30, ' world': 31, '!': 32, 'Hello world': 33,
}

def tokenize_greedy(text):
    """最长匹配优先：从左到右找词表里能匹配的最长片段"""
    tokens = []
    i = 0
    while i < len(text):
        matched = None
        for end in range(len(text), i, -1):
            piece = text[i:end]
            if piece in VOCAB:
                matched = piece
                break
        if matched:
            tokens.append(matched)
            i += len(matched)
        else:
            tokens.append('<unk>')
            i += 1
    return tokens

print('=== 词表里的“合并词” vs 单字符 ===')
for s in ['我们学习大模型', 'Hello world!', '大模型学习']:
    toks = tokenize_greedy(s)
    ids = [VOCAB.get(t, 0) for t in toks]
    print(f'原文: {s}')
    print(f'  token 数: {len(toks)}  序列: {toks}')
    print(f'  token id: {ids}')
    print(f'  还原: {"".join(toks).replace("<unk>", "?")}')
    print()

print('=== 模拟 BPE：统计相邻字符对，合并最高频的一对 ===')
corpus = ['我们学习大模型', '大模型', '大模型学习']
pairs = {}
for s in corpus:
    chars = list(s)
    for a, b in zip(chars, chars[1:]):
        pairs[(a, b)] = pairs.get((a, b), 0) + 1
print('相邻字符对频率:', dict(pairs))
best = max(pairs, key=pairs.get)
merged = ''.join(best)
print(f'最高频 pair: {best} -> 合并为新 token "{merged}"')
for s in corpus:
    print(f'  {s}  ->  {s.replace(merged, "[" + merged + "]")}')
