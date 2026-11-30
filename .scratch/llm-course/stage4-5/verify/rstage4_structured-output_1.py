# -*- coding: utf-8 -*-
print('=== 实验 4-3：结构化输出——JSON Schema 约束 + 提示词模板版本管理 ===\n')

import json
import hashlib

# ---- 1. 定义一份结构化输出的 Schema（用 dict 描述，等价于 JSON Schema）----
SCHEMA = {
    'title': 'Ticket',
    'type': 'object',
    'required': ['ticket_id', 'category', 'priority', 'summary'],
    'properties': {
        'ticket_id': {'type': 'string'},
        'category':  {'type': 'string', 'enum': ['退款', '物流', '质量', '其他']},
        'priority':  {'type': 'string', 'enum': ['高', '中', '低']},
        'summary':   {'type': 'string', 'maxLength': 40},
    },
}

# ---- 2. 提示词模板管理系统：按版本号存放，可追溯、可回滚 ----
class PromptRegistry:
    def __init__(self):
        self.store = {}  # name -> {version: (template, meta)}

    def register(self, name, version, template, note=''):
        digest = hashlib.md5(template.encode('utf-8')).hexdigest()[:8]
        self.store.setdefault(name, {})[version] = {
            'template': template,
            'note': note,
            'hash': digest,
        }
        print(f'  [注册] {name}@{version}  hash={digest}  说明={note}')

    def get(self, name, version):
        return self.store[name][version]['template']

    def render(self, name, version, **kwargs):
        tpl = self.get(name, version)
        for k, v in kwargs.items():
            tpl = tpl.replace('{' + k + '}', str(v))
        return tpl

    def diff_versions(self, name):
        versions = list(self.store[name].keys())
        print(f'  {name} 的版本历史: {versions}')
        for v in versions:
            info = self.store[name][v]
            print(f'    v{v}: hash={info["hash"]} 字数={len(info["template"])}')

reg = PromptRegistry()
print('--- 注册两个版本的提示词模板 ---')
reg.register('ticket_classify', '1.0',
    '请分类这封邮件：{email}，输出分类。', '初版：只有任务')
reg.register('ticket_classify', '2.0',
    '你是售后助手。读取邮件：{email}。输出 JSON，字段：ticket_id/category/priority/summary。category 限退款/物流/质量/其他。',
    '加角色+结构化约束')
print()
reg.diff_versions('ticket_classify')
print()

# ---- 3. 用 2.0 版模板渲染，并模拟模型输出 + 校验 ----
prompt = reg.render('ticket_classify', '2.0', email='订单 88231 的快递丢件了')
print('--- 渲染后的提示词 (v2.0) ---')
print(prompt)
print()

mock_output = json.dumps({
    'ticket_id': '88231', 'category': '物流', 'priority': '高', 'summary': '快递丢件，需补发或退款'
}, ensure_ascii=False)
print(f'--- 模拟模型输出 ---\n{mock_output}\n')

def validate(data, schema):
    errs = []
    for key in schema['required']:
        if key not in data:
            errs.append(f'缺字段 {key}')
    for key, rule in schema['properties'].items():
        if key in data:
            val = data[key]
            if 'enum' in rule and val not in rule['enum']:
                errs.append(f'{key} 不在枚举内: {val}')
            if 'maxLength' in rule and len(val) > rule['maxLength']:
                errs.append(f'{key} 超过最大长度')
    return errs

obj = json.loads(mock_output)
errors = validate(obj, SCHEMA)
print(f'--- Schema 校验 ---\n结果: {"通过 (OK)" if not errors else errors}')

print('\n=== 要点 ===')
print('1. Schema 把「输出长什么样」写成机器可校验的契约。')
print('2. 模板版本管理 = 可追溯 + 可回滚 + 可做 A/B 对比。')
print('3. 校验失败要触发重试或降级，而不是把脏数据放进业务。')
