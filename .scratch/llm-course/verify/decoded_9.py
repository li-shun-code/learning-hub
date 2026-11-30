# -*- coding: utf-8 -*-
# 实验 3-5：SSE 流式响应的解析（用生成器模拟 data: 分块，不联网）
import json

def mock_sse_stream():
    """模拟服务端逐块推送的 SSE 事件"""
    chunks = ['你', '好', '，', '世界', '！']
    for i, ch in enumerate(chunks):
        event = {'choices': [{'delta': {'content': ch}, 'index': 0, 'finish_reason': None}]}
        yield 'data: ' + json.dumps(event, ensure_ascii=False) + '\n\n'
    yield 'data: ' + json.dumps({'choices': [{'delta': {}, 'finish_reason': 'stop'}]}) + '\n\n'
    yield 'data: [DONE]\n\n'

def parse_sse(stream):
    buffer = ''
    for piece in stream:
        buffer += piece
        while '\n\n' in buffer:
            raw, buffer = buffer.split('\n\n', 1)
            for line in raw.splitlines():
                if line.startswith('data: '):
                    yield line[6:]

print('=== 模拟 SSE 原始分块 ===')
for i, chunk in enumerate(mock_sse_stream()):
    print(f'  块{i}: {chunk.strip()}')

print('\n=== 解析并逐字输出 ===')
assistant_text = ''
for data in parse_sse(mock_sse_stream()):
    if data == '[DONE]':
        print('\n[流结束]')
        break
    obj = json.loads(data)
    delta = obj['choices'][0]['delta'].get('content', '')
    if delta:
        assistant_text += delta
        print(delta, end='', flush=True)
print('\n最终拼接文本:', assistant_text)
