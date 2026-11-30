# -*- coding: utf-8 -*-
import json

print('=== 实验 4-2：Few-shot + 思维链 + JSON 校验模拟 ===\n')

# 一个极简的模板渲染器：把 {{变量}} 替换为实际值，等价于真实项目里的 prompt 模板
def render(template, **kwargs):
    for key, value in kwargs.items():
        template = template.replace('{{' + key + '}}', str(value))
    return template

# ---- 1. few-shot 模板：用示例教会模型「输入 → 输出」的映射 ----
FEWSHOT = '''你是数学应用题助手。严格按照示例格式回答，只输出 JSON。

示例1
问：小明有 3 个苹果，又买了 2 个，一共几个？
答：{{"steps":["原有3个","买了2个","3+2=5"],"answer":5}}

示例2
问：一本书 12 元，打八折后多少元？
答：{{"steps":["原价12元","八折=0.8","12*0.8=9.6"],"answer":9.6}}

问：{{question}}
答：'''

# 本地 mock：根据关键词构造带推理步骤的输出（模拟 CoT 先写 steps 再给 answer）
def mock_llm(prompt):
    q = prompt.split('问：')[-1].split('答：')[0]
    if '苹果' in q and '买' in q:
        steps, ans = ['原有3个', '又买2个', '3+2=5'], 5
    elif '打折' in q or '折' in q:
        steps, ans = ['原价若干', '折扣换算', '按乘法计算'], '见步骤'
    else:
        steps, ans = ['识别数量', '执行运算', '得出结果'], 0
    return json.dumps({'steps': steps, 'answer': ans}, ensure_ascii=False)

QUESTIONS = ['小明有 3 个苹果，又买了 2 个，一共几个？', '一支笔 5 元，买 4 支共多少元？']
print('--- Few-shot + CoT 输出 ---')
for q in QUESTIONS:
    prompt = render(FEWSHOT, question=q)
    print(f'问: {q}')
    print(f'答: {mock_llm(prompt)}')
    print(f'提示词字符数: {len(prompt)}')
    print()

# ---- 2. JSON Schema 校验模拟：手写最小校验器，不依赖 jsonschema ----
SCHEMA = {
    'type': 'object',
    'required': ['steps', 'answer'],
    'properties': {
        'steps': {'type': 'array', 'minItems': 1},
        'answer': {'type': ['integer', 'number']},
    },
}

def validate(data, schema):
    errors = []
    if schema['type'] == 'object':
        if not isinstance(data, dict):
            return ['顶层必须是对象']
        for key in schema.get('required', []):
            if key not in data:
                errors.append(f'缺少必填字段: {key}')
        for key, rule in schema.get('properties', {}).items():
            if key in data:
                val = data[key]
                if rule['type'] == 'array':
                    if not isinstance(val, list):
                        errors.append(f'{key} 必须是数组')
                    elif len(val) < rule.get('minItems', 0):
                        errors.append(f'{key} 至少 {rule["minItems"]} 项')
                else:
                    types = rule['type'] if isinstance(rule['type'], list) else [rule['type']]
                    if not any((t == 'number' and isinstance(val, (int, float))) or
                               (t == 'integer' and isinstance(val, int)) for t in types):
                        errors.append(f'{key} 类型不符: {type(val).__name__}')
    return errors

print('--- JSON Schema 校验模拟 ---')
cases = [
    ('合法输出', {'steps': ['算一下'], 'answer': 20}),
    ('缺 answer', {'steps': ['算一下']}),
    ('steps 为空', {'steps': [], 'answer': 20}),
    ('answer 是字符串', {'steps': ['算一下'], 'answer': '20'}),
]
for label, obj in cases:
    errs = validate(obj, SCHEMA)
    print(f'  {label:<16} -> {"通过" if not errs else "失败: " + "; ".join(errs)}')

print()
print('=== 要点 ===')
print('1. few-shot 用示例定义格式，比自然语言描述约束更稳。')
print('2. CoT 让模型先输出 steps 再输出 answer，复杂推理更准。')
print('3. Schema 校验是程序侧的“守门员”，模型输出必须先过校验再进业务。')
