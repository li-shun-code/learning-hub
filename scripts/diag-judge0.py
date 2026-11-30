# -*- coding: utf-8 -*-
"""诊断 Judge0 CE 公共实例：复现 400 并定位原因。"""
import json, urllib.request, urllib.error

BASE = 'https://ce.judge0.com/submissions'

def post(payload, label):
    url = BASE + '?base64_encoded=false&wait=true'
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode('utf-8', 'replace')
            print(f'[{label}] HTTP {r.status} -> {body[:400]}')
    except urllib.error.HTTPError as e:
        print(f'[{label}] HTTP {e.code} -> {e.read().decode("utf-8","replace")[:600]}')
    except Exception as e:
        print(f'[{label}] ERROR {type(e).__name__}: {e}')

# 1. 之前成功过的最简 payload
post({'language_id': 71, 'source_code': 'print("hello from judge0", 6*7)', 'stdin': ''}, 'simple')
# 2. 中文 + f-string
post({'language_id': 71, 'source_code': "print(f'{1+1} 中文测试')", 'stdin': ''}, 'chinese-fstring')
# 3. 带反斜杠转义
post({'language_id': 71, 'source_code': "print('a\\nb')", 'stdin': ''}, 'backslash')
# 4. 检查 languages 端点
try:
    with urllib.request.urlopen('https://ce.judge0.com/languages', timeout=20) as r:
        langs = json.loads(r.read().decode())
        py = [x for x in langs if 'Python' in x['name']]
        print(f'[languages] HTTP {r.status} count={len(langs)} python={py}')
except Exception as e:
    print(f'[languages] ERROR {e}')
