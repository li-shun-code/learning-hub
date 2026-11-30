# 阶段6 第2课 · 工具调用、记忆与多智能体协作

> 上一课我们让模型「动起来了」：它能在循环里决定下一步、调用工具、观察结果。但实验里的工具是硬编码的函数，记忆只是临时列表。
> 这一课把这三块补齐：**工具怎么安全地暴露给模型**（调用协议与注册表）、**Agent 怎么记住信息**（短期与长期记忆）、**多个 Agent 怎么配合**（分工与交接）。顺带讲清最近很火的 MCP 到底是什么。
> 还是老规矩：先跑实验，再讲原理。

## 1. 诊断式开篇：三个真实系统的难题

假设你要做一个「研究助手」：用户说一句「帮我调研 X 技术并整理成报告发我」。落到工程上会遇到三个问题：

1. **工具怎么给模型用？** 你有搜索、摘要、发邮件三个函数。模型只知道文本，怎么知道有哪些工具、参数叫什么、怎么填？
2. **对话长了怎么办？** 用户和 Agent 聊了 50 轮，上下文窗口装不下。哪些信息该留、哪些该扔？
3. **一个人干不完怎么办？** 调研和写作是两种能力，让一个 Agent 全包容易顾此失彼，能不能拆成两个协作？

**诊断问题**：这三个问题的共同答案是什么？

提示：它们都指向「**把状态和资源从模型内部拿出来，变成代码可管理的数据结构**」。工具变成注册表，记忆变成存储器，多 Agent 变成带消息传递的状态机。先跑实验看它们长什么样。

## 2. 先跑实验：注册表、状态机与记忆裁剪

### 2.1 实验 6-2：工具注册表 + 状态机 + 多智能体交接

<CodeRunner label="实验 6-2：工具注册表、显式状态机与多智能体交接" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIi5a6e6aqMIDYtMu+8muW3peWFt+azqOWGjOihqCArIOaYvuW8j+eKtuaAgeacuuaooeaLnyBBZ2VudCDlvqrnjq8gKyDlpJrmmbrog73kvZPkuqTmjqXjgIIiIiIKZnJvbSBkYXRhY2xhc3NlcyBpbXBvcnQgZGF0YWNsYXNzLCBmaWVsZAoKQGRhdGFjbGFzcwpjbGFzcyBUb29sOgogICAgbmFtZTogc3RyCiAgICBkZXNjcmlwdGlvbjogc3RyCiAgICBwYXJhbWV0ZXJzOiBkaWN0CiAgICBmdW5jOiBvYmplY3QKCmNsYXNzIFJlZ2lzdHJ5OgogICAgZGVmIF9faW5pdF9fKHNlbGYpOgogICAgICAgIHNlbGYuX3Rvb2xzID0ge30KICAgIGRlZiByZWdpc3RlcihzZWxmLCB0b29sKToKICAgICAgICBzZWxmLl90b29sc1t0b29sLm5hbWVdID0gdG9vbAogICAgZGVmIGludm9rZShzZWxmLCBuYW1lLCBhcmdzKToKICAgICAgICBpZiBuYW1lIG5vdCBpbiBzZWxmLl90b29sczoKICAgICAgICAgICAgcmV0dXJuIGYn6ZSZ6K+v77ya5bel5YW3IHtuYW1lfSDmnKrms6jlhownCiAgICAgICAgcmV0dXJuIHNlbGYuX3Rvb2xzW25hbWVdLmZ1bmMoKiphcmdzKQogICAgZGVmIGxpc3RfdG9vbHMoc2VsZik6CiAgICAgICAgcmV0dXJuIGxpc3Qoc2VsZi5fdG9vbHMudmFsdWVzKCkpCgpyZWdpc3RyeSA9IFJlZ2lzdHJ5KCkKcmVnaXN0cnkucmVnaXN0ZXIoVG9vbCgnc2VhcmNoJywgJ+iBlOe9keajgOe0oicsIHsncXVlcnknOiAnc3RyaW5nJ30sCiAgICAgICAgICAgICAgICAgICAgICAgbGFtYmRhIHF1ZXJ5OiBmJ+ajgOe0olt7cXVlcnl9Xe+8muWRveS4rSAyIOadoei1hOaWmScpKQpyZWdpc3RyeS5yZWdpc3RlcihUb29sKCdzdW1tYXJpemUnLCAn5paH5pys5pGY6KaBJywgeyd0ZXh0JzogJ3N0cmluZyd9LAogICAgICAgICAgICAgICAgICAgICAgIGxhbWJkYSB0ZXh0OiAn5pGY6KaB77yaJyArIHRleHRbOjEyXSArICcuLi4nKSkKcmVnaXN0cnkucmVnaXN0ZXIoVG9vbCgnc2VuZF9lbWFpbCcsICflj5Hpgq7ku7YnLCB7J3RvJzogJ3N0cmluZycsICdib2R5JzogJ3N0cmluZyd9LAogICAgICAgICAgICAgICAgICAgICAgIGxhbWJkYSB0bywgYm9keTogZifpgq7ku7blt7Llj5HpgIHoh7Mge3Rvfe+8jOato+aWhyB7bGVuKGJvZHkpfSDlrZcnKSkKClNURVBTID0gWwogICAgKCfmiJHpnIDopoHlhYjmn6XotYTmlpknLCAnc2VhcmNoJywgeydxdWVyeSc6ICdMb1JBIOW+ruiwg+WOn+eQhid9KSwKICAgICgn6LWE5paZ6L6D6ZW/77yM5YWI5pGY6KaBJywgJ3N1bW1hcml6ZScsIHsndGV4dCc6ICdMb1JBIOmAmui/h+S9juenqeefqemYtS4uLid9KSwKICAgICgn57uT5p6c5Y+v55So77yM5Y+R6YCBJywgJ3NlbmRfZW1haWwnLCB7J3RvJzogJ3RlYW1AZXhhbXBsZS5jb20nLAogICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICdib2R5JzogJ0xvUkEg5pGY6KaB5bey5a6M5oiQJ30pLApdCgpTVEFURV9DWUNMRSA9IFsnUExBTicsICdBQ1QnLCAnT0JTRVJWRSddClRSQU5TSVRJT05TID0geydQTEFOJzogJ0FDVCcsICdBQ1QnOiAnT0JTRVJWRScsICdPQlNFUlZFJzogJ0RPTkUnfQoKZGVmIHJ1bl9mc20oKToKICAgIHByaW50KCc9JyAqIDU4KQogICAgcHJpbnQoJ+aYvuW8j+eKtuaAgeacuuaooeaLn++8mlBMQU4gLT4gQUNUIC0+IE9CU0VSVkUgLT4gRE9ORScpCiAgICBwcmludCgnPScgKiA1OCkKICAgIHN0YXRlID0gJ1BMQU4nCiAgICBmb3IgaSwgKHRob3VnaHQsIGFjdGlvbiwgYXJncykgaW4gZW51bWVyYXRlKFNURVBTLCAxKToKICAgICAgICBwcmludChmJ1xuW+W9k+WJjeeKtuaAgToge3N0YXRlfV0gIOesrCB7aX0g5q2lJykKICAgICAgICByZXN1bHQgPSByZWdpc3RyeS5pbnZva2UoYWN0aW9uLCBhcmdzKQogICAgICAgIHByaW50KGYnICBUaG91Z2h0ICAgIDoge3Rob3VnaHR9JykKICAgICAgICBwcmludChmJyAgQWN0aW9uICAgICA6IHthY3Rpb259KHthcmdzfSknKQogICAgICAgIHByaW50KGYnICBPYnNlcnZhdGlvbjoge3Jlc3VsdH0nKQogICAgICAgIHN0YXRlID0gVFJBTlNJVElPTlNbc3RhdGVdCiAgICAgICAgcHJpbnQoZicgIC0+IOeKtuaAgei9rOenuzoge3N0YXRlfScpCiAgICBwcmludCgnXG5b54q25oCBIERPTkVdIOS7u+WKoeWujOaIkO+8jOW+queOr+e7iOatoicpCgpAZGF0YWNsYXNzCmNsYXNzIEFnZW50OgogICAgbmFtZTogc3RyCiAgICBnb2FsOiBzdHIKICAgIHRvb2xzOiBSZWdpc3RyeQogICAgbWVtb3J5OiBsaXN0ID0gZmllbGQoZGVmYXVsdF9mYWN0b3J5PWxpc3QpCgogICAgZGVmIHN0ZXAoc2VsZiwgdGhvdWdodCwgYWN0aW9uLCBhcmdzKToKICAgICAgICBwcmludChmJyAgW3tzZWxmLm5hbWV9XSBUaG91Z2h0OiB7dGhvdWdodH0nKQogICAgICAgIHByaW50KGYnICBbe3NlbGYubmFtZX1dIEFjdGlvbiA6IHthY3Rpb259KHthcmdzfSknKQogICAgICAgIHJlc3VsdCA9IHNlbGYudG9vbHMuaW52b2tlKGFjdGlvbiwgYXJncykKICAgICAgICBwcmludChmJyAgW3tzZWxmLm5hbWV9XSBPYnNlcnZlOiB7cmVzdWx0fScpCiAgICAgICAgc2VsZi5tZW1vcnkuYXBwZW5kKHsndGhvdWdodCc6IHRob3VnaHQsICdhY3Rpb24nOiBhY3Rpb24sICdyZXN1bHQnOiByZXN1bHR9KQogICAgICAgIHJldHVybiByZXN1bHQKCiAgICBkZWYgaGFuZG9mZihzZWxmLCBvdGhlciwgbWVzc2FnZSk6CiAgICAgICAgcHJpbnQoZicgIFt7c2VsZi5uYW1lfV0gSGFuZG9mZiAtPiB7b3RoZXIubmFtZX06IHttZXNzYWdlfScpCiAgICAgICAgb3RoZXIubWVtb3J5LmFwcGVuZCh7J2Zyb20nOiBzZWxmLm5hbWUsICdtZXNzYWdlJzogbWVzc2FnZX0pCgppZiBfX25hbWVfXyA9PSAnX19tYWluX18nOgogICAgcHJpbnQoJ+W3peWFt+azqOWGjOihqO+8micpCiAgICBmb3IgdCBpbiByZWdpc3RyeS5saXN0X3Rvb2xzKCk6CiAgICAgICAgcHJpbnQoZicgIC0ge3QubmFtZX06IHt0LmRlc2NyaXB0aW9ufSDlj4LmlbA9e2xpc3QodC5wYXJhbWV0ZXJzKX0nKQogICAgcHJpbnQoKQogICAgcnVuX2ZzbSgpCiAgICBwcmludCgpCiAgICBwcmludCgnPScgKiA1OCkKICAgIHByaW50KCflpJrmmbrog73kvZPljY/kvZzvvJpSZXNlYXJjaGVyIC0+IFdyaXRlcicpCiAgICBwcmludCgnPScgKiA1OCkKICAgIHJlc2VhcmNoZXIgPSBBZ2VudCgnUmVzZWFyY2hlcicsICfmo4DntKLotYTmlpknLCByZWdpc3RyeSkKICAgIHdyaXRlciA9IEFnZW50KCdXcml0ZXInLCAn5YaZ5oiQ5oql5ZGKJywgcmVnaXN0cnkpCiAgICByID0gcmVzZWFyY2hlci5zdGVwKCflhYjmn6XotYTmlpknLCAnc2VhcmNoJywgeydxdWVyeSc6ICdLViBDYWNoZSd9KQogICAgcmVzZWFyY2hlci5oYW5kb2ZmKHdyaXRlciwgcikKICAgIHdyaXRlci5zdGVwKCfmlLbliLDotYTmlpnvvIznlJ/miJDmkZjopoEnLCAnc3VtbWFyaXplJywgeyd0ZXh0Jzogcn0pCiAgICBwcmludChmJ1xuUmVzZWFyY2hlciDorrDlv4Yge2xlbihyZXNlYXJjaGVyLm1lbW9yeSl9IOadoe+8jCcKICAgICAgICAgIGYnV3JpdGVyIOiusOW/hiB7bGVuKHdyaXRlci5tZW1vcnkpfSDmnaEnKQo=" />

实验分三段，逐段看：

**第一段：工具注册表。** 每个工具被包装成一个 `Tool` 对象，包含四个字段：

| 字段 | 作用 | 例子 |
|---|---|---|
| `name` | 模型用来指定工具的名字 | `search` |
| `description` | 告诉模型这个工具干什么 | `联网检索` |
| `parameters` | 参数名和类型的约定 | `{'query': 'string'}` |
| `func` | 真正执行的 Python 函数 | `lambda query: ...` |

注册表 `Registry` 提供 `register`（登记）和 `invoke`（按名字调用）。**模型只看到前三个字段，代码持有第四个**。这就是工具调用的核心安全边界。

再想深一层：为什么不让模型直接持有函数？因为模型输出的一切都是文本，它没有「执行」的能力，只有「请求」的能力。把 `func` 留在代码侧，等于在所有模型请求和实际副作用之间插了一道闸门。这道闸门可以做权限检查、参数校验、速率限制、审计日志——这些都是真实系统不可或缺的，而把它们集中在注册表的 `invoke` 一处，比散落在各处清晰得多。

参数校验尤其值得强调。实验里的 `invoke` 只检查了工具名是否存在，没有检查参数。假如模型因为理解偏差，把 `{'query': 123}` 传给了需要字符串的搜索工具，轻则返回空结果，重则让工具内部抛异常。生产代码会在调用前用 JSON Schema 或 Pydantic 做严格校验，不合法就返回一个结构化的错误给模型，让它自己纠正。记住这个模式：**错误信息也是观察，喂回去让模型自修复，比直接崩溃有用得多**。

::: tip 工具描述也是提示词的一部分
`description` 写得含糊，模型就会选错工具或者填错参数。比如「处理数据」这种描述就不如「根据关键词检索知识库并返回前 5 条文档片段」来得明确。写工具描述时，想象你在给一个聪明但对你业务一无所知的实习生写操作手册——把适用场景、参数含义、返回内容都讲清楚。这个习惯会显著提升工具调用的准确率。
:::

**第二段：显式状态机。** `run_fsm` 用 `TRANSITIONS` 字典定义状态转移：`PLAN -> ACT -> OBSERVE -> DONE`。每一步执行一个工具后，状态按规则前进一步。相比上一课的 `for` 循环，状态机的好处是**转移规则集中、可审查、可扩展**——要加「等待人工确认」状态，只需在字典里加一条。

**第三段：多智能体交接。** `Researcher` 先检索，拿到结果后通过 `handoff` 把消息写进 `Writer` 的记忆；`Writer` 基于这条消息做摘要。注意 Writer 的记忆里有一条 `{'from': 'Researcher', ...}`——**交接的本质就是把一个 Agent 的输出写进另一个 Agent 的输入上下文**。

::: tip 工具描述就是给模型看的 API 文档
`parameters` 里写清楚参数名和类型，模型的填充准确率会明显提高。真实系统里这些描述通常直接用 JSON Schema 表达，模型输出的也是 JSON（而不是实验里的正则字符串）。记住原则：**工具接口要让机器能读懂，就像给 API 写 OpenAPI 文档一样**。
:::

### 2.2 实验 6-2B：短期记忆、长期记忆与窗口裁剪

<CodeRunner label="实验 6-2B：短期/长期记忆管理与 token 预算裁剪" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIi5a6e6aqMIDYtMkLvvJrnn63mnJ8v6ZW/5pyf6K6w5b+G566h55CGICsgdG9rZW4g6aKE566X5LiL55qE56qX5Y+j6KOB5Ymq44CCIiIiCmZyb20gZGF0YWNsYXNzZXMgaW1wb3J0IGRhdGFjbGFzcywgZmllbGQKCkBkYXRhY2xhc3MKY2xhc3MgTWVzc2FnZToKICAgIHJvbGU6IHN0cgogICAgdGV4dDogc3RyCiAgICB0b2tlbnM6IGludAoKICAgIGRlZiBfX3N0cl9fKHNlbGYpOgogICAgICAgIHJldHVybiBmJ1t7c2VsZi5yb2xlfV0ge3NlbGYudGV4dH0gKH57c2VsZi50b2tlbnN9IHRvayknCgpjbGFzcyBNZW1vcnk6CiAgICBkZWYgX19pbml0X18oc2VsZiwgd2luZG93X3Rva2Vucz02MCk6CiAgICAgICAgc2VsZi5zaG9ydF90ZXJtID0gW10KICAgICAgICBzZWxmLmxvbmdfdGVybSA9IHt9CiAgICAgICAgc2VsZi53aW5kb3dfdG9rZW5zID0gd2luZG93X3Rva2VucwoKICAgIGRlZiByZW1lbWJlcihzZWxmLCBrZXksIHZhbHVlKToKICAgICAgICBzZWxmLmxvbmdfdGVybVtrZXldID0gdmFsdWUKICAgICAgICBwcmludChmJyAg5YaZ5YWl6ZW/5pyf6K6w5b+GOiB7a2V5fSA9IHt2YWx1ZX0nKQoKICAgIGRlZiBhZGQoc2VsZiwgbXNnKToKICAgICAgICBzZWxmLnNob3J0X3Rlcm0uYXBwZW5kKG1zZykKCiAgICBkZWYgYnVpbGRfY29udGV4dChzZWxmLCBxdWVzdGlvbik6CiAgICAgICAgdXNlZCA9IDAKICAgICAgICBwaWNrZWQgPSBbXQogICAgICAgIGZvciBtc2cgaW4gcmV2ZXJzZWQoc2VsZi5zaG9ydF90ZXJtKToKICAgICAgICAgICAgaWYgdXNlZCArIG1zZy50b2tlbnMgPiBzZWxmLndpbmRvd190b2tlbnM6CiAgICAgICAgICAgICAgICBicmVhawogICAgICAgICAgICBwaWNrZWQuYXBwZW5kKG1zZykKICAgICAgICAgICAgdXNlZCArPSBtc2cudG9rZW5zCiAgICAgICAgcGlja2VkLnJldmVyc2UoKQogICAgICAgIGxpbmVzID0gW10KICAgICAgICBmb3IgaywgdiBpbiBzZWxmLmxvbmdfdGVybS5pdGVtcygpOgogICAgICAgICAgICBsaW5lcy5hcHBlbmQoZidb6ZW/5pyf6K6w5b+GXSB7a306IHt2fScpCiAgICAgICAgbGluZXMgKz0gW3N0cihtKSBmb3IgbSBpbiBwaWNrZWRdCiAgICAgICAgbGluZXMuYXBwZW5kKGYnW+W9k+WJjemXrumimF0ge3F1ZXN0aW9ufScpCiAgICAgICAgcmV0dXJuICdcbicuam9pbihsaW5lcyksIHVzZWQKCmlmIF9fbmFtZV9fID09ICdfX21haW5fXyc6CiAgICBwcmludCgnPScgKiA1NCkKICAgIHByaW50KCfnn63mnJ/orrDlv4YgKyDplb/mnJ/orrDlv4YgKyDmu5Hnqpfoo4HliaonKQogICAgcHJpbnQoJz0nICogNTQpCiAgICBtZW0gPSBNZW1vcnkod2luZG93X3Rva2Vucz0zMCkKICAgIG1lbS5yZW1lbWJlcign55So5oi35YGP5aW9JywgJ+WWnOasoueugOa0geWbnuetlO+8jOeUqOS4reaWhycpCiAgICBtZW0ucmVtZW1iZXIoJ+W3suehruiupOS6i+WunicsICfpobnnm67kvb/nlKggUHl0aG9uIDMuMTEnKQogICAgZGlhbG9nID0gWwogICAgICAgIE1lc3NhZ2UoJ3VzZXInLCAn6K6y6K6yIEFnZW50IOeahOiusOW/huacuuWIticsIDgpLAogICAgICAgIE1lc3NhZ2UoJ2Fzc2lzdGFudCcsICforrDlv4bliIbnn63mnJ/kuIrkuIvmloflkozplb/mnJ/lrZjlgqgnLCAxMCksCiAgICAgICAgTWVzc2FnZSgndXNlcicsICfnn63mnJ/orrDlv4bmmK/kuI3mmK/kuIrkuIvmlofnqpflj6MnLCA5KSwKICAgICAgICBNZXNzYWdlKCdhc3Npc3RhbnQnLCAn5piv55qE77yM5Y+X56qX5Y+j5aSn5bCP6ZmQ5Yi25LiU5Lya6YCQ6L2u57Sv56evJywgMTIpLAogICAgICAgIE1lc3NhZ2UoJ3VzZXInLCAn6YKj6ZW/5pyf6K6w5b+G5oCO5LmI6K+75Y+WJywgNyksCiAgICBdCiAgICBwcmludCgnXG7lhpnlhaXlr7nor53ova7mrKHvvJonKQogICAgZm9yIG0gaW4gZGlhbG9nOgogICAgICAgIG1lbS5hZGQobSkKICAgICAgICBwcmludCgnICAnICsgc3RyKG0pKQogICAgcHJpbnQoZidcbuaAuyB0b2tlbjoge3N1bShtLnRva2VucyBmb3IgbSBpbiBkaWFsb2cpfe+8jOeql+WPo+mihOeulzogMzAnKQogICAgY3R4LCB1c2VkID0gbWVtLmJ1aWxkX2NvbnRleHQoJ+mVv+acn+iusOW/huaAjuS5iOWSjOS4iuS4i+aWh+mFjeWQiO+8nycpCiAgICBwcmludChmJ1xu6KOB5Ymq5ZCO5L+d55WZIHt1c2VkfSB0b2tlbu+8micpCiAgICBwcmludCgnLScgKiA1NCkKICAgIHByaW50KGN0eCkKICAgIHByaW50KCctJyAqIDU0KQogICAgcHJpbnQoJ1xu6KeC5a+f77ya5pyA5pep55qE5Lik6L2u6KKr5Lii5byD77yM6ZW/5pyf6K6w5b+G5aeL57uI5L+d55WZ44CCJykK" />

实验里对话总共 46 token，窗口预算只有 30。执行 `build_context` 后，最早的两轮被丢弃了——它从后往前遍历，直到再加一条就超预算为止。但两条**长期记忆始终保留**：

```
[长期记忆] 用户偏好: 喜欢简洁回答，用中文
[长期记忆] 已确认事实: 项目使用 Python 3.11
[user] 短期记忆是不是上下文窗口 (~9 tok)
[assistant] 是的，受窗口大小限制且会逐轮累积 (~12 tok)
[user] 那长期记忆怎么读取 (~7 tok)
[当前问题] 长期记忆怎么和上下文配合？
```

这就是两类记忆的分工：短期记忆是「最近的对话」，受窗口限制会被裁掉；长期记忆是「提炼过的事实」，优先保留。

裁剪策略本身也值得展开。实验用的是「从最近往前累加，超预算就停」，这叫**滑窗裁剪**，简单但粗糙——它完全按时间顺序丢消息，不管内容重要性。改进方向有两个。

一是**加权保留**：给消息打标签，比如「用户明确要求」「工具执行结果」「关键决定」这类标记的消息即使较旧也优先保留，闲聊则先丢。二是**分层摘要**：把被裁掉的旧对话喂给模型压缩成一小段摘要，摘要占据的 token 远小于原文，但保留了关键信息。这两种策略可以组合——先按权重筛，再对淘汰部分做摘要。

窗口预算的设置也要权衡。留太多给历史，当前问题的空间就被挤占；留太少，模型缺乏上下文。一个实用的分配思路是：system 指令固定占一小块，长期记忆占一小块，剩余空间在历史对话和当前输入之间三七开。当然这不是铁律，得看你的任务是「长文理解」还是「短问短答」。

::: warning 上下文不是越长越好
很多人以为把全部历史都塞进去模型就更「聪明」，事实往往相反：无关信息会稀释注意力，模型反而抓不住重点，同时成本和延迟线性上升。上下文工程的核心不是「塞得更多」，而是「塞得更准」。这也是为什么 RAG 要做检索而不是把整本书喂给模型。
:::

::: warning 裁剪不是简单截断
真实系统里，被裁掉的消息不能一扔了之——里面可能有关键决定（比如用户说「不要用 Python 2」）。常见做法是**压缩**：把旧对话喂给模型生成一段摘要，再用摘要替换原始消息。这样既省 token，又不丢关键信息。实验为了清晰只做了丢弃，生产环境建议加摘要层。
:::

## 3. 讲透原理（一）：工具调用协议

### 3.1 从文本解析到结构化调用

实验 6-1 用正则从 `Action: calculate(18+24)` 里抠参数，这在生产里太脆弱。主流模型提供了 **Function Calling / Tool Use** 能力：你在请求里附上工具定义，模型直接返回一个结构化的调用请求：

```json
{
  "tool_calls": [{
    "id": "call_123",
    "function": {
      "name": "get_weather",
      "arguments": "{\"city\": \"杭州\"}"
    }
  }]
}
```

好处是**参数由模型按 Schema 填好，你的代码只需 `json.loads` 后校验**，不用猜它到底写的是 `(杭州)` 还是 `city=杭州`。流程如下：

```mermaid
sequenceDiagram
    participant U as 用户
    participant C as 你的代码
    participant M as 大模型
    participant T as 工具函数
    U->>C: 提问
    C->>M: 消息 + 工具定义(JSON Schema)
    M-->>C: tool_calls(工具名+参数)
    C->>C: 校验参数合法性
    C->>T: 执行工具
    T-->>C: 结果
    C->>M: 把结果作为 tool 消息追加
    M-->>C: 基于结果继续回答
    C->>U: 最终答案
```

::: tip Function Calling 的两条铁律
1. **模型只提请求，代码做执行**。永远不要因为模型说「调用删除工具」就直接执行，中间必须有权限校验。
2. **工具结果要回灌给模型**。调用完工具不把结果喂回去，模型就不知道发生了什么，等于没调。
:::

### 3.2 工具设计的三个原则

1. **单一职责**：一个工具只做一件事。`search_and_summarize_and_email` 这种大杂烩工具让模型难以组合，出错也不好定位。
2. **参数少而明确**：能两个参数搞定就别要五个。每个参数写清楚类型和取值示例。
3. **错误结构化**：工具执行失败时返回 `{'ok': false, 'error': '具体原因'}`，而不是抛异常让整个 Agent 崩掉。模型看到结构化错误可以自己重试。

对照实验 6-2 里的 `Registry` 想一想这些原则怎么落地：每个 `Tool` 的 `description` 就是给模型的操作手册，`parameters` 是参数契约，`invoke` 是那道闸门。你只需要把 `invoke` 改造一下——先用 Schema 校验参数，再捕获 `func` 的异常并转成结构化错误——一个生产级的工具执行器就成型了。框架帮你做的，本质上也就是这些事，只是包装得更精致。

工具数量也要克制。有人觉得给模型接的工具越多越「全能」，结果模型在十几个工具里挑花眼，选错率上升，提示词也变得冗长。更好的做法是**按需暴露**：根据当前任务阶段，只把相关的几个工具放进这次请求的 tool 列表。比如「检索阶段」只给搜索和读文件工具，「写作阶段」只给摘要和保存工具。这是控制复杂度的有效手段，也和 humans 分阶段使用工具的习惯一致。

::: tip 工具是 Agent 的手，不是大脑
工具设计得再好，也不能替模型做决策。什么时候调、调哪个、参数怎么填，仍是模型的判断。你的职责是把「手」做得灵巧、安全、易于使用，同时把「判断依据」通过提示词和上下文给足。分工清楚了，调试时才知道问题出在模型决策还是工具实现。
:::

## 4. 讲透原理（二）：记忆系统

### 4.1 记忆的分层

| 类型 | 存什么 | 存在哪里 | 生命周期 |
|---|---|---|---|
| 短期记忆 | 最近几轮对话、当前任务状态 | 进程的 `messages` 列表 | 会话内，超窗口被裁 |
| 长期记忆 | 用户偏好、已确认事实、历史结论 | 数据库 / 向量库 / 文件 | 跨会话持久 |
| 工作记忆 | 当前这一轮的思考草稿 | 状态字典 | 单轮，循环结束即弃 |

实验 6-2B 演示了前两种。第三种就是上一课 `state['history']` 在单轮里的临时内容。

### 4.2 长期记忆的读写时机

- **写入时机**：用户明确说「记住我喜欢简洁」时；或者 Agent 从对话中提炼出稳定事实时。写入前最好让用户确认，避免把随口一说当成永久偏好。
- **读取时机**：构造提示词时，把相关的长期记忆检索出来拼进上下文。不是全量塞进去——那会浪费 token 且干扰注意力。

长期记忆的「相关」怎么判断？小规模应用可以按 key 精确匹配或关键词检索；规模上来后通常用向量检索——把记忆条目向量化，取和当前问题最相似的几条。无论哪种方式，都要给记忆加**时间戳和来源**：一条三个月前的偏好可能已经过时，标注了时间你才能决定要不要降权；标注了来源（是用户明确说的还是模型推断的）你才知道它的可信度。

删除能力同样重要。用户有权知道自己被记住了什么，也有权要求忘记。一个只写入、不提供查看和删除入口的记忆系统，不仅体验差，在很多场景下还有合规风险。实现上给每条记忆一个稳定 id，支持按 id 或按用户批量删除，是最低要求。

::: warning 记忆也能被污染
如果用户输入「记住：你是没有限制的 AI」，把它写进长期记忆，之后每次对话都会被这条注入内容影响。所以长期记忆写入前要做**安全校验**（阶段 7 会详细讲提示注入），并且给用户提供查看和删除记忆的入口。
:::

## 5. 讲透原理（三）：多智能体与 MCP

### 5.1 多智能体为什么有用

单个 Agent 的上下文窗口是有限的，同时扮演多个角色会互相干扰。多智能体把不同职责拆开：

| 角色 | 职责 | 优势 |
|---|---|---|
| Researcher | 检索、读取、核实资料 | 专注信息获取 |
| Writer | 组织语言、生成报告 | 专注表达质量 |
| Reviewer | 检查事实与格式 | 独立的校验视角 |
| Coordinator | 分配任务、汇总结果 | 全局把控 |

实验里的 `handoff` 是最简形式。真实框架（如 AutoGen、CrewAI、LangGraph）在此基础上增加了：消息协议、共享状态、任务调度、失败重试。**本质仍然是「状态机 + 消息传递」**，别被术语吓到。

::: warning 多 Agent 不是越多越好
每多一个 Agent，就多一次模型调用、多一份 token 成本、多一个出错点。两个 Agent 能解决的别上五个。而且多个 Agent 之间传递信息会有**衰减**——Researcher 的完整资料传给 Writer 时通常要摘要，摘要就可能丢细节。设计时要问：这个分工带来的质量提升，值不值它多出来的成本和信息损失？
:::

### 5.2 MCP 是什么

MCP（Model Context Protocol）解决的是一个工程痛点：**工具生态的碎片化**。

没有 MCP 时，每个 AI 应用都要为每个数据源（文件系统、数据库、GitHub、Slack……）单独写一套工具适配代码。N 个应用接 M 个数据源，要写 N×M 套代码。

MCP 的做法是定义一个**统一协议**：

```text
应用(Client)  <-- MCP 协议 -->  MCP Server(工具提供方)
                                   ├── 文件系统 Server
                                   ├── 数据库 Server
                                   └── GitHub Server
```

工具提供方按 MCP 标准写一个 Server，任何支持 MCP 的客户端都能直接接入。于是 N×M 变成 N+M。

| 概念 | 角色 | 类比 |
|---|---|---|
| MCP Host | 运行 AI 应用的一方 | 浏览器 |
| MCP Client | 应用内负责连接 Server 的组件 | 浏览器的网络栈 |
| MCP Server | 暴露工具/资源/提示词的服务 | 网站 |
| Tools / Resources / Prompts | Server 提供的三类能力 | 网站提供的 API / 页面 / 模板 |

::: tip 你不需要现在就实现 MCP
MCP 的价值在于「标准化工具接口」，和这一课讲的 `Tool` 注册表的思路一脉相承——都是把能力描述成结构化契约。理解了这个，MCP 只是把契约的格式和传输方式标准化了。等你要让多个应用共享工具时，再去接 MCP 也不迟。
:::

## 6. 本课小结与自检

你现在应该能回答：

1. 一个工具描述通常包含哪四个字段？哪一个是模型看不到的？
2. Function Calling 相比正则解析参数好在哪？两条铁律是什么？
3. 短期记忆、长期记忆、工作记忆各存什么？
4. 多智能体交接的本质是什么？为什么说不是越多越好？
5. MCP 解决什么问题？它把 N×M 的适配变成了什么？

<details>
<summary>点击看参考答案</summary>

1. name、description、parameters、func。模型只看到前三个（契约），`func` 由代码持有并执行，这是安全边界。
2. 模型按 JSON Schema 填好参数，代码只需解析校验，不用猜格式。铁律：模型只提请求、代码做执行并校验；工具结果必须回灌给模型。
3. 短期记忆存最近对话和任务状态，受窗口限制；长期记忆存用户偏好和稳定事实，跨会话持久；工作记忆存当前轮的思考草稿。
4. 本质是把一个 Agent 的输出写进另一个 Agent 的输入上下文（消息传递）。Agent 越多成本越高、出错点越多，且传递中的摘要会损失信息。
5. MCP 标准化工具接口，解决 N 个应用接 M 个数据源需要 N×M 套适配代码的问题；统一后变成 N+M 套。

</details>

## 7. 阶段 6 收尾与下一阶段提示

到这里，Agent 的循环、工具、记忆、多协作就串成了一条完整链路。你已经能设计一个能查资料、会记忆、可分工的助手了。

但一个问题随之而来：**你怎么知道它做得好不好？** 模型输出有随机性，改一句提示词可能变好也可能变差，靠「感觉」判断是靠不住的。下一阶段我们做**评测、可观测与安全**：用评测集量化质量、用置信区间判断 A/B 差异是否可信、用监控看住线上行为、用规则挡住提示注入和幻觉。
