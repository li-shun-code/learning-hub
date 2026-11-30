import base64, glob, os, re, subprocess, sys
p = r'E:\code\project\python-study\docs\network\lessons\08.md'
text = open(p, encoding='utf-8').read()
pat = re.compile(r'(<CodeRunner\b(?=[^>]*\blabel="([^"]+)")(?=[^>]*\bcode="([^"]+)")(?=[^>]*\bencoded="true")[^>]*?/>)', re.S)
for m in pat.finditer(text):
    if '8-3' not in m.group(2):
        continue
    src = base64.b64decode(m.group(3)).decode('utf-8')
    print('BEFORE hex line:', [l for l in src.split('\n') if 'req.hex' in l][0])
    # Decode once more into a real one-byte string, then re-encode to base64.
    # The source currently contains the two characters \ and x in a bytes literal.
    src = src.replace("b'\\\\x00'", "b'\\x00'")
    print('AFTER hex line:', [l for l in src.split('\n') if 'req.hex' in l][0])
    r = subprocess.run([sys.executable, '-c', src], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=30)
    print('rc', r.returncode)
    print('\n'.join(r.stdout.splitlines()[:8]))
    b64 = base64.b64encode(src.encode('utf-8')).decode('ascii')
    new_tag = m.group(1).replace(m.group(3), b64)
    open(p, 'w', encoding='utf-8', newline='').write(text[:m.start()] + new_tag + text[m.end():])
    print('PATCHED')
