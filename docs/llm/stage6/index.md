# 阶段6 第1课 · Agent 智能体：从聊天到行动

> 前面几课里，模型做的事情本质上都是「你问一句，它答一句」。哪怕是 RAG，也只是先查资料再生成答案——整个过程是**一次性**的。
> 但真实世界的任务很少能一次完成：「帮我调研某个技术并写封邮件」需要先查资料、读几篇文档、提取要点、组织语言、最后调用邮件工具。模型必须**自己决定下一步做什么、调用哪个工具、什么时候停下**。
> 这一课我们就把「聊天模型」升级成「行动智能体」。不堆概念，先跑两个实验，看清楚 Agent 的心脏——那个反复转动的循环到底长什么样。

## 1. 诊断式开篇：聊天模型和 Agent 差在哪

先做一个诊断。回想你写过的调用代码，它大概长这样：

```python
response = client.chat.completions.create(messages=[...])
print(response.choices[0].message.content)
```

这段代码有三个隐含假设：

1. **一轮结束**：模型输出一次就完事，没有「第二步」。
2. **没有手**：模型只能输出文本，不能查数据库、不能发邮件、不能执行计算。
3. **没有记忆**：下一轮对话靠你把历史 `messages` 重新传进去，模型自己不保存状态。

而 Agent 要打破的正是这三条：

| 能力 | 聊天模型 | Agent |
|---|---|---|
| 执行过程 | 单轮输入 → 输出 | 多轮循环，直到任务完成 |
| 外部交互 | 只能输出文字 | 调用工具读写真实世界 |
| 决策权 | 人决定下一步 | 模型自己决定下一步 |
| 终止条件 | 输出完即止 | 达到目标 / 步数上限 / 出错 |

**诊断问题**：如果把「决定下一步」的权力交给模型，我们靠什么保证它不会无限循环、不会乱调工具、不会忘了自己要干什么？

答案是：**用一个显式的循环结构把模型包起来，每轮给它当前状态，让它输出结构化的下一步动作，由代码执行动作并把结果喂回去**。这个结构就是 Agent 循环。先跑实验，你会看到一个最小的循环其实只需要几十行代码。

## 2. 先跑实验：看见 ReAct 循环和规划器

### 2.1 实验 6-1：一个完整的 ReAct 单步循环

<CodeRunner label="实验 6-1：ReAct 循环——Thought / Action / Observation 三段式" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIi5a6e6aqMIDYtMe+8mlJlQWN0IOWNleatpeW+queOr+KAlOKAlFRob3VnaHQvQWN0aW9uL09ic2VydmF0aW9uIOS4ieauteW8j+OAgiIiIgppbXBvcnQgcmUKClRPT0xTID0gewogICAgJ2dldF93ZWF0aGVyJzogbGFtYmRhIGNpdHk6IGYne2NpdHl9IOS7iuWkqSAyNiDluqbvvIzmmbTvvIzlvq7po44nLAogICAgJ2NhbGN1bGF0ZSc6IGxhbWJkYSBleHByOiBzdHIoZXZhbChleHByLCB7J19fYnVpbHRpbnNfXyc6IHt9fSwge30pKSwKfQoKUFJPTVBUID0gJycn5L2g5piv5LiA5Liq5Yqp5omL44CC5oyJ5aaC5LiL5qC85byP6YCQ5q2l5Zue562U77yM5LiN6KaB55So55yf5a6e5bel5YW377yaClRob3VnaHQ6IOS9oOW9k+WJjeeahOaAneiAgwpBY3Rpb246IOW3peWFt+WQjSjlj4LmlbApCk9ic2VydmF0aW9uOiDlt6Xlhbfov5Tlm57nu5PmnpwK77yI6YeN5aSN5Lul5LiK5LiJ5q2l77yM5pyA5ZCO57uZ5Ye6IFRob3VnaHQ6IOaIkeW3sue7j+W+l+WIsOetlOahiO+8jOeEtuWQjiBGaW5hbDogLi4u77yJCuWPr+eUqOW3peWFt++8mmdldF93ZWF0aGVyKGNpdHkpLCBjYWxjdWxhdGUoZXhwcikK6Zeu6aKY77yae3F1ZXN0aW9ufQonJycKCmRlZiBmYWtlX2xsbShwcm9tcHQsIGhpc3RvcnkpOgogICAgIiIi56Gu5a6a5oCnIG1vY2vvvJrmoLnmja7ljoblj7LnirbmgIHlhrPlrprov5nkuIDmraXovpPlh7rku4DkuYjjgIIiIiIKICAgIGlmIG5vdCBoaXN0b3J5OgogICAgICAgIHJldHVybiAnVGhvdWdodDog5oiR6ZyA6KaB5YWI566X5LiA5LiLIDE4IOWKoCAyNOOAglxuQWN0aW9uOiBjYWxjdWxhdGUoMTgrMjQpJwogICAgbGFzdCA9IGhpc3RvcnlbLTFdCiAgICBpZiBsYXN0WydraW5kJ10gPT0gJ29ic2VydmF0aW9uJyBhbmQgbGFzdFsndG9vbCddID09ICdjYWxjdWxhdGUnOgogICAgICAgIHJldHVybiAoJ1Rob3VnaHQ6IOe7k+aenOaYryA0MuOAguaOpeS4i+adpeafpeS4gOS4i+adreW3nuWkqeawlOOAglxuJwogICAgICAgICAgICAgICAgJ0FjdGlvbjogZ2V0X3dlYXRoZXIo5p2t5beeKScpCiAgICBpZiBsYXN0WydraW5kJ10gPT0gJ29ic2VydmF0aW9uJyBhbmQgbGFzdFsndG9vbCddID09ICdnZXRfd2VhdGhlcic6CiAgICAgICAgcmV0dXJuICdUaG91Z2h0OiDmiJHlt7Lnu4/lvpfliLDnrZTmoYjjgIJcbkZpbmFsOiAxOCsyND00Mu+8m+adreW3nuS7iuWkqSAyNiDluqbvvIzmmbTjgIInCiAgICByZXR1cm4gJ1Rob3VnaHQ6IOS/oeaBr+S4jei2s+OAglxuRmluYWw6IOaXoOazleWbnuetlOOAgicKCmRlZiBwYXJzZV9zdGVwKHRleHQpOgogICAgIiIi5LuO5qih5Z6L6L6T5Ye66YeM6Kej5p6QIFRob3VnaHQgLyBBY3Rpb24gLyBPYnNlcnZhdGlvbiAvIEZpbmFs44CCIiIiCiAgICByZXN1bHQgPSB7fQogICAgZm9yIGxpbmUgaW4gdGV4dC5zdHJpcCgpLnNwbGl0bGluZXMoKToKICAgICAgICBpZiAnOicgbm90IGluIGxpbmU6CiAgICAgICAgICAgIGNvbnRpbnVlCiAgICAgICAga2V5LCBfLCB2YWx1ZSA9IGxpbmUucGFydGl0aW9uKCc6JykKICAgICAgICBrZXkgPSBrZXkuc3RyaXAoKQogICAgICAgIGlmIGtleSBpbiAoJ1Rob3VnaHQnLCAnQWN0aW9uJywgJ09ic2VydmF0aW9uJywgJ0ZpbmFsJyk6CiAgICAgICAgICAgIHJlc3VsdFtrZXldID0gdmFsdWUuc3RyaXAoKQogICAgcmV0dXJuIHJlc3VsdAoKZGVmIGNhbGxfdG9vbChhY3Rpb24pOgogICAgbSA9IHJlLm1hdGNoKHInXihcdyspXCgoLiopXCkkJywgYWN0aW9uKQogICAgaWYgbm90IG06CiAgICAgICAgcmV0dXJuIE5vbmUsIGYn5Yqo5L2c5qC85byP6ZSZ6K+vOiB7YWN0aW9ufScKICAgIG5hbWUsIGFyZyA9IG0uZ3JvdXAoMSksIG0uZ3JvdXAoMikuc3RyaXAoKS5zdHJpcCgnIlwnJykKICAgIGlmIG5hbWUgbm90IGluIFRPT0xTOgogICAgICAgIHJldHVybiBuYW1lLCBmJ+acquazqOWGjOeahOW3peWFtzoge25hbWV9JwogICAgcmV0dXJuIG5hbWUsIFRPT0xTW25hbWVdKGFyZykKCmRlZiByZWFjdChxdWVzdGlvbiwgbWF4X3N0ZXBzPTYpOgogICAgcHJpbnQoJz0nICogNTQpCiAgICBwcmludCgn6Zeu6aKYOicsIHF1ZXN0aW9uKQogICAgcHJpbnQoJz0nICogNTQpCiAgICBoaXN0b3J5ID0gW10KICAgIHByb21wdCA9IFBST01QVC5mb3JtYXQocXVlc3Rpb249cXVlc3Rpb24pCiAgICBmb3Igc3RlcCBpbiByYW5nZSgxLCBtYXhfc3RlcHMgKyAxKToKICAgICAgICBwcmludChmJ1xuW+esrCB7c3RlcH0g6L2uXScpCiAgICAgICAgb3V0ID0gZmFrZV9sbG0ocHJvbXB0LCBoaXN0b3J5KQogICAgICAgIHByaW50KCfmqKHlnovovpPlh7o6Jywgb3V0LnJlcGxhY2UoJ1xuJywgJyB8ICcpKQogICAgICAgIHBhcnNlZCA9IHBhcnNlX3N0ZXAob3V0KQogICAgICAgIHByaW50KGYiICBUaG91Z2h0ICAgIDoge3BhcnNlZC5nZXQoJ1Rob3VnaHQnLCAnKOaXoCknKX0iKQogICAgICAgIGlmICdGaW5hbCcgaW4gcGFyc2VkOgogICAgICAgICAgICBwcmludChmIiAgRmluYWwgICAgICA6IHtwYXJzZWRbJ0ZpbmFsJ119IikKICAgICAgICAgICAgcHJpbnQoZidcbuWujOaIkO+8jOWFsSB7c3RlcH0g6L2u77yM5Y6G5Y+y6ZW/5bqmIHtsZW4oaGlzdG9yeSl9JykKICAgICAgICAgICAgcmV0dXJuIHBhcnNlZFsnRmluYWwnXQogICAgICAgIGFjdGlvbiA9IHBhcnNlZC5nZXQoJ0FjdGlvbicpCiAgICAgICAgcHJpbnQoZiIgIEFjdGlvbiAgICAgOiB7YWN0aW9ufSIpCiAgICAgICAgbmFtZSwgb2JzZXJ2YXRpb24gPSBjYWxsX3Rvb2woYWN0aW9uKQogICAgICAgIHByaW50KGYiICBPYnNlcnZhdGlvbjoge29ic2VydmF0aW9ufSIpCiAgICAgICAgaGlzdG9yeS5hcHBlbmQoeydraW5kJzogJ29ic2VydmF0aW9uJywgJ3Rvb2wnOiBuYW1lLCAndmFsdWUnOiBvYnNlcnZhdGlvbn0pCiAgICBwcmludCgn6L6+5Yiw5pyA5aSn5q2l5pWw77yM5YGc5q2i44CCJykKICAgIHJldHVybiBOb25lCgppZiBfX25hbWVfXyA9PSAnX19tYWluX18nOgogICAgcmVhY3QoJzE4IOWKoCAyNCDnrYnkuo7lpJrlsJHvvJ/mna3lt57lpKnmsJTmgI7kuYjmoLfvvJ8nKQogICAgcHJpbnQoKQogICAgcmVhY3QoJ+S7iuWkqeaYhuaYjuWkmuWwkeW6pu+8nycsIG1heF9zdGVwcz0yKQo=" />

跑完你会看到模型输出被拆成三段：

- `Thought`（思考）：模型用自然语言说明「我现在要干什么」。
- `Action`（动作）：模型给出要调用的工具和参数，比如 `calculate(18+24)`。
- `Observation`（观察）：**代码**（不是模型）执行工具后把结果写回来。

然后这个「观察」被拼进下一轮输入，模型再产生新的 Thought。第二轮它决定查天气，第三轮它认为信息够了，输出 `Final`。这就是 ReAct 的全部骨架：**Reasoning（推理）和 Acting（行动）交替进行**。

::: tip 为什么叫 ReAct
名字来自 **Rea**soning + **Act**ing。核心洞察是：让模型在「行动前先说出理由」，中间结果又能反过来支撑下一步推理。相比直接给答案，这种「边想边做」显著减少了胡编乱造，也让过程可追溯——你能看到它每一步为什么这么做。
:::

注意实验里第一个「问题」跑了 3 轮才结束，第二个问题因为设了 `max_steps=2`，只跑 2 轮就强制停下。**步数上限是 Agent 的安全带**，后面讲原理时会解释为什么必须有。

### 2.2 实验 6-1B：规划器先把任务拆成依赖图

<CodeRunner label="实验 6-1B：规划器——任务拆分成 DAG 后拓扑执行" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIi5a6e6aqMIDYtMULvvJrop4TliJLlmajigJTigJTmiornm67moIfmi4bmiJDmnInkvp3otZbnmoTku7vliqEgREFH77yM5YaN5oyJ6aG65bqP5omn6KGM44CCIiIiCmZyb20gY29sbGVjdGlvbnMgaW1wb3J0IGRlZmF1bHRkaWN0LCBkZXF1ZQoKVEFTS1MgPSB7CiAgICAnVDEnOiB7J2Rlc2MnOiAn6K+75Y+W55So5oi36Zeu6aKYJywgJ2RlcHMnOiBbXSwgJ3Rvb2wnOiAncmVhZCd9LAogICAgJ1QyJzogeydkZXNjJzogJ+ajgOe0ouebuOWFs+aWh+ahoycsICdkZXBzJzogWydUMSddLCAndG9vbCc6ICdzZWFyY2gnfSwKICAgICdUMyc6IHsnZGVzYyc6ICforqHnrpfmjIfmoIcnLCAnZGVwcyc6IFsnVDEnXSwgJ3Rvb2wnOiAnY2FsY3VsYXRlJ30sCiAgICAnVDQnOiB7J2Rlc2MnOiAn5rGH5oC755Sf5oiQ562U5qGIJywgJ2RlcHMnOiBbJ1QyJywgJ1QzJ10sICd0b29sJzogJ3N1bW1hcml6ZSd9LAp9CgpkZWYgdG9wb19zb3J0KHRhc2tzKToKICAgIGluZGVnID0ge3RpZDogbGVuKGluZm9bJ2RlcHMnXSkgZm9yIHRpZCwgaW5mbyBpbiB0YXNrcy5pdGVtcygpfQogICAgcmV2ID0gZGVmYXVsdGRpY3QobGlzdCkKICAgIGZvciB0aWQsIGluZm8gaW4gdGFza3MuaXRlbXMoKToKICAgICAgICBmb3IgZGVwIGluIGluZm9bJ2RlcHMnXToKICAgICAgICAgICAgcmV2W2RlcF0uYXBwZW5kKHRpZCkKICAgIHEgPSBkZXF1ZSh0aWQgZm9yIHRpZCwgZCBpbiBpbmRlZy5pdGVtcygpIGlmIGQgPT0gMCkKICAgIG9yZGVyID0gW10KICAgIHdoaWxlIHE6CiAgICAgICAgY3VyID0gcS5wb3BsZWZ0KCkKICAgICAgICBvcmRlci5hcHBlbmQoY3VyKQogICAgICAgIGZvciBueHQgaW4gcmV2W2N1cl06CiAgICAgICAgICAgIGluZGVnW254dF0gLT0gMQogICAgICAgICAgICBpZiBpbmRlZ1tueHRdID09IDA6CiAgICAgICAgICAgICAgICBxLmFwcGVuZChueHQpCiAgICBpZiBsZW4ob3JkZXIpICE9IGxlbih0YXNrcyk6CiAgICAgICAgcmFpc2UgVmFsdWVFcnJvcign5Lu75Yqh5Zu+5a2Y5Zyo546v77yM5peg5rOV6KeE5YiSJykKICAgIHJldHVybiBvcmRlcgoKZGVmIGZha2VfdG9vbChuYW1lLCB0aWQpOgogICAgcmV0dXJuIHsKICAgICAgICAncmVhZCc6ICfpl67popjmlofmnKzlt7Lovb3lhaUnLAogICAgICAgICdzZWFyY2gnOiBmJ3t0aWR9OiDlkb3kuK0gMyDnr4fmlofmoaMnLAogICAgICAgICdjYWxjdWxhdGUnOiBmJ3t0aWR9OiDnu5PmnpwgPSAwLjg2JywKICAgICAgICAnc3VtbWFyaXplJzogZid7dGlkfTog5bey5rGH5oC75oiQ5pyA57uI562U5qGIJywKICAgIH1bbmFtZV0KCmlmIF9fbmFtZV9fID09ICdfX21haW5fXyc6CiAgICBwcmludCgnPScgKiA1MikKICAgIHByaW50KCfop4TliJLpmLbmrrXvvJrku7vliqHkvp3otZblm74gKERBRyknKQogICAgcHJpbnQoJz0nICogNTIpCiAgICBmb3IgdGlkLCBpbmZvIGluIFRBU0tTLml0ZW1zKCk6CiAgICAgICAgcHJpbnQoZiIgIHt0aWR9IHtpbmZvWydkZXNjJ106PDEyfSDkvp3otZY9e2luZm9bJ2RlcHMnXSBvciAn5pegJ30iKQogICAgb3JkZXIgPSB0b3BvX3NvcnQoVEFTS1MpCiAgICBwcmludChmJ1xu5ouT5omR5omn6KGM6aG65bqPOiB7IiAtPiAiLmpvaW4ob3JkZXIpfScpCiAgICBwcmludCgpCiAgICBwcmludCgnPScgKiA1MikKICAgIHByaW50KCfmiafooYzpmLbmrrXvvJrpgJDkuKrosIPnlKjlt6XlhbcnKQogICAgcHJpbnQoJz0nICogNTIpCiAgICByZXN1bHRzID0ge30KICAgIGZvciBpLCB0aWQgaW4gZW51bWVyYXRlKG9yZGVyLCAxKToKICAgICAgICBpbmZvID0gVEFTS1NbdGlkXQogICAgICAgIHJlc3VsdHNbdGlkXSA9IGZha2VfdG9vbChpbmZvWyd0b29sJ10sIHRpZCkKICAgICAgICBwcmludChmIiAg56yse2l95q2lIFt7dGlkfV0ge2luZm9bJ3Rvb2wnXTo8MTB9ID0+IHtyZXN1bHRzW3RpZF19IikKICAgIHByaW50KGYnXG7mnIDnu4jovpPlh7o6IHtyZXN1bHRzWyJUNCJdfScpCiAgICBwcmludChmJ+WFseiwg+eUqOW3peWFtyB7bGVuKHJlc3VsdHMpfSDmrKEnKQo=" />

这个实验没有「边想边做」，而是**先把目标拆成 4 个有依赖关系的任务**，排出一个拓扑顺序 `T1 -> T2 -> T3 -> T4`，再逐个执行。它演示的是 Agent 的另一条路线：**Plan-and-Execute（先规划后执行）**。

| 任务 | 依赖 | 工具 |
|---|---|---|
| T1 读取问题 | 无 | read |
| T2 检索文档 | T1 | search |
| T3 计算指标 | T1 | calculate |
| T4 汇总答案 | T2、T3 | summarize |

`T4` 必须等 `T2` 和 `T3` 都完成才能开始——这就是拓扑排序解决的问题。如果依赖图里有环（比如 T2 等 T3、T3 又等 T2），实验里的 `topo_sort` 会直接报错，因为这样的计划永远无法执行。

::: warning 两条路线不是二选一
ReAct 灵活、容错好，但容易绕路；Plan-and-Execute 目标清晰、可并行，但计划一旦错了后面全错。真实系统常把两者结合：先粗规划，每个子任务内部再用 ReAct 细执行。别被「哪个更好」的争论带偏，**看任务的确定性选路线**。
:::

## 3. 讲透原理：Agent 循环的四个部件

把两个实验抽象一下，任何 Agent 都可以拆成四个部件。用一张图看它们的关系：

```mermaid
flowchart TD
    A[用户目标] --> B[Planner 规划]
    B --> C[当前状态 State]
    C --> D[LLM 思考下一步]
    D --> E{输出类型?}
    E -->|Action| F[执行工具]
    F --> G[Observation 观察结果]
    G --> C
    E -->|Final| H[返回用户]
    E -->|超步数/出错| I[终止并报告]
```

### 3.1 部件一：状态（State）

状态是 Agent 的「工作台」，通常包含：

```python
state = {
    'goal': '调研 LoRA 并写邮件',   # 目标
    'history': [...],              # 已经发生过的思考、动作、观察
    'step': 3,                     # 当前第几轮
    'memory': {...},               # 需要跨轮保留的信息
}
```

每转动一次循环，状态就被更新一次。模型**不保存状态**，状态由你的代码保管。这一点很关键：Agent 的「记忆」其实是外层代码维护的数据结构，下一课会详细展开。

为什么坚持把状态放在外面，而不是让模型自己在对话里记着？有三个实打实的好处。

第一，**可调试**。状态是一个普通字典，你可以随时打印它、写进日志、在出错时把快照存下来复盘。如果状态藏在模型的对话历史里，你只能靠读一大段自然语言去猜它到底记住了什么。

第二，**可干预**。任务跑偏时，代码可以直接改状态：把错误的观察标记成「作废」，把用户的补充说明插进 `goal`，甚至强制把状态回退到上一轮重试。这些操作对一个字典来说就是几行代码，对一段对话历史却很难做。

第三，**可复用**。同一份状态可以喂给不同的模型、不同的提示词模板。你想对比 A 模型和 B 模型在同一个任务上的表现，只要保持初始状态一致即可。这正是阶段 7 做 A/B 评测的基础。

::: tip 状态设计的经验法则
状态里只放「下一轮决策真正需要的信息」，不要什么都往里塞。信息越多，拼成的提示词越长，模型注意力越分散，成本也越高。一个实用的判断标准是：如果删掉某个字段，模型的下一步决策完全不受影响，那它就不该在这一层状态里——应该放进长期记忆按需检索。
:::

### 3.2 部件二：规划（Planner）

规划回答「为了达成目标，下一步最该做什么」。两种做法：

- **隐式规划**：不单独拆任务，让模型每轮现想（实验 6-1 的 `fake_llm` 就是这种）。
- **显式规划**：先产出任务列表或依赖图（实验 6-1B 的 `topo_sort`）。

显式规划的好处是**可检查**：你可以先把计划打印出来让人确认，再执行。对于「转账」「删数据库」这类不可逆操作，这一步是必要的安全阀。

再深入一点，隐式规划和显式规划其实对应了两种「控制权分配」。隐式规划把控制权几乎完全交给模型，代码只负责执行和兜底；显式规划则让代码（甚至人）在计划阶段保留否决权，执行阶段才放手。你可以把它们理解成自动驾驶的等级：ReAct 像辅助驾驶，系统随时准备接管；Plan-and-Execute 像按既定航线飞行，起飞前先由管制员确认航线。

实验 6-1B 里的拓扑排序还有个被忽略的细节：它只检查了「有没有环」，没有处理「任务失败」。真实规划器必须回答：T2 检索失败时，依赖它的 T4 怎么办？常见策略有三种——重试该任务、跳过并标注不完整、整个计划中止回滚。选哪种取决于任务性质：查天气失败可以重试，转账失败必须中止。把失败策略写进规划阶段，比事后在循环里临时补救要可靠得多。

::: warning 计划会过期
在长任务里，计划执行到一半时外部世界可能变了：文档更新了、接口返回了新数据、用户追加了新要求。如果 Agent 死守最初的计划，就会做出过时的事。好的实现会在每个关键节点检查「当前观察是否让原计划失效」，必要时重新规划。这也是为什么很多框架把「反思」单独做成一个节点，而不是塞在循环里。
:::

### 3.3 部件三：工具执行器（Executor）

模型说 `calculate(18+24)` 只是一串文本，**真正执行它的是代码**。执行器要负责：

1. 解析动作字符串，取出工具名和参数；
2. 检查工具是否存在、参数是否合法；
3. 调用工具函数，捕获异常；
4. 把结果转成文本写回状态。

实验 6-1 里的 `call_tool` 用正则 `^(\w+)\((.*)\)$` 做解析，虽然简陋，但把「模型只提请求、代码做校验和执行」这个边界划得很清楚。生产系统里这一步会用严格的 JSON Schema 校验，而不是正则。

### 3.4 部件四：终止条件（Stop）

Agent 必须有明确的出口，否则会烧掉大量 token。常见终止条件：

| 条件 | 说明 | 适用场景 |
|---|---|---|
| 输出 Final | 模型判断任务完成 | 通用 |
| 步数上限 | 超过 `max_steps` 强制停 | 所有 Agent 必配 |
| token 预算 | 累计消耗超预算 | 成本控制 |
| 连续无进展 | 观察结果重复 N 次 | 防止原地打转 |
| 人工确认 | 关键操作前暂停 | 高风险操作 |

::: warning 没有终点的循环就是烧钱机器
实验 6-1 第二个问题跑到第 2 轮被 `max_steps=2` 掐断。别觉得这是「没跑完」——在真实系统里，**一个不会自己停的 Agent 比一个答不出的 Agent 危险得多**。永远设置步数上限和超时。
:::

除了终止条件本身，还要考虑「终止之后的状态」。一个设计良好的 Agent 在退出时应该留下三样东西：最终答案、完整的执行轨迹、以及一个明确的状态标记（成功 / 失败 / 超时 / 人工中止）。执行轨迹尤其重要——它记录了每一步的输入输出，出问题时你能精确复现，而不是面对一个黑箱干瞪眼。阶段 7 讲的 Trace 监控，本质就是把这些轨迹结构化收集起来。

还有一个容易踩的坑：模型有时候会「假装完成」。它输出一句 `Final: 已经处理好了`，但实际上某个工具调用失败了，或者某个关键步骤被跳过了。因此生产系统不会无条件信任模型的 Final，而会加一层**完成校验**：检查必需的工具是否都被成功调用、关键字段是否已填充、观察结果里有没有错误信息。校验不通过就把失败信息喂回去，让模型继续，而不是直接返回用户。

## 4. 从实验到实战：把 ReAct 写进真实项目

真实项目里，上面的 mock 会被替换掉，但结构不变。下面是典型的代码骨架：

```python
def agent_loop(goal, tools, llm, max_steps=8):
    state = {'goal': goal, 'history': [], 'step': 0}
    for _ in range(max_steps):
        state['step'] += 1
        prompt = render_prompt(state)          # 把当前状态拼成提示词
        output = llm(prompt)                    # 调用真实模型
        parsed = parse(output)                  # 解析出 Thought / Action
        if parsed['type'] == 'final':
            return parsed['text']
        observation = tools.invoke(
            parsed['tool'], parsed['args']
        )                                       # 执行工具
        state['history'].append({
            'thought': parsed['thought'],
            'action': parsed['tool'],
            'observation': observation,
        })
    raise TimeoutError('Agent 超过最大步数')
```

几个实战要点：

1. **`render_prompt` 要说明工具契约**：把每个工具的名字、作用、参数格式写进提示词，模型才知道怎么填。这就是「工具调用协议」，下一课重点讲。
2. **`parse` 要容错**：模型偶尔会输出格式不对的动作。解析失败时不要崩溃，而是把错误信息作为观察喂回去，让模型自己纠正——这叫「自修复」。
3. **`invoke` 要做权限校验**：不是所有工具都能被随意调用。删除、支付类工具需要额外的确认层。
4. **全程记录日志**：每一轮的 Thought、Action、Observation 都应该落盘。Agent 出问题时，你是靠这些日志复盘的。

::: tip 先手写循环，再用框架
LangGraph、AutoGPT 这类框架能帮你少写胶水代码，但**建议先用纯 Python 手写一遍上面这个循环**。因为框架的「节点」「边」「状态机」概念，本质就是你手写时定义的那些东西。手写过一遍，再看框架就是看熟悉的结构换了名字。
:::

## 5. Agent 的能力边界与常见误区

明白循环之后，还要知道它**不能**做什么：

| 误区 | 真相 |
|---|---|
| 「Agent 有自主意识」 | 它只是在按提示词预测下一步文本，没有意图和主观判断 |
| 「给个目标就能自己搞定」 | 目标越模糊，越容易绕路；要把目标拆清楚、给足工具 |
| 「工具越多越强」 | 工具太多会干扰模型选择，反而降低准确率 |
| 「跑通一次就稳定了」 | 模型输出有随机性，要在评测集上反复跑（阶段 7 会讲） |
| 「Agent 一定能收敛」 | 没有终止条件就可能无限循环，必须设上限 |

还有一个容易被忽略的点：**Agent 的错误会累积**。第 1 轮检索错了关键词，后面所有推理都建立在错误资料上。所以好的 Agent 设计会在关键节点加「校验器」——比如检索后先让模型判断资料是否相关，不相关就换关键词重来，而不是闷头往下走。

这种「校验器」也叫 Guard（守卫）或 Critic（评审），它可以是另一条提示词、一个规则函数，甚至是第二个模型。放在 Agent 循环的关键节点上，它做三件事：

1. **检查输入**：工具参数是否合法、用户输入是否包含注入攻击。
2. **检查输出**：观察结果是否符合预期、有没有报错字段。
3. **检查进展**：这一轮是否比上一轮更接近目标，还是在做无用功。

把它和循环结合起来，就得到一种更稳健的模式：**执行 → 校验 → 不通过则带着反馈重试**。这和普通编程里的「断言」思想一致——你不指望代码永远正确，而是在关键假设处设检查点，尽早发现偏离。Agent 因为输出是概率性的，这类检查点比传统程序更需要。

::: tip 从「能跑」到「可信」
判断一个 Agent 是否工程化完成，不看它在演示里跑通了几次，而看三件事：有没有明确的终止条件、每个关键动作有没有校验、执行轨迹能不能完整复盘。缺任何一项，它都只是个玩具——在输入干净的演示环境里很惊艳，一到真实流量就露出各种问题。
:::

## 6. 本课小结与自检

你现在应该能回答：

1. 聊天模型和 Agent 的三个本质区别是什么？
2. ReAct 中的 R 和 A 分别指什么？一轮循环包含哪三个字段？
3. Agent 循环的四个部件是什么？状态由谁保管？
4. 为什么必须设置终止条件？至少说出三种。
5. Plan-and-Execute 和 ReAct 各适合什么场景？

<details>
<summary>点击看参考答案</summary>

1. 聊天模型单轮输出、只能输出文本、不保存状态；Agent 多轮循环、能调用工具改变外部世界、由外层代码维护状态。
2. Reasoning（推理）和 Acting（行动）。一轮包含 Thought（思考）、Action（动作）、Observation（观察）。
3. 状态（State）、规划（Planner）、工具执行器（Executor）、终止条件（Stop）。状态由外层 Python 代码保管，模型本身不保存。
4. 防止无限循环烧掉 token 和超时。常见条件：输出 Final、步数上限、token 预算、连续无进展、人工确认。
5. ReAct 灵活容错，适合路径不确定、需要试错的任务；Plan-and-Execute 目标清晰可检查，适合步骤明确、需要人工审核或可并行的任务。生产系统常两者结合。

</details>

## 7. 下一课提示

我们已经让模型「动起来了」，但实验里的工具还是硬编码的函数。下一课解决三个更实际的问题：**工具怎么安全地暴露给模型（调用协议）**、**Agent 怎么记住跨会话的信息（短期/长期记忆）**，以及**多个 Agent 怎么分工协作**、MCP 又是什么。
