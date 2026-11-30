# 阶段2 第2课 · Token 与上下文窗口：从输入到输出的完整旅程

> 上一课我们确认了模型只看 token。这一课解决两个更实际的问题：「模型每次吐字时，是谁在决定吐哪个字？」以及「对话越来越长、窗口快装不下时，我该怎么办？」前者对应 temperature 与 top_p，后者对应上下文预算管理。两个问题都会用实验先跑出来，再讲背后的原理。

## 1. 诊断式开篇：同一个问题，为什么回答每次都不一样？

你把同一段 prompt 发给模型三次，得到三段措辞不同的回答。于是你怀疑：是不是网络抖动？是不是模型状态没重置？都不是。

真正的原因是：**模型在每一步给出的不是一个字，而是一整张「下一个 token 的概率表」**。最后选了哪一个字，由采样策略决定。默认参数下它就带有随机性，所以同样的输入会有不同的输出。

**诊断问题**：这张概率表长什么样？为什么把 temperature 调低后回答变得「死板但稳定」？top_p 又在其中扮演什么角色？当对话历史越来越长，凭什么说「装不下」了，该丢哪一条？

先跑实验，把概率表打印出来看。

## 2. 先跑实验：亲手改写「下一个 token」的概率

<CodeRunner label="实验 2-3：temperature 与 top_p 如何改变 token 概率分布" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMi0y77yadGVtcGVyYXR1cmUg5LiOIHRvcF9wIOWmguS9leaUueWPmOS4i+S4gOS4qiB0b2tlbiDnmoTmpoLnjofliIbluIMKaW1wb3J0IG1hdGgKaW1wb3J0IHJhbmRvbQoKTE9HSVRTID0geyfoi7nmnpwnOiAyLjAsICfpppnolYknOiAxLjUsICfmqZnlrZAnOiAxLjAsICfopb/nk5wnOiAwLjUsICfmprTojrInOiAwLjAsICfmoqgnOiAtMC41fQoKZGVmIHNvZnRtYXgobG9naXRzLCB0ZW1wZXJhdHVyZT0xLjApOgogICAgc2NhbGVkID0ge2s6IHYgLyB0ZW1wZXJhdHVyZSBmb3IgaywgdiBpbiBsb2dpdHMuaXRlbXMoKX0KICAgIG0gPSBtYXgoc2NhbGVkLnZhbHVlcygpKQogICAgZXhwcyA9IHtrOiBtYXRoLmV4cCh2IC0gbSkgZm9yIGssIHYgaW4gc2NhbGVkLml0ZW1zKCl9CiAgICB0b3RhbCA9IHN1bShleHBzLnZhbHVlcygpKQogICAgcmV0dXJuIHtrOiB2IC8gdG90YWwgZm9yIGssIHYgaW4gZXhwcy5pdGVtcygpfQoKZGVmIHRvcF9wX2ZpbHRlcihwcm9icywgcCk6CiAgICBvcmRlcmVkID0gc29ydGVkKHByb2JzLml0ZW1zKCksIGtleT1sYW1iZGEgeDogLXhbMV0pCiAgICBjdW0sIGtlcHQgPSAwLjAsIHt9CiAgICBmb3IgaywgdiBpbiBvcmRlcmVkOgogICAgICAgIGtlcHRba10gPSB2CiAgICAgICAgY3VtICs9IHYKICAgICAgICBpZiBjdW0gPj0gcDoKICAgICAgICAgICAgYnJlYWsKICAgIHRvdGFsID0gc3VtKGtlcHQudmFsdWVzKCkpCiAgICByZXR1cm4ge2s6IHYgLyB0b3RhbCBmb3IgaywgdiBpbiBrZXB0Lml0ZW1zKCl9CgpkZWYgc2FtcGxlKHByb2JzLCBzZWVkKToKICAgIHIgPSByYW5kb20uUmFuZG9tKHNlZWQpCiAgICB4LCBjdW0gPSByLnJhbmRvbSgpLCAwLjAKICAgIGZvciBrLCB2IGluIHByb2JzLml0ZW1zKCk6CiAgICAgICAgY3VtICs9IHYKICAgICAgICBpZiB4IDw9IGN1bToKICAgICAgICAgICAgcmV0dXJuIGsKICAgIHJldHVybiBsaXN0KHByb2JzKVstMV0KCmZvciB0ZW1wIGluIFsxLjAsIDAuNSwgMC4xXToKICAgIHByb2JzID0gc29mdG1heChMT0dJVFMsIHRlbXApCiAgICBwcmludChmJz09PSB0ZW1wZXJhdHVyZSA9IHt0ZW1wfSA9PT0nKQogICAgZm9yIGssIHYgaW4gc29ydGVkKHByb2JzLml0ZW1zKCksIGtleT1sYW1iZGEgeDogLXhbMV0pOgogICAgICAgIHByaW50KGYnICB7a306IHt2Oi4zZn0nKQogICAgcHJpbnQoJyAgNSDmrKHph4fmoLc6JywgW3NhbXBsZShwcm9icywgcykgZm9yIHMgaW4gcmFuZ2UoNSldKQogICAgcHJpbnQoKQoKYmFzZSA9IHNvZnRtYXgoTE9HSVRTLCAxLjApCmZvciBwIGluIFsxLjAsIDAuNiwgMC4zXToKICAgIGZpbHRlcmVkID0gdG9wX3BfZmlsdGVyKGJhc2UsIHApCiAgICBzaG93biA9IHtrOiByb3VuZCh2LCAzKSBmb3IgaywgdiBpbiBmaWx0ZXJlZC5pdGVtcygpfQogICAgcHJpbnQoZid0b3BfcCA9IHtwfSDkv53nlZkge2xlbihmaWx0ZXJlZCl9IOS4quWAmemAiToge3Nob3dufScpCg==" />

实验里我们给六个候选词一组 logits（模型输出的原始分数），然后做三件事：

1. **softmax**：把分数变成概率。
2. **temperature**：把每个 logit 除以温度，再 softmax。
3. **top_p**：按概率从高到低排序，只保留累计概率达到 p 的那一批候选，然后重新归一化。

输出的关键对比：

| temperature | 最高概率候选的概率 | 5 次采样结果 | 直观感受 |
|---|---|---|---|
| 1.0 | 苹果 ≈ 0.414 | 苹果/香蕉混着出现 | 有创意、不稳定 |
| 0.5 | 苹果 ≈ 0.634 | 苹果居多，偶尔香蕉 | 较稳 |
| 0.1 | 苹果 ≈ 0.993 | 几乎全是苹果 | 确定、死板 |

| top_p | 保留候选数 | 效果 |
|---|---|---|
| 1.0 | 全部 6 个 | 所有可能都参与采样 |
| 0.6 | 2 个 | 砍掉长尾，只留主流 |
| 0.3 | 1 个 | 等价于贪心（每次选最高） |

::: tip temperature 与 top_p 的心智模型
把候选词想成一群人排队领奖：temperature 决定「奖品分配有多悬殊」——温度越高，大家拿到的概率越平均，冷门也有机会；越低，则第一名几乎通吃。top_p 决定「队伍裁到哪」——把累计概率达到阈值之后的人直接请出场，剩下的重新分奖。两者同时设时，一般**只重点调一个**（常见建议：二选一），否则很难排查效果变化来自哪里。
:::

::: warning top_p 的「累计」方向容易搞反
实验里 top_p 是**按概率从大到小**累加，达到 p 就停。p 越小，保留的候选越少（输出越确定）；p 越大（接近 1），保留越多（越随机）。很多人误以为「p 越大越保守」，正好说反。
:::

## 3. 上下文窗口实验：窗口满了该丢谁

<CodeRunner label="实验 2-4：上下文窗口预算管理与滑动截断" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMi0077ya5LiK5LiL5paH56qX5Y+j6aKE566X566h55CG77yI6K6h5pWw44CB5oiq5pat44CB5ruR5Yqo56qX5Y+j77yJCk1BWF9DVFggPSAyMCAgIyDlgYforr7mqKHlnovkuIrkuIvmlofnqpflj6Plj6rmnIkgMjAgdG9rZW4KCmRlZiBjb3VudCh0ZXh0KToKICAgICMg566A5YyW6K6h5pWw77ya6Z2e56m655m95a2X56ym5oyJIDEgdG9rZW4g5Lyw566XCiAgICByZXR1cm4gc3VtKDEgZm9yIGNoIGluIHRleHQgaWYgbm90IGNoLmlzc3BhY2UoKSkKCmNvbnZlcnNhdGlvbiA9IFsKICAgICgnc3lzdGVtJywgJ+S9oOaYr+S4gOS4quWKqeaJiycpLAogICAgKCd1c2VyJywgJ+esrOS4gOWPpeivnScpLAogICAgKCdhc3Npc3RhbnQnLCAn5pS25Yiw56ys5LiA5Y+lJyksCiAgICAoJ3VzZXInLCAn56ys5LqM5Y+l6K+dJyksCiAgICAoJ2Fzc2lzdGFudCcsICfmlLbliLDnrKzkuozlj6UnKSwKICAgICgndXNlcicsICfnrKzkuInlj6Xor50nKSwKXQoKZGVmIGJ1aWxkX3dpbmRvdyhtc2dzLCBtYXhfY3R4KToKICAgIHRvdGFsID0gc3VtKGNvdW50KGMpIGZvciBfLCBjIGluIG1zZ3MpCiAgICBrZXB0ID0gbGlzdChtc2dzKQogICAgd2hpbGUga2VwdCBhbmQgdG90YWwgPiBtYXhfY3R4OgogICAgICAgIGlmIGxlbihrZXB0KSA+IDE6CiAgICAgICAgICAgIHJlbW92ZWQgPSBrZXB0LnBvcCgxKSAgIyDkv53nlZkgc3lzdGVt77yM5Lii5o6J5pyA5pep55qE5LiA6L2uCiAgICAgICAgICAgIHRvdGFsIC09IGNvdW50KHJlbW92ZWRbMV0pCiAgICAgICAgZWxzZToKICAgICAgICAgICAgYnJlYWsKICAgIHJldHVybiBrZXB0LCB0b3RhbAoKcHJpbnQoZifkuIrkuIvmlofnqpflj6PkuIrpmZA6IHtNQVhfQ1RYfSB0b2tlbicpCnByaW50KCc9PT0g5Y6f5aeL5raI5oGvID09PScpCmZvciByb2xlLCBjb250ZW50IGluIGNvbnZlcnNhdGlvbjoKICAgIHByaW50KGYnICBbe3JvbGV9XSAoe2NvdW50KGNvbnRlbnQpfSB0b2spIHtjb250ZW50fScpCnByaW50KCcgIOWOn+Wni+aAuyB0b2tlbjonLCBzdW0oY291bnQoYykgZm9yIF8sIGMgaW4gY29udmVyc2F0aW9uKSkKCmtlcHQsIHRvdGFsID0gYnVpbGRfd2luZG93KGNvbnZlcnNhdGlvbiwgTUFYX0NUWCkKcHJpbnQoKQpwcmludCgnPT09IOaIquaWreWQjumAgeWFpeaooeWei+eahOa2iOaBryA9PT0nKQpmb3Igcm9sZSwgY29udGVudCBpbiBrZXB0OgogICAgcHJpbnQoZicgIFt7cm9sZX1dICh7Y291bnQoY29udGVudCl9IHRvaykge2NvbnRlbnR9JykKcHJpbnQoZicgIOWunumZhemAgeWFpSB0b2tlbjoge3RvdGFsfSAgKOmihOeulyB7TUFYX0NUWH0pJykK" />

实验设定窗口只有 20 token。原始六条消息共 28 token，装不下。截断策略是：

```
原始： [system] [user1] [assistant1] [user2] [assistant2] [user3]
                    ↑ 从最早的对话轮次开始丢

截断后：[system]            [user2] [assistant2] [user3]
         ↑ 永久保留           ↑ 保留最近的对话
```

**为什么要保留 system？** 因为 system 里放的是角色设定、输出格式、约束条件——它是整段对话的「宪法」，丢了它模型就会忘记自己该干什么。而最近的几轮对话携带当前话题的上下文，比陈年旧话更有价值。这就是**滑动窗口**策略：system 常驻，历史从旧到新依次淘汰。

```
窗口使用示意（20 token 容量）：
┌──────────────────────────────────────────┐
│ system(6) │ user2(4) │ assistant2(5) │ user3(4) │ 余 1 │
└──────────────────────────────────────────┘
           保留最近，淘汰最早，永不动 system
```

::: warning 滑动窗口不是万能药
简单截断会丢失被淘汰轮次里的重要事实（比如第 1 轮用户说「我住在上海」）。生产系统常用更聪明的办法：把旧对话**摘要**成一条简短消息（用模型自己总结），或者用检索把相关历史按需召回。这些内容会在后续阶段展开；现在先掌握「先算账、再截断」的基本功。
:::

::: tip 给输出留余量
实验里的预算只算了输入。真实调用时还要**预留输出 token**：如果窗口是 8192，你已经塞了 8100 token 的输入，`max_tokens` 却设 500，请求大概率失败或被截断。经验做法是输入用掉窗口的 60%~70%，剩下的留给输出。
:::

## 4. 讲透原理：从 logits 到回复的完整旅程

把两课的内容拼起来，一次完整的对话调用是这样一条链：

```
① 组装 messages（system + 历史 + 当前问题）
        │
        ▼
② tokenizer 编码 → token id 序列（输入 token 计数在这里确定）
        │
        ▼
③ 模型计算 logits（每个候选词的原始分数）
        │
        ▼
④ 采样参数介入：
   temperature → 缩放 logits → softmax → 概率分布
   top_p       → 砍掉长尾候选 → 重新归一化
        │
        ▼
⑤ 按概率抽一个 token，拼回序列，回到 ③
   （循环直到 eos / max_tokens / stop 条件）
        │
        ▼
⑥ 解码成文本 + 统计 usage（输入/输出 token 各多少）
        │
        ▼
⑦ 应用代码校验、格式化，并把本轮追加进历史（回到 ①）
```

理解这条链，你就能定位绝大多数问题：

| 现象 | 出问题的环节 | 排查方向 |
|---|---|---|
| 回答太发散、不聚焦 | ④ 采样 | 调低 temperature 或 top_p |
| 回答千篇一律 | ④ 采样 | 调高 temperature，或放宽 top_p |
| 回答中途被砍断 | ⑤ 结束条件 | 检查 max_tokens 是否太小 |
| 模型「忘了」前面的设定 | ① ③ 窗口 | 检查 system 是否被截断、输入是否超窗 |
| 费用异常高 | ② ⑥ 计数 | 看 usage，检查是否反复粘贴长历史 |

### 4.1 参数选择速查表

| 场景 | temperature | top_p | 说明 |
|---|---|---|---|
| 事实问答、代码生成 | 0 ~ 0.3 | 1.0（或 0.1） | 追求确定、可复现 |
| 通用对话 | 0.7 | 0.9 ~ 1.0 | 平衡稳定与自然 |
| 创意写作、头脑风暴 | 0.9 ~ 1.2 | 0.95 | 鼓励多样性 |
| 抽取结构化信息 | 0 | 1.0 | 几乎贪心，配合格式约束 |

这些是起点，不是教条。**上线前用自己的真实数据做 A/B 测试**，比照搬参数表可靠得多。

### 4.2 窗口管理的四种策略与它们各自丢什么

实验 2-4 用的是最简单的「保留 system + 截断最早轮次」。真实应用里至少有四种策略，理解它们的取舍比记住代码更重要：

| 策略 | 做法 | 优点 | 代价 / 风险 |
|---|---|---|---|
| 硬截断 | 超出就丢最早的若干条 | 实现最简单、成本最低 | 丢掉的轮次里的事实永久消失 |
| 滑动窗口 | 始终保留最近 N 轮 | 保证当前话题连贯 | 长期偏好、早期约束会丢失 |
| 摘要压缩 | 把旧对话让模型总结成一条短消息 | 保留关键信息，压缩比高 | 摘要本身会引入误差，且多一次模型调用 |
| 检索召回 | 历史存外部库，按相关性按需插入 | 只带相关的历史，窗口利用率高 | 需要向量库/检索系统，架构最重 |

一个实用的组合拳是：**system 常驻 + 最近 N 轮滑动 + 更早历史做摘要**。也就是实验中「保留 system、淘汰最早」的思路再加一层——被淘汰的内容不是直接扔掉，而是先压缩成一条摘要留在窗口里：

```
完整历史: [sys] [u1][a1] [u2][a2] [u3][a3] ... [un][an]
                    │  淘汰的旧轮次
                    ▼  摘要（让模型总结事实/偏好/结论）
窗口内容: [sys] [摘要: 用户住在上海，偏好简洁回答...] [u_{n-1}][a_{n-1}] [un][an]
```

::: warning 摘要也会「幻觉」
让模型总结历史时，它可能把不存在的细节写进摘要，而且这个错误会被后续每一轮继承。缓解办法：让摘要只记录**可验证的结构化事实**（如「用户说：我住在上海」），并在摘要里保留原话的关键片段，而不是自由发挥式概括。
:::

### 4.3 「中间丢失」：长上下文里的注意力洼地

模型对窗口里不同位置的信息并不是「一视同仁」。研究发现一个稳定现象：

```
回答准确率
  高 │█                                    █
     │██                                  ██
     │███                                ███
  低 │███████████████████████████████████████
     └────────────────────────────────────────
      开头        中间（注意力洼地）        结尾
      ↑ 放系统指令   ↑ 重要事实别埋这里      ↑ 放当前问题
```

- **开头**的信息（system、任务说明）通常被充分注意。
- **结尾**的信息（当前问题、最近的对话）因为离输出最近，也被充分注意。
- **中间**的长段材料最容易被「略读」。

这对 RAG（检索增强生成）和长文档问答有直接指导意义：**检索到的最相关片段应该放在靠近问题的位置，而不是陈旧地堆在 prompt 中间**。如果必须塞很多材料，把最关键的放在开头和结尾，次要的放中间。

::: tip 做一次「位置实验」
当你觉得模型「明明给了资料却没用上」时，把同一份资料分别放在 prompt 的开头、中间、结尾各试一次。如果效果差异明显，问题多半不在模型能力，而在信息位置。这是排查长上下文问题成本最低的一招。
:::

### 4.4 采样参数在代码里怎么落地的：一个完整的心智演练

为了把 temperature 和 top_p 从「概念」变成「手感」，我们做一次思维实验。假设模型在写完「今天天气」之后，面对下一个 token 的候选概率是这样：

```
候选:    很热   不错   晴朗   下雨   寒冷
概率:    0.40  0.25  0.20  0.10  0.05
```

**场景 A：客服机器人，要求回答稳定。** 设 `temperature=0.2`。低温度把概率分布变得非常尖锐：「很热」的概率被放大到接近 0.9，其他候选几乎没机会。结果是每次问类似的问题，回答措辞都差不多——这正是你要的。代价是创造性差，读起来有点机械。

**场景 B：写朋友圈文案，想要惊喜。** 设 `temperature=1.1, top_p=0.9`。分布被压平，「不错」「晴朗」甚至「寒冷」都有机会被选中，产出更有变化。代价是偶尔会冒出不合时宜的说法，需要人工筛选。

**场景 C：抽取结构化字段，绝对不能乱。** 设 `temperature=0, top_p=1`。每一步都选概率最高的 token，相当于贪心解码，输出完全确定（对同一输入）。配合 JSON Schema 或格式约束，能得到可解析的稳定结果。

| 场景 | temperature | top_p | 你真正想要的 |
|---|---|---|---|
| 稳定客服 | 0.2 | 1.0 | 可复现、不走样 |
| 创意文案 | 1.1 | 0.9 | 多样性、意外感 |
| 结构化抽取 | 0 | 1.0 | 确定性、可解析 |

::: warning 确定性不等于正确性
`temperature=0` 只保证「同样的输入每次给同样的输出」，并不保证输出是对的。如果模型本来就搞错了事实，调低温度只会让它**每次都同样错**。别把「稳定」误当成「准确」。
:::

### 4.5 计数实践：如何在项目里做 token 预算

理论讲完了，落到工程上你需要一套具体的计数习惯：

1. **先用官方分词器量化一次**：拿你最长的那条真实 prompt，用对应模型的 tokenizer 数一遍，得到基线。
2. **设定硬上限**：在代码里写死 `MAX_INPUT_TOKENS`，超过就截断或摘要，不要指望「模型应该能装下」。
3. **给输出留空间**：`max_tokens` 至少留窗口的 20%~30%，否则容易触发 `finish_reason: length`。
4. **运行期监控 usage**：把每次调用的 `usage.total_tokens` 记到日志/指标里，设置告警阈值。

```
预算公式（经验版）：
输入上限 = 窗口大小 × 0.65
输出预留 = 窗口大小 × 0.25
安全余量 = 窗口大小 × 0.10   ← 留给特殊 token 和计费误差

例：窗口 8192
  输入最多约 5325 token
  输出 max_tokens 建议 ≤ 2048
  剩余余量约 819 token
```

::: tip 把预算写进配置，别散落在代码里
`MAX_INPUT_TOKENS`、`MAX_OUTPUT_TOKENS` 这类常量集中放在配置文件中，并注明「基于哪个模型的窗口算的」。将来换模型时，只改配置，不用翻遍代码找那些硬编码的数字。
:::

### 4.6 一个小案例：从「答非所问」到定位根因

假设你做了一个文档问答应用，用户上传一篇 50 页的报告后问「第三季度的营收是多少」，模型却答了一个完全不相关的数字。按链路排查：

1. **检查输入组装**：检索模块是否真的把「第三季度营收」那段文字放进了 `messages`？打印一下实际发送的 prompt 长度和内容片段。很多时候检索根本没召回到正确段落——问题出在检索，不在模型。
2. **检查位置**：即使召回对了，那段文字是否被埋在 50 页材料的正中间？试着把它单独放到问题前面，看答案是否立刻变准。如果是，就是「中间丢失」。
3. **检查窗口**：50 页材料很可能已经超出窗口，被截断了。数一下 token，看看关键的第三季度段落是不是在截断时被丢掉了。
4. **检查采样**：如果检索、位置、窗口都没问题，把 temperature 设为 0 再试。如果答案是稳定但错误，说明模型**确实没理解那段材料**，可能需要改写提示词（比如明确要求「只根据下面的数字回答」）或换更强的模型。
5. **检查幻觉**：如果以上都对但答案仍是编的，在提示词里加上「如果材料中没有该数据，请回答『未找到』」，并写个校验规则：答案里的数字必须能在材料里原文找到，否则拒绝展示。

这个案例说明一件事：**模型出问题时，先怀疑自己的输入，再怀疑模型**。绝大多数「模型不行」的抱怨，最后都定位到 prompt 组装、上下文裁剪或检索环节。阶段 2 的价值，就是给你一套系统的排查顺序，而不是让你凭感觉调参数。

::: tip 保留「实际发送的 prompt」
在生产环境里，把每次请求实际发出的 `messages`（脱敏后）存进日志。用户抱怨答案不对时，你能立刻复现「模型当时到底看到了什么」。没有这份日志，排查就是盲人摸象。
:::

## 5. 从 logits 到回复：一个可复盘的调试清单

把整条链路拆开后，你可以像查电路一样逐段排查。下面这张表把「症状」映射到「环节」和「具体动作」：

| 症状 | 可疑环节 | 先做的三个动作 |
|---|---|---|
| 同样的 prompt 每次输出差异巨大 | ④ 采样 | 1) temperature 降到 0.2 试一次；2) 检查 top_p 是否被设为很小；3) 固定随机种子（若服务支持） |
| 输出永远是最平庸的那句话 | ④ 采样 | 1) temperature 升到 0.8；2) top_p 放宽到 0.95；3) 检查 prompt 是否过度约束格式 |
| 回答写到一半断掉 | ⑤ 结束条件 | 1) 看 `finish_reason` 是不是 `length`；2) 调大 `max_tokens`；3) 检查是否超窗 |
| 模型说「我不知道你前面说了什么」 | ①③ 窗口 | 1) 确认历史消息真的被发过去了；2) 检查 system 是否被裁掉；3) 数一下输入 token 是否超窗 |
| 账单金额远超预期 | ②⑥ 计数 | 1) 打印 `usage`；2) 检查是不是每轮都把全部历史重发；3) 给会话历史上限 |
| 给了长文档却答非所问 | ①③ 位置 | 1) 把关键片段移到结尾靠近问题；2) 缩短文档只留相关段落；3) 做一次位置实验 |

::: warning 不要一次改多个参数
调 temperature 又改 top_p 又改 prompt，效果好坏了你都不知道是谁的功劳。科学做法：**一次只动一个变量**，用固定的几条真实 prompt 做回归测试，记录每次的结果。这看起来慢，实际上是最快的路径。
:::

## 6. 本课小结与自检

你现在应该能回答：

1. 模型每一步输出的是什么？temperature 是如何改变它的？为什么 temperature 越低输出越确定？
2. top_p 的「累计概率」是按什么方向累加的？p 变小时候选集会怎么变？
3. 上下文中为什么要保留 system、优先淘汰最早的对话轮次？这样做的风险是什么？
4. 为什么说「给输出留余量」？输入用掉大部分窗口会带来什么问题？
5. 回答太发散、被中途截断、忘记角色设定，分别该排查哪个环节？

<details>
<summary>点击看参考答案</summary>

1. 每一步输出的是所有候选 token 的 logits（经 softmax 变成概率分布）。temperature 把 logits 除以温度后再 softmax：温度越低，分布越尖锐，最高概率项接近 1，采样几乎总选它，因而输出确定；温度越高，分布越平坦，冷门词也有机会。
2. top_p 按概率**从大到小**累加，达到 p 即停止，保留的候选重新归一化。p 越小保留的候选越少，p 很小时等价于贪心；p 越大（趋近 1）保留越多、越随机。
3. system 承载角色设定和输出约束，丢了会导致模型偏离任务；最近轮次与当前话题最相关。风险是被淘汰的旧轮次里的重要事实（如用户偏好）会永久丢失，需用摘要或检索补救。
4. 窗口容量由输入和输出共享，输入占满就没空间生成完整回答，可能失败或截断。经验上输入控制在窗口的 60%~70%。
5. 太发散查采样参数（调低 temperature/top_p）；被截断查结束条件（max_tokens 是否过小）；忘记设定查窗口管理（system 是否被挤掉、输入是否超窗）。

</details>

## 6. 下一课提示

理论已经够用了。阶段 3 我们进入真正的开发：第 1 课用 `urllib` 亲手构造 OpenAI 兼容的 API 请求，搞懂 messages 角色、多轮对话维护和 function calling；第 2 课解决流式输出（SSE）与多模型接入，让你的应用既流畅又可替换后端。
