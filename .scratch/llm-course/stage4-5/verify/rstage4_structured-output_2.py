# -*- coding: utf-8 -*-
print('=== 实验 4-4：上下文管理与压缩——在有限窗口里装下有效信息 ===\n')

import re

# 模拟一段很长的对话历史（每轮含角色和内容）
HISTORY = [
    ('system', '你是客服助手，回答要简洁。'),
    ('user', '我想问一下订单 1001 的发货时间'),
    ('assistant', '订单 1001 预计明天发货。'),
    ('user', '好的，那地址能改吗？'),
    ('assistant', '可以，请在后台提交地址变更。'),
    ('user', '提交后多久生效？'),
    ('assistant', '一般 2 小时内生效。'),
    ('user', '那顺便问一下，会员积分怎么算？'),
    ('assistant', '每消费 1 元积 1 分。'),
    ('user', '订单 1001 现在到哪了？'),
]

def msg_text(role, content):
    return f'[{role}] {content}'

print('--- 原始对话（按顺序拼接）---')
full = '\n'.join(msg_text(r, c) for r, c in HISTORY)
print(full)
print(f'总字符数: {len(full)}\n')

# ---- 策略1：滑动窗口，只保留最近 N 轮 ----
def sliding_window(history, n=4):
    return history[-n:]

# ---- 策略2：按关键词相关性筛选（保留与当前问题相关的历史）----
def keyword_filter(history, query, topn=3):
    keys = set(re.findall(r'\d+|[\u4e00-\u9fff]{2}', query))
    scored = []
    for i, (role, content) in enumerate(history):
        score = sum(1 for k in keys if k in content)
        scored.append((score, i, (role, content)))
    picked = sorted(scored, key=lambda x: (-x[0], -x[1]))[:topn]
    return [p[2] for p in sorted(picked, key=lambda x: x[1])]  # 按原顺序返回

# ---- 策略3：摘要压缩——把多轮合并成一句要点 ----
def summarize(history):
    # 简化版：抽取所有出现的订单号 + 关键结论词
    text = ' '.join(c for _, c in history)
    orders = sorted(set(re.findall(r'\d{3,}', text)))
    keywords = [k for k in ['发货', '改地址', '生效', '积分'] if k in text]
    return f'历史要点: 涉及订单 {",".join(orders)}；讨论过 {"、".join(keywords)}。'

query = '订单 1001 现在到哪了？'
win = sliding_window(HISTORY, 4)
kf = keyword_filter(HISTORY, query, 3)
summary = summarize(HISTORY)

print('--- 策略1：滑动窗口（最近4轮）---')
print('\n'.join(msg_text(r, c) for r, c in win))
print(f'字符数: {len(chr(10).join(msg_text(r,c) for r,c in win))}\n')

print('--- 策略2：关键词筛选（与当前问题相关）---')
print('\n'.join(msg_text(r, c) for r, c in kf))
print(f'字符数: {len(chr(10).join(msg_text(r,c) for r,c in kf))}\n')

print('--- 策略3：摘要压缩 ---')
print(summary)
print(f'字符数: {len(summary)}\n')

# ---- 对比表 ----
print('=== 三种策略对比 ===')
print(f'{"策略":<14}{"字符数":<10}{"保留系统提示":<14}{"适合场景":<20}')
print('-' * 60)
print(f'{"原始全量":<14}{len(full):<10}{"是":<14}{"窗口充足时":<20}')
print(f'{"滑动窗口":<14}{len(chr(10).join(msg_text(r,c) for r,c in win)):<10}{"否(需强制保留)":<14}{"连续对话":<20}')
print(f'{"关键词筛选":<14}{len(chr(10).join(msg_text(r,c) for r,c in kf)):<10}{"视情况":<14}{"多主题长对话":<20}')
print(f'{"摘要压缩":<14}{len(summary):<10}{"可并入":<14}{"超长历史":<20}')

print('\n=== 要点 ===')
print('1. 上下文窗口有限，全量塞入既费钱又会被无关信息干扰。')
print('2. system 提示通常必须保留；滑动窗口要小心丢掉它。')
print('3. 压缩不是删字，而是保留对当前任务有用的信息。')
