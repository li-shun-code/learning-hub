# -*- coding: utf-8 -*-
# 实验 2-4：上下文窗口预算管理（计数、截断、滑动窗口）
MAX_CTX = 20  # 假设模型上下文窗口只有 20 token

def count(text):
    # 简化计数：非空白字符按 1 token 估算
    return sum(1 for ch in text if not ch.isspace())

conversation = [
    ('system', '你是一个助手'),
    ('user', '第一句话'),
    ('assistant', '收到第一句'),
    ('user', '第二句话'),
    ('assistant', '收到第二句'),
    ('user', '第三句话'),
]

def build_window(msgs, max_ctx):
    total = sum(count(c) for _, c in msgs)
    kept = list(msgs)
    while kept and total > max_ctx:
        if len(kept) > 1:
            removed = kept.pop(1)  # 保留 system，丢掉最早的一轮
            total -= count(removed[1])
        else:
            break
    return kept, total

print(f'上下文窗口上限: {MAX_CTX} token')
print('=== 原始消息 ===')
for role, content in conversation:
    print(f'  [{role}] ({count(content)} tok) {content}')
print('  原始总 token:', sum(count(c) for _, c in conversation))

kept, total = build_window(conversation, MAX_CTX)
print()
print('=== 截断后送入模型的消息 ===')
for role, content in kept:
    print(f'  [{role}] ({count(content)} tok) {content}')
print(f'  实际送入 token: {total}  (预算 {MAX_CTX})')
