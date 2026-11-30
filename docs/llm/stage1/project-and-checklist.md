# 阶段1 第7课 · 阶段实战与自测

> 到这里，你已经会写 Python 函数、拆模块、做校验、开 HTTP 接口、存数据库、配日志和 Git。但知识点会，不等于能把它们组装成一个项目。这一课我们做一件「收官」的事：从零构建一个**文本处理小工具**，它同时提供命令行（CLI）和 HTTP 两种入口，背后共用一套领域逻辑、一套测试。
> 这不是玩具——它的分层方式、返回契约、测试思路，就是你以后写模型服务、RAG 接口、Agent 后端的骨架。我们照例先跑实验，看清「双入口」到底怎么共用代码。

## 1. 诊断式开篇：从「会写函数」到「能交付项目」

先描述我们要做的东西：

> **文本处理小工具**
> 1. 命令行输入 `python -m textcli summarize --text "..." --max-len 20`，输出摘要。
> 2. 同一个工具启动 HTTP 服务，提供 `POST /summarize` 和 `POST /stats`，输入 JSON，输出 JSON。
> 3. 两种入口用**完全相同**的摘要/统计逻辑，改一次两边都生效。
> 4. 有单元测试守住核心逻辑，改坏了测试会报错。
> 5. 有配置、有日志、有清晰的目录结构、有 Git 提交。

**诊断问题**：如果 CLI 和 HTTP 各写一份摘要逻辑，会发生什么？如何让「业务规则」只存在一份？一份好的交付清单应该包含哪些项？

先跑实验，看共用的领域层和统一的返回契约长什么样。

## 2. 先跑实验：领域层与测试驱动

<CodeRunner label="实验 7-1：文本处理核心引擎（CLI 与 HTTP 共用的领域层）" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IHJlCmltcG9ydCBqc29uCgpwcmludCgnPT09IOWunumqjCA3LTHvvJrmlofmnKzlpITnkIbmoLjlv4PlvJXmk47vvIhDTEkg5LiOIEhUVFAg5YWx55So55qE6aKG5Z+f5bGC77yJPT09XG4nKQoKU1RPUFdPUkRTID0geyfnmoQnLCAn5LqGJywgJ+WSjCcsICfmmK8nLCAn5ZyoJywgJ2EnLCAndGhlJywgJ2lzJywgJ2FuZCcsICd0bycsICdvZid9CgpkZWYgdG9rZW5pemUodGV4dCk6CiAgICAiIiLmiormlofmnKzliIfmiJDlsI/lhpnor43lhYPvvIzov4fmu6TlgZznlKjor43jgIIiIiIKICAgIHdvcmRzID0gcmUuZmluZGFsbChyJ1tcd1x1NGUwMC1cdTlmZmZdKycsIHRleHQubG93ZXIoKSkKICAgIHJldHVybiBbdyBmb3IgdyBpbiB3b3JkcyBpZiB3IGFuZCB3IG5vdCBpbiBTVE9QV09SRFNdCgpkZWYgc3VtbWFyaXplKHRleHQsIG1heF9sZW49NTApOgogICAgIiIiIGV4dHJhY3RzIOWJjSBtYXhfbGVuIOWtl+espuS9nOS4uuaRmOimgeOAgiIiIgogICAgY2xlYW4gPSByZS5zdWIocidccysnLCAnICcsIHRleHQpLnN0cmlwKCkKICAgIHJldHVybiBjbGVhbls6bWF4X2xlbl0gKyAoJy4uLicgaWYgbGVuKGNsZWFuKSA+IG1heF9sZW4gZWxzZSAnJykKCmRlZiB3b3JkX3N0YXRzKHRleHQsIHRvcF9uPTUpOgogICAgdG9rZW5zID0gdG9rZW5pemUodGV4dCkKICAgIGZyZXEgPSB7fQogICAgZm9yIHcgaW4gdG9rZW5zOgogICAgICAgIGZyZXFbd10gPSBmcmVxLmdldCh3LCAwKSArIDEKICAgIHJhbmtlZCA9IHNvcnRlZChmcmVxLml0ZW1zKCksIGtleT1sYW1iZGEga3Y6ICgta3ZbMV0sIGt2WzBdKSkKICAgIHJldHVybiB7J3RvdGFsX3Rva2Vucyc6IGxlbih0b2tlbnMpLCAndW5pcXVlJzogbGVuKGZyZXEpLCAndG9wJzogcmFua2VkWzp0b3Bfbl19CgpTQU1QTEUgPSAoJ+Wkp+aooeWei+W6lOeUqOW8gOWPkeW+iOaciei2o+OAgkZhc3RBUEkg6K6p5o6l5Y+j5byA5Y+R5Y+Y5b6X566A5Y2V77yMJwogICAgICAgICAgJ1B5ZGFudGljIOW4ruaIkeS7rOagoemqjOaVsOaNru+8jFNRTGl0ZSDlrZjkuIvmiJHku6znmoTnrJTorrDjgIInCiAgICAgICAgICAnVGhlIEFQSSBpcyBmYXN0IGFuZCB0aGUgZGF0YSBpcyBjbGVhbi4nKQoKcHJpbnQoJ1vovpPlhaXmlofmnKxdJykKcHJpbnQoZicgIHtTQU1QTEV9XG4nKQpwcmludCgnW3Rva2VuaXplIOe7k+aenF0nKQpwcmludChmJyAge3Rva2VuaXplKFNBTVBMRSl9JykKcHJpbnQoJ1xuW3N1bW1hcml6ZShtYXhfbGVuPTIwKV0nKQpwcmludChmJyAge3N1bW1hcml6ZShTQU1QTEUsIDIwKX0nKQpwcmludCgnXG5bd29yZF9zdGF0cyh0b3Bfbj01KV0nKQpwcmludChqc29uLmR1bXBzKHdvcmRfc3RhdHMoU0FNUExFLCA1KSwgZW5zdXJlX2FzY2lpPUZhbHNlLCBpbmRlbnQ9MikpCgpwcmludCgnXG5b5YiG5bGC5p625p6E56S65oSPXScpCnByaW50KCcgIENMSSDlhaXlj6Mg4pSA4pSQJykKcHJpbnQoJyAgICAgICAgICAgIOKUnOKUgD4gc2VydmljZe+8iOmihuWfn+mAu+i+ke+8mnRva2VuaXplL3N1bW1hcml6ZS9zdGF0c++8iScpCnByaW50KCcgIEhUVFAg5YWl5Y+jIOKUgOKUmCAgICAgICAgICDilIInKQpwcmludCgnICAgICAgICAgICAgICAgICAgICAgICAgdicpCnByaW50KCcgICAgICAgICAgICAgICAgICDnuq/lh73mlbDvvIzml6AgSU/vvIzmmJPmtYvor5UnKQoKcHJpbnQoJ1xuLS0tIOe7k+iuuiAtLS0nKQpwcmludCgn5oqK44CM5Lia5Yqh6KeE5YiZ44CN5YaZ5oiQ5LiN5L6d6LWWIENMSS9IVFRQIOeahOe6r+WHveaVsO+8jOS4pOS4quWFpeWPo+WPquWBmuWPguaVsOino+aekOS4jue7k+aenOW6j+WIl+WMluOAgicpCg==" />

实验 7-1 定义了三个纯函数：

- `tokenize(text)`：切词并过滤停用词
- `summarize(text, max_len)`：截断并加省略号
- `word_stats(text, top_n)`：统计词频、返回高频词

注意它们的关键特征：**不读文件、不发网络请求、不依赖任何框架**。输入什么就输出什么，同样是 `"abc"` 永远得到同样的结果。这种函数叫**纯函数**，它是项目里最该被保护的部分——因为它最容易测试、最容易复用。

```mermaid
flowchart TD
    subgraph 入口层
        A[CLI 解析参数]
        B[HTTP 解析 JSON]
    end
    subgraph 领域层
        C[tokenize / summarize / word_stats<br/>纯函数，零 IO]
    end
    A --> C
    B --> C
    C --> D[(统一返回结构<br/>ok / data / error)]
    D --> A
    D --> B
```

::: tip 为什么领域层不能有 IO
如果 `summarize` 里直接 `print()` 或直接读文件，HTTP 入口就很难复用它（你不希望调用接口时结果打到服务器控制台）。把 IO 推到最外层入口，领域层只做「数据进、数据出」，是分层架构最核心的一条纪律。
:::

## 3. 先跑实验：用 unittest 守住行为

<CodeRunner label="实验 7-2：unittest 测试领域层 + CLI 输出契约" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IHVuaXR0ZXN0CmltcG9ydCBpbwppbXBvcnQgc3lzCmltcG9ydCBqc29uCgpwcmludCgnPT09IOWunumqjCA3LTLvvJp1bml0dGVzdCDmtYvor5Xpoobln5/lsYIgKyBDTEkg6L6T5Ye65aWR57qmID09PVxuJykKCiMgLS0tLS0tLS0tLSDpoobln5/lsYLvvIjooqvmtYvku6PnoIHvvIzkuI7lrp7pqowgNy0xIOWQjOaehO+8iSAtLS0tLS0tLS0tClNUT1BXT1JEUyA9IHsn55qEJywgJ+S6hicsICflkownLCAn5pivJywgJ+WcqCcsICdhJywgJ3RoZScsICdpcycsICdhbmQnLCAndG8nLCAnb2YnfQoKZGVmIHRva2VuaXplKHRleHQpOgogICAgaW1wb3J0IHJlCiAgICB3b3JkcyA9IHJlLmZpbmRhbGwocidbXHdcdTRlMDAtXHU5ZmZmXSsnLCB0ZXh0Lmxvd2VyKCkpCiAgICByZXR1cm4gW3cgZm9yIHcgaW4gd29yZHMgaWYgdyBhbmQgdyBub3QgaW4gU1RPUFdPUkRTXQoKZGVmIHN1bW1hcml6ZSh0ZXh0LCBtYXhfbGVuPTUwKToKICAgIGltcG9ydCByZQogICAgY2xlYW4gPSByZS5zdWIocidccysnLCAnICcsIHRleHQpLnN0cmlwKCkKICAgIHJldHVybiBjbGVhbls6bWF4X2xlbl0gKyAoJy4uLicgaWYgbGVuKGNsZWFuKSA+IG1heF9sZW4gZWxzZSAnJykKCmRlZiB3b3JkX3N0YXRzKHRleHQsIHRvcF9uPTUpOgogICAgdG9rZW5zID0gdG9rZW5pemUodGV4dCkKICAgIGZyZXEgPSB7fQogICAgZm9yIHcgaW4gdG9rZW5zOgogICAgICAgIGZyZXFbd10gPSBmcmVxLmdldCh3LCAwKSArIDEKICAgIHJhbmtlZCA9IHNvcnRlZChmcmVxLml0ZW1zKCksIGtleT1sYW1iZGEga3Y6ICgta3ZbMV0sIGt2WzBdKSkKICAgIHJldHVybiB7J3RvdGFsX3Rva2Vucyc6IGxlbih0b2tlbnMpLCAndW5pcXVlJzogbGVuKGZyZXEpLCAndG9wJzogcmFua2VkWzp0b3Bfbl19CgojIC0tLS0tLS0tLS0g5Y2V5YWD5rWL6K+VIC0tLS0tLS0tLS0KY2xhc3MgVGVzdFRleHRTZXJ2aWNlKHVuaXR0ZXN0LlRlc3RDYXNlKToKICAgIGRlZiB0ZXN0X3Rva2VuaXplX2ZpbHRlcnNfc3RvcHdvcmRzKHNlbGYpOgogICAgICAgIHNlbGYuYXNzZXJ0RXF1YWwodG9rZW5pemUoJ1RoZSBBUEkgaXMgZmFzdCcpLCBbJ2FwaScsICdmYXN0J10pCgogICAgZGVmIHRlc3Rfc3VtbWFyaXplX3RydW5jYXRlcyhzZWxmKToKICAgICAgICBzZWxmLmFzc2VydEVxdWFsKHN1bW1hcml6ZSgnYWJjZGVmZ2hpaicsIDQpLCAnYWJjZC4uLicpCgogICAgZGVmIHRlc3Rfc3VtbWFyaXplX3Nob3J0X3RleHQoc2VsZik6CiAgICAgICAgc2VsZi5hc3NlcnRFcXVhbChzdW1tYXJpemUoJ2hpJywgMTApLCAnaGknKQoKICAgIGRlZiB0ZXN0X3dvcmRfc3RhdHNfY291bnRzKHNlbGYpOgogICAgICAgIHIgPSB3b3JkX3N0YXRzKCdhIGIgYiBjJywgMykKICAgICAgICBzZWxmLmFzc2VydEVxdWFsKHJbJ3RvdGFsX3Rva2VucyddLCAzKQogICAgICAgIHNlbGYuYXNzZXJ0RXF1YWwoclsndW5pcXVlJ10sIDIpCiAgICAgICAgc2VsZi5hc3NlcnRFcXVhbChyWyd0b3AnXVswXSwgKCdiJywgMikpCgpwcmludCgnW+i/kOihjCB1bml0dGVzdCDmtYvor5XlpZfku7ZdJykKc3VpdGUgPSB1bml0dGVzdC5kZWZhdWx0VGVzdExvYWRlci5sb2FkVGVzdHNGcm9tVGVzdENhc2UoVGVzdFRleHRTZXJ2aWNlKQpidWYgPSBpby5TdHJpbmdJTygpCnJlc3VsdCA9IHVuaXR0ZXN0LlRleHRUZXN0UnVubmVyKHN0cmVhbT1idWYsIHZlcmJvc2l0eT0yKS5ydW4oc3VpdGUpCnByaW50KGJ1Zi5nZXR2YWx1ZSgpKQpwcmludChmJyAg5rWL6K+V57uT5p6cOiBydW49e3Jlc3VsdC50ZXN0c1J1bn0gZmFpbHVyZXM9e2xlbihyZXN1bHQuZmFpbHVyZXMpfSBlcnJvcnM9e2xlbihyZXN1bHQuZXJyb3JzKX0nKQoKIyAtLS0tLS0tLS0tIENMSSDovpPlh7rlpZHnuqYgLS0tLS0tLS0tLQpkZWYgY2xpX2hhbmRsZXIoY29tbWFuZCwgdGV4dCwgbWF4X2xlbj0yMCk6CiAgICBpZiBjb21tYW5kID09ICdzdW1tYXJpemUnOgogICAgICAgIHJldHVybiB7J29rJzogVHJ1ZSwgJ2RhdGEnOiB7J3N1bW1hcnknOiBzdW1tYXJpemUodGV4dCwgbWF4X2xlbil9fQogICAgaWYgY29tbWFuZCA9PSAnc3RhdHMnOgogICAgICAgIHJldHVybiB7J29rJzogVHJ1ZSwgJ2RhdGEnOiB3b3JkX3N0YXRzKHRleHQpfQogICAgcmV0dXJuIHsnb2snOiBGYWxzZSwgJ2Vycm9yJzogZid1bmtub3duIGNvbW1hbmQ6IHtjb21tYW5kfSd9CgpwcmludCgnXG5bQ0xJIOi+k+WHuuWlkee6pumqjOivge+8iOavj+S4quWRveS7pOi/lOWbnue7k+aehOWMliBKU09O77yJXScpCmZvciBjbWQsIHR4dCBpbiBbKCdzdW1tYXJpemUnLCAn6L+Z5piv5LiA5q615b6I6ZW/55qE5paH5pys55So5LqO5ryU56S65pGY6KaB5Yqf6IO9JyksCiAgICAgICAgICAgICAgICAgKCdzdGF0cycsICdGYXN0QVBJIGlzIGZhc3QgYW5kIFB5ZGFudGljIHZhbGlkYXRlcyB0aGUgQVBJJyksCiAgICAgICAgICAgICAgICAgKCdib2d1cycsICd3aGF0ZXZlcicpXToKICAgIG91dCA9IGNsaV9oYW5kbGVyKGNtZCwgdHh0KQogICAgbGluZSA9IGpzb24uZHVtcHMob3V0LCBlbnN1cmVfYXNjaWk9RmFsc2UpCiAgICBwcmludChmJyAge2NtZDoxMH0gLT4ge2xpbmV9JykKCnByaW50KCdcbi0tLSDnu5PorrogLS0tJykKcHJpbnQoJ+aKiumihuWfn+WHveaVsOW9k+iiq+a1i+WNleWFg++8jHVuaXR0ZXN0IOS8muWcqOavj+asoeaUueWKqOWQjuabv+S9oOWuiOS9j+ihjOS4uu+8mycpCnByaW50KCfnu5/kuIAgQ0xJL0hUVFAg55qE6L+U5Zue5L+h5bCBIHtvaywgZGF0YSwgZXJyb3J977yM5YmN56uv5LiO6ISa5pys6YO96IO956iz5a6a6Kej5p6Q44CCJykK" />

实验 7-2 做了两件事。首先，用 `unittest` 给领域函数写了四个测试：

```python
class TestTextService(unittest.TestCase):
    def test_tokenize_filters_stopwords(self):
        self.assertEqual(tokenize('The API is fast'), ['api', 'fast'])

    def test_summarize_truncates(self):
        self.assertEqual(summarize('abcdefghij', 4), 'abcd...')
    # ...
```

`python -m unittest` 跑一遍，4 个测试全绿。以后你改了 `summarize` 的实现，只要行为没变，测试还是绿；一旦不小心改坏了，立刻红给你看。**这就是「回归保护」**——测试是写给未来的自己的。

其次，实验演示了**统一返回信封**：

```python
def cli_handler(command, text, max_len=20):
    if command == 'summarize':
        return {'ok': True, 'data': {'summary': summarize(text, max_len)}}
    if command == 'stats':
        return {'ok': True, 'data': word_stats(text)}
    return {'ok': False, 'error': f'unknown command: {command}'}
```

无论 CLI 还是 HTTP，返回值都是 `{ok, data, error}` 结构。客户端只要判断 `ok` 就能知道成败，再从 `data` 或 `error` 取内容。**契约统一，调用方就不用为每个入口写不同的解析逻辑。**

::: warning 测试不是写给自己看的
好的测试要覆盖三类情况：**正常输入**（happy path）、**边界输入**（空字符串、刚好到上限）、**非法输入**（类型错、缺字段）。实验 7-2 覆盖了前两类，第 5 课的 Pydantic 负责挡第三类。三者合起来才完整。
:::

## 4. 讲透原理：项目的骨架怎么搭

### 4.1 需求拆解：从一句话到任务列表

拿到「做个文本处理工具」这种需求，第一步不是写代码，而是**拆成可验证的小块**：

| 编号 | 子任务 | 验收标准 |
|---|---|---|
| R1 | 领域函数 | `summarize`/`tokenize`/`stats` 纯函数实现 |
| R2 | CLI 入口 | `argparse` 解析参数，输出 JSON |
| R3 | HTTP 入口 | FastAPI 两个 POST 接口，Pydantic 校验 |
| R4 | 测试 | 领域层 4+ 测试全绿 |
| R5 | 工程化 | 配置、日志、`.gitignore`、README |
| R6 | 自检 | 按清单逐项确认 |

**先拆再写**的好处：每一块都能单独验证，出问题时定位范围小。这就是「分而治之」。

### 4.2 目录结构：每一层只干一件事

```
textcli/
├── src/
│   ├── __init__.py
│   ├── config.py       # 配置：Settings.from_env()
│   ├── logger.py       # 日志：JsonFormatter
│   ├── domain.py       # 领域纯函数（实验 7-1 的三个函数）
│   ├── repository.py   # 存取层（本例可接 sqlite3 存历史）
│   ├── service.py      # 编排：调用 domain + repository
│   ├── api.py          # HTTP 入口（FastAPI）
│   └── cli.py          # CLI 入口（argparse）
├── tests/
│   └── test_domain.py  # 领域层测试（实验 7-2）
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

依赖方向是单向的：`api.py` / `cli.py` → `service.py` → `domain.py` / `repository.py`。**内层不知道外层的存在**——`domain.py` 里绝不会出现 `from fastapi import ...`。

```mermaid
flowchart LR
    CLI[cli.py] --> SVC[service.py]
    API[api.py] --> SVC
    SVC --> DOM[domain.py]
    SVC --> REPO[repository.py]
    DOM -.纯函数.-> OK[(无外部依赖)]
```

### 4.3 两个入口的实现

**CLI 入口**（`cli.py`）：

```python
import argparse
import json
from service import process

def main():
    parser = argparse.ArgumentParser(prog='textcli')
    parser.add_argument('command', choices=['summarize', 'stats'])
    parser.add_argument('--text', required=True)
    parser.add_argument('--max-len', type=int, default=50)
    args = parser.parse_args()

    result = process(args.command, args.text, args.max_len)
    print(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    main()
```

**HTTP 入口**（`api.py`）：

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from service import process

app = FastAPI()

class TextIn(BaseModel):
    text: str
    max_len: int = Field(default=50, ge=1, le=200)

@app.post('/summarize')
async def summarize(payload: TextIn):
    return process('summarize', payload.text, payload.max_len)

@app.post('/stats')
async def stats(payload: TextIn):
    return process('stats', payload.text)
```

两个入口都只做**翻译**：CLI 把命令行参数翻译成 `process(...)` 调用，HTTP 把 JSON 翻译成同样的调用。业务逻辑全在 `service.py` 和它调用的 `domain.py` 里——**只有一份**。

::: tip `if __name__ == '__main__'`
这行让 `cli.py` 被直接运行时才执行 `main()`，被其他模块 import 时不执行。这样测试代码可以安全地 `import cli` 而不触发命令行解析。第 3 课讲模块时埋下的伏笔，在这里兑现了。
:::

### 4.4 配置与日志接进来

用第 6 课的 `Settings` 和 `JsonFormatter`，在 `service.py` 里加日志：

```python
import logging
from config import settings
from logger import setup_logging

setup_logging()
log = logging.getLogger('textcli')

def process(command, text, max_len):
    log.info('处理请求', extra={'command': command, 'text_len': len(text)})
    try:
        if command == 'summarize':
            return {'ok': True, 'data': {'summary': summarize(text, max_len)}}
        if command == 'stats':
            return {'ok': True, 'data': word_stats(text)}
        return {'ok': False, 'error': f'unknown command: {command}'}
    except Exception as e:
        log.error('处理失败', extra={'error': str(e)})
        return {'ok': False, 'error': str(e)}
```

现在每次调用都有 INFO 日志，异常有 ERROR 日志，模型名、调试开关都从配置读。**一个脚本就此变成了「可观测、可配置」的服务。**

## 5. 从实验到交付：完整走一遍

### 5.1 实现顺序（推荐）

1. **先写 `domain.py` + 测试** → 跑 `python -m unittest`，绿了再往下。
2. **写 `service.py`** → 把领域函数包成统一信封。
3. **写 `cli.py`** → 跑一次命令行，确认输出 JSON。
4. **写 `api.py`** → 启动服务，`curl` 两个接口。
5. **接配置和日志** → 确认 `.env` 覆盖默认值。
6. **写 README + .gitignore** → 首次 `git commit`。

每一步都能单独验证。**测试先行**不是形式主义，而是让你在改第 4 步时，第 1 步的正确性依然有保障。

### 5.2 验证命令

```bash
# 单元测试
python -m unittest discover -s tests -v

# CLI 验证
python -m src.cli summarize --text "大模型应用开发很有趣" --max-len 8
python -m src.cli stats --text "FastAPI is fast and the API is clean"

# HTTP 验证
uvicorn src.api:app --reload
curl -X POST http://127.0.0.1:8000/summarize \
  -H 'Content-Type: application/json' \
  -d '{"text":"大模型应用开发很有趣","max_len":8}'
curl -X POST http://127.0.0.1:8000/stats \
  -H 'Content-Type: application/json' \
  -d '{"text":"FastAPI is fast"}'

# 文档
# 浏览器打开 http://127.0.0.1:8000/docs
```

### 5.3 阶段 1 自检清单

交付前逐项打勾。这不是形式——它就是你判断「我真的会了吗」的标尺：

| # | 检查项 | 通过标准 |
|---|---|---|
| 1 | 虚拟环境 | `sys.executable` 指向 `.venv`，`pip list` 有 fastapi/pydantic |
| 2 | 领域层 | 三个纯函数无 IO，测试 4+ 全绿 |
| 3 | CLI | 两个命令都输出合法 JSON |
| 4 | HTTP | 两个接口 `curl` 通，`/docs` 能打开 |
| 5 | 校验 | 传 `max_len=0` 返回 422 |
| 6 | 配置 | 设 `APP_DEBUG=true` 后行为变化，源码未改 |
| 7 | 日志 | 每次调用有 INFO 日志，格式为 JSON |
| 8 | 分层 | `domain.py` 不 import fastapi / sqlite3 |
| 9 | Git | `.env` 不在仓库里，有至少一次有意义的 commit |
| 10 | 文档 | README 写清安装、运行、测试三步 |

::: warning 最容易被跳过的一项
第 8 项「分层纪律」。初学者常图省事在 `domain.py` 里直接 `print()` 或 `import fastapi`，短期能跑，长期让测试和复用变成噩梦。**领域层的纯净是整个项目可维护性的地基。**
:::

## 6. 本课小结与自检

你现在应该能回答：

1. 为什么领域层要写成纯函数？把 IO 推到外层有什么好处？
2. CLI 和 HTTP 两个入口如何共用业务逻辑？它们各自负责什么？
3. 统一返回信封 `{ok, data, error}` 的收益是什么？
4. 为什么推荐「先写领域函数 + 测试，再写入口」的实现顺序？
5. 自检清单里，你认为最容易被忽略的是哪一项？为什么？

<details>
<summary>点击看参考答案</summary>

1. 纯函数无外部依赖、同样输入永远同样输出，因此易测试、易复用。IO 推到入口后，同一逻辑可被 CLI、HTTP、测试脚本任意调用而不产生副作用。
2. 两者都只把各自的输入（命令行参数 / JSON）翻译成 `service.process(...)` 调用。CLI 负责参数解析与打印，HTTP 负责 Pydantic 校验与 JSON 序列化，业务只在 service/domain 里有一份。
3. 调用方只需判断 `ok` 再取 `data` 或 `error`，不必为不同入口写不同解析；也便于统一错误处理和前端封装。
4. 领域层是地基，先用测试锁定其行为，后续接入口、改配置时都有回归保护；反过来先写入口会把业务逻辑和框架耦合，难拆难测。
5. 开放题。常见答案是「分层纪律」——在领域层里夹带 `print` 或框架依赖，短期无感，长期破坏可测试性与复用；也可能是「.gitignore 排除 .env」，漏掉就是安全事故。

</details>


## 8. 从项目到产品：还要补上什么

第 7 课的项目已经是个完整的小系统。但如果你要把它交给别人用，还有几层要考虑。

### 8.1 README：项目的门面

一个好 README 让陌生人 3 分钟内跑起来。必备四段：

```markdown
# textcli · 文本处理小工具

一句话说明：同时提供 CLI 和 HTTP 接口的文本摘要/统计工具。

## 安装
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

## 使用
CLI:  python -m src.cli summarize --text "..." --max-len 20
HTTP: uvicorn src.api:app --reload  然后访问 /docs

## 测试
python -m unittest discover -s tests -v
```

::: tip README 是写给「未来的陌生人」的
包括三个月后的你自己。别假设读者知道你当时的思路。写清楚「能做什么、怎么跑、怎么验证」三件事，比长篇设计文档有用得多。
:::

### 8.2 错误处理：让失败也可预测

实验 7-2 的 `{ok, data, error}` 是一个好的开始，但还不够。生产级错误应该带**错误码**，而不是只有自然语言：

```python
ERRORS = {
    'EMPTY_TEXT': ('text 不能为空', 422),
    'TOO_LONG': ('文本超过上限', 422),
    'INTERNAL': ('服务内部错误', 500),
}

def fail(code):
    msg, status = ERRORS[code]
    return {'ok': False, 'error': {'code': code, 'message': msg}}
```

前端遇到 `error.code == 'TOO_LONG'` 可以显示特定提示；遇到 `INTERNAL` 引导用户稍后重试。**机器可读的错误码 + 人可读的消息**，两者缺一不可。

### 8.3 为「真实大模型」留出升级口

这个项目现在用纯文本函数。将来要接入真实模型，只需替换领域层的实现：

```python
# domain.py —— 现在的版本
def summarize(text, max_len=50):
    return text[:max_len]

# 未来的版本（接口不变）
async def summarize(text, max_len=50):
    resp = await model_client.chat(
        messages=[{'role': 'user', 'content': f'请用 {max_len} 字摘要：{text}'}]
    )
    return resp.content
```

调用方（`service.py`、`api.py`、`cli.py`）**一行都不用改**——因为契约没变。这就是分层架构的回报：**上层稳定，下层可替换**。你今天练的每一层，都是为了明天的这种替换做准备。

::: warning 异步传播
注意上面把 `summarize` 改成了 `async def`。异步是有「传染性」的：一旦领域层变异步，调用它的 `service.py` 也要 `await`，进而 `cli.py` 要用 `asyncio.run(main())`。所以设计初期就该想清楚「这个领域函数未来会不会变异步」——阶段 1 选纯函数是为了先跑通结构，阶段 2 接入模型时会自然过渡。
:::

## 9. 阶段 1 知识全景复盘

把七课的内容铺成一张图：

```mermaid
flowchart TB
    ENV[第1课 环境搭建<br/>解释器 / venv] --> PY[第2课 语法基础<br/>变量 / 容器 / 推导式]
    PY --> FN[第3课 函数模块<br/>拆分 / 复用]
    FN --> FILE[第4课 文件/JSON/异常<br/>数据交换与容错]
    FILE --> API[第5课 FastAPI<br/>HTTP / 校验 / 异步 / OpenAPI]
    FILE --> DB[第6课 数据库与工程<br/>SQL / 配置 / 日志 / Git]
    API --> PROJ[第7课 综合项目<br/>分层 / 双入口 / 测试 / 清单]
    DB --> PROJ
    PROJ --> NEXT[阶段2<br/>真实模型调用 / RAG / Agent]
```

这张图里没有「孤立的知识」：

- **类型注解**从第 2 课的语法，到第 5 课的 Pydantic 校验，再到第 6 课的 ORM 映射，一路复用。
- **函数拆分**从第 3 课的模块，到第 7 课的领域层/入口层，是同一个思想在不同尺度上的应用。
- **异常处理**从第 4 课的 `try/except`，到第 5 课的 422 响应，再到第 7 课的 `{ok, error}` 信封，层层递进。
- **测试**从第 4 课的「手动跑一下」，到第 7 课的 `unittest` 自动化，是质量意识的升级。

::: tip 费曼检验：你能讲给谁听
学完阶段 1，试着向不懂编程的朋友解释这三件事：① 为什么一个 Python 函数通过网络就能被别人调用？② 为什么数据要存数据库而不是文本文件？③ 为什么改代码前要先写测试？如果你能用日常类比讲清楚，说明真的懂了；如果卡在某个环节，那就是回去补的地方。
:::

## 10. 自检加强题（开口回答）

不看前面的内容，回答下面五个问题。答不上来的，回到对应课重跑实验。

1. **诊断题**：同事说「我 `pip install fastapi` 成功了，但 `import fastapi` 报 ModuleNotFoundError」。你的排查步骤是什么？（提示：第 1 课）
2. **设计题**：要做一个「用户上传文档 → 返回摘要」的接口，你会怎么定义 Pydantic 模型？用 GET 还是 POST？为什么？（提示：第 5 课）
3. **SQL 题**：写一个查询，找出 `score > 80` 的笔记按分数降序排列，只用参数化不用字符串拼接。（提示：第 6 课）
4. **架构题**：为什么 `domain.py` 里不该出现 `print()`？如果出现了，测试会受什么影响？（提示：第 7 课）
5. **综合题**：如果要把本项目的摘要功能换成调用真实大模型，哪些文件要改、哪些不用改？（提示：第 7 课 8.3）

<details>
<summary>点击看参考答案</summary>

1. 先跑 `sys.executable` 看当前解释器路径；再 `python -m pip show fastapi` 看是否装到了这个解释器里。常见原因是没激活虚拟环境，库装到了另一个环境。激活后重装即可。
2. 模型至少含 `file_content: str` 或 `file_url: str`、`max_len: int = Field(ge=1, le=500)`。用 POST——因为要传较大内容（URL 有长度限制）且生成不幂等。GET 只适合查询小参数。
3. `conn.execute('SELECT * FROM note WHERE score > ? ORDER BY score DESC', (80,))`。参数 `80` 通过 `?` 绑定，用户可控值永远不拼进 SQL 文本。
4. `print()` 产生副作用，让纯函数变不纯：测试时输出污染测试报告，且 HTTP 调用时结果会打到服务器控制台而非返回给客户端。领域层应保持「数据进、数据出」。
5. 只需改 `domain.py` 里 `summarize` 的实现（变成 async 调用模型）。`service.py`、`api.py`、`cli.py` 的调用契约不变——但异步会向上传播，这些文件里的调用处要加 `await`/`asyncio.run`。这正是分层架构「替换实现不改契约」的价值与代价。

</details>


## 11. 常见失败模式与对策

即使按清单做了，项目仍可能以可预测的方式失败。提前认识它们，出问题时就不会慌。

| 失败模式 | 典型症状 | 对策 |
|---|---|---|
| 领域层被污染 | 测试输出里混着业务日志，HTTP 调用时结果打到控制台 | 把 IO 移到入口层，领域函数只返回数据 |
| 契约漂移 | 改了返回字段名，CLI 正常但前端全白屏 | 用 Pydantic 模型定义响应，加契约测试 |
| 配置硬编码 | 换台电脑要改代码才能跑 | 所有环境差异走 `Settings.from_env()` |
| 测试依赖顺序 | 单独跑某个测试失败，全套跑却通过 | 每个测试自造数据、自清状态，不共享可变全局 |
| 错误吞掉 | 接口永远返回 200，失败也看不出来 | 用状态码 + `{ok, error}` 明确表达失败 |
| 异步误用 | 加了 `async` 反而更慢 | 只在真正等待 IO 的地方 `await`，别在纯计算里用 |

::: warning 最隐蔽的一种：测试依赖顺序
比如测试 A 往全局列表里加了一条数据，测试 B 假设这条数据存在。单独跑 B 就失败。这种 bug 在开发时不易发现，CI 上随机崩。**原则**：测试之间零依赖，每个测试自己准备数据、自己清理。
:::

## 12. 写给阶段 2 的自己：这张骨架会怎么用

你现在可能会觉得「为一个文本小工具搞这么多层，有点过度」。等到阶段 2 接入真实模型，你会发现每一层都刚好派上用场：

- **领域层**会变成包装模型调用的函数——仍是「输入文本、输出结果」的纯接口（只是变成 async）。
- **服务层**会负责重试、超时、缓存、错误转换——这些横切关注点不该塞进领域函数。
- **入口层**（CLI + HTTP）完全不变——前端和脚本继续用同样的请求格式。
- **测试**会把模型调用 mock 掉，只测你自己的编排逻辑——这就是分层带来的可测试性。

**你现在搭的不是「文本处理工具」，而是「任何 AI 应用的骨架」**。文本处理只是个容易验证的填充物。等换成大模型、换成向量检索、换成 Agent 调度，骨架不动，只换血肉。这是阶段 1 最值得带走的东西。

## 7. 阶段 1 收官：你建立了什么

回头看这七课，你走过了一条完整的路：

```
环境搭建 → 语法基础 → 函数模块 → 文件/JSON/异常
        → FastAPI 接口 → 数据库与工程习惯 → 综合项目
```

你掌握的不只是几个库的名字，而是一套**可迁移的思维框架**：

- **先实验，后结论**——看到一个机制，先拆开跑一遍，再谈原理。
- **声明式代替手工**——Pydantic 管校验、ORM 管映射、类型注解管契约。
- **分层隔离**——入口、业务、存储各司其职，内层不依赖外层。
- **测试守护**——纯函数 + unittest，让改动有安全网。
- **工程化**——配置、日志、Git、清单，让脚本变成能交付的系统。

这套框架在阶段 2、阶段 3 依然成立。当你写 RAG 系统时，检索函数是领域层，FastAPI 是入口，向量库是存储；当你写 Agent 时，调度逻辑是领域层，工具调用是外部 IO。**壳子在变，骨架不变。**

准备好进入下一阶段了吗？那里我们会把「文本处理」升级成「调用真实大模型」——但接口契约、分层、测试，你都已经会了。
