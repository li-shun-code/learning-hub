# -*- coding: utf-8 -*-
# 实验 3-3：function calling 的请求结构与工具回调流程（纯模拟）
import json

TOOLS = [{
    'type': 'function',
    'function': {
        'name': 'get_weather',
        'description': '获取指定城市的天气',
        'parameters': {
            'type': 'object',
            'properties': {'city': {'type': 'string', 'description': '城市名'}},
            'required': ['city'],
        },
    },
}]

def fake_model_with_tool(messages, tools):
    last = messages[-1]['content']
    if '天气' in last:
        return {'tool_calls': [{'id': 'call_1', 'type': 'function', 'function': {
            'name': 'get_weather', 'arguments': json.dumps({'city': '北京'})}}]}
    return {'content': '我无法处理这个请求'}

def run_tool(name, args_json):
    if name == 'get_weather':
        city = json.loads(args_json)['city']
        return f'{city}今天晴，25°C'
    return '未知工具'

messages = [{'role': 'user', 'content': '北京天气怎么样？'}]
resp = fake_model_with_tool(messages, TOOLS)
print('=== 模型返回 tool_calls ===')
print(json.dumps(resp, ensure_ascii=False, indent=2))
if 'tool_calls' in resp:
    call = resp['tool_calls'][0]
    result = run_tool(call['function']['name'], call['function']['arguments'])
    print('\n=== 执行工具结果 ===:', result)
    messages.append({'role': 'assistant', 'content': None, 'tool_calls': resp['tool_calls']})
    messages.append({'role': 'tool', 'tool_call_id': call['id'], 'content': result})
    second = fake_model_with_tool(messages, TOOLS)
    print('\n=== 把工具结果送回模型后的最终回复 ===')
    print('  （模拟）根据天气结果生成自然语言回答：', result + '，注意防晒。')
