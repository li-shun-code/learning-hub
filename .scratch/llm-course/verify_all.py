# -*- coding: utf-8 -*-
import re, base64, subprocess, sys, os

files = [
    r'E:\code\project\python-study\docs\llm\stage2\index.md',
    r'E:\code\project\python-study\docs\llm\stage2\token-and-context.md',
    r'E:\code\project\python-study\docs\llm\stage3\index.md',
    r'E:\code\project\python-study\docs\llm\stage3\streaming-and-multi-provider.md',
]
tmpdir = r'E:\code\project\python-study\.scratch\llm-course\verify'
os.makedirs(tmpdir, exist_ok=True)
runner_re = re.compile(r'<CodeRunner\s+[^>]*?code="([A-Za-z0-9+/=]+)"\s*/>')
total = passed = failed = 0
for md_path in files:
    with open(md_path, encoding='utf-8') as f:
        text = f.read()
    matches = runner_re.findall(text)
    print('FILE', os.path.basename(md_path), 'runners=', len(matches))
    for i, b64 in enumerate(matches, 1):
        total += 1
        try:
            assert not re.search(r'\s', b64)
            src_bytes = base64.b64decode(b64, validate=True)
            src = src_bytes.decode('utf-8')
        except Exception as e:
            print('  runner%d: DECODE FAIL len=%d mod4=%d %r' % (i, len(b64), len(b64)%4, e))
            failed += 1
            continue
        pyfile = os.path.join(tmpdir, 'decoded_%d.py' % total)
        with open(pyfile, 'wb') as f:
            f.write(src_bytes)
        r = subprocess.run([sys.executable, pyfile], capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 0:
            print('  runner%d: PASS rc=0 stdout=%d bytes' % (i, len(r.stdout)))
            passed += 1
        else:
            print('  runner%d: FAIL rc=%d stdout=%d stderr=%s' % (
                i, r.returncode, len(r.stdout), r.stderr.decode('utf-8', 'replace')[:300]))
            failed += 1
print('TOTAL=%d PASS=%d FAIL=%d' % (total, passed, failed))
sys.exit(0 if (failed == 0 and total == 10) else 1)
