# -*- coding: utf-8 -*-
# 实验 3-6：多 provider 适配层（统一接口，屏蔽不同厂商差异）
class Provider:
    def __init__(self, name, base_url, model):
        self.name, self.base_url, self.model = name, base_url, model

    def build_request(self, messages):
        # 统一成 OpenAI 兼容格式；不同厂商只差 base_url / model
        return {'url': self.base_url + '/chat/completions', 'model': self.model,
                'messages': messages, 'format': 'OpenAI-compatible'}

providers = [
    Provider('Provider A', 'https://api.a.com/v1', 'model-a'),
    Provider('Provider B', 'https://api.b.com/v1', 'model-b'),
    Provider('本地模型', 'http://localhost:8000/v1', 'local-7b'),
]

messages = [{'role': 'user', 'content': '你好'}]
print('=== 统一 messages，切换 provider ===')
for p in providers:
    req = p.build_request(messages)
    print(f"[{p.name}] url={req['url']}  model={req['model']}  format={req['format']}")
    print(f'  请求体: {req}')

print('\n=== 业务代码只依赖统一接口 ===')
def ask(provider, messages):
    req = provider.build_request(messages)
    return f"模拟调用 {provider.name} -> {req['url']} (model={req['model']})"

for p in providers:
    print(' ', ask(p, messages))
