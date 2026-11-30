import base64, glob, os, re
pat = re.compile(r'<CodeRunner\b(?=[^>]*\blabel="([^"]+)")(?=[^>]*\bcode="([^"]+)")[^>]*?/>', re.S)
for p in sorted(glob.glob(r'E:\code\project\python-study\docs\network\lessons\*.md')):
    text = open(p, encoding='utf-8').read()
    for m in pat.finditer(text):
        label = m.group(1)
        if '8-3' in label or '11-2' in label:
            src = base64.b64decode(m.group(2)).decode('utf-8')
            print('===', os.path.basename(p), label, '===')
            for i, line in enumerate(src.split('\n'), 1):
                print(f'{i:2d}| {line}')
