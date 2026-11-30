import base64, os, re
p = r'E:\code\project\python-study\docs\network\lessons\08.md'
text = open(p, encoding='utf-8').read()
pat = re.compile(r'<CodeRunner\b(?=[^>]*\blabel="([^"]+)")(?=[^>]*\bcode="([^"]+)")[^>]*?/>', re.S)
for m in pat.finditer(text):
    if '8-3' in m.group(1):
        src = base64.b64decode(m.group(2)).decode('utf-8')
        for i, line in enumerate(src.split('\n')[:16], 1):
            print(f'{i:2d}| {line}')
