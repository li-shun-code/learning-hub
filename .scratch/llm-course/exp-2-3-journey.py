# -*- coding: utf-8 -*-
# 实验 2-3：一次推理的完整旅程（输入文本 -> token -> 模型 -> token -> 输出文本）
VOCAB = {
    '<pad>': 0, '<bos>': 1, '<eos>': 2,
    '你': 3, '好': 4, '，': 5, '我': 6, '是': 7, '助': 8, '手': 9, '。': 10, 'AI': 11,
}
ID2TOK = {v: k for k, v in VOCAB.items()}

def encode(text):
    ids = []
    i = 0
    while i < len(text):
        for end in range(len(text), i, -1):
            piece = text[i:end]
            if piece in VOCAB:
                ids.append(VOCAB[piece])
                i = end
                break
        else:
            i += 1
    return ids

def decode(ids):
    return ''.join(ID2TOK.get(i, '?') for i in ids if i not in (1, 2))

def fake_model(prompt_ids, max_new=8):
    # 玩具模型：规则式回复“我是助手。”，演示输出同样是 token 序列
    reply = [6, 7, 8, 9, 10]
    return reply[:max_new]

prompt = '你好，AI'
pids = encode(prompt)
print('步骤1 输入文本        :', prompt)
print('步骤2 编码 token id   :', pids, '共', len(pids), '个 token')
print('步骤3 加特殊 token    :', [1] + pids + [2])
rids = fake_model(pids)
print('步骤4 输出 token id   :', rids)
print('步骤5 解码输出文本    :', decode(rids))
print('步骤6 本次推理 token 账本:')
print(f'   输入 {len(pids)} + 输出 {len(rids)} = 合计 {len(pids) + len(rids)} token')
