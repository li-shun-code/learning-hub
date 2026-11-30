# 阶段3 第2课 · 流式输出与多模型接入

> 上一课我们发出了完整的请求、拿到了完整的响应。但你可能注意到：真实产品里的回答是一个字一个字蹦出来的，不是等半天突然甩给你一整段。这背后是 SSE 流式协议。另外，当你想同时在几个模型厂商之间切换、或者从云端切到本地模型时，如果每个厂商都写一套代码，维护会变成噩梦。这一课用两个实验把「流式」和「适配层」讲透。

## 1. 诊断式开篇：为什么产品里的字是一个个蹦出来的？

两个原因，一个体验、一个技术：

- **体验**：用户不用盯着空白等十几秒，第一个字出来就开始读，感觉更快。
- **技术**：模型本来就是一个 token 一个 token 生成的（阶段 2 讲过），流式只是把这个自然过程实时传给你，而不是攒完再发。

**诊断问题**：服务端怎么把「一个个 token」通过一次 HTTP 连接送过来？客户端怎么知道哪个字属于哪条消息、什么时候结束？如果我要把后端从 A 厂商换成 B 厂商，业务逻辑要改多少？

先跑第一个实验，自己造一段 SSE 流，再亲手解析它。

## 2. 先跑实验：模拟并解析 SSE 流

SSE（Server-Sent Events）是基于普通 HTTP 的单向流式协议：服务端保持连接，按约定格式一块块推送数据。流式的 Chat Completions 响应里，每块都是一行 `data: <JSON>`，块与块之间用空行分隔，最后以 `data: [DONE]` 结束。

<CodeRunner label="实验 3-5：SSE 流式响应的生成器模拟与 data: 事件解析" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMy0177yaU1NFIOa1geW8j+WTjeW6lOeahOino+aekO+8iOeUqOeUn+aIkOWZqOaooeaLnyBkYXRhOiDliIblnZfvvIzkuI3ogZTnvZHvvIkKaW1wb3J0IGpzb24KCmRlZiBtb2NrX3NzZV9zdHJlYW0oKToKICAgICIiIuaooeaLn+acjeWKoeerr+mAkOWdl+aOqOmAgeeahCBTU0Ug5LqL5Lu2IiIiCiAgICBjaHVua3MgPSBbJ+S9oCcsICflpb0nLCAn77yMJywgJ+S4lueVjCcsICfvvIEnXQogICAgZm9yIGksIGNoIGluIGVudW1lcmF0ZShjaHVua3MpOgogICAgICAgIGV2ZW50ID0geydjaG9pY2VzJzogW3snZGVsdGEnOiB7J2NvbnRlbnQnOiBjaH0sICdpbmRleCc6IDAsICdmaW5pc2hfcmVhc29uJzogTm9uZX1dfQogICAgICAgIHlpZWxkICdkYXRhOiAnICsganNvbi5kdW1wcyhldmVudCwgZW5zdXJlX2FzY2lpPUZhbHNlKSArICdcblxuJwogICAgeWllbGQgJ2RhdGE6ICcgKyBqc29uLmR1bXBzKHsnY2hvaWNlcyc6IFt7J2RlbHRhJzoge30sICdmaW5pc2hfcmVhc29uJzogJ3N0b3AnfV19KSArICdcblxuJwogICAgeWllbGQgJ2RhdGE6IFtET05FXVxuXG4nCgpkZWYgcGFyc2Vfc3NlKHN0cmVhbSk6CiAgICBidWZmZXIgPSAnJwogICAgZm9yIHBpZWNlIGluIHN0cmVhbToKICAgICAgICBidWZmZXIgKz0gcGllY2UKICAgICAgICB3aGlsZSAnXG5cbicgaW4gYnVmZmVyOgogICAgICAgICAgICByYXcsIGJ1ZmZlciA9IGJ1ZmZlci5zcGxpdCgnXG5cbicsIDEpCiAgICAgICAgICAgIGZvciBsaW5lIGluIHJhdy5zcGxpdGxpbmVzKCk6CiAgICAgICAgICAgICAgICBpZiBsaW5lLnN0YXJ0c3dpdGgoJ2RhdGE6ICcpOgogICAgICAgICAgICAgICAgICAgIHlpZWxkIGxpbmVbNjpdCgpwcmludCgnPT09IOaooeaLnyBTU0Ug5Y6f5aeL5YiG5Z2XID09PScpCmZvciBpLCBjaHVuayBpbiBlbnVtZXJhdGUobW9ja19zc2Vfc3RyZWFtKCkpOgogICAgcHJpbnQoZicgIOWdl3tpfToge2NodW5rLnN0cmlwKCl9JykKCnByaW50KCdcbj09PSDop6PmnpDlubbpgJDlrZfovpPlh7ogPT09JykKYXNzaXN0YW50X3RleHQgPSAnJwpmb3IgZGF0YSBpbiBwYXJzZV9zc2UobW9ja19zc2Vfc3RyZWFtKCkpOgogICAgaWYgZGF0YSA9PSAnW0RPTkVdJzoKICAgICAgICBwcmludCgnXG5b5rWB57uT5p2fXScpCiAgICAgICAgYnJlYWsKICAgIG9iaiA9IGpzb24ubG9hZHMoZGF0YSkKICAgIGRlbHRhID0gb2JqWydjaG9pY2VzJ11bMF1bJ2RlbHRhJ10uZ2V0KCdjb250ZW50JywgJycpCiAgICBpZiBkZWx0YToKICAgICAgICBhc3Npc3RhbnRfdGV4dCArPSBkZWx0YQogICAgICAgIHByaW50KGRlbHRhLCBlbmQ9JycsIGZsdXNoPVRydWUpCnByaW50KCdcbuacgOe7iOaLvOaOpeaWh+acrDonLCBhc3Npc3RhbnRfdGV4dCkK" />

实验做了两件事：

1. `mock_sse_stream()` 用**生成器**模拟服务端：每次 `yield` 一块 `data: {...}\n\n`，最后 `yield 'data: [DONE]\n\n'`。
2. `parse_sse()` 是客户端解析器的核心：用 `buffer` 拼接收到的碎片（网络分块不保证和消息边界对齐！），遇到 `\n\n` 就切出一条完整事件，提取 `data:` 后面的内容。

流式响应块的结构和非流式不同：

| 字段 | 非流式响应 | 流式响应块 |
|---|---|---|
| 内容位置 | `choices[0].message.content` | `choices[0].delta.content` |
| 结束标志 | `finish_reason: "stop"` | `delta: {}` + `finish_reason: "stop"`，最后 `data: [DONE]` |
| 返回方式 | 一次性完整 JSON | 多个 `data:` 事件逐个推送 |

::: tip 为什么解析器要有 buffer
HTTP 传输可能把一条消息拆成多个网络包，也可能把多条消息合在一个包里。实验中 `parse_sse` 先把收到的 piece 追加到 `buffer`，再循环切出所有完整的 `\n\n` 分隔块——这样无论网络怎么切包，都能正确还原事件边界。自己写 SSE 客户端时**必须**处理这一点，不能假设「一次 read 就是一条完整消息」。
:::

::: warning `delta.content` 可能不存在
流式块里 `delta` 有时是 `{}`（比如最后一块只带 `finish_reason`，或者角色消息只带 `role`）。代码里要用 `.get('content', '')` 安全取值，直接 `delta['content']` 会 `KeyError`。另外 `[DONE]` 不是 JSON，要单独判断，不能送进 `json.loads()`。
:::

### 2.1 用 urllib 读真实 SSE（原理示意）

真实调用时，把请求体的 `stream` 设为 `true`，然后用 `urllib.request.urlopen()` 拿到响应对象，逐行读取：

```python
req = urllib.request.Request(url, data=..., headers=...)  # stream:true
with urllib.request.urlopen(req) as resp:
    for raw_line in resp:              # 按行迭代，SSE 每行一条
        line = raw_line.decode('utf-8').strip()
        if line.startswith('data: '):
            data = line[6:]
            if data == '[DONE]':
                break
            chunk = json.loads(data)
            piece = chunk['choices'][0]['delta'].get('content', '')
            print(piece, end='', flush=True)
```

生产环境更推荐用官方 SDK 的 `stream=True`，它已经处理好 buffer、重连、错误事件。但你现在知道自己动手该注意什么了。

### 2.2 流式调用的两种结束路径与常见异常

实验 3-5 演示的是「正常结束」：一块块 `delta.content` 之后跟一个 `finish_reason: "stop"` 的块，再以 `[DONE]` 收尾。但真实流里还会遇到另外几种情况：

| 结束/异常 | 流里的表现 | 客户端该怎么处理 |
|---|---|---|
| 正常结束 | `finish_reason: "stop"` → `data: [DONE]` | 拼接文本，正常收尾 |
| 输出被截断 | `finish_reason: "length"` → `[DONE]` | 提示用户「可能被截断」，或调大 `max_tokens` 重试 |
| 工具调用 | `delta.tool_calls` 出现，分片传函数名和参数 | 按 `index` 拼接参数字符串，结束后走工具回调（第 1 课第 4 节） |
| 内容过滤 | `finish_reason: "content_filter"` | 走安全兜底，不展示被拦截内容 |
| 网络中断 | 流中途断开，没有 `[DONE]` | 捕获异常；若已收到部分文本，标注「输出不完整」 |
| 服务端错误事件 | `data: {"error": {...}}` | 解析 error 字段，按错误类型决定是否重试 |

**工具调用的流式分片**尤其容易踩坑：模型不会在一个块里给出完整参数，而是把 `arguments` 拆成多片：

```
data: {"choices":[{"delta":{"tool_calls":[
        {"index":0,"id":"call_1","function":{"name":"get_weather","arguments":""}}]}}]}

data: {"choices":[{"delta":{"tool_calls":[
        {"index":0,"function":{"arguments":"{\"city\":"}}]}}]}

data: {"choices":[{"delta":{"tool_calls":[
        {"index":0,"function":{"arguments":"\"北京\"}"}}]}}]}
```

客户端必须按 `index` 把 `arguments` 的碎片**拼成完整字符串**，最后再 `json.loads()`。如果每片都解析一次，会全部失败。

::: warning 流中途断了，已显示的文本怎么办
很多实现里，网络断开抛异常后，界面上已经打出的字就那么悬着，用户以为回答完了。正确做法是捕获异常后**明确标记状态**（如末尾加「（连接中断，回答可能不完整）」），而不是静默吞掉错误。流式体验好，但错误处理比非流式更难，别只顾着打字机效果。
:::

### 2.3 流式 vs 非流式：怎么选

| 维度 | 非流式（`stream: false`） | 流式（`stream: true`） |
|---|---|---|
| 首字延迟 | 等全部生成完 | 很快出第一个字 |
| 客户端复杂度 | 解析一个 JSON 即可 | 要处理 buffer、分片、中断 |
| 错误发现时机 | 响应到达时就知道 | 可能已经输出一半才出错 |
| 适用场景 | 结构化抽取、后台批处理、需要完整 JSON 再解析 | 聊天界面、长文生成、需要即时反馈 |
| token 成本 | 相同 | 相同（流式不更便宜） |

::: tip 结构化输出就别用流式
如果你要模型返回严格的 JSON 并直接 `json.loads()`，流式反而添乱——你得等流结束拼完整文本再解析，等于没享受到流的好处，还多了一层复杂度。**要即时展示给人看 → 流式；要机器直接消费 → 非流式**。
:::

## 3. 多 provider 适配：同一套代码，切换不同后端

现在的问题是：A 厂商、B 厂商、本地模型，它们的接口地址、模型名、鉴权方式各不相同。如果业务代码里到处写 `if provider == ...`，加一个新厂商就要改一堆地方。正确做法是抽一层**适配器**：业务代码只依赖统一接口，差异封装在适配器内部。

<CodeRunner label="实验 3-6：多 provider 统一接口适配层" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMy0277ya5aSaIHByb3ZpZGVyIOmAgumFjeWxgu+8iOe7n+S4gOaOpeWPo++8jOWxj+iUveS4jeWQjOWOguWVhuW3ruW8gu+8iQpjbGFzcyBQcm92aWRlcjoKICAgIGRlZiBfX2luaXRfXyhzZWxmLCBuYW1lLCBiYXNlX3VybCwgbW9kZWwpOgogICAgICAgIHNlbGYubmFtZSwgc2VsZi5iYXNlX3VybCwgc2VsZi5tb2RlbCA9IG5hbWUsIGJhc2VfdXJsLCBtb2RlbAoKICAgIGRlZiBidWlsZF9yZXF1ZXN0KHNlbGYsIG1lc3NhZ2VzKToKICAgICAgICAjIOe7n+S4gOaIkCBPcGVuQUkg5YW85a655qC85byP77yb5LiN5ZCM5Y6C5ZWG5Y+q5beuIGJhc2VfdXJsIC8gbW9kZWwKICAgICAgICByZXR1cm4geyd1cmwnOiBzZWxmLmJhc2VfdXJsICsgJy9jaGF0L2NvbXBsZXRpb25zJywgJ21vZGVsJzogc2VsZi5tb2RlbCwKICAgICAgICAgICAgICAgICdtZXNzYWdlcyc6IG1lc3NhZ2VzLCAnZm9ybWF0JzogJ09wZW5BSS1jb21wYXRpYmxlJ30KCnByb3ZpZGVycyA9IFsKICAgIFByb3ZpZGVyKCdQcm92aWRlciBBJywgJ2h0dHBzOi8vYXBpLmEuY29tL3YxJywgJ21vZGVsLWEnKSwKICAgIFByb3ZpZGVyKCdQcm92aWRlciBCJywgJ2h0dHBzOi8vYXBpLmIuY29tL3YxJywgJ21vZGVsLWInKSwKICAgIFByb3ZpZGVyKCfmnKzlnLDmqKHlnosnLCAnaHR0cDovL2xvY2FsaG9zdDo4MDAwL3YxJywgJ2xvY2FsLTdiJyksCl0KCm1lc3NhZ2VzID0gW3sncm9sZSc6ICd1c2VyJywgJ2NvbnRlbnQnOiAn5L2g5aW9J31dCnByaW50KCc9PT0g57uf5LiAIG1lc3NhZ2Vz77yM5YiH5o2iIHByb3ZpZGVyID09PScpCmZvciBwIGluIHByb3ZpZGVyczoKICAgIHJlcSA9IHAuYnVpbGRfcmVxdWVzdChtZXNzYWdlcykKICAgIHByaW50KGYiW3twLm5hbWV9XSB1cmw9e3JlcVsndXJsJ119ICBtb2RlbD17cmVxWydtb2RlbCddfSAgZm9ybWF0PXtyZXFbJ2Zvcm1hdCddfSIpCiAgICBwcmludChmJyAg6K+35rGC5L2TOiB7cmVxfScpCgpwcmludCgnXG49PT0g5Lia5Yqh5Luj56CB5Y+q5L6d6LWW57uf5LiA5o6l5Y+jID09PScpCmRlZiBhc2socHJvdmlkZXIsIG1lc3NhZ2VzKToKICAgIHJlcSA9IHByb3ZpZGVyLmJ1aWxkX3JlcXVlc3QobWVzc2FnZXMpCiAgICByZXR1cm4gZiLmqKHmi5/osIPnlKgge3Byb3ZpZGVyLm5hbWV9IC0+IHtyZXFbJ3VybCddfSAobW9kZWw9e3JlcVsnbW9kZWwnXX0pIgoKZm9yIHAgaW4gcHJvdmlkZXJzOgogICAgcHJpbnQoJyAnLCBhc2socCwgbWVzc2FnZXMpKQo=" />

实验里 `Provider` 类把三个差异封装成三个属性：

| 差异项 | Provider A | Provider B | 本地模型 |
|---|---|---|---|
| base_url | `https://api.a.com/v1` | `https://api.b.com/v1` | `http://localhost:8000/v1` |
| model | `model-a` | `model-b` | `local-7b` |
| 请求格式 | OpenAI 兼容 | OpenAI 兼容 | OpenAI 兼容 |

因为格式统一，`build_request()` 对三者返回的结构完全一样，业务函数 `ask(provider, messages)` 根本不需要知道当前是哪家厂商。加一个新 provider，只要多实例化一个 `Provider(...)`，业务代码一行不改。

::: tip 兼容不等于完全一样
「OpenAI 兼容」说的是请求/响应结构兼容，但各厂商仍有细节差异：模型名不同、最大上下文不同、function calling 的支持程度不同、限流策略不同。适配层里最好把「差异清单」集中管理（比如每个 provider 的 `max_tokens` 上限、是否支持 tools），而不是散落在业务代码各处。
:::

::: warning 别把 API Key 写死在代码里
实验里用的是模拟 URL 和假 key。真实项目中，密钥应该从**环境变量或密钥管理服务**读取，绝不提交到 Git。适配层可以在初始化时从 `os.environ` 取 key，并在日志里对 Authorization 头做脱敏（实验 3-1 里演示了脱敏打印）。
:::

### 3.1 适配层应该封装哪些差异

实验 3-6 只封装了 `base_url` 和 `model`，真实项目里适配层通常还要处理下面这些差异：

| 差异维度 | 举例 | 封装位置 |
|---|---|---|
| 端点地址 | `/v1/chat/completions` vs 厂商自定义路径 | Provider 配置 |
| 鉴权 | Bearer Token / API Key 头名不同 | Provider 的 `headers()` 方法 |
| 模型名 | 不同厂商对同类模型的命名不同 | Provider 配置 |
| 上下文上限 | 8K / 32K / 128K 不等 | Provider 的 `max_context` 属性 |
| 能力开关 | 是否支持 tools、是否支持 vision | Provider 的 `capabilities` 集合 |
| 错误格式 | 错误体字段结构不同 | 统一异常映射层 |
| 限流策略 | 重试等待时间、每秒请求数不同 | Provider 的 `retry_policy` |

一个更完整的接口大概长这样：

```
┌──────────────────────────────────────────┐
│              业务代码                     │
│   ask(provider, messages, tools=None)    │
└───────────────────┬──────────────────────┘
                    │ 只依赖统一接口
┌───────────────────▼──────────────────────┐
│            Provider 适配层               │
│  build_request()  headers()  parse_resp()│
│  max_context      capabilities  retry    │
└──────┬──────────────┬──────────────┬─────┘
       │              │              │
   Provider A     Provider B    本地模型
```

::: tip 用配置驱动，而不是 `if else`
把 provider 的差异写成配置（字典或 YAML），代码里只写一套通用逻辑。加新厂商时只加一份配置，不改业务代码。实验 3-6 里的 `Provider(name, base_url, model)` 就是这个思路的最小版本——真实项目只是把配置项扩充了而已。
:::

### 3.2 切换 provider 时的回归测试

「兼容」不代表「行为一致」。同一段 prompt 在 A 和 B 上可能给出不同格式、不同长度、不同风格的回答。切换后端前建议做一组固定回归集：

1. 准备 10~20 条真实业务 prompt（覆盖常见场景和边界情况）。
2. 对每个 provider 各跑一遍，记录输出和 token 用量。
3. 对比：格式是否符合要求、事实是否准确、耗时与成本差异。
4. 只有全部通过，才把新 provider 切到生产流量。

这一步能挡掉大量「换了模型结果全乱了」的事故。尤其当你从大厂 API 切到本地小模型时，能力差距往往比想象中大。

## 3.3 一个真实的多 provider 决策场景

假设你在做一个面向国内用户的应用，需求是：日常问题走云端大模型（效果好），涉及隐私的数据走本地模型（不出内网），高峰期云端限流时自动降级到备用厂商。用适配层怎么实现？

```
                    ┌─────────────────┐
用户请求 ──────────→│  路由决策模块    │
                    └───┬─────┬─────┬─┘
          隐私数据      │     │     │  通用问题
        ┌──────────────┘     │     └──────────────┐
        ▼                    ▼                    ▼
   本地模型             云端主厂商          备用厂商（降级）
   local-7b             provider A          provider B
        │                    │                    │
        └────────────────────┴────────────────────┘
                   统一返回格式
                           │
                           ▼
                   业务代码不关心来自谁
```

路由决策可以基于规则（关键词判断、数据分级标签），也可以基于模型（先让一个小模型判断意图）。关键在于：**下游的业务逻辑完全不感知后端是谁**，因为所有 provider 都实现了同一个 `ask()` 接口。这就是适配层带来的最大价值——它把「选哪个模型」从架构决策降级成了配置决策。

::: warning 降级要透明
当主厂商限流、自动切到备用厂商时，要在日志和监控里清楚记录这次切换，并在必要时告知用户「当前由备用模型回答」。不同模型的能力有差异，静默降级可能让用户对回答质量产生错误预期。
:::

## 4. 把两条线合起来：一个健壮的调用闭环

把第 1 课和这一课串起来，一个生产级的调用应包含这些环节：

```
① 从配置选择 provider（base_url / model / key）
        │
② 组装 messages（system + 历史 + 本轮，按窗口裁剪）
        │
③ 构造请求体（stream 按需开关，采样参数集中配置）
        │
④ 发出请求 + 指数退避重试（区分可重试/不可重试错误）
        │
   ┌────┴────┐
 stream=false       stream=true
   │                  │
 解析完整 JSON      逐块解析 SSE（buffer + delta.content）
   │                  │
   └────┬────┘
        ▼
⑤ 校验输出（格式、事实、安全）→ 返回给用户
        ▼
⑥ 把 assistant 回复追加进会话历史（供下一轮使用）
```

这张图里的每一环，你都在最近两课里亲手跑过。缺哪个，回头看对应的实验。

### 4.1 流式场景下的会话状态维护

把流式和非流式混用时，有一个容易被忽略的细节：**流式输出结束后，你才把完整的 assistant 回复存进历史**。如果在流还没结束时用户就发了新消息（比如点了「停止生成」然后立刻追问），会话历史里就缺少上一轮的完整回答。

处理办法：

- 收到 `[DONE]` 或明确的结束块后，再把拼接好的完整文本写入历史。
- 中途取消时，把已收到的部分文本作为一条带标记的消息存入（例如内容末尾加「（已取消）」），或者干脆不存——但要在 UI 上让用户知道对话断在哪。
- 绝不把「正在流式输出中的半成品」当作完整历史发给下一轮请求。

```
时间线：
  用户发问 → 模型开始流式输出 → (字一个个出来) → [DONE]
                                                    │
                                                    ▼
                                        此刻才 append 到 messages
                                                    │
                                                    ▼
                                          下一轮请求才带上它
```

::: warning 并发请求下的会话覆盖
如果用户快速连发两条消息，两个请求可能同时读取同一份会话历史，各自追加后写回，导致后写的覆盖先写的，丢失一轮对话。解决方式是给会话加**锁**或**版本号**：同一会话ID的请求串行处理，或在写入时检查历史版本是否变化。这是多轮对话应用里最隐蔽的 bug 之一。
:::

### 4.2 从本课到实际项目：一份最小检查清单

在你把这段代码应用到真实项目前，逐条确认：

- [ ] API Key 从环境变量读取，没有硬编码
- [ ] 请求体里 `model` / `messages` / `stream` / 采样参数都显式设置
- [ ] 响应先检查 HTTP 状态，再解析业务数据
- [ ] `finish_reason` 被检查，截断/过滤有兜底逻辑
- [ ] 流式客户端有 buffer，处理了 `[DONE]` 和异常中断
- [ ] 会话历史按会话ID存储，有上限和裁剪策略
- [ ] 错误重试区分了可重试/不可重试类型，加了退避
- [ ] provider 差异集中在配置或适配层，业务代码不含厂商判断
- [ ] 日志里对 Authorization 头脱敏，能按请求 ID 追踪
- [ ] 切换 provider 前跑过固定回归集

这张清单里的每一条，都能在最近两课找到对应的实验或原理。它不是「最佳实践」的空洞口号，而是从每个实验的「为什么这么做」里长出来的。

### 4.3 SSE 之外的流式协议：别被名词绕晕

你可能在文档里见过几种不同的流式说法，这里顺便理清它们的关系：

| 名称 | 本质 | 与本课的关系 |
|---|---|---|
| SSE | 基于 HTTP 的单向服务器推送，用 `data:` 行 | 本课实验模拟的就是它 |
| Server-Sent Events | SSE 的全称 | 同一个东西 |
| `stream: true` | API 请求参数，开启流式 | 开启后服务端以 SSE 形式返回 |
| chunk / delta | 流式响应的数据块 / 块里的增量内容 | `delta.content` 就是新吐出的字 |
| WebSocket | 双向通信协议 | **不是**大模型流式的主流方式，别混淆 |

大模型 API 绝大多数用 SSE，而不是 WebSocket，原因很简单：对话流是**单向**的（服务往客户端推），SSE 足够且更简单（普通 HTTP、自动重连、防火墙友好）。WebSocket 的双向能力在这里用不上。

::: tip 调试 SSE 的一个小技巧
用 `curl -N` 加 `-H "Accept: text/event-stream"` 可以直接在终端看到原始的 `data:` 块，比通过 SDK 观察更直观。当你怀疑「为什么界面上少了一个字」时，先看原始流——问题往往在客户端解析，不在服务端生成。
:::

## 5. 本课小结与自检

你现在应该能回答：

1. SSE 流式响应中，内容放在哪个字段？和普通响应有什么不同？怎么判断流结束？
2. 为什么 SSE 解析器需要 `buffer`？为什么 `delta.content` 要用 `.get()` 取值？
3. 多 provider 适配层解决什么问题？为什么「OpenAI 兼容」让适配变得简单？
4. 兼容格式下，各厂商仍有哪些不能忽视的差异？API Key 应该怎么管理？
5. 一个健壮的调用闭环包含哪些环节？重试时要注意什么？

<details>
<summary>点击看参考答案</summary>

1. 流式内容在 `choices[0].delta.content`，普通响应在 `choices[0].message.content`。流以 `data: [DONE]` 结束，结束块通常 `delta: {}` 且带 `finish_reason: "stop"`。
2. 网络可能拆包/合包，一条消息未必在一次读取中完整到达，buffer 用来攒够 `\n\n` 分隔的完整事件再解析。`delta` 有时不含 `content` 键（如结束块），用 `.get('content', '')` 可避免 KeyError。
3. 适配层把各厂商的 base_url、model、鉴权等差异封装起来，让业务代码只依赖统一接口；因为大家请求/响应结构一致，切换时只需改配置，不用改业务逻辑。
4. 差异包括模型名、上下文上限、function calling 支持度、限流策略等；API Key 应从环境变量或密钥服务读取，日志中脱敏，绝不硬编码进代码。
5. 闭环：选 provider → 组装/裁剪 messages → 构造请求 → 发请求并按需重试 → 按 stream 模式解析响应 → 校验输出 → 追加历史。重试要区分错误类型（429/5xx 可重试，401/400 不可），加指数退避和幂等保护。

</details>

## 6. 阶段收尾与下一阶段提示

阶段 2 让你理解了模型看到的世界（token、窗口、采样），阶段 3 让你掌握了和它对话的工程手段（请求格式、多轮、工具、流式、适配、重试）。接下来你可以进入更高阶的主题：**提示工程与结构化输出**、**RAG 检索增强**，以及 **Agent 编排**——它们都建立在你现在掌握的地基之上。
