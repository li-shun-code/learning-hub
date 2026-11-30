# 阶段1 第4课 · 文件、JSON 与异常处理

> 前几课我们造出了请求对象、拆好了函数模块，但数据还停在内存里。真实应用必须面对三件事：配置从文件读、API 响应是 JSON 字符串、网络随时可能失败。
> 这一课把这三件事一次讲透。学完你会明白：为什么 `with open(...)` 比裸 `open()` 安全，为什么 `json.loads()` 经常要包在 `try` 里，以及一个配置文件的报错怎么一路追溯到根因。

## 1. 诊断式开篇：AI 应用的三条数据通道

任何一个大模型应用，数据都在三条通道里流动：

```
   ① 配置通道                ② 请求通道                 ③ 响应通道
config.json / .env        Python 对象 → JSON         JSON → Python 对象
      ↓ 读取                    ↓ 序列化                  ↓ 反序列化
  程序配置参数            HTTP 请求体发送            提取回复内容
      ↓                        ↓                          ↓
  模型名/温度/密钥          model.temperature        choices[0].message
```

**诊断问题**：

- 配置文件写到一半程序崩了，文件会不会损坏？
- API 返回了格式错误的 JSON，你的程序会直接崩溃吗？
- 一个 `KeyError` 到底该在哪里捕获、在哪里抛出？

这些问题分别对应本课的三大主题：**文件与上下文管理器**、**JSON 序列化**、**异常层级与处理**。

## 2. 先跑实验：JSON 序列化与异常捕获

<CodeRunner label="实验 4-1：JSON 序列化与反序列化" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IGpzb24KZnJvbSBjb2xsZWN0aW9ucyBpbXBvcnQgQ291bnRlcgpmcm9tIGRhdGV0aW1lIGltcG9ydCBkYXRldGltZQoKcHJpbnQoJz09PSDlrp7pqowgNC0x77yaSlNPTiDluo/liJfljJbkuI7lj43luo/liJfljJYgPT09JykKCmFwaV9yZXNwb25zZSA9ICcnJ3sKICAiaWQiOiAiY21wbC1hYmMxMjMiLAogICJvYmplY3QiOiAiY2hhdC5jb21wbGV0aW9uIiwKICAiY3JlYXRlZCI6IDE3MDAwMDAwMDAsCiAgIm1vZGVsIjogImRlbW8tbW9kZWwiLAogICJjaG9pY2VzIjogWwogICAgeyJpbmRleCI6IDAsICJtZXNzYWdlIjogeyJyb2xlIjogImFzc2lzdGFudCIsICJjb250ZW50IjogIkhlbGxvISBIb3cgY2FuIEkgaGVscD8ifSwgImZpbmlzaF9yZWFzb24iOiAic3RvcCJ9CiAgXSwKICAidXNhZ2UiOiB7InByb21wdF90b2tlbnMiOiA5LCAiY29tcGxldGlvbl90b2tlbnMiOiA3LCAidG90YWxfdG9rZW5zIjogMTZ9Cn0nJycKCnByaW50KCfljp/lp4vlk43lupTvvIjlrZfnrKbkuLLvvInnsbvlnos6JywgdHlwZShhcGlfcmVzcG9uc2UpLl9fbmFtZV9fKQpkYXRhID0ganNvbi5sb2FkcyhhcGlfcmVzcG9uc2UpCnByaW50KCdqc29uLmxvYWRzIOWQjuexu+WeiyAgICAgOicsIHR5cGUoZGF0YSkuX19uYW1lX18pCnByaW50KCfpobblsYLplK4gICAgICAgICAgICAgICAgIDonLCBsaXN0KGRhdGEua2V5cygpKSkKcHJpbnQoJ+WKqeaJi+WbnuWkjeWGheWuuSAgICAgICAgICAgOicsIGRhdGFbJ2Nob2ljZXMnXVswXVsnbWVzc2FnZSddWydjb250ZW50J10pCnByaW50KCfmgLsgdG9rZW4g5pWwICAgICAgICAgICAgOicsIGRhdGFbJ3VzYWdlJ11bJ3RvdGFsX3Rva2VucyddKQoKcHJpbnQoKQpwcmludCgnPT09IGR1bXBz77ya5oqKIFB5dGhvbiDlr7nosaHlhpnlm54gSlNPTiA9PT0nKQpjb21wYWN0ID0ganNvbi5kdW1wcyhkYXRhLCBzZXBhcmF0b3JzPSgnLCcsICc6JykpCnByZXR0eSA9IGpzb24uZHVtcHMoZGF0YSwgZW5zdXJlX2FzY2lpPUZhbHNlLCBpbmRlbnQ9MikKcHJpbnQoJ+e0p+WHkeaooeW8j+mVv+W6piAgICAgICAgICA6JywgbGVuKGNvbXBhY3QpKQpwcmludCgn576O5YyW5qih5byP5YmNIDYwIOWtl+espiAgICA6JywgcmVwcihwcmV0dHlbOjYwXSkpCnByaW50KCflvoDov5TkuIDoh7TmgKcgICAgICAgICAgICA6JywganNvbi5sb2Fkcyhjb21wYWN0KSA9PSBkYXRhKQoKcHJpbnQoKQpwcmludCgnPT09IOS4reaWh+S4jueJueauiuWAvOWkhOeQhu+8iGVuc3VyZV9hc2NpaSAvIGRlZmF1bHTvvIkgPT09JykKY24gPSB7J3Byb21wdCc6ICfor7fnlKjkuK3mloflm57nrZQnLCAndGVtcGVyYXR1cmUnOiAwLjV9CnByaW50KCdlbnN1cmVfYXNjaWk9VHJ1ZSAgICAgOicsIGpzb24uZHVtcHMoY24pKQpwcmludCgnZW5zdXJlX2FzY2lpPUZhbHNlICAgIDonLCBqc29uLmR1bXBzKGNuLCBlbnN1cmVfYXNjaWk9RmFsc2UpKQpwcmludCgnTm9uZSAtPiBudWxsICAgICAgICAgIDonLCBqc29uLmR1bXBzKHsneCc6IE5vbmV9KSkKcHJpbnQoJ2RhdGV0aW1lIOmcgCBkZWZhdWx0ICAgOicsIGpzb24uZHVtcHMoeyd0JzogZGF0ZXRpbWUoMjAyNCwgMSwgMSl9LCBkZWZhdWx0PWxhbWJkYSBvOiBvLmlzb2Zvcm1hdCgpKSkKCnByaW50KCkKcHJpbnQoJz09PSDlvILluLjlpITnkIbvvJrmjZXojrcgSlNPTiDop6PmnpDplJnor68gPT09JykKYmFkX3BheWxvYWRzID0gWyd7IngiOiAxfScsICdub3QganNvbicsICd7IngiOiAnLCAnJ10KZm9yIHBheWxvYWQgaW4gYmFkX3BheWxvYWRzOgogICAgdHJ5OgogICAgICAgIG9iaiA9IGpzb24ubG9hZHMocGF5bG9hZCkKICAgICAgICBwcmludChmJyAg6L6T5YWlIHtwYXlsb2FkIXI6MTJ9IC0+IOino+aekOaIkOWKnzoge29ian0nKQogICAgZXhjZXB0IGpzb24uSlNPTkRlY29kZUVycm9yIGFzIGV4YzoKICAgICAgICBwcmludChmJyAg6L6T5YWlIHtwYXlsb2FkIXI6MTJ9IC0+IOino+aekOWksei0pToge2V4Yy5tc2d9ICjkvY3nva4ge2V4Yy5wb3N9KScpCgpwcmludCgpCnByaW50KCc9PT0g566A5Y2V57uf6K6h77ya57uf6K6h5ZON5bqU6YeM5q+P5Liq6ZSu5Ye6546w5qyh5pWwID09PScpCmRlZiBjb3VudF9rZXlzKG9iaiwgY291bnRlcj1Ob25lKToKICAgIGlmIGNvdW50ZXIgaXMgTm9uZToKICAgICAgICBjb3VudGVyID0gQ291bnRlcigpCiAgICBpZiBpc2luc3RhbmNlKG9iaiwgZGljdCk6CiAgICAgICAgZm9yIGssIHYgaW4gb2JqLml0ZW1zKCk6CiAgICAgICAgICAgIGNvdW50ZXJba10gKz0gMQogICAgICAgICAgICBjb3VudF9rZXlzKHYsIGNvdW50ZXIpCiAgICBlbGlmIGlzaW5zdGFuY2Uob2JqLCBsaXN0KToKICAgICAgICBmb3IgaXRlbSBpbiBvYmo6CiAgICAgICAgICAgIGNvdW50X2tleXMoaXRlbSwgY291bnRlcikKICAgIHJldHVybiBjb3VudGVyCgpjb3VudHMgPSBjb3VudF9rZXlzKGRhdGEpCnByaW50KCfplK7lh7rnjrDpopHmrKEgICAgICAgICAgICA6JywgZGljdChjb3VudHMubW9zdF9jb21tb24oNikpKQo=" />

实验 4-1 用的是一份**高度仿真的模型响应**——字段结构和主流聊天 API 几乎一样。我们先看核心结论：

### 2.1 loads / dumps：两个方向

```python
data = json.loads(api_response)   # JSON 字符串 → Python 字典
text = json.dumps(data)           # Python 对象 → JSON 字符串
```

| 函数 | 输入 | 输出 | 用在什么时候 |
|---|---|---|---|
| `json.loads()` | JSON 格式字符串 | `dict` / `list` | 收到 API 响应后解析 |
| `json.load()` | 文件对象 | `dict` / `list` | 从 `.json` 配置文件读取 |
| `json.dumps()` | Python 对象 | JSON 字符串 | 构造请求体、写日志 |
| `json.dump()` | Python 对象 + 文件对象 | 写入文件 | 保存配置、缓存结果 |

实验里验证了往返一致性：`json.loads(json.dumps(data)) == data` 为 `True`。这意味着只要数据结构是 JSON 兼容的（字典、列表、字符串、数字、布尔、None），来回转换不会丢信息。

### 2.2 从响应里提取你要的内容

```python
content = data['choices'][0]['message']['content']
tokens = data['usage']['total_tokens']
```

这是你以后每天都要写的两行代码。模型响应是嵌套字典：

```
data
├── id, model, object, created
├── choices[]                    ← 候选回复列表
│   └── [0]
│       ├── message
│       │   ├── role: 'assistant'
│       │   └── content: 'Hello! ...'   ← 这是你要的
│       └── finish_reason: 'stop'
└── usage
    ├── prompt_tokens
    ├── completion_tokens
    └── total_tokens              ← 计费看这个
```

::: tip 为什么要留着 usage
`total_tokens` 直接决定你的 API 账单。在实际项目里，你应该把每次调用的 token 数记入日志或数据库。实验 4-1 最后用 `count_keys()` 递归统计了响应里每个键的出现次数，就是为了让你看清响应的结构层级。
:::

### 2.3 ensure_ascii 与中文

实验里对比了两种输出：

```python
json.dumps({'prompt': '请用中文回答'})
# '{"prompt": "\u8bf7\u7528\u4e2d\u6587\u56de\u7b54"}'

json.dumps({'prompt': '请用中文回答'}, ensure_ascii=False)
# '{"prompt": "请用中文回答"}'
```

默认情况下 `json.dumps` 会把非 ASCII 字符转义成 `\uXXXX`。功能上等价，但**可读性和字节数**不同。处理中文 prompt 时建议始终写 `ensure_ascii=False`。

### 2.4 JSON 不认识的东西：default 参数

```python
json.dumps({'t': datetime(2024, 1, 1)}, default=lambda o: o.isoformat())
```

`datetime` 对象不是 JSON 基本类型，直接 `dumps` 会抛 `TypeError`。`default=` 给它一个「翻译函数」，把不认识的对象转成字符串。以后遇到 Pydantic 模型、自定义类，同样的套路。

### 2.5 解析失败：JSONDecodeError

实验 4-1 故意喂了几个坏字符串：

| 输入 | 结果 |
|---|---|
| `'{"x": 1}'` | 成功 |
| `'not json'` | 失败：`Expecting value (位置 0)` |
| `'{"x": '` | 失败：`Expecting value (位置 6)` |
| `''` | 失败：`Expecting value (位置 0)` |

`json.JSONDecodeError` 里带着 `msg`（错误原因）和 `pos`（出错位置），这两个字段在调试时非常有用。**API 返回的并不总是合法 JSON**——网络超时可能返回 HTML 错误页，密钥错误可能返回一段纯文本。生产代码里 `json.loads()` 必须包在 `try/except` 里。

::: warning 别把 json.loads 的结果当字典直接用
即使是合法 JSON，也可能返回的是列表、字符串或 `null`。比如 `json.loads('"hello"')` 返回字符串，`json.loads('null')` 返回 `None`。取值前最好用 `isinstance(data, dict)` 确认一下结构。
:::

## 3. 讲透异常：层级、捕获与上下文管理器

### 3.1 异常不是一类，而是一棵树

所有异常都继承自 `BaseException`，但我们平时捕获的是 `Exception` 这一支：

```
BaseException
├── SystemExit          ← exit() 抛出，通常不捕获
├── KeyboardInterrupt   ← Ctrl+C，通常不捕获
└── Exception           ← 所有「程序错误」的基类
    ├── ValueError              ← 值不合法：int('abc')
    ├── TypeError               ← 类型不对：'a' + 1
    ├── LookupError
    │   ├── KeyError            ← 字典键不存在
    │   └── IndexError          ← 下标越界
    ├── ZeroDivisionError       ← 除零
    ├── OSError
    │   ├── FileNotFoundError   ← 文件不存在
    │   └── PermissionError     ← 权限不足
    └── json.JSONDecodeError    ← JSON 解析失败（继承 ValueError）
```

实验 4-2 验证了继承关系：`issubclass(KeyError, LookupError)` 为 `True`，`issubclass(ValueError, Exception)` 为 `True`。

::: warning 不要裸 except
`except:` 会连 `KeyboardInterrupt` 都吞掉，你连 Ctrl+C 都停不掉程序。至少写 `except Exception:`。更推荐具体捕获——只接你预期的异常，其他让程序暴露出来。

```python
# ❌ 太宽泛
try:
    ...
except:
    pass

# ✅ 精确
try:
    data = json.loads(text)
except json.JSONDecodeError as exc:
    logger.error(f'解析失败: {exc}')
```
:::

### 3.2 try / except / else / finally 的完整语义

实验 4-2 里的 `divide()` 展示了四件套：

```python
def divide(a, b):
    try:
        result = a / b          # 可能出错的代码
    except ZeroDivisionError:   # 出错时执行
        ...
        return None
    else:                       # 没出错时执行
        ...
        return result
    finally:                    # 无论如何都执行
        log_lines.append('FINALLY: cleanup done')
```

实验输出显示：无论成功还是失败，`finally` 都会跑。这就是**资源清理的黄金位置**——关文件、关数据库连接、释放锁，都放这里。

### 3.3 raise from：保留异常链

```python
try:
    int('not-a-number')
except ValueError as cause:
    raise RuntimeError('配置解析失败') from cause
```

输出会展示外层异常 `RuntimeError: 配置解析失败`，同时通过 `__cause__` 保留根因 `ValueError`。在 AI 应用里这非常实用：底层是「API 返回格式错误」，上层包装成「模型调用失败」，调试时还能顺着链条找到真正的根因。

## 4. 第二个实验：文件读写与上下文管理器

<CodeRunner label="实验 4-2：文件读写与异常层级（内存模拟）" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IGlvCgpwcmludCgnPT09IOWunumqjCA0LTLvvJrmlofku7bor7vlhpnkuI7lvILluLjlsYLnuqfvvIjlhoXlrZjmqKHmi5/vvIzml6DnnJ/lrp7mlofku7YgSU/vvIkgPT09JykKCiMg55SoIGlvLlN0cmluZ0lPIOaooeaLn+S4gOS4quKAnOmFjee9ruaWh+S7tuKAneWSjOKAnOaXpeW/l+aWh+S7tuKAne+8jOmBv+WFjeecn+WunuaWh+S7tiBJTwpjb25maWdfdGV4dCA9ICcnJ1thcHBdCm1vZGVsID0gZGVtby1tb2RlbAp0ZW1wZXJhdHVyZSA9IDAuNwptYXhfdG9rZW5zID0gNTEyCicnJwpsb2dfbGluZXMgPSBbXQoKIyAx77yJ5qih5ouf5YaZ5paH5Lu277yad2l0aCDkuIrkuIvmlofnrqHnkIblmajoh6rliqjlhbPpl63otYTmupAKd2l0aCBpby5TdHJpbmdJTygpIGFzIGY6CiAgICBmLndyaXRlKGNvbmZpZ190ZXh0KQogICAgY29uZmlnX2NvbnRlbnQgPSBmLmdldHZhbHVlKCkKcHJpbnQoJ+aooeaLn+WGmeWFpemFjee9ruWGheWuuSAgIDonLCByZXByKGNvbmZpZ19jb250ZW50Wzo0MF0pICsgJy4uLicpCnByaW50KCd3aXRoIOWdl+aJp+ihjOWujOavlSAgICAgOiDotYTmupDlt7Loh6rliqjph4rmlL7vvIjkuIrkuIvmlofnrqHnkIblmajnlJ/mlYjvvIknKQoKIyAy77yJ5qih5ouf6K+75paH5Lu25bm26YCQ6KGM6Kej5p6QCnBhcnNlZCA9IHt9CndpdGggaW8uU3RyaW5nSU8oY29uZmlnX2NvbnRlbnQpIGFzIGY6CiAgICBmb3IgbGluZSBpbiBmOgogICAgICAgIGxpbmUgPSBsaW5lLnN0cmlwKCkKICAgICAgICBpZiAnPScgaW4gbGluZSBhbmQgbm90IGxpbmUuc3RhcnRzd2l0aCgnWycpOgogICAgICAgICAgICBrLCB2ID0gbGluZS5zcGxpdCgnPScsIDEpCiAgICAgICAgICAgIHBhcnNlZFtrLnN0cmlwKCldID0gdi5zdHJpcCgpCnByaW50KCfop6PmnpDlkI7nmoTphY3nva7pobkgICAgIDonLCBwYXJzZWQpCgpwcmludCgpCnByaW50KCc9PT0g5byC5bi45bGC57qn77ya5o2V6I635Z+657G75LiO5a2Q57G7ID09PScpCmVycm9ycyA9IFsKICAgIFZhbHVlRXJyb3IoJ+aXoOaViOeahOaVsOWAvCcpLAogICAgS2V5RXJyb3IoJ21vZGVsJyksCiAgICBUeXBlRXJyb3IoJ+exu+Wei+S4jeWMuemFjScpLAogICAgWmVyb0RpdmlzaW9uRXJyb3IoJ+mZpOmbticpLApdCmZvciBleGMgaW4gZXJyb3JzOgogICAgdHJ5OgogICAgICAgIHJhaXNlIGV4YwogICAgZXhjZXB0IFZhbHVlRXJyb3IgYXMgdmU6CiAgICAgICAgcHJpbnQoZicgIHt0eXBlKGV4YykuX19uYW1lX186MTh9IC0+IOiiqyBWYWx1ZUVycm9yIOaNleiOtzoge3ZlfScpCiAgICBleGNlcHQgRXhjZXB0aW9uIGFzIGU6CiAgICAgICAgcHJpbnQoZicgIHt0eXBlKGV4YykuX19uYW1lX186MTh9IC0+IOiiq+mAmueUqCBFeGNlcHRpb24g5o2V6I63OiB7ZX0nKQoKcHJpbnQoKQpwcmludCgnPT09IOW8guW4uOe7p+aJv+WFs+ezu+mqjOivgSA9PT0nKQpwcmludCgnS2V5RXJyb3Ig5pivIExvb2t1cEVycm9yIOWtkOexuyA6JywgaXNzdWJjbGFzcyhLZXlFcnJvciwgTG9va3VwRXJyb3IpKQpwcmludCgnVmFsdWVFcnJvciDmmK8gRXhjZXB0aW9uIOWtkOexuyA6JywgaXNzdWJjbGFzcyhWYWx1ZUVycm9yLCBFeGNlcHRpb24pKQpwcmludCgnRXhjZXB0aW9uIOaYryBCYXNlRXhjZXB0aW9uIOWtkOexuzonLCBpc3N1YmNsYXNzKEV4Y2VwdGlvbiwgQmFzZUV4Y2VwdGlvbikpCgpwcmludCgpCnByaW50KCc9PT0gdHJ5IC8gZXhjZXB0IC8gZWxzZSAvIGZpbmFsbHkg5a6M5pW05rWB56iLID09PScpCmRlZiBkaXZpZGUoYSwgYik6CiAgICB0cnk6CiAgICAgICAgcmVzdWx0ID0gYSAvIGIKICAgIGV4Y2VwdCBaZXJvRGl2aXNpb25FcnJvcjoKICAgICAgICBsb2dfbGluZXMuYXBwZW5kKCdFUlJPUjogZGl2aXNpb24gYnkgemVybycpCiAgICAgICAgcmV0dXJuIE5vbmUKICAgIGVsc2U6CiAgICAgICAgbG9nX2xpbmVzLmFwcGVuZCgnT0s6IGRpdmlkZWQgc3VjY2Vzc2Z1bGx5JykKICAgICAgICByZXR1cm4gcmVzdWx0CiAgICBmaW5hbGx5OgogICAgICAgIGxvZ19saW5lcy5hcHBlbmQoJ0ZJTkFMTFk6IGNsZWFudXAgZG9uZScpCgpwcmludCgnZGl2aWRlKDEwLCAyKSAgICAgIDonLCBkaXZpZGUoMTAsIDIpKQpwcmludCgnZGl2aWRlKDEsIDApICAgICAgIDonLCBkaXZpZGUoMSwgMCkpCnByaW50KCfml6Xlv5fntK/np68gICAgICAgICAgIDonLCBsb2dfbGluZXMpCgpwcmludCgpCnByaW50KCc9PT0gcmFpc2UgZnJvbe+8muS/neeVmeW8guW4uOmTvu+8iOiwg+ivlSBBUEkg6LCD55So5pe25pyJ55So77yJID09PScpCnRyeToKICAgIHRyeToKICAgICAgICBpbnQoJ25vdC1hLW51bWJlcicpCiAgICBleGNlcHQgVmFsdWVFcnJvciBhcyBjYXVzZToKICAgICAgICByYWlzZSBSdW50aW1lRXJyb3IoJ+mFjee9ruino+aekOWksei0pScpIGZyb20gY2F1c2UKZXhjZXB0IFJ1bnRpbWVFcnJvciBhcyBlcnI6CiAgICBwcmludCgn5aSW5bGC5byC5bi4ICAgICAgICAgICA6JywgZXJyKQogICAgcHJpbnQoJ+agueWboOW8guW4uCAgICAgICAgICAgOicsIHJlcHIoZXJyLl9fY2F1c2VfXykpCg==" />

### 4.1 为什么用 with

实验 4-2 用 `io.StringIO` 模拟文件（避免真实文件 IO，符合 Judge0 沙箱限制），但语法和真实文件完全一样：

```python
with open('config.ini', 'r', encoding='utf-8') as f:
    for line in f:
        ...
# 离开 with 块，文件自动关闭，即使中间抛异常也会关
```

不用 `with` 的写法：

```python
f = open('config.ini', encoding='utf-8')
data = f.read()      # 如果这里抛异常，f.close() 永远不会被调用
f.close()
```

文件描述符是有限资源。忘记关闭，程序跑久了会报 `Too many open files`。`with` 语句（上下文管理器协议）保证退出时一定调用 `__exit__` 清理资源。

::: tip 读取配置的标准写法
```python
import json
with open('config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)
```
注意是 `json.load`（不带 s），直接接收文件对象。写文件时对应 `json.dump(config, f, ensure_ascii=False, indent=2)`。
:::

### 4.2 文本文件 vs 二进制文件

| 模式 | 含义 | 用途 |
|---|---|---|
| `'r'` | 只读文本 | 读配置、读 prompt 模板 |
| `'w'` | 写文本（覆盖） | 保存结果 |
| `'a'` | 追加文本 | 写日志 |
| `'rb'` / `'wb'` | 二进制 | 图片、模型权重文件 |
| `'r+'` | 读写 | 少用，容易出错 |

**永远显式指定 `encoding='utf-8'`**。不写的话 Windows 默认用 GBK（或系统区域编码），读到中文配置文件就会乱码或抛 `UnicodeDecodeError`。

### 4.3 配置文件的演进路线

实验 4-2 模拟了一个 INI 风格的配置文件（`key = value`）。真实项目的演进通常是：

```
硬编码常量  →  config.json  →  .env 环境变量  →  配置类（Pydantic Settings）
```

- **硬编码**：`MODEL = 'gpt-4o'`，改一次要动代码
- **config.json**：能放嵌套结构，但密钥提交到 Git 就泄露了
- **.env 文件**：密钥放环境变量，配合 `python-dotenv` 读取（第 6 课会讲）
- **Pydantic Settings**：把环境变量自动映射成带校验的配置对象

无论哪种形式，底层都是本课的「读文件 → 解析 → 处理异常」三板斧。

### 4.4 写入的原子性：一个进阶提醒

直接 `open('config.json', 'w')` 后写入，如果写到一半进程崩溃，文件会损坏。生产做法是**先写临时文件再替换**：

```python
import os
with open('config.json.tmp', 'w', encoding='utf-8') as f:
    json.dump(config, f, ensure_ascii=False, indent=2)
os.replace('config.json.tmp', 'config.json')   # 原子替换
```

`os.replace` 在同一文件系统上是原子操作，要么全成功要么全失败。阶段 1 不必强求，但你要知道「直接覆盖写」有这个风险。

## 5. 一张对照表：把四课串起来

| 需求 | 用到的知识 | 出处 |
|---|---|---|
| 建干净环境 | `venv` / `pip` / `requirements.txt` | 第 1 课 |
| 存 prompt 和消息 | `str` / `list` / `dict` | 第 2 课 |
| 批量清洗输入 | 推导式 / 切片 / `.strip()` | 第 2 课 |
| 封装请求构造 | 函数 + `*` 关键字参数 | 第 3 课 |
| 拆分代码文件 | 模块 + `__all__` | 第 3 课 |
| 请求参数建模 | `@dataclass` | 第 3 课 |
| 读配置文件 | `with open()` + `json.load()` | 第 4 课 |
| 解析 API 响应 | `json.loads()` + `JSONDecodeError` | 第 4 课 |
| 处理调用失败 | `try/except/finally` + `raise from` | 第 4 课 |

这四课合起来，就是你写 FastAPI 服务、调用大模型 API 所需的全部 Python 基础。后面的课程只是在这些地基上叠加框架知识。

## 6. 本课小结与自检

你现在应该能回答：

1. `json.loads()` 和 `json.load()` 的区别是什么？分别用在什么场景？
2. 为什么处理中文时要写 `ensure_ascii=False`？
3. `except:` 和 `except Exception:` 有什么区别？为什么前者危险？
4. `try/except/else/finally` 里，哪一段保证执行？适合放什么代码？
5. `with open(...)` 相比裸 `open()` 的优势是什么？
6. 实验 4-2 里 `issubclass(KeyError, LookupError)` 为 True 说明了什么？

<details>
<summary>点击看参考答案</summary>

1. `loads` 接收 JSON 字符串，`load` 接收文件对象。前者用于解析 API 响应文本，后者用于读取 `.json` 文件。
2. 默认会把中文转成 `\uXXXX` 转义序列，可读性差且字节数更多。`ensure_ascii=False` 保留原字符。
3. `except:` 连 `KeyboardInterrupt`、`SystemExit` 都捕获，可能让程序无法用 Ctrl+C 停止。`except Exception:` 只捕获程序错误，是更安全的最低限度。
4. `finally` 保证执行，适合放资源清理（关文件、关连接、释放锁）。
5. `with` 是上下文管理器，退出代码块时自动调用清理逻辑关闭文件，即使中途抛异常也不会泄漏文件描述符。
6. 说明 `KeyError` 是 `LookupError` 的子类，所以 `except LookupError` 能同时捕获 `KeyError` 和 `IndexError`。捕获基类可以一次处理一类相关异常。

</details>

## 7. 下一课提示

Python 基础到此闭环。第 5 课进入 **FastAPI 接口开发**：你会用第 3 课的 Pydantic 模型做请求校验，用第 4 课的异常处理返回友好的错误信息，用第 1 课的环境跑起一个真正的 HTTP 服务。前面四课的所有知识，都会在那一课里同时登场。
