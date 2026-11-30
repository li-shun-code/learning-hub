# -*- coding: utf-8 -*-
import json

print('=== 实验 4-1：同一个需求，两种提示词，两种结果 ===\n')

TASK = '把用户的售后邮件分类，并给出优先级'

bad_prompt = '帮我处理这封邮件：{email}'

good_prompt = '''# 角色
你是一名电商售后工单分类助手。

# 任务
对邮件做分类，并判断处理优先级。

# 约束
- 只输出一个 JSON 对象，不要任何解释文字。
- 字段固定为 category / priority / reason 三个。
- category 只能是：退款、物流、质量、咨询、其他。
- priority 只能是：高、中、低。
- reason 不超过 30 个汉字。

# 示例
输入：收到的杯子是碎的，我要退货
输出：{{"category":"质量","priority":"高","reason":"商品破损需退换"}}

# 输入
{email}'''

EMAILS = [
    '快递显示签收但我没收到， Order 88231',
    '这个东西太一般了，随便吧',
    '刚收到的键盘有个键按不下去，怎么换？',
]

def mock_llm(prompt):
    # 本地模拟模型：只遵守「结构化约束」的提示词才产出可解析 JSON
    if '只输出一个 JSON 对象' in prompt and '# 示例' in prompt:
        if '签收' in prompt and '没收到' in prompt:
            cat, pri, reason = '物流', '高', '疑似虚假签收'
        elif '按不下去' in prompt or '键' in prompt:
            cat, pri, reason = '质量', '中', '按键失灵申请换货'
        else:
            cat, pri, reason = '咨询', '低', '需要进一步确认'
        return json.dumps({'category': cat, 'priority': pri, 'reason': reason}, ensure_ascii=False)
    # 弱提示词：模型自由发挥，返回自然语言
    return '这看起来是个物流问题，应该挺紧急的吧，建议尽快处理一下。'

for i, email in enumerate(EMAILS, 1):
    print(f'--- 邮件 {i}: {email} ---')
    weak = mock_llm(bad_prompt.format(email=email))
    strong = mock_llm(good_prompt.format(email=email))
    print(f'  弱提示词输出: {weak}')
    try:
        obj = json.loads(strong)
        ok = set(obj.keys()) == {'category', 'priority', 'reason'}
        print(f'  强提示词输出: {strong}')
        print(f'  JSON 可解析: 是 | 字段正确: {"是" if ok else "否"}')
    except json.JSONDecodeError:
        print(f'  强提示词输出: {strong}')
        print('  JSON 可解析: 否')
    print()

print('=== 结构对比 ===')
print(f'{"维度":<12}{"弱提示词":<26}{"强提示词":<26}')
print('-' * 66)
rows = [
    ('角色设定', '无', '电商售后分类助手'),
    ('任务描述', '模糊的“处理”', '分类 + 优先级'),
    ('输出约束', '无', 'JSON / 固定字段 / 枚举'),
    ('示例', '无', '1 个 few-shot'),
    ('可解析性', '需人工阅读', '程序可直接 json.loads'),
]
for a, b, c in rows:
    print(f'{a:<12}{b:<26}{c:<26}')
