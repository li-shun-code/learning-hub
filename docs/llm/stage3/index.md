# 阶段3 第1课 · 大模型 API 开发：从 Hello World 到多轮对话

> 理解了 token 之后，终于要动手写调用了。你可能用过 SDK，一行 `client.chat.completions.create(...)` 就拿到结果，但那层封装把请求格式、消息角色、错误重试全藏起来了。这一课我们反其道而行：用 Python 标准库 `urllib` 亲手构造一次 OpenAI 兼容的 HTTP 请求，看清请求体和响应体的每个字段，再往上搭多轮对话和 function calling。

## 1. 诊断式开篇：SDK 帮你藏了什么？

先看一段你可能很熟悉的 SDK 代码：

```python
client = OpenAI(api_key='...')
resp = client.chat.completions.create(
    model='gpt-4o-mini',
    messages=[{'role': 'user', 'content': '你好'}],
)
print(resp.choices[0].message.content)
```

三行就跑通了。但当你遇到这些问题时就傻眼了：

- 为什么 `messages` 必须是列表，且每条都要有 `role`？
- 为什么模型明明返回了东西，`resp.choices[0]` 却报越界？
- 为什么换个厂商，SDK 要重新装、代码要重写？

**诊断问题**：这行调用在网络上到底发出了什么？如果不用 SDK，只用标准库，我们能不能自己把这件事做出来？

答案是能，而且强烈建议你至少做一次。因为所有主流大模型服务都收敛到了一种事实标准格式——**OpenAI 兼容的 Chat Completions API**。看懂了它，你就看懂了绝大多数厂商的接口。

## 2. 先跑实验：亲手构造一个 API 请求

下面这个实验不联网。它用 `urllib.request.Request` 把请求对象造出来，再把请求体和模拟响应原样打印给你看。

<CodeRunner label="实验 3-1：OpenAI 兼容请求体的构造与响应解析" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMy0x77yaT3BlbkFJIOWFvOWuueivt+axguS9k+eahOaehOmAoO+8iOS4jeiBlOe9ke+8jOe6ryB1cmxsaWIg6K+35rGC5p6E6YCg77yJCmltcG9ydCBqc29uCmltcG9ydCB1cmxsaWIucmVxdWVzdAoKZGVmIGJ1aWxkX3JlcXVlc3QobW9kZWwsIG1lc3NhZ2VzLCB0ZW1wZXJhdHVyZT0wLjcsIG1heF90b2tlbnM9MjAwKToKICAgIHBheWxvYWQgPSB7CiAgICAgICAgJ21vZGVsJzogbW9kZWwsCiAgICAgICAgJ21lc3NhZ2VzJzogbWVzc2FnZXMsCiAgICAgICAgJ3RlbXBlcmF0dXJlJzogdGVtcGVyYXR1cmUsCiAgICAgICAgJ21heF90b2tlbnMnOiBtYXhfdG9rZW5zLAogICAgICAgICdzdHJlYW0nOiBGYWxzZSwKICAgIH0KICAgIGRhdGEgPSBqc29uLmR1bXBzKHBheWxvYWQsIGVuc3VyZV9hc2NpaT1GYWxzZSkuZW5jb2RlKCd1dGYtOCcpCiAgICByZXEgPSB1cmxsaWIucmVxdWVzdC5SZXF1ZXN0KAogICAgICAgICdodHRwczovL2FwaS5leGFtcGxlLmNvbS92MS9jaGF0L2NvbXBsZXRpb25zJywKICAgICAgICBkYXRhPWRhdGEsCiAgICAgICAgbWV0aG9kPSdQT1NUJywKICAgICAgICBoZWFkZXJzPXsnQ29udGVudC1UeXBlJzogJ2FwcGxpY2F0aW9uL2pzb24nLCAnQXV0aG9yaXphdGlvbic6ICdCZWFyZXIgTU9DSy1LRVknfSwKICAgICkKICAgIHJldHVybiByZXEsIHBheWxvYWQKCm1lc3NhZ2VzID0gWwogICAgeydyb2xlJzogJ3N5c3RlbScsICdjb250ZW50JzogJ+S9oOaYr+S4gOS4queugOa0geeahOWKqeaJiyd9LAogICAgeydyb2xlJzogJ3VzZXInLCAnY29udGVudCc6ICfnlKjkuIDlj6Xor53op6Pph4rku4DkuYjmmK8gdG9rZW4nfSwKXQoKcmVxLCBwYXlsb2FkID0gYnVpbGRfcmVxdWVzdCgnZ3B0LTRvLW1pbmknLCBtZXNzYWdlcykKcHJpbnQoJz09PSDor7fmsYLmlrnms5UgPT09OicsIHJlcS5nZXRfbWV0aG9kKCkpCnByaW50KCc9PT0g6K+35rGCIFVSTCAgPT09OicsIHJlcS5mdWxsX3VybCkKcHJpbnQoJz09PSDor7fmsYLlpLQgPT09JykKZm9yIGssIHYgaW4gcmVxLmhlYWRlcl9pdGVtcygpOgogICAgaWYgay5sb3dlcigpID09ICdhdXRob3JpemF0aW9uJzoKICAgICAgICB2ID0gJ0JlYXJlciBNT0NLLUtFWSjlt7LohLHmlY8pJwogICAgcHJpbnQoZicgIHtrfToge3Z9JykKcHJpbnQoJz09PSDor7fmsYLkvZPvvIhKU09O77yJID09PScpCnByaW50KGpzb24uZHVtcHMocGF5bG9hZCwgZW5zdXJlX2FzY2lpPUZhbHNlLCBpbmRlbnQ9MikpCnByaW50KCkKcHJpbnQoJz09PSDpooTmnJ/lk43lupTmoLzlvI/vvIjmqKHmi5/vvIkgPT09JykKbW9ja19yZXNwID0gewogICAgJ2lkJzogJ2NoYXRjbXBsLW1vY2sxMjMnLCAnb2JqZWN0JzogJ2NoYXQuY29tcGxldGlvbicsICdtb2RlbCc6ICdncHQtNG8tbWluaScsCiAgICAnY2hvaWNlcyc6IFt7CiAgICAgICAgJ2luZGV4JzogMCwgJ21lc3NhZ2UnOiB7J3JvbGUnOiAnYXNzaXN0YW50JywgJ2NvbnRlbnQnOiAndG9rZW4g5piv5qih5Z6L5aSE55CG5paH5pys55qE5Z+65pys5Y2V5L2NJ30sCiAgICAgICAgJ2ZpbmlzaF9yZWFzb24nOiAnc3RvcCcsCiAgICB9XSwKICAgICd1c2FnZSc6IHsncHJvbXB0X3Rva2Vucyc6IDI4LCAnY29tcGxldGlvbl90b2tlbnMnOiAxMiwgJ3RvdGFsX3Rva2Vucyc6IDQwfSwKfQpwcmludChqc29uLmR1bXBzKG1vY2tfcmVzcCwgZW5zdXJlX2FzY2lpPUZhbHNlLCBpbmRlbnQ9MikpCnByaW50KCfmj5Dlj5blm57lpI06JywgbW9ja19yZXNwWydjaG9pY2VzJ11bMF1bJ21lc3NhZ2UnXVsnY29udGVudCddKQo=" />

实验打印出来的请求体就是 SDK 在背后发出的东西：

```json
{
  "model": "gpt-4o-mini",
  "messages": [
    {"role": "system", "content": "你是一个简洁的助手"},
    {"role": "user", "content": "用一句话解释什么是 token"}
  ],
  "temperature": 0.7,
  "max_tokens": 200,
  "stream": false
}
```

对应的 HTTP 请求：

```
POST https://api.example.com/v1/chat/completions
Content-Type: application/json
Authorization: Bearer <你的 API Key>
```

而响应体长得像这样：

```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "model": "gpt-4o-mini",
  "choices": [{
    "index": 0,
    "message": {"role": "assistant", "content": "token 是模型处理文本的基本单位"},
    "finish_reason": "stop"
  }],
  "usage": {"prompt_tokens": 28, "completion_tokens": 12, "total_tokens": 40}
}
```

::: tip 为什么是「OpenAI 兼容」
Chat Completions 这套 `/v1/chat/completions` 路径 + `messages` 数组 + `choices[].message` 的结构，已经成了行业事实标准。大量国产模型、开源推理服务（如本地部署的模型）都提供兼容端点：**只要改 `base_url` 和 `model` 名，请求体几乎不用动**。阶段 3 第 2 课会专门利用这一点做多 provider 适配。
:::

::: warning 请求体字段名容易记混
- `max_tokens` 限制的是**输出** token 数，不是输入。
- `stream: false` 表示一次性返回完整响应；改成 `true` 就是流式（下一课）。
- `temperature` / `top_p` 是采样参数，翻译成白话是「说话的风格」，不影响模型知道什么。
:::

### 2.1 messages 的三个角色

| role | 谁说的 | 作用 | 使用要点 |
|---|---|---|---|
| `system` | 开发者/应用 | 设定角色、规则、输出格式 | 通常放最前，全局生效，别让用户覆盖 |
| `user` | 最终用户 | 提问、提供材料 | 应用的输入主体 |
| `assistant` | 模型 | 之前的回答 | 多轮对话时由应用把历史回答回填 |

还有一种 `tool` 角色（配合 function calling 使用，见第 4 节）。**消息的顺序就是时间顺序**，模型按顺序读完整段对话再生成下一条。

## 3. 多轮对话：模型本身没有记忆

这是新手最容易踩的坑：**大模型 API 是无状态的**。每一次请求都是全新的，模型不会记得你上一轮说了什么。所谓「多轮对话」，其实是你的应用代码把历史消息**每次都重新发一遍**。

看实验：

<CodeRunner label="实验 3-2：多轮对话的 messages 维护与历史裁剪" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMy0y77ya5aSa6L2u5a+56K+d55qEIG1lc3NhZ2VzIOe7tOaKpO+8iOS4jeeUqOe9kee7nO+8jOaJi+W3peaooeaLn+WKqeaJi+WbnuetlO+8iQpkZWYgY2hhdChtZXNzYWdlcywgdXNlcl90ZXh0LCBtYXhfdHVybnM9NCk6CiAgICBtZXNzYWdlcy5hcHBlbmQoeydyb2xlJzogJ3VzZXInLCAnY29udGVudCc6IHVzZXJfdGV4dH0pCiAgICByZXBseSA9IGYn77yI5qih5ouf5Zue562U77yJ5oiR5pS25Yiw5LqG77yae3VzZXJfdGV4dH0nCiAgICBtZXNzYWdlcy5hcHBlbmQoeydyb2xlJzogJ2Fzc2lzdGFudCcsICdjb250ZW50JzogcmVwbHl9KQogICAgIyDkv53nlZkgc3lzdGVtICsg5pyA6L+RIG1heF90dXJucyDmnaHvvIzmqKHmi5/kuIrkuIvmlofpooTnrpcKICAgIHN5c3RlbSA9IFttIGZvciBtIGluIG1lc3NhZ2VzIGlmIG1bJ3JvbGUnXSA9PSAnc3lzdGVtJ10KICAgIHJlY2VudCA9IFttIGZvciBtIGluIG1lc3NhZ2VzIGlmIG1bJ3JvbGUnXSAhPSAnc3lzdGVtJ11bLW1heF90dXJuczpdCiAgICByZXR1cm4gc3lzdGVtICsgcmVjZW50CgptZXNzYWdlcyA9IFt7J3JvbGUnOiAnc3lzdGVtJywgJ2NvbnRlbnQnOiAn5L2g5piv5LiA5Liq6ICQ5b+D55qE6ICB5biIJ31dCnByaW50KCc9PT0g5aSa6L2u5a+56K+d5ryU56S6ID09PScpCnR1cm5zID0gWyfku4DkuYjmmK8gdG9rZW7vvJ8nLCAn6YKj5a6D5ZKM5a2X5pyJ5LuA5LmI5Yy65Yir77yfJywgJ+S4vuS4quS+i+WtkCcsICflho3nroDljZXkuIDngrknXQpmb3IgaSwgcSBpbiBlbnVtZXJhdGUodHVybnMsIDEpOgogICAgbWVzc2FnZXMgPSBjaGF0KG1lc3NhZ2VzLCBxKQogICAgcHJpbnQoZidcbi0tLSDnrKwge2l9IOi9ruWQju+8jG1lc3NhZ2VzIOWFsSB7bGVuKG1lc3NhZ2VzKX0g5p2hIC0tLScpCiAgICBmb3IgbSBpbiBtZXNzYWdlczoKICAgICAgICBwcmludChmIiAgW3ttWydyb2xlJ119XSB7bVsnY29udGVudCddfSIpCg==" />

实验演示了对话维护的完整逻辑：

```
第 1 轮： [system] [user1] [assistant1]
第 2 轮： [system] [user1] [assistant1] [user2] [assistant2]
第 3 轮： [system] [user1] [assistant1] [user2] [assistant2] [user3] [assistant3]
              ↑ 超过保留上限，开始滑动裁剪，丢掉最早的轮次
```

每一轮的代码都做同一件事：

1. 把用户的本轮输入作为 `user` 消息追加。
2. 调用模型（实验里用模拟回答代替），拿到 `assistant` 消息追加。
3. 如果历史太长，保留 system + 最近若干条，防止超窗（这正是阶段 2 第 2 课讲的滑动窗口）。

::: warning 别忘了把 assistant 的回答也存回去
很多初学者只存 user 消息，结果模型每轮都「失忆」，因为请求里根本没有它自己说过的话。完整的历史必须**成对**保存：一条 user 对应一条 assistant。丢弃时也要成对丢，否则会出现「user 消息紧挨着 user 消息」的畸形序列。
:::

::: tip 会话存哪里
实验中 messages 存在内存列表里，适合单进程演示。生产环境要按会话 ID 存到 Redis / 数据库 / 文件系统，每次请求先按 ID 取出历史、追加本轮、调用完再存回。记住：**存储的是消息列表，不是某种神秘的「模型记忆」**。
:::

## 4. Function calling：让模型调用你的代码

模型自己不会查天气、不会算精确账目——但它可以**告诉你它想调用哪个函数、参数是什么**，由你的代码去执行，再把结果喂回给它。这就是 function calling（工具调用）。

流程分两轮请求：

```
第 1 轮请求：带上 tools 定义 + 用户问题
    ↓ 模型不直接回答，而是返回 tool_calls（函数名 + JSON 参数）
你的代码：解析参数 → 执行真实函数 → 得到结果
第 2 轮请求：把工具结果作为 role=tool 消息追加，再调用模型
    ↓ 模型基于结果生成最终自然语言回答
```

<CodeRunner label="实验 3-3：function calling 的请求结构与工具回调流程" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMy0z77yaZnVuY3Rpb24gY2FsbGluZyDnmoTor7fmsYLnu5PmnoTkuI7lt6Xlhbflm57osIPmtYHnqIvvvIjnuq/mqKHmi5/vvIkKaW1wb3J0IGpzb24KClRPT0xTID0gW3sKICAgICd0eXBlJzogJ2Z1bmN0aW9uJywKICAgICdmdW5jdGlvbic6IHsKICAgICAgICAnbmFtZSc6ICdnZXRfd2VhdGhlcicsCiAgICAgICAgJ2Rlc2NyaXB0aW9uJzogJ+iOt+WPluaMh+WumuWfjuW4gueahOWkqeawlCcsCiAgICAgICAgJ3BhcmFtZXRlcnMnOiB7CiAgICAgICAgICAgICd0eXBlJzogJ29iamVjdCcsCiAgICAgICAgICAgICdwcm9wZXJ0aWVzJzogeydjaXR5Jzogeyd0eXBlJzogJ3N0cmluZycsICdkZXNjcmlwdGlvbic6ICfln47luILlkI0nfX0sCiAgICAgICAgICAgICdyZXF1aXJlZCc6IFsnY2l0eSddLAogICAgICAgIH0sCiAgICB9LAp9XQoKZGVmIGZha2VfbW9kZWxfd2l0aF90b29sKG1lc3NhZ2VzLCB0b29scyk6CiAgICBsYXN0ID0gbWVzc2FnZXNbLTFdWydjb250ZW50J10KICAgIGlmICflpKnmsJQnIGluIGxhc3Q6CiAgICAgICAgcmV0dXJuIHsndG9vbF9jYWxscyc6IFt7J2lkJzogJ2NhbGxfMScsICd0eXBlJzogJ2Z1bmN0aW9uJywgJ2Z1bmN0aW9uJzogewogICAgICAgICAgICAnbmFtZSc6ICdnZXRfd2VhdGhlcicsICdhcmd1bWVudHMnOiBqc29uLmR1bXBzKHsnY2l0eSc6ICfljJfkuqwnfSl9fV19CiAgICByZXR1cm4geydjb250ZW50JzogJ+aIkeaXoOazleWkhOeQhui/meS4quivt+axgid9CgpkZWYgcnVuX3Rvb2wobmFtZSwgYXJnc19qc29uKToKICAgIGlmIG5hbWUgPT0gJ2dldF93ZWF0aGVyJzoKICAgICAgICBjaXR5ID0ganNvbi5sb2FkcyhhcmdzX2pzb24pWydjaXR5J10KICAgICAgICByZXR1cm4gZid7Y2l0eX3ku4rlpKnmmbTvvIwyNcKwQycKICAgIHJldHVybiAn5pyq55+l5bel5YW3JwoKbWVzc2FnZXMgPSBbeydyb2xlJzogJ3VzZXInLCAnY29udGVudCc6ICfljJfkuqzlpKnmsJTmgI7kuYjmoLfvvJ8nfV0KcmVzcCA9IGZha2VfbW9kZWxfd2l0aF90b29sKG1lc3NhZ2VzLCBUT09MUykKcHJpbnQoJz09PSDmqKHlnovov5Tlm54gdG9vbF9jYWxscyA9PT0nKQpwcmludChqc29uLmR1bXBzKHJlc3AsIGVuc3VyZV9hc2NpaT1GYWxzZSwgaW5kZW50PTIpKQppZiAndG9vbF9jYWxscycgaW4gcmVzcDoKICAgIGNhbGwgPSByZXNwWyd0b29sX2NhbGxzJ11bMF0KICAgIHJlc3VsdCA9IHJ1bl90b29sKGNhbGxbJ2Z1bmN0aW9uJ11bJ25hbWUnXSwgY2FsbFsnZnVuY3Rpb24nXVsnYXJndW1lbnRzJ10pCiAgICBwcmludCgnXG49PT0g5omn6KGM5bel5YW357uT5p6cID09PTonLCByZXN1bHQpCiAgICBtZXNzYWdlcy5hcHBlbmQoeydyb2xlJzogJ2Fzc2lzdGFudCcsICdjb250ZW50JzogTm9uZSwgJ3Rvb2xfY2FsbHMnOiByZXNwWyd0b29sX2NhbGxzJ119KQogICAgbWVzc2FnZXMuYXBwZW5kKHsncm9sZSc6ICd0b29sJywgJ3Rvb2xfY2FsbF9pZCc6IGNhbGxbJ2lkJ10sICdjb250ZW50JzogcmVzdWx0fSkKICAgIHNlY29uZCA9IGZha2VfbW9kZWxfd2l0aF90b29sKG1lc3NhZ2VzLCBUT09MUykKICAgIHByaW50KCdcbj09PSDmiorlt6Xlhbfnu5PmnpzpgIHlm57mqKHlnovlkI7nmoTmnIDnu4jlm57lpI0gPT09JykKICAgIHByaW50KCcgIO+8iOaooeaLn++8ieagueaNruWkqeawlOe7k+aenOeUn+aIkOiHqueEtuivreiogOWbnuetlO+8micsIHJlc3VsdCArICfvvIzms6jmhI/pmLLmmZLjgIInKQo=" />

实验里 `tools` 用 JSON Schema 描述了一个 `get_weather` 函数：名字、说明、参数（城市名，必填）。模型读完后返回的是：

```json
{
  "tool_calls": [{
    "id": "call_1",
    "type": "function",
    "function": {"name": "get_weather", "arguments": "{\"city\": \"北京\"}"}
  }]
}
```

注意 `arguments` 是**字符串形式的 JSON**，需要 `json.loads()` 解析后才能真正使用。你的代码执行函数后，要追加两条消息再发第二次请求：

1. `{"role": "assistant", "content": null, "tool_calls": [...]}` —— 记录模型「想调用」这件事。
2. `{"role": "tool", "tool_call_id": "call_1", "content": "北京今天晴，25°C"}` —— 把结果交回去，`tool_call_id` 必须和请求的 id 对应。

::: warning 工具调用不是模型在「执行代码」
模型只负责「选择函数 + 填参数」，真正的执行发生在你的应用里。因此你拥有最终控制权：可以校验参数、限制权限、拒绝危险调用。**永远不要直接执行模型给出的任意代码或命令**，只执行你预先定义并登记在 `tools` 里的函数。
:::

::: tip function calling 的三大用途
1. **补足知识**：查数据库、调搜索 API、读文件。
2. **精确计算**：让代码做算术、日期、单位换算。
3. **产生副作用**：发邮件、写记录、下单——这类要格外小心，最好加确认步骤。
:::

## 5. 错误处理与重试：生产调用的必备防线

网络会抖动，服务会限流（HTTP 429），模型偶尔返回 500。一个健壮的调用必须经过**指数退避重试**：失败后等一小会儿再试，每次等待时间翻倍，并加一点随机抖动避免多个客户端同时重试。

<CodeRunner label="实验 3-4：幂等请求的指数退避重试（模拟失败与成功）" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMy0077ya5bmC562J6K+35rGC55qE5oyH5pWw6YCA6YG/6YeN6K+V77yI5qih5ouf6ZSZ6K+v5LiO5oiQ5Yqf77yM5LiN6IGU572R44CB5LiN6ZW/IHNsZWVw77yJCmltcG9ydCByYW5kb20KCmRlZiBjYWxsX2FwaV9vbmNlKGF0dGVtcHQpOgogICAgIiIi5qih5oufIEFQSe+8muWJjeS4pOasoeWksei0pe+8jOesrOS4ieasoeaIkOWKnyIiIgogICAgaWYgYXR0ZW1wdCA8IDM6CiAgICAgICAgcmFpc2UgUnVudGltZUVycm9yKGYnSFRUUCA1MDAgKOesrCB7YXR0ZW1wdH0g5qyhKScpCiAgICByZXR1cm4geydjaG9pY2VzJzogW3snbWVzc2FnZSc6IHsnY29udGVudCc6ICfmiJDlip8nfX1dfQoKZGVmIHdpdGhfcmV0cnkoZm4sIG1heF9yZXRyaWVzPTMsIGJhc2VfZGVsYXk9MC4wMSk6CiAgICBmb3IgYXR0ZW1wdCBpbiByYW5nZSgxLCBtYXhfcmV0cmllcyArIDEpOgogICAgICAgIHRyeToKICAgICAgICAgICAgcmV0dXJuIGZuKGF0dGVtcHQpLCBhdHRlbXB0CiAgICAgICAgZXhjZXB0IFJ1bnRpbWVFcnJvciBhcyBlOgogICAgICAgICAgICBwcmludChmJyAg56ysIHthdHRlbXB0fSDmrKHlpLHotKU6IHtlfScpCiAgICAgICAgICAgIGlmIGF0dGVtcHQgPT0gbWF4X3JldHJpZXM6CiAgICAgICAgICAgICAgICByYWlzZQogICAgICAgICAgICBkZWxheSA9IGJhc2VfZGVsYXkgKiAoMiAqKiAoYXR0ZW1wdCAtIDEpKQogICAgICAgICAgICBqaXR0ZXIgPSByYW5kb20uUmFuZG9tKGF0dGVtcHQpLnVuaWZvcm0oMCwgZGVsYXkgKiAwLjEpCiAgICAgICAgICAgIHByaW50KGYnICAgIOmAgOmBvyB7ZGVsYXkgKyBqaXR0ZXI6LjNmfXMg5ZCO6YeN6K+V77yI5qih5ouf77yM5LiN55yf5q2jIHNsZWVw77yJJykKCnJlc3VsdCwgdHJpZXMgPSB3aXRoX3JldHJ5KGNhbGxfYXBpX29uY2UpCnByaW50KGYnPT09IOmHjeivleaIkOWKn++8jOWFseWwneivlSB7dHJpZXN9IOasoe+8jOe7k+aenDoge3Jlc3VsdH0gPT09JykK" />

重试策略要点：

| 错误类型 | 是否重试 | 说明 |
|---|---|---|
| HTTP 429（限流） | 是 | 遵守 `Retry-After` 头，退避时间可更长 |
| HTTP 5xx（服务端） | 是 | 临时故障，适合重试 |
| HTTP 401/403（鉴权） | 否 | 重试无用，检查 API Key |
| HTTP 400（请求格式错） | 否 | 重试同样的错误请求没有意义 |
| 网络超时 | 是 | 但要注意请求是否已经送达（幂等性） |

::: warning 重试的前提是「幂等」
同样的请求发两次，效果应该和发一次一样。查询类调用天然幂等；但「发邮件」「扣款」这类副作用操作，重试可能导致重复执行。解决方案是用**幂等键**（每次请求带一个唯一 ID，服务端据此去重），或在重试前确认上一次是否真的失败。
:::

### 5.1 响应体逐字段拆解：别只看 content

实验 3-1 的模拟响应里有很多字段，新手往往只取 `choices[0].message.content`，把其余的全忽略。但其余字段藏着重要信息：

| 字段 | 含义 | 什么时候必须看 |
|---|---|---|
| `id` | 本次请求的唯一标识 | 报障、对账、日志追踪时用它定位 |
| `model` | 实际服务的模型名 | 你请求 A，可能被路由到 B；核对是否如预期 |
| `choices[]` | 候选回答列表 | 某些参数（`n`）会返回多个候选，别默认只有一个 |
| `index` | 候选序号 | 多候选时区分是哪一条 |
| `message.role` | 回答角色 | 一般是 `assistant`，但别硬编码假设 |
| `finish_reason` | 结束原因 | **`stop` 正常；`length` 说明被 max_tokens 截断；`tool_calls` 是工具调用；`content_filter` 是安全拦截** |
| `usage` | token 用量 | 成本核算、预算告警全靠它 |

`finish_reason` 尤其值得单独说。如果你不检查它，可能出现这种事故：模型写到一半被 `max_tokens` 截断，你的代码却当完整回答用了，下游解析 JSON 直接失败。健壮的代码应该这样写：

```
if finish_reason == 'stop':        正常用 content
elif finish_reason == 'length':    知道它被截断了 → 要么调大 max_tokens 重试，要么明确告知用户
elif finish_reason == 'tool_calls': 走工具调用流程（第 4 节）
elif finish_reason == 'content_filter': 内容被拦截 → 走安全兜底逻辑
```

::: warning `choices` 可能为空
虽然少见，但某些异常响应里 `choices` 可能是空数组。直接写 `resp['choices'][0]` 会抛 `IndexError`，让整个服务崩掉。生产代码应先判断 `if not resp.get('choices'): ...` 再取值。实验里为了突出主线没加这层保护，你自己在项目里要补上。
:::

### 5.2 一次调用的完整时序：把各环节串起来

把请求、响应、多轮、工具、重试放在同一条时间线上，你会更容易理解「为什么每一步都不能省」：

```
应用代码                                    模型服务
    │
    │ ① 组装 messages（system + 历史 + 本轮）
    │ ② 构造 payload（model/messages/参数）
    │ ③ POST /v1/chat/completions ──────────→ 收到
    │                                          ④ 编码 token → 推理 → 采样 → 解码
    │ ←────────────────────── ⑤ 返回 JSON（choices + usage + finish_reason）
    │ ⑥ 检查 HTTP 状态 / finish_reason
    │    ├─ 可重试错误 → 退避 → 回到 ③
    │    └─ 成功 → 提取 content 或 tool_calls
    │ ⑦ 把 assistant 回复追加进会话历史
    │ ⑧ 返回给用户 / 进入下一轮
```

注意几点：

- 第 ③ 步的 **API Key 放在 HTTP 头里**，不在请求体里。日志里要脱敏（实验 3-1 演示了）。
- 第 ⑥ 步的**错误检查要在解析业务数据之前**。HTTP 429 的响应体不是聊天 JSON，直接 `choices[0]` 会崩。
- 第 ⑦ 步的**历史追加是应用自己做的**，模型服务完全不知道你存了什么。

::: tip 用「请求 ID」串起整条链路
每次调用生成并携带一个唯一的 `X-Request-ID`，同时在应用日志和模型服务日志里都能查到它。出问题时你能快速定位是哪一次请求、哪个参数、哪段响应。这是排查线上大模型应用最省时间的习惯之一。
:::

### 5.3 三种常见的接口「坑」及规避

**坑一：把 system 当成「一次性设置」。** 有些初学者第一轮发了 system，后面几轮只发 user。但 API 是无状态的——第二轮请求里没有 system，模型就不知道自己该扮演什么角色。**每一轮都要把 system 带上**（实验 3-2 的做法）。

**坑二：消息顺序错乱。** `messages` 是按时间顺序处理的。如果你从并发缓存里取历史，乱序的多条消息会让模型看到一段逻辑混乱的对话，输出自然也乱。存历史时要有明确的序号或时间戳字段，取出时按序排列。

**坑三：把工具定义和业务提示混在一起。** function calling 的 `tools` 是和 `messages` 平级的独立字段（见实验 3-3），不是写在 system 里的一段文字。把工具说明塞进 system 而不填 `tools`，模型不会按结构化格式返回 `tool_calls`。

| 坑 | 现象 | 规避 |
|---|---|---|
| 少带 system | 几轮后模型「忘了角色」 | 每轮请求都拼上 system |
| 历史乱序 | 回答莫名其妙、上下文断裂 | 按序号/时间戳排序后再发 |
| 工具说明写进 prompt | 模型用自然语言「假装」调用工具 | 用 `tools` 字段传 JSON Schema |

### 5.4 从单次调用到产品级封装：一个最小客户端的形状

把前面所有知识点收拢，一个值得写进项目的轻量客户端至少包含这些部分：

```
LLMClient
├── __init__(provider, model, api_key, max_context)
│     保存配置，从环境变量读 key
├── chat(messages, tools=None, stream=False, **params)
│     组装 payload → 发请求 → 重试 → 解析 → 返回统一结果
├── _build_request(...)
│     统一请求格式（第 1 课实验 3-1）
├── _parse_response(...)
│     检查 finish_reason / choices / usage（第 5.1 节）
├── _retry(...)
│     指数退避 + 错误分类（第 5 节）
└── _window(messages)
      按 max_context 裁剪历史（阶段 2 第 2 课）
```

业务代码只调用 `client.chat(messages, ...)`，不接触 `urllib`、`json.dumps`、错误码这些细节。当你需要切换 provider 时，只要换掉 `provider` 配置（阶段 3 第 2 课），客户端内部逻辑不变。

::: tip 先手写，再换 SDK
你可能觉得「既然 SDK 都做好了，为什么要自己写」。答案是：**先用标准库手写一遍，你才知道 SDK 在帮你做什么**。等你理解了请求格式、消息角色、错误重试，再用 SDK 提高效率——那时它对你来说是透明的封装，而不是黑魔法。这个顺序能让你在 SDK 出问题时快速定位，而不是束手无策。
:::

### 5.5 提示词与代码的分工：把不确定性关进笼子

最后聊一个工程观念。大模型应用的代码和传统代码有一个根本区别：**传统代码里，函数输出是确定的；大模型调用的输出是概率的**。因此架构上要尽量把「不确定性」限制在最小范围：

| 环节 | 谁负责 | 确定性要求 |
|---|---|---|
| 输入校验 | 你的代码 | 必须严格：类型、长度、权限 |
| 提示词组装 | 你的代码 | 必须可控：模板化，不拼接用户输入到指令里 |
| 模型生成 | 模型 | 概率性：接受它不稳定，用采样参数调控 |
| 输出校验 | 你的代码 | 必须严格：格式、事实、安全规则 |
| 副作用执行 | 你的代码 | 必须严格：确认、权限、幂等 |

换句话说：**不要让模型做它能搞砸的事，让代码守住边界**。模型负责「理解意图、生成文本」，代码负责「校验、执行、兜底」。这条原则会贯穿后面所有高阶主题——RAG、Agent、结构化输出，本质上都是把模型的概率输出接到确定的工程护栏里。

::: warning 永远不要把用户输入直接拼进 system 指令
如果你写 `system = '你是助手。用户说：' + user_input`，用户就能通过精心构造的输入「覆盖」你的指令（提示注入）。正确做法是把用户输入放在 `user` 角色的消息里，与 system 指令在结构上分离。模型未必能百分百抵抗注入，但结构分离是第一道防线。
:::

### 5.6 function calling 的安全边界：名义、参数、权限三道闸

第 4 节演示了 function calling 的完整流程，但实验里的 `run_tool()` 是无条件执行的。真实系统里，模型给出的工具调用必须经过三道闸：

1. **名义闸**：只执行登记在 `tools` 里的函数名。如果模型返回了一个你没定义过的名字（比如它「幻觉」出一个 `delete_all()`），直接拒绝。
2. **参数闸**：用 JSON Schema 或代码校验参数类型和范围。实验里 `city` 应该是字符串；如果模型返回了数字或空字符串，先修正或拒绝，不要直接传给真实函数。
3. **权限闸**：即使函数和参数都合法，也要检查当前用户是否有权限执行。发邮件、转账、删数据这类操作，最好加二次确认。

```
模型返回 tool_calls
       │
       ▼
① 函数名在白名单里？ ──否──→ 拒绝，记录异常
       │是
       ▼
② 参数通过 Schema 校验？ ──否──→ 让模型重试或报错
       │是
       ▼
③ 当前用户有权限？ ──否──→ 拒绝，提示无权限
       │是
       ▼
   执行真实函数 → 结果写回 messages（role=tool）
```

::: warning 不要用 `eval()` 执行模型返回的参数字符串
实验 3-3 里 `arguments` 是 JSON 字符串，我们用 `json.loads()` 解析——这是安全的。但如果你图省事用 `eval()` 去「解析」，模型返回的恶意字符串就能执行任意代码。**只解析，不执行**，这是处理模型输出的铁律。
:::

## 6. 本课小结与自检

你现在应该能回答：

1. OpenAI 兼容的 Chat Completions 请求体包含哪些关键字段？`max_tokens` 限制的是输入还是输出？
2. `messages` 的三个主要 role 分别是什么？为什么模型本身没有「记忆」？
3. 维护多轮对话时，为什么 user 和 assistant 消息要成对保存和裁剪？
4. function calling 的两轮请求流程是怎样的？`arguments` 字段为什么需要 `json.loads()`？
5. 哪些错误适合重试？重试为什么要加指数退避和幂等保护？

<details>
<summary>点击看参考答案</summary>

1. 关键字段有 `model`、`messages`、`temperature`、`max_tokens`、`stream` 等。`max_tokens` 只限制**输出** token 数。
2. role 有 `system`（角色/规则/格式）、`user`（用户输入）、`assistant`（模型历史回答）。API 是无状态的，每次请求都是独立的新会话，所谓多轮是应用把历史消息重新发送。
3. 因为模型要看到完整的问答交替才能理解上下文；只存 user 会「失忆」，裁剪时不成对会产生畸形序列，所以按对保留/淘汰，并常驻 system。
4. 第一轮带 `tools` 定义和问题，模型返回 `tool_calls`（函数名 + JSON 字符串参数）；应用解析 `arguments` 并执行函数，追加 `role=tool` 的结果消息发起第二轮，模型再生成最终回答。`arguments` 是 JSON 字符串，必须解析成字典才能用。
5. 429 限流、5xx 服务端错误、网络超时适合重试；401/403 鉴权错、400 请求格式错不适合。指数退避避免重试风暴，幂等保护防止重复执行有副作用的调用。

</details>

## 7. 下一课提示

第 2 课《流式输出与多模型接入》会解决两个「让应用真正好用」的问题：用 SSE 让回答像打字机一样逐字出现（并学会自己解析 `data:` 事件），以及用一层适配代码屏蔽不同厂商的差异——同一套业务逻辑，换个 `base_url` 就能切换模型后端。
