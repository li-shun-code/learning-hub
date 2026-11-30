# 阶段1 第3课 · 函数、模块与面向对象

> 学完第 2 课你能用列表和字典写出「能跑」的脚本，但很快会碰到一个瓶颈：同样的 prompt 拼接逻辑在三个地方复制粘贴；所有代码堆在一个文件里越来越长；请求参数是一堆散装字典，改一个字段名要找五处。
> 这一课解决的就是**代码组织**问题：函数封装行为、模块划分职责、类把数据建模成有类型的对象。这三件事，正是后面学 Pydantic、FastAPI、LangChain 的直接地基。

## 1. 诊断式开篇：从「散装字典」到「可维护应用」

回想第 2 课里构造请求参数的方式：

```python
params = {
    'model': 'demo-model',
    'temperature': 0.7,
    'max_tokens': 512,
}
messages = [
    {'role': 'system', 'content': '你是一个助手。'},
    {'role': 'user', 'content': prompt},
]
```

这在单文件小脚本里够用。但真实 AI 应用会遇到三个问题：

1. **重复**：拼接 `messages` 的逻辑在登录、聊天、总结三个功能里都要写一遍。
2. **散乱**：配置、请求构造、响应处理全塞进一个 `.py` 文件，500 行以后找一段代码像大海捞针。
3. **无约束**：`params` 是个字典，谁都能往里塞一个拼错的键 `'temperatre'`，运行时才报错，而且报错信息莫名其妙。

**诊断问题**：如果你要写三个不同的大模型调用，怎么让「构造请求」这件事只写一次？如果请求参数有 10 个字段，怎么保证不漏、不错？

答案就是这一课的三个工具：**函数**（封装行为）、**模块**（拆分文件）、**类/数据类**（约束数据）。

## 2. 先跑实验：函数参数与作用域

<CodeRunner label="实验 3-1：函数参数与作用域" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IGluc3BlY3QKCnByaW50KCc9PT0g5a6e6aqMIDMtMe+8muWHveaVsOWPguaVsOS4juS9nOeUqOWfnyA9PT0nKQoKZGVmIGJ1aWxkX3Byb21wdChzeXN0ZW0sIHVzZXIsICosIHRlbXBlcmF0dXJlPTAuNywgbWF4X3Rva2Vucz01MTIsIHN0b3A9Tm9uZSk6CiAgICBtZXNzYWdlcyA9IFsKICAgICAgICB7J3JvbGUnOiAnc3lzdGVtJywgJ2NvbnRlbnQnOiBzeXN0ZW19LAogICAgICAgIHsncm9sZSc6ICd1c2VyJywgJ2NvbnRlbnQnOiB1c2VyfSwKICAgIF0KICAgIHJldHVybiB7CiAgICAgICAgJ21lc3NhZ2VzJzogbWVzc2FnZXMsCiAgICAgICAgJ3RlbXBlcmF0dXJlJzogdGVtcGVyYXR1cmUsCiAgICAgICAgJ21heF90b2tlbnMnOiBtYXhfdG9rZW5zLAogICAgICAgICdzdG9wJzogc3RvcCBvciBbXSwKICAgIH0KCnNpZyA9IGluc3BlY3Quc2lnbmF0dXJlKGJ1aWxkX3Byb21wdCkKcHJpbnQoJ+WHveaVsOetvuWQjSAgICAgICAgIDonLCBzaWcpCmZvciBuYW1lLCBwYXJhbSBpbiBzaWcucGFyYW1ldGVycy5pdGVtcygpOgogICAgcHJpbnQoZicgIOWPguaVsCB7bmFtZToxMn0gLT4g57G75Z6LIHtwYXJhbS5raW5kLm5hbWU6MTZ9IOm7mOiupOWAvCB7cGFyYW0uZGVmYXVsdH0nKQoKcHJpbnQoKQpwcmludCgnPT09IOS4ieenjeiwg+eUqOaWueW8jyA9PT0nKQpwMSA9IGJ1aWxkX3Byb21wdCgnWW91IGFyZSBoZWxwZnVsLicsICdIZWxsbycpCnAyID0gYnVpbGRfcHJvbXB0KCdZb3UgYXJlIGhlbHBmdWwuJywgJ0hlbGxvJywgdGVtcGVyYXR1cmU9MC4yKQpwMyA9IGJ1aWxkX3Byb21wdCgnWW91IGFyZSBoZWxwZnVsLicsICdIZWxsbycsIDAuNSwgMTI4LCBbJ0VORCddKSBpZiBGYWxzZSBlbHNlIE5vbmUKcHJpbnQoJ+m7mOiupOWPguaVsOiwg+eUqCAgICAgOicsIHAxWyd0ZW1wZXJhdHVyZSddLCBwMVsnbWF4X3Rva2VucyddKQpwcmludCgn5YWz6ZSu5a2X6KaG55uWICAgICAgIDonLCBwMlsndGVtcGVyYXR1cmUnXSwgcDJbJ21heF90b2tlbnMnXSkKcHJpbnQoJ3N0b3Ag6buY6K6k5YC8ICAgICAgOicsIHAyWydzdG9wJ10pCgpwcmludCgpCnByaW50KCc9PT0g5L2c55So5Z+f77ya5bGA6YOoIC8g5YWo5bGAIC8gbm9ubG9jYWwgPT09JykKY291bnRlciA9IDAKCmRlZiBtYWtlX2NvdW50ZXIoKToKICAgIGdsb2JhbCBjb3VudGVyCiAgICBjb3VudGVyICs9IDEKICAgIHJldHVybiBjb3VudGVyCgpkZWYgb3V0ZXIoKToKICAgIHggPSAxMAogICAgZGVmIGlubmVyKCk6CiAgICAgICAgbm9ubG9jYWwgeAogICAgICAgIHggKz0gNQogICAgICAgIHJldHVybiB4CiAgICByZXR1cm4gaW5uZXIoKSwgeAoKcHJpbnQoJ2dsb2JhbCDkv67mlLnlkI4gICAgOicsIG1ha2VfY291bnRlcigpLCBtYWtlX2NvdW50ZXIoKSkKcHJpbnQoJ25vbmxvY2FsIOS/ruaUueWQjiAgOicsIG91dGVyKCkpCgpwcmludCgpCnByaW50KCc9PT0g5Y+v5Y+Y5a+56LGh5L2c5Li66buY6K6k5Y+C5pWw55qE6Zm36ZixID09PScpCmRlZiBiYWRfYXBwZW5kKGl0ZW0sIGJ1Y2tldD1bXSk6CiAgICBidWNrZXQuYXBwZW5kKGl0ZW0pCiAgICByZXR1cm4gYnVja2V0CgpyMSA9IGJhZF9hcHBlbmQoJ2EnKQpyMiA9IGJhZF9hcHBlbmQoJ2InKQpwcmludCgn56ys5LiA5qyh6LCD55So57uT5p6cICAgOicsIHIxKQpwcmludCgn56ys5LqM5qyh6LCD55So57uT5p6cICAgOicsIHIyLCAn77yI5ZCM5LiA5Liq6buY6K6k5YiX6KGo6KKr5aSN55So77yB77yJJykKCmRlZiBnb29kX2FwcGVuZChpdGVtLCBidWNrZXQ9Tm9uZSk6CiAgICBpZiBidWNrZXQgaXMgTm9uZToKICAgICAgICBidWNrZXQgPSBbXQogICAgYnVja2V0LmFwcGVuZChpdGVtKQogICAgcmV0dXJuIGJ1Y2tldAoKcHJpbnQoJ+S/ruWkjeWQjuesrOS4gOasoSAgICAgOicsIGdvb2RfYXBwZW5kKCdhJykpCnByaW50KCfkv67lpI3lkI7nrKzkuozmrKEgICAgIDonLCBnb29kX2FwcGVuZCgnYicpKQoKcHJpbnQoKQpwcmludCgnPT09IOmXreWMhe+8muW3peWOguWHveaVsOeUn+aIkOS4jeWQjOmFjee9rueahOiwg+eUqOWZqCA9PT0nKQpkZWYgbWFrZV9jbGllbnQobW9kZWwpOgogICAgZGVmIGNhbGwocHJvbXB0KToKICAgICAgICByZXR1cm4gZidbe21vZGVsfV0gLT4ge3Byb21wdH0nCiAgICByZXR1cm4gY2FsbAoKZ3B0ID0gbWFrZV9jbGllbnQoJ2dwdC1kZW1vJykKY2xhdWRlID0gbWFrZV9jbGllbnQoJ2NsYXVkZS1kZW1vJykKcHJpbnQoJ+mXreWMhSAxIOi+k+WHuiAgICAgIDonLCBncHQoJ2hpJykpCnByaW50KCfpl63ljIUgMiDovpPlh7ogICAgICA6JywgY2xhdWRlKCdoaScpKQo=" />

实验 3-1 的第一段是这一课最重要的模式：

```python
def build_prompt(system, user, *, temperature=0.7, max_tokens=512, stop=None):
    ...
```

`inspect.signature` 打印出的参数类型告诉我们两件事：

| 参数 | 类型 | 含义 |
|---|---|---|
| `system`, `user` | `POSITIONAL_OR_KEYWORD` | 可以位置传，也可以 `user=...` 传 |
| `temperature`, `max_tokens`, `stop` | `KEYWORD_ONLY` | 星号 `*` 之后，**必须用关键字传** |

::: tip 为什么要强制关键字参数
大模型 SDK 的配置项动辄十几个：`temperature`、`top_p`、`max_tokens`、`stop`、`stream`……如果允许位置传参，调用方很容易写反顺序且不会报错。用 `*` 强制关键字传参，调用时必须写 `temperature=0.2`，一眼看清在配什么。这是现代 Python API 设计的标准做法，你在 `openai` SDK 里会大量见到。
:::

### 2.1 作用域：局部 / 全局 / nonlocal

实验里演示了两种修改外层变量的方式：

```
global counter    → 修改模块级变量（实验里计数器 0→1→2）
nonlocal x        → 修改嵌套函数的外层局部变量（10→15）
```

在 AI 应用里，**大多数时候你应该避免全局变量**。配置应该通过函数参数传进去，而不是让函数偷偷读一个全局变量。原因很简单：全局状态让函数的行为不可预测，测试时难以隔离。

### 2.2 可变默认参数：一个必踩的坑

```python
def bad_append(item, bucket=[]):     # ❌ 默认列表只创建一次！
    bucket.append(item)
    return bucket

bad_append('a')  # ['a']
bad_append('b')  # ['a', 'b']  ← 上一次的 'a' 还在！
```

实验输出清楚显示两次调用的结果都是 `['a', 'b']`。**默认参数在函数定义时求值一次，之后所有调用共享同一个对象。**

正确写法：

```python
def good_append(item, bucket=None):   # ✅ 用 None 做哨兵
    if bucket is None:
        bucket = []
    ...
```

这个坑在 AI 应用里尤其危险——如果你写了个 `def chat(history=[]):`，用户的对话历史会**跨会话串台**。

### 2.3 闭包：工厂函数

实验最后演示了闭包：

```python
def make_client(model):
    def call(prompt):
        return f'[{model}] -> {prompt}'
    return call

gpt = make_client('gpt-demo')
claude = make_client('claude-demo')
```

`gpt` 和 `claude` 是两个独立的函数，各自「记住」了创建时的 `model`。这就是闭包——函数携带了它定义时的环境。后面学装饰器、学 LangChain 的 `Chain` 构造时，你会反复见到这个模式。

## 3. 模块：把代码按职责拆开

单个文件写长了怎么办？拆成模块。Python 里一个 `.py` 文件就是一个模块：

```
llm-app/
├── config.py       # 只管配置：读环境变量、定义常量
├── prompts.py      # 只管 prompt 模板：SYSTEM_PROMPT, build_prompt()
├── client.py       # 只管调用 API：call_model()
└── main.py         # 入口：把上面三个串起来
```

导入方式：

```python
import config                          # 用 config.MODEL_NAME
from prompts import build_prompt       # 直接用 build_prompt()
from client import call_model as call  # 起别名
```

### 3.1 __all__：控制对外暴露什么

实验 3-2 里手工构造了一个「模块」对象，并演示了 `__all__`：

```python
fake_module.__all__ = ['MODEL_NAME', 'build_url']
```

`__all__` 决定了 `from module import *` 会把哪些名字导入。更重要的是，它传达了一个**设计意图**：这个模块的公共接口就是这些，其他都是内部实现。

::: warning 少用 import *
`from module import *` 会让命名空间变得不可预测——你不知道 `build_url` 是从哪来的，也可能覆盖掉本地变量。在生产代码里明确写 `from module import build_url` 更好。
:::

### 3.2 模块搜索路径

`import xxx` 时 Python 去哪找 `xxx.py`？按顺序查：

1. 当前脚本所在目录
2. 环境变量 `PYTHONPATH` 里的目录
3. 标准库目录
4. site-packages（第三方库）

这就是为什么实验 1-1 要看 `sys.executable`——不同解释器有不同的 site-packages，`import` 找的是当前解释器对应的那些目录。

## 4. 第二个实验：用 dataclass 做数据建模

<CodeRunner label="实验 3-2：模块导入与数据建模（Pydantic 前置）" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IHR5cGVzCgpwcmludCgnPT09IOWunumqjCAzLTLvvJrmqKHlnZflr7zlhaXkuI7mlbDmja7lu7rmqKEgPT09JykKCiMg5omL5bel5p6E5bu65LiA5Liq4oCc5qih5Z2X4oCd5a+56LGh77yM5qih5oufIGltcG9ydCDlkI7nmoTlkb3lkI3nqbrpl7QKZmFrZV9tb2R1bGUgPSB0eXBlcy5Nb2R1bGVUeXBlKCdsbG1fY29uZmlnJykKZmFrZV9tb2R1bGUuTU9ERUxfTkFNRSA9ICdkZW1vLW1vZGVsJwpmYWtlX21vZHVsZS5URU1QRVJBVFVSRSA9IDAuMwpmYWtlX21vZHVsZS5TVVBQT1JURURfTU9ERUxTID0gKCdkZW1vLW1vZGVsJywgJ2xvY2FsLW1vZGVsJykKcHJpbnQoJ+aooeaLn+aooeWdl+WQjSAgICAgICA6JywgZmFrZV9tb2R1bGUuX19uYW1lX18pCnByaW50KCfmqKHlnZflsZ7mgKcgTU9ERUwgICA6JywgZmFrZV9tb2R1bGUuTU9ERUxfTkFNRSkKcHJpbnQoJ+aooeWdl+WxnuaApyBURU1QRVIgIDonLCBmYWtlX21vZHVsZS5URU1QRVJBVFVSRSkKcHJpbnQoJ+aUr+aMgeeahOaooeWei+WFg+e7hCAgIDonLCBmYWtlX21vZHVsZS5TVVBQT1JURURfTU9ERUxTKQoKcHJpbnQoKQpwcmludCgnPT09IF9fYWxsX18g5LiOIGZyb20gLi4uIGltcG9ydCAqIOeahOaOp+WItiA9PT0nKQpmYWtlX21vZHVsZS5fX2FsbF9fID0gWydNT0RFTF9OQU1FJywgJ2J1aWxkX3VybCddCmRlZiBidWlsZF91cmwoZW5kcG9pbnQpOgogICAgcmV0dXJuIGYnaHR0cHM6Ly9hcGkuZXhhbXBsZS5jb20vdjEve2VuZHBvaW50fScKZmFrZV9tb2R1bGUuYnVpbGRfdXJsID0gYnVpbGRfdXJsCnByaW50KCdfX2FsbF9fIOaatOmcsiAgICAgOicsIGZha2VfbW9kdWxlLl9fYWxsX18pCnByaW50KCfosIPnlKjmqKHlnZflh73mlbAgICAgIDonLCBmYWtlX21vZHVsZS5idWlsZF91cmwoJ2NoYXQvY29tcGxldGlvbnMnKSkKCnByaW50KCkKcHJpbnQoJz09PSDnlKggZGF0YWNsYXNzIOWBmuaVsOaNruW7uuaooe+8iFB5ZGFudGljIOWJjee9ru+8iSA9PT0nKQpmcm9tIGRhdGFjbGFzc2VzIGltcG9ydCBkYXRhY2xhc3MsIGZpZWxkCmZyb20gdHlwaW5nIGltcG9ydCBMaXN0LCBPcHRpb25hbAoKQGRhdGFjbGFzcwpjbGFzcyBNZXNzYWdlOgogICAgcm9sZTogc3RyCiAgICBjb250ZW50OiBzdHIKCkBkYXRhY2xhc3MKY2xhc3MgQ2hhdFJlcXVlc3Q6CiAgICBtb2RlbDogc3RyCiAgICBtZXNzYWdlczogTGlzdFtNZXNzYWdlXSA9IGZpZWxkKGRlZmF1bHRfZmFjdG9yeT1saXN0KQogICAgdGVtcGVyYXR1cmU6IGZsb2F0ID0gMC43CiAgICBtYXhfdG9rZW5zOiBPcHRpb25hbFtpbnRdID0gTm9uZQoKICAgIGRlZiBhZGRfdXNlcihzZWxmLCB0ZXh0KToKICAgICAgICBzZWxmLm1lc3NhZ2VzLmFwcGVuZChNZXNzYWdlKCd1c2VyJywgdGV4dCkpCgpyZXEgPSBDaGF0UmVxdWVzdChtb2RlbD0nZGVtby1tb2RlbCcsIHRlbXBlcmF0dXJlPTAuMikKcmVxLmFkZF91c2VyKCdIZWxsbyBmcm9tIGRhdGFjbGFzcyEnKQpyZXEuYWRkX3VzZXIoJ1NlY29uZCBtZXNzYWdlLicpCnByaW50KCfor7fmsYLlr7nosaEgICAgICAgICA6JywgcmVxKQpwcmludCgn5raI5oGv5pWw6YePICAgICAgICAgOicsIGxlbihyZXEubWVzc2FnZXMpKQpwcmludCgn56ys5LiA5p2h5raI5oGv6KeS6ImyICAgOicsIHJlcS5tZXNzYWdlc1swXS5yb2xlKQpwcmludCgn56ys5LqM5p2h5raI5oGv5YaF5a65ICAgOicsIHJlcS5tZXNzYWdlc1sxXS5jb250ZW50KQoKcHJpbnQoKQpwcmludCgnPT09IOexu+Wei+ajgOafpe+8iOS7hea8lOekuu+8jOS4jeWBmuW8uuWItuagoemqjO+8iSA9PT0nKQpmb3IgZmllbGRfbmFtZSwgZXhwZWN0ZWQgaW4gWygnbW9kZWwnLCBzdHIpLCAoJ3RlbXBlcmF0dXJlJywgZmxvYXQpLCAoJ21lc3NhZ2VzJywgbGlzdCldOgogICAgdmFsdWUgPSBnZXRhdHRyKHJlcSwgZmllbGRfbmFtZSkKICAgIHByaW50KGYnICB7ZmllbGRfbmFtZToxMn0g5YC8PXt2YWx1ZSFyOjMwfSDlrp7pmYXnsbvlnos9e3R5cGUodmFsdWUpLl9fbmFtZV9fOjh9IOacn+acmz17ZXhwZWN0ZWQuX19uYW1lX199JykKCnByaW50KCkKcHJpbnQoJz09PSDlrZflhbggPC0+IOWvueixoSDkupLovazvvIjkuLogUHlkYW50aWMg5omT5Z+656GA77yJID09PScpCmFzX2RpY3QgPSB7J21vZGVsJzogcmVxLm1vZGVsLCAndGVtcGVyYXR1cmUnOiByZXEudGVtcGVyYXR1cmUsCiAgICAgICAgICAgJ21lc3NhZ2VzJzogW3sncm9sZSc6IG0ucm9sZSwgJ2NvbnRlbnQnOiBtLmNvbnRlbnR9IGZvciBtIGluIHJlcS5tZXNzYWdlc119CnJlYnVpbHQgPSBDaGF0UmVxdWVzdCgqKntrOiB2IGZvciBrLCB2IGluIGFzX2RpY3QuaXRlbXMoKSBpZiBrICE9ICdtZXNzYWdlcyd9KQpyZWJ1aWx0Lm1lc3NhZ2VzID0gW01lc3NhZ2UoKiptKSBmb3IgbSBpbiBhc19kaWN0WydtZXNzYWdlcyddXQpwcmludCgn5bqP5YiX5YyW5Li65a2X5YW4ICAgICA6JywgYXNfZGljdCkKcHJpbnQoJ+S7juWtl+WFuOmHjeW7uuWvueixoSAgIDonLCByZWJ1aWx0KQpwcmludCgn5Lik6ICF562J5Lu3ICAgICAgICAgOicsIHJlYnVpbHQgPT0gcmVxKQo=" />

实验 3-2 定义了两个数据类：

```python
@dataclass
class Message:
    role: str
    content: str

@dataclass
class ChatRequest:
    model: str
    messages: List[Message] = field(default_factory=list)
    temperature: float = 0.7
    max_tokens: Optional[int] = None
```

### 4.1 dataclass 解决了什么问题

不用 dataclass 时，你得手写 `__init__`、`__repr__`、`__eq__`：

```python
class Message:
    def __init__(self, role, content):
        self.role = role
        self.content = content
    def __repr__(self):
        return f'Message(role={self.role!r}, content={self.content!r})'
    def __eq__(self, other):
        ...
```

`@dataclass` 一行装饰器自动生成这些样板代码。实验里 `print(req)` 能输出完整结构、`rebuilt == req` 能比较相等，都是它自动生成的。

### 4.2 类型注解的价值：不是强制，是意图

实验里 `temperature: float = 0.7` 只是**注解**，不会强制你传字符串进去。那它有什么用？

1. **IDE 提示**：写代码时编辑器知道 `req.temperature` 是浮点数，能提示 `.as_integer_ratio()` 等方法。
2. **文档作用**：看一行 `messages: List[Message]` 就知道该传什么。
3. **给 Pydantic 铺路**：Pydantic 正是在运行时读取这些注解，做**真正的类型校验和转换**。你在这里写的每一个 `: str`、`: float`，在 Pydantic 里都会变成一条校验规则。

::: tip 从 dataclass 到 Pydantic
| | dataclass | Pydantic BaseModel |
|---|---|---|
| 类型注解 | 有（仅提示） | 有（强制校验） |
| 传错类型 | 静默接受 | 自动转换或报错 |
| 缺必填字段 | 运行时才炸 | 构造时就报错 |
| JSON 序列化 | 手写 | 内置 `.model_dump_json()` |
| 用途 | 内部数据结构 | API 请求/响应校验 |

第 5 课学 FastAPI 时，你会把这里的 `ChatRequest` 换成 Pydantic 模型，立刻获得「字段缺失自动返回 422 错误」的能力。
:::

### 4.3 default_factory：可变默认值的正确解法

```python
messages: List[Message] = field(default_factory=list)
```

这和第 2.2 节的 `bucket=None` 是同一个道理：每个 `ChatRequest` 实例都拿到一个**新的空列表**，不会串台。以后你自己写类时，只要默认值是 `list`、`dict`、`set`，就必须用 `field(default_factory=...)`。

### 4.4 字典 ↔ 对象：为 JSON 通信做准备

实验最后演示了互转：

```python
as_dict = {'model': req.model, 'messages': [{'role': m.role, ...} for m in req.messages]}
rebuilt = ChatRequest(**as_dict)
```

模型的 API 只认 JSON（本质是字典），你的代码更适合用对象（清晰、有类型）。所以实际开发中总在两者之间转换：

```
Python 对象  ──序列化──>  JSON 字典/字符串  ──HTTP──>  模型服务
     ↑                                                   │
     └────────────── 反序列化 <──────────────────────────┘
```

Pydantic 把这两个方向都封装成了 `.model_dump()` 和 `.model_validate()`。你现在理解了底层在做「逐个字段读写」，到时候用起来就很自然。

## 5. 三者如何配合：一个完整的组织范式

把函数、模块、类放在一起，一个 AI 应用的典型结构是：

```
config.py           模块：定义 MODEL_NAME、TEMPERATURE 等常量
models.py           模块：定义 Message、ChatRequest 数据类
prompts.py          模块：build_prompt() 函数（带 * 关键字参数）
client.py           模块：call_model(request) 函数，接收 ChatRequest 对象
main.py             入口：导入上面所有模块，串起流程
```

数据流：

```
用户输入
  │
  ▼
build_prompt(system, user, temperature=0.2)   ← 函数封装
  │
  ▼
ChatRequest(model=..., messages=[Message(...)])  ← 类建模
  │
  ▼
call_model(request)  ← 另一个模块里的函数
  │
  ▼
响应字典 → Message(role='assistant', ...)  ← 再转回对象
```

每个部分职责单一，改 prompt 模板不用碰 API 代码，改数据字段不用改函数签名。这就是「可维护」的含义。

## 6. 本课小结与自检

你现在应该能回答：

1. `def f(a, b, *, c=1)` 里星号 `*` 的作用是什么？为什么 AI SDK 爱这么写？
2. `def chat(history=[])` 有什么隐患？正确写法是什么？
3. `global` 和 `nonlocal` 分别修改哪一层作用域？
4. `__all__` 控制什么？为什么生产代码里不推荐 `import *`？
5. `@dataclass` 自动生成了哪些方法？它和 Pydantic 的核心区别是什么？
6. 实验 3-2 里为什么用 `field(default_factory=list)` 而不是直接 `= []`？

<details>
<summary>点击看参考答案</summary>

1. `*` 后面的参数必须用关键字传（KEYWORD_ONLY），避免十几个配置参数顺序写反，调用时一眼看清配的是什么。
2. 默认列表在函数定义时只创建一次，所有调用共享。用户对话历史会串台。正确写法是 `history=None`，函数内 `if history is None: history = []`。
3. `global` 修改模块级全局变量；`nonlocal` 修改嵌套函数中外层函数的局部变量。
4. `__all__` 决定 `from module import *` 导入哪些名字，同时声明模块的公共接口。`import *` 污染命名空间、来源不明、可能覆盖本地变量。
5. 自动生成 `__init__`、`__repr__`、`__eq__` 等。dataclass 的注解只是提示不校验；Pydantic 在运行时强制校验、自动转换、缺字段报错，且内置 JSON 序列化。
6. 每个实例需要独立的空列表；直接写 `= []` 会让所有 `ChatRequest` 共享同一个列表对象。

</details>

## 7. 下一课提示

数据已经能用对象建模了，函数也拆成了模块。第 4 课我们解决**数据从哪来、到哪去、出错怎么办**：文件读写、JSON 序列化、异常层级、上下文管理器。配置要从文件加载，API 响应是 JSON 字符串，网络请求随时可能失败——这些全是 AI 应用的日常。学完第 4 课，你就具备写出完整小服务所需的全部 Python 基础。
