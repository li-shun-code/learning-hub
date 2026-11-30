p = r'E:\code\project\python-study\scripts\debug-12-2.py'
s = open(p, encoding='utf-8').read()
s = s.replace("src = m.normalize_general(raw)", "src = m.fix_12_2(m.normalize_general(raw))")
open(p, 'w', encoding='utf-8').write(s)
