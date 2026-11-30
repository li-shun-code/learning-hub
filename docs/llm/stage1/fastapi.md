# 阶段1 第5课 · FastAPI 接口开发

> 前面几课我们写的程序，都是「自己跑完就结束」的脚本。但大模型应用几乎从不单独运行：前端要调用它，别的服务要调用它，你自己的调试脚本也要调用它。把一段 Python 逻辑变成「别人能通过 HTTP 访问的能力」，就是这一课要解决的问题。
> 我们不急着 `pip install fastapi`，而是先拆开一个真实的 HTTP 请求，看清接口到底传了什么。理解了本质，FastAPI 的那些装饰器、模型、异步关键字就不再是需要背诵的魔法。

## 1. 诊断式开篇：你的函数为什么「别人用不了」

假设你写了一个很好的摘要函数：

```python
def summarize(text: str, max_len: int = 50) -> str:
    return text[:max_len]
```

在本机，你调用 `summarize("...", 20)` 一切正常。但同事在另一台电脑上想用，立刻遇到三个问题：

1. **他怎么把 `text` 传给你？** 复制粘贴？传文件？还是通过网络发过来？
2. **他怎么知道参数叫 `text` 还是 `content`？** 你改了参数名，他那边就崩了。
3. **他传了 `max_len="二十"`（字符串）怎么办？** 你的切片直接抛异常。

这三个问题分别对应接口设计的三件事：**传输协议**、**契约定义**、**数据校验**。HTTP 是最通用的传输协议，FastAPI 则帮你把后两件事变得几乎零成本。

**诊断问题**：一个 HTTP 请求从浏览器到你的 Python 函数，中间究竟经过了哪些结构？服务器凭什么知道该调用 `summarize` 而不是 `chat`？

先跑实验，把请求拆开看。

## 2. 先跑实验：拆开一个 HTTP 请求，再模拟路由

<CodeRunner label="实验 5-1：HTTP 请求解剖 + 路由匹配模拟" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KZnJvbSB1cmxsaWIucGFyc2UgaW1wb3J0IHVybHBhcnNlLCBwYXJzZV9xcwoKcHJpbnQoJz09PSDlrp7pqowgNS0x77yaSFRUUCDor7fmsYLop6PliZYgKyDot6/nlLHljLnphY3mqKHmi58gPT09XG4nKQoKcmF3ID0gJ1BPU1QgL2FwaS92MS9zdW1tYXJpemU/bGFuZz16aCZzdHlsZT1icmllZiBIVFRQLzEuMVxuSG9zdDogZXhhbXBsZS5jb21cbkNvbnRlbnQtVHlwZTogYXBwbGljYXRpb24vanNvblxuQ29udGVudC1MZW5ndGg6IDU0XG5BdXRob3JpemF0aW9uOiBCZWFyZXIgZGVtby10b2tlblxuXG57InRleHQiOiLlpKfmqKHlnovlupTnlKjlvIDlj5HlvojmnInotqMiLCJtYXhfbGVuIjoyMH0nCmhlYWQsIGJvZHkgPSByYXcuc3BsaXQoJ1xuXG4nLCAxKQpsaW5lcyA9IGhlYWQuc3BsaXQoJ1xuJykKc3RhcnQgPSBsaW5lc1swXS5zcGxpdCgnICcpCm1ldGhvZCwgdGFyZ2V0LCB2ZXJzaW9uID0gc3RhcnRbMF0sIHN0YXJ0WzFdLCBzdGFydFsyXQpwYXJzZWQgPSB1cmxwYXJzZSh0YXJnZXQpCnFzID0gcGFyc2VfcXMocGFyc2VkLnF1ZXJ5KQpoZWFkZXJzID0ge30KZm9yIGxpbmUgaW4gbGluZXNbMTpdOgogICAgaywgXywgdiA9IGxpbmUucGFydGl0aW9uKCc6JykKICAgIGhlYWRlcnNbay5zdHJpcCgpXSA9IHYuc3RyaXAoKQoKcHJpbnQoJ1vor7fmsYLooYxdJykKcHJpbnQoZicgIOaWueazlSBtZXRob2QgICA6IHttZXRob2R9JykKcHJpbnQoZicgIOebruaghyB0YXJnZXQgICA6IHt0YXJnZXR9JykKcHJpbnQoZicgIOi3r+W+hCBwYXRoICAgICA6IHtwYXJzZWQucGF0aH0nKQpwcmludChmJyAg5p+l6K+iIHF1ZXJ5ICAgIDoge3BhcnNlZC5xdWVyeX0gLT4ge3FzfScpCnByaW50KGYnICDljY/orq4gdmVyc2lvbiAgOiB7dmVyc2lvbn0nKQpwcmludCgnW+ivt+axguWktF0nKQpmb3IgaywgdiBpbiBoZWFkZXJzLml0ZW1zKCk6CiAgICBtYXNrZWQgPSAnQmVhcmVyICoqKicgaWYgayA9PSAnQXV0aG9yaXphdGlvbicgZWxzZSB2CiAgICBwcmludChmJyAge2t9OiB7bWFza2VkfScpCnByaW50KGYnW+ivt+axguS9k10gY29udGVudC1sZW5ndGg9e2hlYWRlcnMuZ2V0KCJDb250ZW50LUxlbmd0aCIpfSDlrp7pmYXlrZfoioI9e2xlbihib2R5LmVuY29kZSgidXRmLTgiKSl9JykKcHJpbnQoZicgIGJvZHkgPSB7Ym9keX0nKQoKcHJpbnQoJ1xuPT09IOi3r+eUseihqOWMuemFjSA9PT0nKQpyb3V0ZXMgPSBbCiAgICAoJ0dFVCcsICAnLycsICAgICAgICAgICAgICAgICAgICAncm9vdCcpLAogICAgKCdHRVQnLCAgJy9oZWFsdGgnLCAgICAgICAgICAgICAgJ2hlYWx0aCcpLAogICAgKCdQT1NUJywgJy9hcGkvdjEvc3VtbWFyaXplJywgICAgJ3N1bW1hcml6ZScpLAogICAgKCdQT1NUJywgJy9hcGkvdjEvY2hhdC97bW9kZWx9JywgJ2NoYXQnKSwKXQoKZGVmIG1hdGNoKG1ldGhvZCwgcGF0aCk6CiAgICBmb3IgbSwgcGF0dGVybiwgbmFtZSBpbiByb3V0ZXM6CiAgICAgICAgaWYgbSAhPSBtZXRob2Q6CiAgICAgICAgICAgIGNvbnRpbnVlCiAgICAgICAgcHAgPSBwYXR0ZXJuLnNwbGl0KCcvJykKICAgICAgICBjcCA9IHBhdGguc3BsaXQoJy8nKQogICAgICAgIHBhcmFtcyA9IHt9CiAgICAgICAgaWYgbGVuKHBwKSAhPSBsZW4oY3ApOgogICAgICAgICAgICBjb250aW51ZQogICAgICAgIG9rID0gVHJ1ZQogICAgICAgIGZvciBhLCBiIGluIHppcChwcCwgY3ApOgogICAgICAgICAgICBpZiBhLnN0YXJ0c3dpdGgoJ3snKSBhbmQgYS5lbmRzd2l0aCgnfScpOgogICAgICAgICAgICAgICAgcGFyYW1zW2FbMTotMV1dID0gYgogICAgICAgICAgICBlbGlmIGEgIT0gYjoKICAgICAgICAgICAgICAgIG9rID0gRmFsc2UKICAgICAgICAgICAgICAgIGJyZWFrCiAgICAgICAgaWYgb2s6CiAgICAgICAgICAgIHJldHVybiBuYW1lLCBwYXJhbXMKICAgIHJldHVybiBOb25lLCB7fQoKdGVzdHMgPSBbCiAgICAoJ0dFVCcsICAnL2hlYWx0aCcpLAogICAgKCdQT1NUJywgJy9hcGkvdjEvc3VtbWFyaXplJyksCiAgICAoJ1BPU1QnLCAnL2FwaS92MS9jaGF0L2dwdC00bycpLAogICAgKCdQT1NUJywgJy9hcGkvdjEvbm9wZScpLAogICAgKCdHRVQnLCAgJy9hcGkvdjEvc3VtbWFyaXplJyksCl0KZm9yIG0sIHAgaW4gdGVzdHM6CiAgICBuYW1lLCBwYXJhbXMgPSBtYXRjaChtLCBwKQogICAgc3RhdHVzID0gZicyMDAgLT4ge25hbWV9JyBpZiBuYW1lIGVsc2UgJzQwNCAtPiBOb3QgRm91bmQnCiAgICBleHRyYSA9IGYnIHBhcmFtcz17cGFyYW1zfScgaWYgcGFyYW1zIGVsc2UgJycKICAgIHByaW50KGYnICB7bTo0fSB7cDozMH0gPT4ge3N0YXR1c317ZXh0cmF9JykKCnByaW50KCdcbi0tLSDnu5PorrogLS0tJykKcHJpbnQoJ0hUVFAg5o6l5Y+j5pys6LSoID0g5pa55rOVICsg6Lev5b6EICsg5aS0ICsg5L2T77yb6Lev55Sx5bCx5piv5oyJ5pa55rOV5LiO6Lev5b6E5qih5p2/5p+l6KGo44CCJykKcHJpbnQoJ+i3r+W+hOWPguaVsCB7bW9kZWx9IOWcqOWMuemFjeaXtuaPkOWPluaIkOWPmOmHj++8m+aWueazleS4jui3r+W+hOWQjOaXtuS4jeespuWNsyA0MDTjgIInKQo=" />

实验 5-1 做了两件事。前半段把一个原始 HTTP 请求拆成了四个部分：

| 部分 | 例子 | 作用 |
|---|---|---|
| 请求行 | `POST /api/v1/summarize?lang=zh HTTP/1.1` | 方法、路径、查询参数、协议版本 |
| 请求头 | `Content-Type: application/json` | 告诉服务器「体里是什么格式」 |
| 空行 | `\n\n` | 分隔头和体的硬边界 |
| 请求体 | `{"text":"...","max_len":20}` | 真正要处理的数据 |

后半段实现了一个**迷你路由器**：维护一张 `(方法, 路径模板) -> 处理函数名` 的表，收到请求时逐条比对。注意到 `GET /api/v1/summarize` 返回 404——因为表里只注册了 `POST`。**方法和路径必须同时匹配**，这是很多新手调试接口时第一个踩的坑。

::: tip 路径参数不是魔法
`/api/v1/chat/{model}` 里的 `{model}` 只是「这一段随便是什么，但我要把它存成变量」。实验里用 `zip` 逐段比对，遇到 `{...}` 就把对应位置的实际值记进 `params`。FastAPI 的路由原理与此完全一致，只是实现得更严谨（支持类型转换、优先级、正则约束）。
:::

## 3. 讲透原理：从裸 socket 到 FastAPI

### 3.1 HTTP 接口的本质：一行文本 + 约定

HTTP 本身并不神秘。它是一套**客户端和服务器都同意的文本格式**。服务器做的所有事情，可以浓缩成一张图：

```mermaid
flowchart LR
    A[客户端<br/>浏览器 / 脚本] -->|"1. 发送 HTTP 请求"| B[Web 服务器<br/>解析请求行/头/体]
    B -->|"2. 路由匹配<br/>方法 + 路径"| C[处理函数<br/>你的 Python 代码]
    C -->|"3. 返回 Python 对象"| D[序列化层<br/>对象 -> JSON]
    D -->|"4. HTTP 响应<br/>状态码 + 头 + 体"| A
```

FastAPI 站在第 2、3、4 步的位置。**它不负责监听端口**（那是 uvicorn 的事），也不负责业务逻辑（那是你写的事）。它负责的是：把 HTTP 请求翻译成 Python 函数调用，再把函数返回值翻译回 HTTP 响应。

### 3.2 ASGI：FastAPI 脚下的地基

你可能在安装说明里见过 `uvicorn`、`ASGI` 这些词。它们的关系是：

```
┌─────────────────────────────────────────────┐
│  你的业务代码  （summarize / chat 函数）      │  ← 你写的
├─────────────────────────────────────────────┤
│  FastAPI       （路由 / 校验 / OpenAPI）     │  ← 框架做的
├─────────────────────────────────────────────┤
│  ASGI 接口     （统一的应用调用约定）         │  ← 标准协议
├─────────────────────────────────────────────┤
│  uvicorn       （真正监听端口、收发字节）     │  ← 服务器做的
└─────────────────────────────────────────────┘
```

**ASGI**（Asynchronous Server Gateway Interface）规定了一个简单的契约：服务器把请求打包成 `scope`（连接信息）、`receive`（取请求体的异步函数）、`send`（发响应的异步函数）三样东西，交给应用；应用处理完调用 `send` 回写。FastAPI 就是一个符合这个契约的应用。

::: warning 为什么不用 Flask 那套 WSGI 就好
WSGI 是同步时代的协议，一个请求占用一个线程/进程。大模型应用的特点是**大量时间花在等待外部 API 返回**——这种情况用异步的 ASGI 才能用少量资源扛住很多并发连接。这也是 FastAPI 成为 LLM 服务首选框架的根本原因。
:::

### 3.3 Pydantic：把「校验」从代码里删掉

回到开头那三个问题。第三个（用户传错类型）在传统写法里要这样处理：

```python
@app.post('/summarize')
def summarize_endpoint(request: Request):
    body = await request.json()          # 手动解析
    if 'text' not in body:               # 手动检查字段
        return {'error': 'text required'}, 400
    if not isinstance(body['text'], str):# 手动检查类型
        return {'error': 'text must be str'}, 400
    max_len = body.get('max_len', 50)
    if not isinstance(max_len, int) or not 1 <= max_len <= 200:
        return {'error': 'bad max_len'}, 400
    return {'summary': do_summarize(body['text'], max_len)}
```

十行校验代码，还容易漏。FastAPI 的做法是**声明一个模型**：

```python
from pydantic import BaseModel, Field

class SummarizeIn(BaseModel):
    text: str
    max_len: int = Field(default=50, ge=1, le=200)

@app.post('/api/v1/summarize')
def summarize(payload: SummarizeIn):
    return {'summary': do_summarize(payload.text, payload.max_len)}
```

类型注解 `str`、`int` 和 `Field(ge=1, le=200)` 就是校验规则。请求进来时，FastAPI 先按模型解析：缺 `text`、类型不对、超出范围，都会自动返回 **422 Unprocessable Entity**，并附上精确到字段的错误信息。你的业务函数拿到的永远是合法数据。

实验 5-2 的第二部分模拟了这个过程：

<CodeRunner label="实验 5-2：请求校验 + 异步并发 + OpenAPI 模拟" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KZnJvbSB1cmxsaWIucGFyc2UgaW1wb3J0IHVybHBhcnNlLCBwYXJzZV9xcwppbXBvcnQganNvbgoKcHJpbnQoJz09PSDlrp7pqowgNS0y77ya6K+35rGC5qCh6aqMICsg5byC5q2l5bm25Y+RICsgT3BlbkFQSSDmqKHmi58gPT09XG4nKQoKIyAtLS0tLS0tLS0tIDEpIOaooeaLnyBQeWRhbnRpYyDmlbDmja7moKHpqowgLS0tLS0tLS0tLQpjbGFzcyBWYWxpZGF0aW9uSXNzdWU6CiAgICBkZWYgX19pbml0X18oc2VsZiwgZmllbGQsIG1zZyk6CiAgICAgICAgc2VsZi5maWVsZCA9IGZpZWxkCiAgICAgICAgc2VsZi5tc2cgPSBtc2cKCmRlZiB2YWxpZGF0ZV9zdW1tYXJpemUocGF5bG9hZCk6CiAgICBpc3N1ZXMgPSBbXQogICAgdGV4dCA9IHBheWxvYWQuZ2V0KCd0ZXh0JykKICAgIG1heF9sZW4gPSBwYXlsb2FkLmdldCgnbWF4X2xlbicsIDUwKQogICAgaWYgbm90IGlzaW5zdGFuY2UodGV4dCwgc3RyKToKICAgICAgICBpc3N1ZXMuYXBwZW5kKFZhbGlkYXRpb25Jc3N1ZSgndGV4dCcsICdmaWVsZCByZXF1aXJlZCAvIG11c3QgYmUgc3RyJykpCiAgICBlbGlmIGxlbih0ZXh0KSA8IDE6CiAgICAgICAgaXNzdWVzLmFwcGVuZChWYWxpZGF0aW9uSXNzdWUoJ3RleHQnLCAndGV4dCBtdXN0IG5vdCBiZSBlbXB0eScpKQogICAgaWYgbm90IGlzaW5zdGFuY2UobWF4X2xlbiwgaW50KSBvciBpc2luc3RhbmNlKG1heF9sZW4sIGJvb2wpOgogICAgICAgIGlzc3Vlcy5hcHBlbmQoVmFsaWRhdGlvbklzc3VlKCdtYXhfbGVuJywgJ211c3QgYmUgaW50JykpCiAgICBlbGlmIG5vdCAoMSA8PSBtYXhfbGVuIDw9IDIwMCk6CiAgICAgICAgaXNzdWVzLmFwcGVuZChWYWxpZGF0aW9uSXNzdWUoJ21heF9sZW4nLCAnbXVzdCBiZSBiZXR3ZWVuIDEgYW5kIDIwMCcpKQogICAgcmV0dXJuIGlzc3Vlcywgeyd0ZXh0JzogdGV4dCwgJ21heF9sZW4nOiBtYXhfbGVufQoKcHJpbnQoJ1sxXSDor7fmsYLmoKHpqozvvIjmqKHmi58gUHlkYW50aWMgdjLvvIknKQpjYXNlcyA9IFsKICAgIHsndGV4dCc6ICdoZWxsbyB3b3JsZCcsICdtYXhfbGVuJzogMjB9LAogICAgeyd0ZXh0JzogJycsICdtYXhfbGVuJzogMjB9LAogICAgeyd0ZXh0JzogJ29rJywgJ21heF9sZW4nOiA1MDB9LAogICAgeydtYXhfbGVuJzogMTB9LApdCmZvciBwYXlsb2FkIGluIGNhc2VzOgogICAgaXNzdWVzLCBfID0gdmFsaWRhdGVfc3VtbWFyaXplKHBheWxvYWQpCiAgICBpZiBpc3N1ZXM6CiAgICAgICAgZGV0YWlsID0gJzsgJy5qb2luKGYne2kuZmllbGR9OiB7aS5tc2d9JyBmb3IgaSBpbiBpc3N1ZXMpCiAgICAgICAgcHJpbnQoZicgIHBheWxvYWQ9e3BheWxvYWQhczo0MH0gLT4gNDIyICB7ZGV0YWlsfScpCiAgICBlbHNlOgogICAgICAgIHByaW50KGYnICBwYXlsb2FkPXtwYXlsb2FkIXM6NDB9IC0+IDIwMCAg5qCh6aqM6YCa6L+HJykKCiMgLS0tLS0tLS0tLSAyKSDmqKHmi58gYXN5bmMg5bm25Y+R77yI55Sf5oiQ5Zmo5Lqk6ZSZ5omn6KGM77yJIC0tLS0tLS0tLS0KZGVmIGZha2VfY2FsbF9tb2RlbCh0YXNrX2lkLCBzdGVwcz0zKToKICAgICIiIuaooeaLn+S4gOasoeW8guatpeaooeWei+iwg+eUqO+8mnlpZWxkIOihqOekuuiuqeWHuuS6i+S7tuW+queOr+OAgiIiIgogICAgdG90YWwgPSAwCiAgICBmb3IgaSBpbiByYW5nZShzdGVwcyk6CiAgICAgICAgeWllbGQgZicgIHRhc2ste3Rhc2tfaWR9OiBzdGVwIHtpKzF9IOetieW+hSBJTyAtPiB5aWVsZCcKICAgICAgICB0b3RhbCArPSBpICsgMQogICAgeWllbGQgZicgIHRhc2ste3Rhc2tfaWR9OiDlrozmiJDvvIznu5Pmnpw9e3RvdGFsfScKCnByaW50KCdcblsyXSDlvILmraXlubblj5HmqKHmi5/vvIjljZXnur/nqIvlhoXkuqTplJnmjqjov5vvvIzpnZ7nnJ/nur/nqIvvvIknKQpnZW5zID0gW2Zha2VfY2FsbF9tb2RlbChpKSBmb3IgaSBpbiByYW5nZSgxLCA0KV0Kd2hpbGUgZ2VuczoKICAgIHN0aWxsID0gW10KICAgIGZvciBnIGluIGdlbnM6CiAgICAgICAgdHJ5OgogICAgICAgICAgICBwcmludChuZXh0KGcpKQogICAgICAgICAgICBzdGlsbC5hcHBlbmQoZykKICAgICAgICBleGNlcHQgU3RvcEl0ZXJhdGlvbjoKICAgICAgICAgICAgcGFzcwogICAgZ2VucyA9IHN0aWxsCgojIC0tLS0tLS0tLS0gMykg5qih5oufIE9wZW5BUEkg5paH5qGj55Sf5oiQIC0tLS0tLS0tLS0KZGVmIG9wZXJhdGlvbihtZXRob2QsIHBhdGgsIHN1bW1hcnksIHBhcmFtcywgc2NoZW1hKToKICAgIHJldHVybiB7J21ldGhvZCc6IG1ldGhvZCwgJ3BhdGgnOiBwYXRoLCAnc3VtbWFyeSc6IHN1bW1hcnksCiAgICAgICAgICAgICdwYXJhbWV0ZXJzJzogcGFyYW1zLCAncmVxdWVzdEJvZHknOiBzY2hlbWF9CgpzcGVjX29wcyA9IFsKICAgIG9wZXJhdGlvbignUE9TVCcsICcvYXBpL3YxL3N1bW1hcml6ZScsICfmkZjopoHmlofmnKwnLAogICAgICAgICAgICAgIFt7J25hbWUnOiAnbGFuZycsICdpbic6ICdxdWVyeScsICdzY2hlbWEnOiB7J3R5cGUnOiAnc3RyaW5nJ319XSwKICAgICAgICAgICAgICB7J1N1bW1hcml6ZUluJzogeyd0ZXh0JzogJ3N0cmluZycsICdtYXhfbGVuJzogJ2ludGVnZXInfX0pLAogICAgb3BlcmF0aW9uKCdQT1NUJywgJy9hcGkvdjEvY2hhdC97bW9kZWx9JywgJ+WvueivneihpeWFqCcsCiAgICAgICAgICAgICAgW3snbmFtZSc6ICdtb2RlbCcsICdpbic6ICdwYXRoJywgJ3NjaGVtYSc6IHsndHlwZSc6ICdzdHJpbmcnfX1dLAogICAgICAgICAgICAgIHsnQ2hhdEluJzogeydtZXNzYWdlcyc6ICdhcnJheSd9fSksCl0KCnByaW50KCdcblszXSBPcGVuQVBJIOaWh+aho+aooeaLn++8iOS7jui3r+eUsSvnsbvlnovms6jop6PnlJ/miJDvvIknKQpmb3Igb3AgaW4gc3BlY19vcHM6CiAgICBwcmludChmIiAge29wWydtZXRob2QnXTo1fSB7b3BbJ3BhdGgnXToyNX0gLSB7b3BbJ3N1bW1hcnknXX0iKQogICAgZm9yIHAgaW4gb3BbJ3BhcmFtZXRlcnMnXToKICAgICAgICBwcmludChmIiAgICAgIHBhcmFtOiB7cFsnbmFtZSddfSBpbj17cFsnaW4nXX0gdHlwZT17cFsnc2NoZW1hJ11bJ3R5cGUnXX0iKQogICAgZm9yIHNjaGVtYSwgZmllbGRzIGluIG9wWydyZXF1ZXN0Qm9keSddLml0ZW1zKCk6CiAgICAgICAgcHJpbnQoZiIgICAgICBzY2hlbWE6IHtzY2hlbWF9IC0+IHtmaWVsZHN9IikKCnByaW50KCdcbi0tLSDnu5PorrogLS0tJykKcHJpbnQoJ1B5ZGFudGljIOaKiuiEj+aVsOaNruaMoeWcqOS4muWKoeWHveaVsOWklu+8m2FzeW5jIOiuqSBJTyDnrYnlvoXml7bliIfmjaLljrvlubLliKvnmoTor7fmsYLvvJsnKQpwcmludCgnT3BlbkFQSSDnm7TmjqXku47lh73mlbDnrb7lkI0v5rOo6Kej55Sf5oiQ77yM5paH5qGj5LiO5Luj56CB5rC46L+c5ZCM5q2l44CCJykK" />

实验里四组 payload 的结果值得细看：

| 输入 | 结果 | 原因 |
|---|---|---|
| `{'text': 'hello world', 'max_len': 20}` | 200 | 合法 |
| `{'text': '', 'max_len': 20}` | 422 | 空字符串被拒 |
| `{'text': 'ok', 'max_len': 500}` | 422 | 超出 `le=200` |
| `{'max_len': 10}` | 422 | 缺 `text` 字段 |

::: tip 422 不是 400
HTTP 400 表示「请求语法有问题」，422 表示「语法没问题但语义不合法」。用户传了 `max_len=500` 是合法 JSON，只是值不合法，所以是 422。Pydantic 的错误体里会给出 `loc`（出错字段位置）、`msg`（原因）、`type`（错误类型），前端可以据此做精确提示。
:::

### 3.4 异步：等待的时候去干别的

实验 5-2 的第二段用生成器模拟了 `async` 的调度。三个任务各执行三步，每步 `yield` 一次表示「我在等 IO」。调度器轮流推进它们，输出是：

```
task-1: step 1 ...    task-2: step 1 ...    task-3: step 1 ...
task-1: step 2 ...    task-2: step 2 ...    task-3: step 2 ...
```

而不是「task-1 全部跑完再 task-2」。这就是事件循环的本质：**一个单线程调度器，在 IO 等待点切换任务**。

写成 FastAPI 就是这样：

```python
import asyncio
import httpx

@app.post('/api/v1/chat')
async def chat(payload: ChatIn):
    # 假设要调用外部模型 API，这一句会等待网络
    resp = await httpx.AsyncClient().post(
        'https://api.example.com/v1/chat',
        json=payload.model_dump(),
    )
    return resp.json()
```

`await` 的含义是「这里要等，等的时候你可以去处理别的请求」。**注意**：`async def` 本身不会让代码变快。如果你的函数全是 CPU 计算（比如加密、大量循环），加 `async` 反而不利。异步的收益只出现在「等待外部资源」的场景——而这恰好是调用大模型 API 的常态。

::: warning 异步函数里别调用同步阻塞库
在 `async def` 里直接调用 `requests.get()`（同步库）会把整个事件循环卡住，所有并发优势瞬间归零。要么用 `httpx.AsyncClient` 这类异步库，要么用 `run_in_threadpool` 把同步调用丢到线程池。这是 LLM 服务最常见的性能杀手。
:::

### 3.5 OpenAPI：让文档自己长出来

实验 5-2 的第三段演示了 OpenAPI 的生成思路。因为路由表和类型注解都在代码里，框架完全可以在启动时把它们导出成一份机器可读的文档：

```mermaid
flowchart TD
    A[函数签名与类型注解] --> B[FastAPI 收集元数据]
    B --> C["/openapi.json<br/>机器可读的 API 描述"]
    C --> D["/docs<br/>Swagger UI 交互文档"]
    C --> E["/redoc<br/>ReDoc 文档"]
    D --> F[前端照着文档生成调用代码]
    E --> F
```

这就是 FastAPI 最被称道的地方：**代码即文档，永远同步**。你改了字段类型，`/docs` 立刻跟着变，不会出现「文档说上限 100，代码里其实是 200」这种漂移。对团队协作尤其重要——后端改一行注解，前端生成的 TypeScript 客户端自动更新。

## 4. 从实验到实战：一个能跑的最小服务

理解了原理，现在的代码就很好读了。一个完整的 FastAPI 应用长这样：

```python
# main.py
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title='文本处理 API', version='1.0')

class SummarizeIn(BaseModel):
    text: str
    max_len: int = Field(default=50, ge=1, le=200)

@app.get('/health')
async def health():
    return {'status': 'ok'}

@app.post('/api/v1/summarize', summary='摘要文本')
async def summarize(payload: SummarizeIn):
    clean = ' '.join(payload.text.split())
    return {
        'summary': clean[:payload.max_len],
        'original_len': len(payload.text),
    }
```

启动它：

```bash
uvicorn main:app --reload --port 8000
```

然后验证：

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/api/v1/summarize \
  -H 'Content-Type: application/json' \
  -d '{"text":"大模型应用开发很有趣","max_len":8}'
```

打开 `http://127.0.0.1:8000/docs`，你会看到两个接口和它们的参数表单——你一行文档都没写。

### 4.1 状态码怎么选

| 场景 | 状态码 | 说明 |
|---|---|---|
| 查询成功 | 200 OK | 最常见 |
| 创建资源成功 | 201 Created | `POST` 创建类接口 |
| 参数校验失败 | 422 | Pydantic 自动返回 |
| 未登录 / 无权限 | 401 / 403 | 认证中间件负责 |
| 资源不存在 | 404 | 路由未匹配或查库为空 |
| 服务端异常 | 500 | 未捕获异常，应记录日志 |

::: warning 别把所有错误都返回 200
有些初学者图省事，永远返回 `{'ok': false, 'error': '...'}` 配 200。这样客户端无法用状态码判断结果，监控也无法统计错误率。让 HTTP StatusCode 表达语义，是接口设计的基本修养。
:::

### 4.2 为模型 API 服务打基础

第 5 课的接口结构，就是后面所有模型服务的外壳。等你学到调用大模型 API 时，只需要把 `summarize` 里的本地切片换成一次 `await` 模型调用：

```python
class ChatIn(BaseModel):
    model: str = 'gpt-4o-mini'
    messages: list[dict]
    temperature: float = Field(default=0.7, ge=0, le=2)

@app.post('/api/v1/chat')
async def chat(payload: ChatIn):
    # 未来：这里是 await 模型 SDK 的调用
    # 现在：先用一个本地模拟返回，保证接口契约稳定
    return {
        'model': payload.model,
        'reply': f'收到 {len(payload.messages)} 条消息',
    }
```

**先固定契约，再替换实现**——这是接口驱动开发的精髓。前端现在就能按这个格式对接，等你接入真模型时，接口一个字都不用改。

## 5. 常见误区清单

1. **把 `@app.get` 写成 `@app.post` 客户端却用 GET 调** → 404。方法必须一致。
2. **函数参数名和模型字段对不上** → FastAPI 会把它当成查询参数，而不是请求体的一部分。
3. **在 `async def` 里用 `time.sleep`** → 阻塞事件循环。用 `asyncio.sleep`。
4. **忘了 `await`** → 拿到的是协程对象而不是结果，JSON 序列化会报错。
5. **把密钥写进代码** → 应该用环境变量或 `.env`，第 6 课会讲配置管理。

## 6. 本课小结与自检

你现在应该能回答：

1. 一个 HTTP 请求由哪几部分组成？为什么说「方法 + 路径」是路由匹配的关键？
2. ASGI 在 FastAPI 技术栈里处于什么位置？为什么大模型服务偏爱异步框架？
3. Pydantic 模型替你省掉了哪类代码？校验失败时返回什么状态码？
4. `async def` 里的 `await` 到底做了什么？什么时候异步反而没有收益？
5. OpenAPI 文档为什么能跟代码永远保持同步？

<details>
<summary>点击看参考答案</summary>

1. 请求行、请求头、空行、请求体。路由按方法和路径模板共同匹配，任一不符即 404。
2. ASGI 是 FastAPI 与 uvicorn 之间的标准调用契约（scope/receive/send）。大模型服务大量时间在等外部 API，异步能在等待时切换处理其他请求，提升并发吞吐。
3. 省掉了手工的字段存在性检查和类型/范围校验。失败返回 422，错误体精确到字段。
4. `await` 挂起当前协程、把控制权交还事件循环，等 IO 完成后再恢复。纯 CPU 计算没有等待点，异步无收益甚至更慢。
5. 因为文档直接从路由定义和类型注解生成，源码一改文档立刻重算，不存在人工维护导致的漂移。

</details>


## 8. 深入一点：HTTP 状态码与幂等性的真实含义

很多初学者把状态码背成一张表，却不知道它们背后的**语义契约**。理解了语义，你不需要背——遇到场景自然知道该返回什么。

HTTP 状态码分五大类，用首位数字区分：

| 首位 | 类别 | 含义 | 接口设计中的典型场景 |
|---|---|---|---|
| 1xx | 信息 | 请求已收到，继续处理 | 很少直接用，WebSocket 升级会见 |
| 2xx | 成功 | 请求已被成功处理 | 200 查询、201 创建、204 无内容 |
| 3xx | 重定向 | 需要客户端进一步操作 | 301 永久跳转、304 缓存未变 |
| 4xx | 客户端错误 | 客户端发的东西不对 | 400 语法错、401 未登录、404 不存在、422 语义错 |
| 5xx | 服务端错误 | 服务器自己出了问题 | 500 未捕获异常、503 暂时不可用 |

**幂等性**（idempotency）是另一个高频概念：同一个请求执行一次和执行多次，效果应该相同。这对重试机制至关重要——网络抖动时客户端会自动重试，如果非幂等接口被重复执行，可能造成重复扣款、重复下单。

| 方法 | 幂等？ | 原因 |
|---|---|---|
| GET | 是 | 查询不改变状态 |
| PUT | 是 | 用完整资源覆盖，执行几次结果一样 |
| DELETE | 是 | 删一次和删多次，资源都不存在 |
| POST | 否 | 通常表示「新建」，执行两次会创建两条 |

::: tip 设计模型接口时的取舍
调用大模型生成内容通常是 POST——它不幂等（每次调用消耗额度、产生不同结果）。但你可以在业务层做幂等：给每个请求带一个 `request_id`，服务端缓存结果，相同 `request_id` 直接返回缓存。这是生产级 LLM 服务的常见做法，既省额度又抗重试。
:::

### 8.1 请求头里那些「看不见的约定」

实验 5-1 里我们打印了请求头，但没有深究。实际上头信息承载了很多关键语义：

- **`Content-Type: application/json`**：告诉服务器请求体是 JSON。FastAPI 据此决定用哪个解析器；发错类型会直接 422。
- **`Accept: application/json`**：告诉服务器客户端希望收到什么格式。API 一般固定返回 JSON，可以不管。
- **`Authorization: Bearer <token>`**：认证凭证。第 5 课不实现认证，但你需要知道它放在头里而不是 URL 里——URL 会被日志、浏览器历史记录，token 放那里等于泄露。
- **`User-Agent`**：客户端标识。统计和排障时有用。

::: warning CORS：前后端分离的第一道坎
浏览器出于安全考虑，默认禁止网页向「不同源」（协议/域名/端口任一不同）的服务器发请求。你的前端跑在 `localhost:3000`、后端在 `localhost:8000`，就是跨域。FastAPI 需要 `from fastapi.middleware.cors import CORSMiddleware` 并配置允许的来源才能通。这是调试时最常遇到的「明明 curl 能通、浏览器却报 CORS」的原因。
:::

## 9. 数据校验进阶：嵌套模型与自定义约束

实验 5-2 的 Pydantic 模型只有两个字段。真实的 LLM 应用请求往往复杂得多，比如对话接口：

```python
from pydantic import BaseModel, Field, field_validator, ConfigDict

class Message(BaseModel):
    role: str = Field(pattern='^(system|user|assistant)$')
    content: str = Field(min_length=1)

class ChatIn(BaseModel):
    model_config = ConfigDict(extra='forbid')  # 禁止多余字段
    model: str = 'gpt-4o-mini'
    messages: list[Message] = Field(min_length=1)
    temperature: float = Field(default=0.7, ge=0, le=2)

    @field_validator('messages')
    @classmethod
    def must_end_with_user(cls, msgs):
        if msgs[-1].role != 'user':
            raise ValueError('最后一条消息必须是 user')
        return msgs
```

这段代码里出现了几个新东西，逐一解释：

1. **嵌套模型**：`messages: list[Message]` 表示「消息列表里每一项都要符合 `Message` 模型」。Pydantic 会递归校验每一层，任何一层出错都返回精确到路径的错误（如 `messages.0.role`）。
2. **`Field(pattern=...)`**：正则表达式约束。`role` 只能是三种值之一，传 `role='tool'` 直接 422。
3. **`field_validator`**：自定义校验函数。`must_end_with_user` 检查对话是否以用户消息结尾——这是 OpenAI 风格 API 的常见要求。
4. **`ConfigDict(extra='forbid')`**：禁止请求里出现模型没定义的字段。默认行为是忽略多余字段，但严格模式下拼错字段名（如 `temperatura`）会被立刻发现，而不是悄悄用默认值。

::: warning 校验不是万能的
Pydantic 挡住的是**结构错误**（类型、范围、格式）。它挡不住**语义错误**——比如用户传了一段毫无意义的文本，或者要求模型做危险的事。后者需要业务层的判断，甚至需要专门的内容安全模块。别把校验层当成安全边界。
:::

### 9.1 错误处理的统一出口

业务函数抛出的异常如果没人管，FastAPI 会返回 500 和一段堆栈——生产环境既泄露信息又难排查。推荐用**异常处理器**统一包装：

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

class BusinessError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message

@app.exception_handler(BusinessError)
async def handle_business_error(request: Request, exc: BusinessError):
    return JSONResponse(
        status_code=400,
        content={'ok': False, 'error': {'code': exc.code, 'message': exc.message}},
    )
```

这样业务代码里只要 `raise BusinessError('QUOTA_EXCEEDED', '额度不足')`，客户端就会收到结构一致的错误。**统一错误格式是接口成熟度的标志**——第 7 课的 `{ok, data, error}` 信封正是这个思路的简化版。

## 10. 性能与可观测性：从「能跑」到「跑得好」

当一个 LLM 服务上线，你会关心三个指标：

| 指标 | 含义 | FastAPI/LLM 场景的关注点 |
|---|---|---|
| 延迟 (Latency) | 单个请求耗时 | 模型 API 的网络等待是大头，用异步掩盖 |
| 吞吐 (Throughput) | 单位时间处理请求数 | 并发连接数、事件循环是否被阻塞 |
| 错误率 (Error Rate) | 失败请求占比 | 上游模型超时、限流是常见来源 |

提升延迟和吞吐的手段：

1. **异步到底**：从路由函数到模型 SDK 全链路异步，任何一环阻塞都会拖垮整体。
2. **连接池**：`httpx.AsyncClient` 应该复用，而不是每次请求都新建一个（新建要重新握手，慢且耗资源）。用 FastAPI 的 lifespan 在启动时创建、关闭时销毁。
3. **流式响应**：模型生成长文本时，用 `StreamingResponse` 边生成边返回，用户不用等全部完成。这是 ChatGPT 那种「逐字蹦出」效果的原理。
4. **缓存**：相同请求（相同 prompt、相同参数）缓存结果，命中直接返回。

::: tip 先测量，再优化
不要凭感觉改代码。用 `/metrics` 暴露 Prometheus 指标，或用 OpenTelemetry 做链路追踪，先找到真正的瓶颈。很多时候瓶颈在下游模型 API，你优化本地代码毫无意义。
:::

## 11. 把第 5 课接进阶段 1 的知识网

回顾前面的课，你会发现 FastAPI 并非孤立的新东西：

| 前序知识 | 在 FastAPI 里的体现 |
|---|---|
| 第 2 课：函数与类型注解 | 路由函数签名就是接口契约的来源 |
| 第 3 课：模块与包 | `app.include_router()` 拆分多个模块 |
| 第 4 课：JSON 与异常 | 请求体/响应体都是 JSON；异常变错误响应 |
| 第 6 课：配置与日志 | 环境变量控制 debug；中间件记录访问日志 |

知识是网状的，不是线性的。你现在写的每一行 FastAPI 代码，都在调用前几课练过的肌肉记忆。**这也是为什么「先打基础再学框架」比「直接背框架 API」有效率得多**——框架只是把你已经会的东西组织起来。

## 7. 下一课提示

接口能对外提供服务了，但数据还只活在函数里。第 6 课我们解决**持久化与工程化**：用 `sqlite3` 把笔记存进数据库，用 Git 管理版本，用日志和配置把「散落的脚本」变成「能维护的项目」。你会发现，ORM 不过是第 5 课 Pydantic 思路在数据层的翻版。
