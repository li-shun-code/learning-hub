import base64, glob, os, re, subprocess, sys
pat = re.compile(r'<CodeRunner\b(?=[^>]*\bencoded="true")(?=[^>]*\bcode="([^"]+)")[^>]*?/>', re.S)
for p in sorted(glob.glob(r'E:\code\project\python-study\docs\network\lessons\*.md')):
    text = open(p, encoding='utf-8').read()
    for i, m in enumerate(pat.finditer(text), 1):
        src = base64.b64decode(m.group(1)).decode('utf-8')
        r = subprocess.run([sys.executable, '-c', src], capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=30)
        lines = [l for l in r.stdout.splitlines() if l.strip()]
        if any(re.search(r'None|SyntaxError|Traceback|应为 \d+|\\x[0-9a-fA-F]{2}\\', l) for l in lines):
            print('SUSPECT', os.path.basename(p), i)
            for l in lines:
                print('  ', l)
