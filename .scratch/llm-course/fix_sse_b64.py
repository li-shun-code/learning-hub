# -*- coding: utf-8 -*-
import re, base64

md_path = r'E:\code\project\python-study\docs\llm\stage3\streaming-and-multi-provider.md'
src_path = r'E:\code\project\python-study\.scratch\llm-course\exp-3-5-sse.py'

with open(md_path, encoding='utf-8') as f:
    text = f.read()
with open(src_path, 'rb') as f:
    correct = base64.b64encode(f.read()).decode('ascii')

print('correct b64 length:', len(correct))
# Only the runner whose code starts with the SSE marker gets replaced
marker = 'IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMy0177yaU1NF'
runner_re = re.compile(r'(<CodeRunner\s+[^>]*?code=")([A-Za-z0-9+/=]+)("\s*/>)')

count = {'n': 0}
def repl(m):
    b = m.group(2)
    if b.startswith(marker):
        count['n'] += 1
        return m.group(1) + correct + m.group(3)
    return m.group(0)

new_text = runner_re.sub(repl, text)
assert count['n'] == 1, 'expected exactly 1 SSE runner, got %d' % count['n']
with open(md_path, 'w', encoding='utf-8') as f:
    f.write(new_text)
print('replaced SSE runner and written; file length', len(new_text))
