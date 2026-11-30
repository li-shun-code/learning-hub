# -*- coding: utf-8 -*-
# 实验 3-4：幂等请求的指数退避重试（模拟错误与成功，不联网、不长 sleep）
import random

def call_api_once(attempt):
    """模拟 API：前两次失败，第三次成功"""
    if attempt < 3:
        raise RuntimeError(f'HTTP 500 (第 {attempt} 次)')
    return {'choices': [{'message': {'content': '成功'}}]}

def with_retry(fn, max_retries=3, base_delay=0.01):
    for attempt in range(1, max_retries + 1):
        try:
            return fn(attempt), attempt
        except RuntimeError as e:
            print(f'  第 {attempt} 次失败: {e}')
            if attempt == max_retries:
                raise
            delay = base_delay * (2 ** (attempt - 1))
            jitter = random.Random(attempt).uniform(0, delay * 0.1)
            print(f'    退避 {delay + jitter:.3f}s 后重试（模拟，不真正 sleep）')

result, tries = with_retry(call_api_once)
print(f'=== 重试成功，共尝试 {tries} 次，结果: {result} ===')
