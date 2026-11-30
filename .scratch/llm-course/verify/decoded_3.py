# -*- coding: utf-8 -*-
# 实验 2-2：temperature 与 top_p 如何改变下一个 token 的概率分布
import math
import random

LOGITS = {'苹果': 2.0, '香蕉': 1.5, '橙子': 1.0, '西瓜': 0.5, '榴莲': 0.0, '梨': -0.5}

def softmax(logits, temperature=1.0):
    scaled = {k: v / temperature for k, v in logits.items()}
    m = max(scaled.values())
    exps = {k: math.exp(v - m) for k, v in scaled.items()}
    total = sum(exps.values())
    return {k: v / total for k, v in exps.items()}

def top_p_filter(probs, p):
    ordered = sorted(probs.items(), key=lambda x: -x[1])
    cum, kept = 0.0, {}
    for k, v in ordered:
        kept[k] = v
        cum += v
        if cum >= p:
            break
    total = sum(kept.values())
    return {k: v / total for k, v in kept.items()}

def sample(probs, seed):
    r = random.Random(seed)
    x, cum = r.random(), 0.0
    for k, v in probs.items():
        cum += v
        if x <= cum:
            return k
    return list(probs)[-1]

for temp in [1.0, 0.5, 0.1]:
    probs = softmax(LOGITS, temp)
    print(f'=== temperature = {temp} ===')
    for k, v in sorted(probs.items(), key=lambda x: -x[1]):
        print(f'  {k}: {v:.3f}')
    print('  5 次采样:', [sample(probs, s) for s in range(5)])
    print()

base = softmax(LOGITS, 1.0)
for p in [1.0, 0.6, 0.3]:
    filtered = top_p_filter(base, p)
    shown = {k: round(v, 3) for k, v in filtered.items()}
    print(f'top_p = {p} 保留 {len(filtered)} 个候选: {shown}')
