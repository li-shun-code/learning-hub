# -*- coding: utf-8 -*-
"""Repair CodeRunner sources in the 12 lesson md files and encode them in base64.

The earlier damage turned literal backslash-n sequences inside single-quoted
Python strings into real newlines, and replaced some double quotes. Here every
damaged block gets an explicit, hand-verified source; untouched blocks are
restored from their existing '\\n' attribute. All sources are compile-checked
before any file is written.
"""
import base64
import glob
import os
import re
import sys

DIR = r'E:\code\project\python-study\docs\network\lessons'


def extract(text):
    pos = 0
    while True:
        start = text.find('<CodeRunner', pos)
        if start < 0:
            return
        code_start = text.find(' code="', start)
        tag_end = text.find('/>', start)
        if code_start < 0 or tag_end < code_start:
            raise RuntimeError('malformed CodeRunner at %d' % start)
        close = tag_end
        while close > code_start and text[close - 1] in ' \t\r\n':
            close -= 1
        if close <= code_start or text[close - 1] != '"':
            raise RuntimeError('missing code quote at %d' % start)
        lm = re.search(r'\blabel="(.*?)"', text[start:code_start])
        yield start, tag_end + 2, lm.group(1), text[code_start + 7:close - 1]
        pos = tag_end + 2


def fix_1_2(src):
    return src.replace("print('\n--- 接收方解封装 ---')", "print('\\n--- 接收方解封装 ---')")


def fix_2_1(src):
    # Restore the HTTP request literal and the print(replace(...)) line.
    start = src.index('request = (')
    end = src.index('\n\nprint(', start)
    request = (
        "request = (\n"
        "    'GET / HTTP/1.1\\r\\n'\n"
        "    'Host: www.example.com\\r\\n'\n"
        "    'User-Agent: ManualHTTPClient/1.0\\r\\n'\n"
        "    'Accept: */*\\r\\n'\n"
        "    'Connection: close\\r\\n'\n"
        "    '\\r\\n'\n"
        ")"
    )
    src = src[:start] + request + src[end:]
    p_start = src.index("print(request.replace(")
    p_end = src.index('\n\n# 注意：真实连接', p_start)
    src = src[:p_start] + "print(request.replace('\\r\\n', '\\\\r\\\\n'))" + src[p_end:]
    # The split('\r\n') literal was damaged the same way.
    src = re.sub(
        r"lines = request\.split\('[^'\n]*\n'\)",
        "lines = request.split('\\\\r\\\\n')",
        src,
    )
    # The remaining print('\n...') literal was damaged the same way.
    src = src.replace("print('\n=== 解析结果 ===')", "print('\\n=== 解析结果 ===')")
    return src


def fix_3_2(src):
    src = src.replace("print(f'=== 查询 {domain} 的 IP ===\n')", "print(f'=== 查询 {domain} 的 IP ===\\n')")
    src = src.replace("print(f'\n[本地DNS] → [客户端]: {domain} 的 IP 是 {ip}')",
                      "print(f'\\n[本地DNS] → [客户端]: {domain} 的 IP 是 {ip}')")
    return src.replace("print('\n结论：客户端只问了1次，本地DNS替它跑了3次 → 这就是递归+迭代的配合')",
                       "print('\\n结论：客户端只问了1次，本地DNS替它跑了3次 → 这就是递归+迭代的配合')")


def fix_4_1(src):
    return src.replace("print('=== 模拟不可靠网络上的可靠传输 ===\n')", "print('=== 模拟不可靠网络上的可靠传输 ===\\n')")


def fix_4_2(src):
    src = src.replace("print(f'{'序号':<4} {'采样RTT':<8} {'SRTT':<8} {'RTTVAR':<8} {'RTO':<8}')",
                      'print(f"{\'序号\':<4} {\'采样RTT\':<8} {\'SRTT\':<8} {\'RTTVAR\':<8} {\'RTO\':<8}")')
    return src.replace("print('\n观察：第4次采样 RTT=200ms（网络抖动），SRTT 只小幅上升，')",
                       "print('\\n观察：第4次采样 RTT=200ms（网络抖动），SRTT 只小幅上升，')")


def fix_6_1(src):
    return src.replace("print('\n网段:', net)", "print('\\n网段:', net)")


def fix_6_2(src):
    return src.replace("print('\n/25 是 /24 的子网吗:', small.subnet_of(net))",
                       "print('\\n/25 是 /24 的子网吗:', small.subnet_of(net))")


def fix_6_3(src):
    return src.replace("print('\nVLSM 按需切分:')", "print('\\nVLSM 按需切分:')")


def fix_6_4(src):
    return src.replace("print('\n回环地址展开:', loop.exploded, '是回环吗:', loop.is_loopback)",
                       "print('\\n回环地址展开:', loop.exploded, '是回环吗:', loop.is_loopback)")


def fix_7_3(src):
    return src.replace("print('\n真实 traceroute 通过记录每跳返回的 ICMP 超时包，拼出完整路径。')",
                       "print('\\n真实 traceroute 通过记录每跳返回的 ICMP 超时包，拼出完整路径。')")


def fix_8_1(src):
    return src.replace("print('\n模拟 ARP 缓存表:', arp_cache)", "print('\\n模拟 ARP 缓存表:', arp_cache)")


def fix_8_2(src):
    src = src.replace("print('\n--- 解析结果 ---')", "print('\\n--- 解析结果 ---')")
    return src.replace("print('\nARP 请求帧的目的 MAC:', bytes_to_mac(arp_frame[0:6]), '(广播!)')",
                       "print('\\nARP 请求帧的目的 MAC:', bytes_to_mac(arp_frame[0:6]), '(广播!)')")


def fix_8_3(src):
    return src.replace("print('\n--- 解析结果 ---')", "print('\\n--- 解析结果 ---')")


def fix_8_4(src):
    return src.replace("print('\n最终 MAC 表:', sw.mac_table)", "print('\\n最终 MAC 表:', sw.mac_table)")


def fix_12_2(src):
    # 12.md's HTML strings were placeholders; reconstruct the whole
    # handle_request function and request loop with proper CRLF escapes.
    s = src.index('def handle_request(request_text):')
    e = src.index('\n# 模拟', s)
    function = """def handle_request(request_text):
    # 解析请求行
    method, path, version = request_text.split('\\r\\n')[0].split(' ')
    status, body = route(path)
    # 构造响应
    response = (
        f'HTTP/1.1 {status}\\r\\n'
        f'Content-Type: text/html; charset=utf-8\\r\\n'
        f'Content-Length: {len(body.encode('utf-8'))}\\r\\n'
        '\\r\\n' + body
    )
    return response
"""
    loop = """# 模拟三个客户端请求
for path in ['/', '/about', '/notexist']:
    req = f'GET {path} HTTP/1.1\\r\\n' + 'Host: 127.0.0.1\\r\\n' + '\\r\\n'
    resp = handle_request(req)
    print(f'请求 {path:12s} -> 状态行: {resp.split(chr(13)+chr(10))[0]}')
    print(f"{' ' * 20} 响应体: {resp.split(chr(13)+chr(10)+chr(13)+chr(10))[1]}")
"""
    return src[:s] + function + src[e:].replace(src[e:], '\n' + loop, 1)


FIXES = {
    '实验 1-2：模拟分层封装与解封装': fix_1_2,
    '实验 2-1：手写 HTTP 请求报文并查看响应': fix_2_1,
    '实验 3-2：模拟 DNS 分层查询（递归 + 迭代）': fix_3_2,
    '实验 4-1：模拟序号确认与超时重传': fix_4_1,
    '实验 4-2：模拟 RTT 测量与平滑 RTO 计算': fix_4_2,
    '实验 6-1：ipaddress 基础操作': fix_6_1,
    '实验 6-2：同网段判断与地址计算': fix_6_2,
    '实验 6-3：用 ipaddress 做子网划分': fix_6_3,
    '实验 6-4：IPv6 地址处理': fix_6_4,
    '实验 7-3：模拟 TTL 递减与 traceroute': fix_7_3,
    '实验 8-1：用代码查看和模拟 ARP 缓存': fix_8_1,
    '实验 8-2：构造与解析以太网帧': fix_8_2,
    '实验 8-3：构造与解析 ARP 请求包': fix_8_3,
    '实验 8-4：模拟交换机自学习': fix_8_4,
    '实验 12-2：模拟服务器的请求路由逻辑': fix_12_2,
}


def normalize_general(raw):
    src = raw.replace('\\n', '\n').replace('＜', '<').replace('＞', '>')
    src = src.replace('[h1]', '<h1>').replace('[/h1]', '</h1>')
    src = src.replace('[CRLF]', '\\\\r\\\\n')
    # f-strings whose expression contains a single-quoted literal need a
    # double-quoted outer literal in Python < 3.12.
    src = src.replace(
        "f'Content-Length: {len(body.encode('utf-8'))}\\r\\n'",
        'f"Content-Length: {len(body.encode(\'utf-8\'))}\\r\\n"',
    )
    src = src.replace(
        "print(f'{' ' * 20} 响应体: {resp.split(chr(13)+chr(10)+chr(13)+chr(10))[1]}')",
        "print(f\"{' ' * 20} 响应体: {resp.split(chr(13)+chr(10)+chr(13)+chr(10))[1]}\")",
    )
    src = src.replace(
        "print(f'  {repr(ch):8s} -> {len(ch.encode('utf-8'))} 字节')",
        "print(f\"  {repr(ch):8s} -> {len(ch.encode('utf-8'))} 字节\")",
    )
    return src


def main():
    write = '--write' in sys.argv
    files = sorted(glob.glob(os.path.join(DIR, '*.md')))
    assert len(files) == 12, files
    total = 0
    plan = []
    for path in files:
        text = open(path, encoding='utf-8').read()
        edits = []
        for start, end, label, raw in extract(text):
            total += 1
            src = normalize_general(raw)
            if label in FIXES:
                src = FIXES[label](src)
            try:
                compile(src, '<string>', 'exec')
            except SyntaxError as e:
                lines = src.split('\n')
                ln = e.lineno or 1
                print('SYNTAX FAIL', os.path.basename(path), label, '|', e.msg, 'line', ln)
                for k in range(max(0, ln - 3), min(len(lines), ln + 2)):
                    print('   %3d| %s' % (k + 1, lines[k]))
                sys.exit(1)
            b64 = base64.b64encode(src.encode('utf-8')).decode('ascii')
            edits.append((start, end, '<CodeRunner label="%s" encoded="true" code="%s" />' % (label, b64)))
        plan.append((path, text, edits))
    if not write:
        print('DRY RUN OK: files=%d codeRunners=%d' % (len(plan), total))
        return
    for path, text, edits in plan:
        for start, end, replacement in reversed(edits):
            text = text[:start] + replacement + text[end:]
        with open(path, 'w', encoding='utf-8', newline='') as fh:
            fh.write(text)
        print('WROTE', os.path.basename(path), len(edits), 'CodeRunner')


if __name__ == '__main__':
    main()
