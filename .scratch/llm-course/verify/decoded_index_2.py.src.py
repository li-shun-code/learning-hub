# -*- coding: utf-8 -*-
# 实验 3-2：多轮对话的 messages 维护（不用网络，手工模拟助手回答）
def chat(messages, user_text, max_turns=4):
    messages.append({'role': 'user', 'content': user_text})
    reply = f'（模拟回答）我收到了：{user_text}'
    messages.append({'role': 'assistant', 'content': reply})
    # 保留 system + 最近 max_turns 条，模拟上下文预算
    system = [m for m in messages if m['role'] == 'system']
    recent = [m for m in messages if m['role'] != 'system'][-max_turns:]
    return system + recent

messages = [{'role': 'system', 'content': '你是一个耐心的老师'}]
print('=== 多轮对话演示 ===')
turns = ['什么是 token？', '那它和字有什么区别？', '举个例子', '再简单一点']
for i, q in enumerate(turns, 1):
    messages = chat(messages, q)
    print(f'\n--- 第 {i} 轮后，messages 共 {len(messages)} 条 ---')
    for m in messages:
        print(f"  [{m['role']}] {m['content']}")
