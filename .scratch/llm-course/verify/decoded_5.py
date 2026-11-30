# -*- coding: utf-8 -*-
# 实验 3-1：OpenAI 兼容请求体的构造（不联网，纯 urllib 请求构造）
import json
import urllib.request

def build_request(model, messages, temperature=0.7, max_tokens=200):
    payload = {
        'model': model,
        'messages': messages,
        'temperature': temperature,
        'max_tokens': max_tokens,
        'stream': False,
    }
    data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(
        'https://api.example.com/v1/chat/completions',
        data=data,
        method='POST',
        headers={'Content-Type': 'application/json', 'Authorization': 'Bearer MOCK-KEY'},
    )
    return req, payload

messages = [
    {'role': 'system', 'content': '你是一个简洁的助手'},
    {'role': 'user', 'content': '用一句话解释什么是 token'},
]

req, payload = build_request('gpt-4o-mini', messages)
print('=== 请求方法 ===:', req.get_method())
print('=== 请求 URL  ===:', req.full_url)
print('=== 请求头 ===')
for k, v in req.header_items():
    if k.lower() == 'authorization':
        v = 'Bearer MOCK-KEY(已脱敏)'
    print(f'  {k}: {v}')
print('=== 请求体（JSON） ===')
print(json.dumps(payload, ensure_ascii=False, indent=2))
print()
print('=== 预期响应格式（模拟） ===')
mock_resp = {
    'id': 'chatcmpl-mock123', 'object': 'chat.completion', 'model': 'gpt-4o-mini',
    'choices': [{
        'index': 0, 'message': {'role': 'assistant', 'content': 'token 是模型处理文本的基本单位'},
        'finish_reason': 'stop',
    }],
    'usage': {'prompt_tokens': 28, 'completion_tokens': 12, 'total_tokens': 40},
}
print(json.dumps(mock_resp, ensure_ascii=False, indent=2))
print('提取回复:', mock_resp['choices'][0]['message']['content'])
