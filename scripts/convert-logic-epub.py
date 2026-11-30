# -*- coding: utf-8 -*-
"""把《逻辑学导论（第15版）》EPUB 转成 VitePress Markdown，本地化图片。

与 convert-epub.py 同一套路，差异：
- 按「章」合并多个 split html（本书每章被切成若干文件）
- 保留上下标、脚注、图片宽度等版式信息
- 练习题星标、`~` 否定号等 Markdown 特殊字符做转义
"""
import html
import json
import os
import re
import zipfile

from bs4 import BeautifulSoup, NavigableString

SRC = (r'C:\Users\admin\Downloads\逻辑学导论（第15版） ([美] 欧文·M.柯匹  '
       r'[美] 卡尔·科恩  [加] 维克多·罗迪奇) (z-library.sk, 1lib.sk, z-lib.sk).epub')
OUT = r'E:\code\project\python-study\docs\logic\chapters'
IMG = r'E:\code\project\python-study\docs\logic\images'
os.makedirs(OUT, exist_ok=True)
os.makedirs(IMG, exist_ok=True)

# (文件名, 章标题, 起始 split 序号, 结束 split 序号, 标题级别映射)
GROUPS = [
    ('01', '前言', 0, 0, {}),
    ('02', '极简逻辑史', 1, 1, {}),
    ('03', '第1章 逻辑学的基本概念', 2, 9, {}),
    ('04', '第2章 论证的分析', 10, 14, {}),
    ('05', '第3章 语言与定义', 15, 22, {}),
    ('06', '第4章 谬误', 23, 31, {}),
    ('07', '第5章 直言命题', 32, 41, {}),
    ('08', '第6章 直言三段论', 42, 49, {}),
    ('09', '第7章 日常语言中的论证', 50, 59, {}),
    ('10', '第8章 命题逻辑Ⅰ：真值函项陈述与论证', 60, 72, {}),
    ('11', '第9章 命题逻辑Ⅱ：演绎方法', 73, 87, {}),
    ('12', '第10章 谓词逻辑：量化理论', 88, 97, {}),
    ('13', '第11章 类比推理', 98, 103, {}),
    ('14', '第12章 因果推理', 104, 110, {}),
    ('15', '第13章 科学与假说', 111, 116, {}),
    ('16', '第14章 概率', 117, 122, {}),
    ('17', '附录', 123, 127, {}),
    ('18', '逻辑学家小传', 128, 128, {5: 2}),
    ('19', '部分练习题解答', 129, 129, {6: 2, 5: 3}),
    ('20', '中英文术语索引', 130, 130, {}),
    ('21', '译者后记', 131, 133, {}),
]

DEFAULT_LEVEL = {1: 2, 2: 2, 3: 2, 4: 2, 5: 3, 6: 3}
MD_SPECIAL = set('*_~[]|`<>')


def norm(s):
    return re.sub(r'\s+', '', s)


def esc(text):
    """转义 Markdown 与 HTML 特殊字符，使正文按字面渲染。"""
    text = text.replace('\\', '\\\\')
    text = text.replace('&', '&amp;')
    text = text.replace('<', '&lt;').replace('>', '&gt;')
    out = []
    for ch in text:
        out.append('\\' + ch if ch in MD_SPECIAL else ch)
    return ''.join(out)


def esc_para(text):
    """段落起始处的有序列表 / 标题等语法需要额外转义。"""
    return re.sub(r'^(\d+)\.', r'\1\\.', text)


class Converter:
    def __init__(self, zf, group_title, level_map):
        self.z = zf
        self.title = group_title
        self.level = {**DEFAULT_LEVEL, **level_map}
        self.notes = []
        self.images = set()
        self.missing = []

    # ---------- 行内 ----------
    def img_tag(self, node):
        src = node.get('src', '')
        name = os.path.basename(src)
        if name not in self.z.namelist():
            self.missing.append(src)
            return ''
        if name not in self.images:
            with open(os.path.join(IMG, name), 'wb') as f:
                f.write(self.z.read(name))
            self.images.add(name)
        width = node.get('data-w-new') or node.get('data-w') or ''
        width = width.replace('px', '').strip()
        attr = f' width="{width}"' if width.isdigit() else ''
        return f'<img src="../images/{name}"{attr} alt="">'

    def inline(self, node):
        parts = []
        for child in node.children:
            if isinstance(child, NavigableString):
                parts.append(esc(str(child)))
                continue
            name = child.name
            if name == 'img':
                parts.append(self.img_tag(child))
            elif name == 'br':
                parts.append('<br>')
            elif name == 'span':
                note = child.get('data-wr-footernote')
                cls = child.get('class') or []
                inner = self.inline(child)
                if note:
                    self.notes.append(note)
                    n = len(self.notes)
                    parts.append(f'<sup><a href="#fn-{n}">[{n}]</a></sup>')
                    parts.append(inner)
                elif 'bold' in cls:
                    parts.append(f'<strong>{inner}</strong>')
                elif 'sub' in cls:
                    parts.append(f'<sub>{inner}</sub>')
                elif 'super' in cls:
                    parts.append(f'<sup>{inner}</sup>')
                else:
                    parts.append(inner)
            else:
                parts.append(self.inline(child))
        return ''.join(parts)

    # ---------- 块级 ----------
    def heading(self, node):
        text = node.get_text('', strip=True)
        if norm(text) == norm(self.title):
            return None
        level = self.level.get(int(node.name[1]), 3)
        return '#' * level + ' ' + esc(text)

    def figure(self, node):
        blocks = []
        img = node.find('img')
        if img:
            blocks.append(f'<p align="center">{self.img_tag(img)}</p>')
        caption = node.find('p', class_='content-center')
        if caption:
            blocks.append(
                f'<p align="center"><em>{self.inline(caption)}</em></p>')
        return blocks

    def callout(self, node):
        title = ''
        body = []
        children = [c for c in node.children if getattr(c, 'name', None)]
        for i, child in enumerate(children):
            if i == 0 and 'tips-title' in (child.get('class') or []):
                title = child.get_text('', strip=True)
                continue
            if not title and child.name in ('h5', 'h6'):
                title = child.get_text('', strip=True)
                continue
            body.extend(self.block(child))
        head = f'::: tip {esc(title)}' if title else '::: tip'
        return [head, '', '\n\n'.join(body), '', ':::']

    def block(self, node):
        name = node.name
        cls = node.get('class') or []
        if name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            text = node.get_text('', strip=True)
            if name in ('h2', 'h3') and text.endswith('篇'):
                return ['> ' + esc(text)]
            h = self.heading(node)
            return [h] if h else []
        if name == 'div':
            if 'bodypic' in cls:
                return self.figure(node)
            if 'heart' in cls:
                return self.callout(node)
            blocks = []
            for child in node.children:
                if getattr(child, 'name', None):
                    blocks.extend(self.block(child))
            return blocks
        if name == 'p':
            text = self.inline(node).strip()
            if not text:
                return []
            if 'content-center' in cls:
                return [f'<p align="center"><em>{text}</em></p>']
            if 'quotation' in cls or 'quotation-right' in cls:
                return ['> ' + esc_para(text)]
            return [esc_para(text)]
        return []

    def convert_file(self, path):
        soup = BeautifulSoup(self.z.read(path), 'html.parser')
        for tag in soup(['script', 'style', 'head']):
            tag.decompose()
        # 一个 split 文件里可能包含多个正文容器（分页导致），全部遍历
        roots = soup.find_all('div', attrs={'data-wr-bd': True})
        if not roots:
            roots = [soup.body] if soup.body else []
        blocks = []
        for root in roots:
            for child in root.children:
                if getattr(child, 'name', None):
                    blocks.extend(self.block(child))
        return blocks


def main():
    z = zipfile.ZipFile(SRC)
    names = {i: f'Luo Ji Xue Dao Lun (Di 15Ban )_split_{i:03d}.html'
             for i in range(134)}
    summary = {'chapters': 0, 'images': 0, 'missing': []}
    for slug, title, start, end, level_map in GROUPS:
        conv = Converter(z, title, level_map)
        blocks = []
        for i in range(start, end + 1):
            path = names[i]
            if path not in z.namelist():
                summary['missing'].append(path)
                continue
            blocks.extend(conv.convert_file(path))
        body = '\n\n'.join(b for b in blocks if b.strip())
        if conv.notes:
            body += '\n\n## 注释\n\n'
            body += '\n'.join(
                f'{n}. <span id="fn-{n}"></span>{esc(note)}'
                for n, note in enumerate(conv.notes, 1))
        md = f'# {title}\n\n{body}\n'
        with open(os.path.join(OUT, slug + '.md'), 'w', encoding='utf-8') as f:
            f.write(md)
        summary['chapters'] += 1
        summary['missing'].extend(conv.missing)

    summary['images'] = len(os.listdir(IMG))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
