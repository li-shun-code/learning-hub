import importlib.util
spec = importlib.util.spec_from_file_location('r', r'E:\code\project\python-study\scripts\repair-coderunner.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
text = open(r'E:\code\project\python-study\docs\network\lessons\12.md', encoding='utf-8').read()
for s, e, l, raw in m.extract(text):
    if '12-2' in l:
        src = m.fix_12_2(m.normalize_general(raw))
        for i, line in enumerate(src.split('\n'), 1):
            print(f'{i:3d}| {line}')
