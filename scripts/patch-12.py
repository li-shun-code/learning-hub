p = r'E:\code\project\python-study\scripts\repair-coderunner.py'
s = open(p, encoding='utf-8').read()
start = s.index('def fix_12_2')
end = s.index('\n\nFIXES = {', start)
new_func = '''def fix_12_2(src):
    # 12.md's HTML strings were placeholders; reconstruct the whole
    # handle_request function and request loop with proper CRLF escapes.
    s = src.index('def handle_request(request_text):')
    e = src.index('\\n# 模拟', s)
    function = """def handle_request(request_text):
    # 解析请求行
    method, path, version = request_text.split('\\\\r\\\\n')[0].split(' ')
    status, body = route(path)
    # 构造响应
    response = (
        f'HTTP/1.1 {status}\\\\r\\\\n'
        f'Content-Type: text/html; charset=utf-8\\\\r\\\\n'
        f'Content-Length: {len(body.encode('utf-8'))}\\\\r\\\\n'
        '\\\\r\\\\n' + body
    )
    return response
"""
    loop = """# 模拟三个客户端请求
for path in ['/', '/about', '/notexist']:
    req = f'GET {path} HTTP/1.1\\\\r\\\\n' + 'Host: 127.0.0.1\\\\r\\\\n' + '\\\\r\\\\n'
    resp = handle_request(req)
    print(f'请求 {path:12s} -> 状态行: {resp.split(chr(13)+chr(10))[0]}')
    print(f"{' ' * 20} 响应体: {resp.split(chr(13)+chr(10)+chr(13)+chr(10))[1]}")
"""
    return src[:s] + function + src[e:].replace(src[e:], '\\n' + loop, 1)
'''
s = s[:start] + new_func + s[end:]
open(p, 'w', encoding='utf-8').write(s)
