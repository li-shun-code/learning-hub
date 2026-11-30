# 阶段1 第2课 · Python 核心语法（AI 应用视角）

> 市面上讲 Python 语法的书，会花大量篇幅教你 `while` 循环打印九九乘法表。但大模型应用开发里，你 90% 的时间在处理**字符串、列表、字典**——它们分别对应 prompt 文本、消息序列、请求参数。
> 这一课我们不写乘法表。所有实验都围绕「用户输入的 prompt 怎么变成结构化数据」展开，学完你就能看懂任何大模型 SDK 的输入输出。

## 1. 诊断式开篇：AI 应用的输入到底是什么

先看一段真实的大模型 API 请求（简化后）：

```python
messages = [
    {'role': 'system', 'content': '你是一个编程助手。'},
    {'role': 'user', 'content': '用 Python 写个快排。'},
]
params = {
    'model': 'gpt-4o-mini',
    'temperature': 0.7,
    'max_tokens': 512,
}
```

就这么两段东西：**一个列表 + 一个字典**。列表里装的是字典，字典里是字符串。

**诊断问题**：你能说出上面每个值的类型吗？知道 `messages.append(...)` 和 `content.strip()` 的区别吗？如果用户输入里有多余空行，你怎么批量清理？

这些就是本课要解决的问题。我们不把 Python 当通用语言学，而是把它当**处理 prompt 的工具**来学。

## 2. 先跑实验：看清变量、类型与容器

<CodeRunner label="实验 2-1：变量类型与容器行为" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IGtleXdvcmQKaW1wb3J0IGJ1aWx0aW5zCmZyb20gY29sbGVjdGlvbnMgaW1wb3J0IENvdW50ZXIKCnByaW50KCc9PT0g5a6e6aqMIDItMe+8muWPmOmHj+exu+Wei+S4juWuueWZqOihjOS4uiA9PT0nKQoKcHJvbXB0ID0gJyAgV3JpdGUgYSBQeXRob24gZnVuY3Rpb24gdG8gc3VtbWFyaXplIHRleHQuICAnCnRlbXBlcmF0dXJlID0gMC43Cm1heF90b2tlbnMgPSA1MTIKbWVzc2FnZXMgPSBbeydyb2xlJzogJ3N5c3RlbScsICdjb250ZW50JzogJ1lvdSBhcmUgYSBoZWxwZXIuJ30sCiAgICAgICAgICAgIHsncm9sZSc6ICd1c2VyJywgJ2NvbnRlbnQnOiBwcm9tcHQuc3RyaXAoKX1dCmNvbmZpZyA9IHsnbW9kZWwnOiAnZGVtby1tb2RlbCcsICd0ZW1wZXJhdHVyZSc6IHRlbXBlcmF0dXJlLCAnbWF4X3Rva2Vucyc6IG1heF90b2tlbnN9CnRhZ3MgPSB7J3B5dGhvbicsICdjb2RpbmcnLCAncHl0aG9uJ30KCnByaW50KCdwcm9tcHQg5Y+Y6YeP57G75Z6LICAgOicsIHR5cGUocHJvbXB0KS5fX25hbWVfXykKcHJpbnQoJ3RlbXBlcmF0dXJlIOexu+WeiyAgOicsIHR5cGUodGVtcGVyYXR1cmUpLl9fbmFtZV9fKQpwcmludCgnbWF4X3Rva2VucyDnsbvlnosgICA6JywgdHlwZShtYXhfdG9rZW5zKS5fX25hbWVfXykKcHJpbnQoJ21lc3NhZ2VzIOexu+WeiyAgICAgOicsIHR5cGUobWVzc2FnZXMpLl9fbmFtZV9fLCAnfCDplb/luqY6JywgbGVuKG1lc3NhZ2VzKSkKcHJpbnQoJ2NvbmZpZyDnsbvlnosgICAgICAgOicsIHR5cGUoY29uZmlnKS5fX25hbWVfXywgJ3wg6ZSuOicsIHNvcnRlZChjb25maWcua2V5cygpKSkKcHJpbnQoJ3RhZ3Mg57G75Z6LICAgICAgICAgOicsIHR5cGUodGFncykuX19uYW1lX18sICd8IOWOu+mHjeWQjjonLCBzb3J0ZWQodGFncykpCgpwcmludCgpCnByaW50KCc9PT0g5Y+v5Y+YIHZzIOS4jeWPr+WPmO+8mkFJIOW6lOeUqOW4uOingeeahOWdkSA9PT0nKQppbW11dGFibGVfc3RyID0gcHJvbXB0Cm11dGFibGVfbGlzdCA9IG1lc3NhZ2VzCnByaW50KCflrZfnrKbkuLLmmK/lkKblj6/lk4jluIwgOicsIGlzaW5zdGFuY2UoaW1tdXRhYmxlX3N0ciwgc3RyKSwgJ3wg5LiN5Y+v5Y+Y57G75Z6L56S65L6LJykKbXV0YWJsZV9saXN0LmFwcGVuZCh7J3JvbGUnOiAnYXNzaXN0YW50JywgJ2NvbnRlbnQnOiAnJ30pCnByaW50KCfliJfooajov73liqDlkI7plb/luqYgICA6JywgbGVuKG11dGFibGVfbGlzdCksICfvvIjljp/lj5jph4/ooqvljp/lnLDkv67mlLnvvIknKQoKcHJpbnQoKQpwcmludCgnPT09IOaOqOWvvOW8j++8muS7jiBwcm9tcHQg6YeM5o+Q5Y+W5YWz6ZSu6K+NID09PScpCndvcmRzID0gcHJvbXB0LnN0cmlwKCkubG93ZXIoKS5yZXBsYWNlKCcuJywgJyAnKS5zcGxpdCgpCmxlbmd0aHMgPSBbbGVuKHcpIGZvciB3IGluIHdvcmRzXQp1cHBlcl9tYXAgPSB7dzogdy51cHBlcigpIGZvciB3IGluIHdvcmRzfQpsb25nX3dvcmRzID0gW3cgZm9yIHcgaW4gd29yZHMgaWYgbGVuKHcpID4gNV0KcHJpbnQoJ+WNleivjeWIl+ihqCAgICAgICAgIDonLCB3b3JkcykKcHJpbnQoJ+WQhOWNleivjemVv+W6piAgICAgICA6JywgbGVuZ3RocykKcHJpbnQoJ+Wkp+WGmeaYoOWwhCAgICAgICAgIDonLCB1cHBlcl9tYXApCnByaW50KCfplb/luqY+NSDnmoTljZXor40gICAgOicsIGxvbmdfd29yZHMpCgpwcmludCgpCnByaW50KCc9PT0g5YiH54mH5LiO5a2X56ym5Liy5aSE55CG77yI5Li6IHByb21wdCDlpITnkIbmiZPln7rnoYDvvIkgPT09JykKdGV4dCA9ICdIZWxsbywgdGhpcyBpcyBhIHByb21wdCBmb3IgTExNLicKcHJpbnQoJ+WOn+aWhyAgICAgICAgICAgICAgIDonLCB0ZXh0KQpwcmludCgn5YmNIDUg5Liq5a2X56ymICAgICAgICA6JywgcmVwcih0ZXh0Wzo1XSkpCnByaW50KCflkI4gNiDkuKrlrZfnrKYgICAgICAgIDonLCByZXByKHRleHRbLTY6XSkpCnByaW50KCfmjInpgJflj7fliIfliIYgICAgICAgICA6JywgdGV4dC5zcGxpdCgnLCcpKQpwcmludCgn5Y6756m65qC85bm25pu/5o2iICAgICAgIDonLCB0ZXh0LnN0cmlwKCkucmVwbGFjZSgnICcsICdfJykpCnByaW50KCfmmK/lkKbljIXlkKvlhbPplK7lrZcgTExNIDonLCAnTExNJyBpbiB0ZXh0KQoKcHJpbnQoKQpwcmludCgnPT09IFB5dGhvbiDlhbPplK7lrZfmlbDph4/vvIjor63oqIDln7rnoYDkuovlrp7vvIkgPT09JykKcHJpbnQoJ+WFs+mUruWtl+S4quaVsCAgICAgICAgIDonLCBsZW4oa2V5d29yZC5rd2xpc3QpKQpwcmludCgn6YOo5YiG5YWz6ZSu5a2X56S65L6LICAgICA6JywgJywgJy5qb2luKGtleXdvcmQua3dsaXN0WzoxMF0pKQpwcmludCgn5YaF572u5Ye95pWw5pWw6YePICAgICAgIDonLCBsZW4oZGlyKGJ1aWx0aW5zKSkpCnByaW50KCflrZfnrKbpopHmrKHnu5/orqEgICAgICAgOicsIGRpY3QoQ291bnRlcigncHJvbXB0JykpKQo=" />

实验里这些变量的类型，就是所有大模型 SDK 的通用语言：

| 变量名 | 类型 | 在 AI 应用里对应什么 |
|---|---|---|
| `prompt` | `str` | 用户输入 / 系统提示词 |
| `temperature` | `float` | 采样温度（控制随机性） |
| `max_tokens` | `int` | 最大生成长度 |
| `messages` | `list` | 多轮对话的消息序列 |
| `config` | `dict` | 请求参数 / 配置 |
| `tags` | `set` | 去重的标签集合 |

::: tip 类型不是装饰，是契约
当你看到 `messages: list[dict]`，你就知道它支持 `.append()`、能按下标取、能遍历。反之 `prompt: str` 是**不可变**的——`prompt[0] = 'H'` 会报错。理解「可变 vs 不可变」，才能在 `messages.append(...)` 和 `content = content.strip()` 之间做出正确选择。
:::

### 2.1 可变与不可变：实验里埋的坑

实验 2-1 里有一个重要观察：

```python
mutable_list = messages
mutable_list.append({'role': 'assistant', 'content': ''})
print(len(mutable_list))  # 从 2 变成 3
```

`mutable_list` 和 `messages` 指向**同一个列表对象**。这在 AI 应用里极易踩坑：

```python
def add_message(messages, new_msg):
    messages.append(new_msg)   # 调用方传进来的列表被原地改了！
    return messages
```

如果你没意识到这一点，会在调试「为什么对话历史莫名多了一条」时浪费半小时。**记住：列表、字典、集合是可变的；字符串、数字、元组是不可变的。**

### 2.2 推导式：批量处理 prompt 的利器

实验 2-1 里的三行是本节核心：

```python
words = prompt.strip().lower().replace('.', ' ').split()
lengths = [len(w) for w in words]
upper_map = {w: w.upper() for w in words}
long_words = [w for w in words if len(w) > 5]
```

这就是**推导式（comprehension）**：用一行代码从旧容器生成新容器。

- 列表推导式 `[表达式 for 元素 in 可迭代对象 if 条件]`
- 字典推导式 `{键: 值 for 元素 in 可迭代对象 if 条件}`
- 集合推导式 `{表达式 for ...}`

在 AI 应用里，推导式最常见的用途：

| 场景 | 推导式写法 |
|---|---|
| 清洗一批 prompt | `[p.strip() for p in raw_prompts]` |
| 提取消息内容 | `[m['content'] for m in messages if m['role'] == 'user']` |
| 构造请求参数 | `{k: v for k, v in params.items() if v is not None}` |
| 统计 token 分布 | `[len(t) for t in tokens]` |

::: warning 推导式别写太深
嵌套两层以上、带多个 `if` 的推导式可读性很差。AI 应用逻辑本来就复杂，代码要让人一眼看懂。超过两层的逻辑，老老实实写 `for` 循环。
:::

## 3. 切片与文本处理：prompt 工程的代码底座

实验 2-1 下半段演示了字符串处理：

```python
text = 'Hello, this is a prompt for LLM.'
text[:5]        # 'Hello'          前 5 个字符
text[-6:]       # 'r LLM.'         后 6 个字符
text.split(',') # ['Hello', ' this is a prompt for LLM.']
text.strip()    # 去掉首尾空白
text.replace(' ', '_')
'LLM' in text   # True，成员判断
```

**切片语法**：`序列[起点:终点:步长]`

```
  H  e  l  l  o  ,     t  h  i  s  ...
  0  1  2  3  4  5  6  7  8  9
 [   0  :  5  )   ← 含头不含尾
```

关键规则：

1. **含头不含尾**：`[0:5]` 取索引 0,1,2,3,4，不含 5。
2. **负数从尾部数**：`[-6:]` 取最后 6 个字符。
3. **省略即默认**：`[:5]` 起点默认 0，`[5:]` 终点默认到末尾。
4. **步长**：`[::2]` 每隔一个取一个，`[::-1]` 反转字符串。

在 prompt 处理里，切片和字符串方法常用来做这些事：

- **截断上下文**：`long_prompt[:2000]` 控制输入长度（注意中文按字符数算，不按字节）
- **提取关键段**：`response.split('```')[1]` 从模型输出里抠出代码块
- **标准化空白**：`' '.join(text.split())` 把多余空格/换行压成一个空格

::: tip 中文文本的长度陷阱
`len('你好')` 是 2，但 `'你好'.encode('utf-8')` 是 6 字节。模型的 token 数跟两者都不完全相等，但**按字符截断**通常比按字节截断安全（不会把 UTF-8 字符切一半变成乱码）。精确计算要用的 `tiktoken` 是第三方库，阶段 1 先不引入。
:::

## 4. 第二个实验：容器转换与结构化数据

<CodeRunner label="实验 2-2：容器转换与结构化数据建模" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IGpzb24KZnJvbSBjb2xsZWN0aW9ucyBpbXBvcnQgT3JkZXJlZERpY3QKCnByaW50KCc9PT0g5a6e6aqMIDItMu+8muWuueWZqOi9rOaNouS4jue7k+aehOWMluaVsOaNruW7uuaooSA9PT0nKQoKIyDmqKHmi5/kuIDmrrXnlKjmiLfovpPlhaXnmoQgcHJvbXB0IOS4juaooeWei+eahOWTjeW6lAp1c2VyX2lucHV0ID0gJ1N1bW1hcml6ZSB0aGlzOiBBSSBjb2RpbmcgaXMgZnVuLicKcmVzcG9uc2UgPSB7J2lkJzogJ2NtcGwtMTIzJywgJ2Nob2ljZXMnOiBbeyd0ZXh0JzogJ0FJIG1ha2VzIGNvZGluZyBmdW4uJywgJ2luZGV4JzogMH1dLAogICAgICAgICAgICAndXNhZ2UnOiB7J3Byb21wdF90b2tlbnMnOiA3LCAnY29tcGxldGlvbl90b2tlbnMnOiA1fX0KCnByaW50KCfljp/lp4vovpPlhaXnsbvlnosgICAgIDonLCB0eXBlKHVzZXJfaW5wdXQpLl9fbmFtZV9fKQpwcmludCgn5ZON5bqU57G75Z6LICAgICAgICAgOicsIHR5cGUocmVzcG9uc2UpLl9fbmFtZV9fKQpwcmludCgn5ZON5bqU6aG25bGC6ZSuICAgICAgIDonLCBsaXN0KHJlc3BvbnNlLmtleXMoKSkpCgpwcmludCgpCnByaW50KCc9PT0g5YiX6KGoIDwtPiDlhYPnu4QgPC0+IOmbhuWQiCDovazmjaIgPT09JykKcmF3X3RhZ3MgPSBbJ3Byb21wdCcsICdsbG0nLCAncHJvbXB0JywgJ2FpJ10KdGFnX3R1cGxlID0gdHVwbGUocmF3X3RhZ3MpCnRhZ19zZXQgPSBzZXQocmF3X3RhZ3MpCnByaW50KCfliJfooaggICAgICAgICAgICAgOicsIHJhd190YWdzKQpwcmludCgn6L2s5YWD57uE77yI5LiN5Y+v5Y+Y77yJIDonLCB0YWdfdHVwbGUpCnByaW50KCfovazpm4blkIjvvIjljrvph43vvIkgICA6Jywgc29ydGVkKHRhZ19zZXQpKQpwcmludCgn5YaN6L2s5Zue5pyJ5bqP5YiX6KGoICAgOicsIHNvcnRlZCh0YWdfc2V0KSkKCnByaW50KCkKcHJpbnQoJz09PSDlrZflhbjmjqjlr7zlvI/vvJrmj5Dlj5blk43lupTkuK3miJHku6zlhbPlv4PnmoTlrZfmrrUgPT09JykKc3VtbWFyeSA9IHtrOiB2IGZvciBrLCB2IGluIHJlc3BvbnNlLml0ZW1zKCkgaWYgayBpbiAoJ2lkJywgJ3VzYWdlJyl9CnByaW50KCfmj5Dlj5bnu5PmnpwgICAgICAgICA6Jywgc3VtbWFyeSkKCnByaW50KCkKcHJpbnQoJz09PSBPcmRlcmVkRGljdCDkuI4gZGljdCDpobrluo/vvIhQeXRob24gMy43KyDpg73kv53luo/vvIkgPT09JykKb2QgPSBPcmRlcmVkRGljdChbKCdmaXJzdCcsIDEpLCAoJ3NlY29uZCcsIDIpXSkKcHJpbnQoJ09yZGVyZWREaWN0ICAgICAgOicsIGRpY3Qob2QpKQpwcmludCgn5pmu6YCaIGRpY3Qg5p6E6YCgICAgOicsIGRpY3QoWygnZmlyc3QnLCAxKSwgKCdzZWNvbmQnLCAyKV0pKQoKcHJpbnQoKQpwcmludCgnPT09IOe7n+iuoeS4juaOkuW6j++8muaJvuWHuui+k+WFpeS4reacgOmVv+eahOivjSA9PT0nKQp3b3JkcyA9IHVzZXJfaW5wdXQucmVwbGFjZSgnOicsICcnKS5zcGxpdCgpCmxvbmdlc3QgPSBtYXgod29yZHMsIGtleT1sZW4pCnByaW50KCfljZXor43liJfooaggICAgICAgICA6Jywgd29yZHMpCnByaW50KCfmnIDplb/nmoTor40gICAgICAgICA6JywgbG9uZ2VzdCwgJ3wg6ZW/5bqmOicsIGxlbihsb25nZXN0KSkKCnByaW50KCkKcHJpbnQoJz09PSDlrZfnrKbkuLLnvJbnoIHvvJp0ZXh0IOS4jiBieXRlcyDnmoTovazmjaLvvIhBUEkg6YCa5L+h5Z+656GA77yJID09PScpCnBheWxvYWQgPSBqc29uLmR1bXBzKHsncHJvbXB0JzogdXNlcl9pbnB1dCwgJ21heF90b2tlbnMnOiA2NH0sIGVuc3VyZV9hc2NpaT1GYWxzZSkKZW5jb2RlZCA9IHBheWxvYWQuZW5jb2RlKCd1dGYtOCcpCmRlY29kZWQgPSBlbmNvZGVkLmRlY29kZSgndXRmLTgnKQpwcmludCgnSlNPTiDlrZfnrKbkuLIgICAgICA6JywgcGF5bG9hZCkKcHJpbnQoJ1VURi04IOWtl+iKguaVsCAgICAgOicsIGxlbihlbmNvZGVkKSkKcHJpbnQoJ+ino+eggeWQjuS4gOiHtCAgICAgICA6JywgZGVjb2RlZCA9PSBwYXlsb2FkKQo=" />

实验 2-2 演示了 AI 应用里的几个高频操作：

### 4.1 列表 / 元组 / 集合：什么时候用哪个

```
列表 list    [a, b, c]      有序、可变、可重复   → 对话消息序列
元组 tuple   (a, b, c)      有序、不可变、可重复 → 固定的配置常量
集合 set     {a, b, c}      无序、可变、去重     → 标签、已处理 ID
```

- **列表**：需要顺序和频繁增删（如 `messages.append()`）
- **元组**：数据不该被改（如 `SUPPORTED_MODELS = ('gpt-4o', 'claude-3')`），且能当字典的键
- **集合**：去重和快速成员判断（`'user' in role_set` 比在列表里快得多）

实验里 `raw_tags` 转成 `set` 后重复的 `'prompt'` 自动消失，这就是集合的核心价值。

### 4.2 字典推导式：从响应里提取你关心的字段

```python
summary = {k: v for k, v in response.items() if k in ('id', 'usage')}
```

模型返回的 JSON 通常有一堆你不需要的字段（`object`、`created` 等）。用字典推导式一行就能过滤出 `id` 和 `usage`，比写循环简洁得多。

### 4.3 dict 的顺序保证与 OrderedDict

Python 3.7+ 的普通 `dict` **保证插入顺序**。实验里对比了 `OrderedDict` 和 `dict`，结果一致。这意味着你构造的请求参数序列化成 JSON 后，字段顺序和你写代码的顺序一样——对调试和日志很有帮助。

### 4.4 text ↔ bytes：API 通信的底层

```python
payload = json.dumps({...}, ensure_ascii=False)
encoded = payload.encode('utf-8')   # str → bytes
decoded = encoded.decode('utf-8')   # bytes → str
```

所有网络传输（HTTP 请求、文件存储）最终都是 **bytes**。你写的 prompt 是 `str`，发出去前要编码成 UTF-8 bytes，收到响应后要解码回 `str`。实验里验证了往返一致性——这一步在后面学 `requests` / `httpx` 时天天见。

::: warning 编码不一致是隐形炸弹
如果一端用 UTF-8 编码、另一端用 GBK 解码，中文就会变成乱码。Python 3 的默认字符串是 Unicode（`str`），只要你在 `.encode()` / `.decode()` 时统一写 `'utf-8'`，就不会出问题。永远不要依赖系统默认编码。
:::

## 5. 一张表总结：AI 应用常用语法速查

| 你要做的事 | 用到的语法 | 示例 |
|---|---|---|
| 存一段 prompt | `str` | `prompt = '总结这段话'` |
| 存多轮对话 | `list[dict]` | `messages.append({'role': 'user', 'content': prompt})` |
| 存请求参数 | `dict` | `params = {'temperature': 0.7}` |
| 去掉 prompt 首尾空白 | `.strip()` | `prompt.strip()` |
| 按行拆分文本 | `.splitlines()` | `text.splitlines()` |
| 批量清洗一组 prompt | 列表推导式 | `[p.strip() for p in prompts]` |
| 取前 2000 字符 | 切片 | `prompt[:2000]` |
| 去重标签 | `set()` | `list(set(tags))` |
| 构造 JSON 字符串 | `json.dumps()` | `json.dumps(params, ensure_ascii=False)` |
| 把模型响应转成对象 | `json.loads()` | `data = json.loads(response_text)` |

## 6. 本课小结与自检

你现在应该能回答：

1. `messages` 是什么类型？为什么 `messages.append(...)` 会影响原变量？
2. 列表推导式 `[len(w) for w in words]` 做了什么？如果加个 `if len(w) > 3` 呢？
3. `text[-6:]` 取的是哪部分？为什么不能说「后 6 个字符包含第 6 个」？
4. `str` 和 `bytes` 怎么互转？为什么 API 通信必须做这个转换？
5. 实验 2-2 里，`set` 和 `tuple` 各自解决了什么问题？

<details>
<summary>点击看参考答案</summary>

1. `messages` 是 `list`（列表），属于可变对象。`append` 是原地修改操作，所有指向同一个列表的变量都会看到变化。
2. 对 `words` 里每个元素计算长度，生成一个新列表。加上 `if len(w) > 3` 后只保留长度大于 3 的单词的长度。
3. 取最后 6 个字符。Python 切片是「含头不含尾」，负数索引从 `-1`（最后一个）开始，`[-6:]` 表示从倒数第 6 个一直取到末尾。
4. `str.encode('utf-8')` 得到 bytes，`bytes.decode('utf-8')` 回到 str。网络传输和文件存储都以字节为单位，必须先编码。
5. `set` 用于去重（重复的 `'prompt'` 只留一个）；`tuple` 用于表示不可变的固定数据（如支持模型列表）。

</details>

## 7. 下一课提示

语法只是砖块，第 3 课我们学**怎么搭房子**：函数把重复的 prompt 处理逻辑封装起来，模块把代码按职责拆成文件，类（dataclass）把请求参数建模成有类型的对象——这正是后面学 Pydantic 数据校验的直接前置。你会第一次看到「对象」而不是「一堆散装字典」长什么样。
