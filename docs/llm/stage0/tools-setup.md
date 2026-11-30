# 阶段0 第2课 · 工具选择与上下文管理

> 一位同学在同一条指令下，用 Copilot 补全出了能跑的代码，用 Claude Code 却改了五个文件、还顺手「优化」了他没让动的模块。他以为是模型差别，其实是**交互模式**的差别：一个是「你写它补」，一个是「你让它改」。选错工具，就像用扳手拧螺丝——工具没错，场景错了。
> 这一课我们从实验出发，搞清楚三件事：工具怎么选、上下文为什么是稀缺资源、怎么用规则文件和会话管理把有限上下文花在刀刃上。

## 1. 先跑实验：上下文是一场零和游戏

先看第一个实验。它模拟一个 10 万 token 的上下文窗口，把一次典型对话里塞进去的东西列出来，算算「性价比」。

<CodeRunner label="实验 2-1：上下文窗口的预算账本" encoded="true" code="aW1wb3J0IGpzb24KClRPVEFMID0gMTAwMDAwICAjIOWBh+iuvueahOS4iuS4i+aWh+eql+WPo+Wkp+Wwj++8iHRva2Vu77yJCgpJVEVNUyA9IFsKICAgICgn57O757uf6KeE5YiZJywgMzAwMCwgMTApLAogICAgKCfpobnnm67or7TmmI4gQ0xBVURFLm1kJywgNTAwMCwgOSksCiAgICAoJ+acrOaWh+S7tuWFqOaWhycsIDIwMDAwLCAxMCksCiAgICAoJ+ebuOWFs+aWh+S7tiAzIOS4qicsIDE1MDAwLCA4KSwKICAgICgn5Y6G5Y+y5a+56K+dIDIwIOi9ricsIDMwMDAwLCA0KSwKICAgICgn5peg5YWz5pel5b+XJywgMjUwMDAsIDEpLAogICAgKCfmnKzova7mj5Dpl64nLCA1MDAsIDEwKSwKXQoKdXNlZCA9IHN1bShzaXplIGZvciBfLCBzaXplLCBfIGluIElURU1TKQpwcmludChmJ+WBh+iuvuS4iuS4i+aWh+eql+WPozoge1RPVEFMfSB0b2tlbnMnKQpwcmludChmJ+W3suaUvuWFpeWGheWuueaAu+mHjzoge3VzZWR9IHRva2VucyAoe3VzZWQqMTAwLy9UT1RBTH0lKScpCnByaW50KGYn5Ymp5L2Z56m66Ze0OiB7VE9UQUwgLSB1c2VkfSB0b2tlbnNcbicpCgpwcmludChmJ3si5YaF5a65Ijo8MjB9eyLljaDnlKgiOj44fXsi55u45YWz5oCnIjo+OH17IuaAp+S7t+avlCI6PjEwfScpCnByaW50KCctJyAqIDQ4KQpmb3IgbmFtZSwgc2l6ZSwgcmVsIGluIElURU1TOgogICAgcmF0aW8gPSByZWwgKiAxMDAwIC8gc2l6ZQogICAgcHJpbnQoZid7bmFtZTo8MjB9e3NpemU6Pjd9e3JlbDo+OH17cmF0aW86PjEwLjFmfScpCgpwcmludCgnXG7nu5Porro6IOWOhuWPsuWvueivneS4juaXoOWFs+aXpeW/l+WNoOS6hiA1NSUg56m66Ze077yM55u45YWz5oCn5Y205pyA5L2O44CCJykKcHJpbnQoJ+WBmuazlTog5byA5paw5Lya6K+d77yI5riF56m65Y6G5Y+y77yJKyDlj6rluKbnm7jlhbPmlofku7bvvIzlj6/ohb7lh7rnuqYgNTUwMDAgdG9rZW5z44CCJykKcHJpbnQoZifohb7lh7rlkI7lj6/nlKjmr5Tkvos6IHsoVE9UQUwgLSB1c2VkICsgNTUwMDApKjEwMC8vVE9UQUx9JScpCg==" />

输出里最触目惊心的一行是：**历史对话 20 轮 + 无关日志占了 55% 的空间，相关性却只有 4 和 1。** 系统规则和本轮提问只占 3.5%，却是真正决定输出质量的部分。

::: tip 关键认知
上下文窗口不是「内存」，而是**预算**。每一段塞进去的文本都在花你的钱（token），而且花出去就挤掉了别的东西。管理上下文的核心动作只有一个：**把低相关性的内容请出去，把高相关性的内容请进来。**
:::

## 2. 三个工具，三种交互范式

现在回答「选哪个工具」。先看第二个实验，它把三个主流工具按交互方式拆开对比。

<CodeRunner label="实验 2-2：工具选择决策表" encoded="true" code="aW1wb3J0IGpzb24KClRPT0xTID0gWwogICAgKCdDdXJzb3InLCAnIFRhYiDooaXlhaggKyBDb21wb3NlciDlpJrmlofku7YnLCAn5pel5bi45YaZ5Luj56CB44CB5bCP5q2l6L+t5LujJywgJ+S4rScsICfpq5gnKSwKICAgICgnQ2xhdWRlIENvZGUnLCAnIOe7iOerr+mHjOWvueivneW8j+aUueaVtOS4qumhueebricsICfot6jmlofku7bph43mnoTjgIHor7vku6PnoIHlupMnLCAn6auYJywgJ+S4rScpLAogICAgKCdDb3BpbG90JywgJyBJREUg5YaF6IGU6KGl5YWoICsg6IGK5aSpJywgJ+agt+adv+S7o+eggeOAgeWNleihjOihpeWFqCcsICfkvY4nLCAn6auYJyksCl0KCnByaW50KGYneyLlt6XlhbciOjwxNH17IuaguOW/g+S6pOS6kiI6PDI4fXsi5pyA6YCC5ZCIIjo8MjR9eyLoh6rkuLvluqYiOjw4fXsi5Y2z5pe25oCnIjo8OH0nKQpwcmludCgnLScgKiA4NCkKZm9yIG5hbWUsIGhvdywgZml0LCBhdXRvLCBmYXN0IGluIFRPT0xTOgogICAgcHJpbnQoZid7bmFtZTo8MTR9e2hvdzo8Mjh9e2ZpdDo8MjR9e2F1dG86PDh9e2Zhc3Q6PDh9JykKCnByaW50KCdcbj09PSDlhrPnrZbop4TliJkgPT09JykKc2NlbmFyaW9zID0gWwogICAgKCflhpkgMjAg6KGM5bel5YW36ISa5pysJywgJ0NvcGlsb3QvQ3Vyc29yIOWGheiBlOihpeWFqCcsICflv6vvvIzovrnlhpnovrnlh7onKSwKICAgICgn5pS5IDEwIOS4quaWh+S7tueahOaOpeWPoycsICdDbGF1ZGUgQ29kZScsICfpnIDopoHnkIbop6Plhajpobnnm67lho3liqjmiYsnKSwKICAgICgn5a2m5pawIEFQSSDmn6XnlKjms5UnLCAn6IGK5aSp5byP77yI5Lu75LiA77yJJywgJ+imgeino+mHiuiAjOmdnuebtOaOpeaUueS7o+eggScpLAogICAgKCflrqHmn6XkuIDmrrXpmYznlJ/ku6PnoIEnLCAnQ2xhdWRlIENvZGUgLyDogYrlpKknLCAn5YWI6Zeu44CM6L+Z5q615Luj56CB5YGa5LqG5LuA5LmI44CN5YaN5pS5JyksCl0KZm9yIHNjZW5lLCB0b29sLCB3aHkgaW4gc2NlbmFyaW9zOgogICAgcHJpbnQoZicgIHtzY2VuZTo8MTh9IC0+IHt0b29sOjwyNH0g5Y6f5ZugOiB7d2h5fScpCgpwcmludCgnXG7msqHmnInjgIzmnIDlpb3jgI3nmoTlt6XlhbfvvIzlj6rmnInjgIzlvZPliY3ku7vliqHmnIDpobrmiYvjgI3nmoTkuqTkupLmlrnlvI/jgIInKQo=" />

三个工具的本质差别，不在「模型谁更强」，而在**谁掌握主动权**：

| 工具 | 交互范式 | 主动权 | 典型动作 | 认知负荷 |
|---|---|---|---|---|
| **Cursor** | Tab 补全 + Composer 多文件编辑 | 你写它补，可切到多文件 | 边写边接受建议 | 中 |
| **Claude Code** | 终端对话式，自主读改整个项目 | 它主你审 | 「把这个接口改到所有调用点」 | 高（要验收） |
| **Copilot** | IDE 内联补全 + 聊天 | 它补你写 | 写一半自动补完 | 低 |

::: warning 「自主度越高」不等于「越好」
实验 2-2 的决策表已经说明：写 20 行脚本，Copilot/Cursor 的即时补全最快；改 10 个文件的接口，才需要 Claude Code 去通读项目。用高自主度工具做小任务，就像用起重机搬一本书——不是不行，是**你得花更多力气检查它有没有碰坏别的东西**。
:::

### 2.1 按任务选工具，不按忠诚度选

实验里的四条场景规则值得单独拎出来：

```
写 20 行工具脚本       → Copilot / Cursor 内联补全    （快，边写边出）
改 10 个文件的接口     → Claude Code                  （要理解全项目再动手）
学新 API 查用法        → 聊天式（任一）               （要解释，不是要改代码）
审查一段陌生代码       → Claude Code / 聊天           （先问「做了什么」再改）
```

你会发现**「学新东西」和「改代码」用的是同一种工具，但目标完全不同**。前者你要的是解释，后者你要的是修改。所以在聊天式工具里，第一句应该说清：「**只解释，不要改文件**」——否则它可能自作主张动手了。

### 2.2 工具会变，范式不会变

具体产品三个月一迭代，但你今天学的三种范式是稳定的：

- **补全式**：你主导，AI 填空 → 适合小块、高频
- **对话式**：双方轮流 → 适合澄清、学习
- **代理式**：AI 主导，你验收 → 适合可测试的批量任务

以后出现新工具，你只要判断它属于哪种范式，就知道该在什么场景用它、该花多少力气审查。

## 3. 上下文窗口：一个必须理解的物理限制

回到实验 2-1。为什么长对话会让 AI「变笨」？

### 3.1 不是它忘了，是它被淹没了

上下文窗口是模型一次能「看到」的全部文本，包含：系统提示、规则文件、当前文件、历史对话、你的新提问。这些文本共同决定下一个 token 的概率分布。

当窗口里塞进 20 轮无关对话和 25000 token 的日志时，真正相关的指令（500 token，相关性 10）在统计上的**权重被稀释**了。表现出来就是：

- 你前面说过的约束，它开始违反
- 你纠正过的错误，它又犯一遍
- 它开始「顾左右而言他」，回答一些你没问的东西

::: tip 一个比喻
上下文窗口像一张桌子。你摆得越满，真正要用的那张纸越难被看见。**整理桌面（清理上下文）比换一张更大的桌子（换更长上下文的模型）更常用、更便宜。**
:::

### 3.2 上下文优先级：什么该留，什么该扔

| 优先级 | 内容 | 理由 | 处理 |
|---|---|---|---|
| P0 | 系统规则、本轮任务、验收标准 | 决定输出对不对 | 必须常驻 |
| P1 | 项目说明、相关文件内容 | 提供必要背景 | 精选后带入 |
| P2 | 近期对话（1~3 轮） | 维持连贯性 | 保留 |
| P3 | 早期对话、调试日志、废弃方案 | 相关性低 | **开新会话清掉** |

实验 2-1 里 P3 的内容占了 55%——这就是「越聊越笨」的根源。

## 4. 规则文件：一次性注入，长期生效

既然上下文有限，就不能每轮都重复写「用 Python3、不用第三方库、先跑再改」这些话。解决办法是**规则文件**：把它写成项目里的一个固定文件，工具每次自动带入。

以 Claude Code 的 `CLAUDE.md` 为例，一个面向本课程的最小规则文件应该长这样：

```
# 项目规则（示例）

## 全局约束
- 语言：Python 3.10+
- 只用标准库，除非本文件明确允许
- 不联网、不调用真实 API
- 修改文件前先说明计划，等确认

## 代码风格
- 函数要有类型注解
- 不用 input()，参数走命令行
- 每个功能配至少一个可运行的 self-test

## 审查要求
- 涉及删除/覆盖文件的操作，必须先输出干跑计划
- 每次改动后运行 python -m py_compile 验证语法
```

::: warning 规则文件不是越长越好
规则文件本身也占上下文。把它当成**宪法**而不是**百科全书**：只写那些「违反了会出事」的硬约束，把「推荐风格」留给代码评审。一份 50 行的硬规则，胜过 500 行没人读的规范。
:::

### 4.1 规则文件解决什么问题

1. **一致性**：同一个项目里，不管开多少会话，AI 都遵守同一套约束。
2. **省 token**：不必每轮重复「不用第三方库」这类话。
3. **可审查**：规则写在文件里，可以 review、可以版本控制、可以团队共享。

### 4.2 会话管理：什么时候该开新会话

规则文件管「常量」，会话管理管「变量」。判断该不该开新会话，看三个信号：

```
信号 1：对话超过 15~20 轮，且 topic 已经转了两次以上
信号 2：AI 开始违反你第 3 轮就说过的约束
信号 3：你正在给它看一个全新的、和之前无关的文件
任意一条命中 → 开新会话，只带当前需要的上下文
```

开新会话前，做一件小事：**把当前会话里最有价值的结论写成 3~5 行摘要**，粘到新会话开头。这样你既清掉了噪音，又没丢掉真正重要的决策。

## 5. 把三者串起来：一个实际工作流

把工具选择、上下文预算、规则文件串成一条可执行的流程：

```
① 判断任务类型     小补全过程 / 学习澄清 / 批量可测任务
② 选工具和范式     补全式 / 对话式 / 代理式
③ 检查上下文       清掉 P3，必要时开新会话
④ 确认规则文件     硬约束是否已在 CLAUDE.md / 等效文件里
⑤ 写本轮指令       任务 + 验收标准，一句话说清
⑥ 跑、看、迭代     结果不对先怀疑上下文，再怀疑模型
```

第 ⑥ 步有个反直觉的经验：**同样的指令，AI 这次做错了，先别急着改指令，先看看窗口里是不是混进了噪音。** 很多「模型不稳定」的 complaints，其实是上下文管理问题。

::: tip 一个立刻能用的习惯
每次会话结束时，在文件顶部（或规则文件里）维护一个「**当前任务状态**」小节：已经做了什么、下一步做什么、哪些约束不能破。下次开新会话，把这几行粘进去，30 秒恢复状态，比翻 20 轮历史高效得多。
:::

## 5. 上下文工程的三个层次

上一节把上下文比作"桌子"，这一节我们把这个比喻细化成三个可以分别操作的层次。理解层次的好处是：出问题时，你知道该动哪一层，而不是笼统地"重新组织语言"。

```
第三层：会话层（Session）
  ├─ 什么时候开新会话、什么时候继续
  ├─ 跨会话的状态怎么传递（摘要、规则文件）
  └─ 一次任务该分几个会话完成

第二层：对话层（Conversation）
  ├─ 当前窗口里放哪些轮次的历史
  ├─ 什么时候显式覆盖旧结论
  └─ 如何避免"越聊越偏"

第一层：单条指令层（Prompt）
  ├─ 这一句话里写什么、不写什么
  ├─ 样例和约束怎么排布
  └─ 用最少的 token 表达最明确的契约
```

**大多数人的问题，是在第一层反复修改指令，却从不动第二、三层。** 他们在一句已经很长的 prompt 里加第十四条约束，却没意识到真正的病根是对话里混进了八轮前废弃的方案。

::: tip 排查顺序
效果不好时，按这个顺序排查：**先看会话层（是不是该开新会话了）→ 再看对话层（是不是有旧结论在干扰）→ 最后才改指令层**。这个顺序是"成本从低到高"的反面——因为越往上层的改动，往往越能根治问题。
:::

### 5.1 一个会话管理的具体例子

假设你正在写一个数据清洗脚本，对话已经进行了 18 轮。中间你换过三次方案：先用正则、再改字符串分割、最后决定用标准库的 `csv` 模块。现在你想让 AI 帮你加异常处理。

**错误做法**：直接在第 19 轮说"帮我加异常处理"。

会发生什么？AI 的窗口里同时存在三种方案的代码片段，它可能给你一个混合方案——用着 `csv` 的 reader，却带着正则方案的变量名。

**正确做法**：

```
① 写一段 3~5 行的状态摘要：
   "当前方案：用 csv.DictReader 读取 UTF-8 文件；
    已实现：列校验、空行跳过；
    未实现：异常处理；
    废弃方案：正则/字符串分割（不要再引用）"

② 开新会话，把摘要 + 规则文件要点粘进去

③ 再说"帮我加异常处理，要求..."
```

这样 AI 的窗口里只有当前方案，没有历史噪音。你可能觉得"重新说一遍"很麻烦，但对比一下"拿到混合代码再花三轮纠正"的成本，前者的总耗时更低。

## 6. 多工具组合：不是选一个，是按需切换

第 2 节的决策表暗示了一件事：不同任务适合不同工具。实际工作里，你完全可以在同一个项目里切换使用它们。

一个典型的三工具组合流程：

```
阶段 1：需求澄清（对话式工具）
  → "我要做 X，先列出需求里模糊的地方"
  → 拿到 AI 的追问清单，补完信息

阶段 2：批量生成（代理式工具，如 Claude Code）
  → "按这份规格，新建 renamer.py 和它的测试"
  → 它读项目结构，一次性产出多个文件

阶段 3：日常微调（补全式工具，如 Cursor/Copilot）
  → 读到第 37 行，Tab 补一个参数校验
  → 小步快跑，不涉及整体结构

阶段 4：审查验收（回到对话式工具）
  → "只审查，不要改。列出这段代码的边界风险"
  → 用第 1 课的五项清单对照
```

注意每个阶段的目标不同：**澄清、生成、微调、验收**。把它们分开，比"一个工具从头用到尾"更可控，因为每个阶段你都清楚自己在让 AI 做什么、该检查什么。

::: warning 切换工具时的上下文断裂
多工具组合的最大风险是"上下文丢失"——你在 A 工具里澄清的结论，B 工具看不到。解决办法就是把结论**落到文件里**（规则文件、设计说明、任务状态摘要），而不是留在某个工具的对话历史里。文件是跨工具的通用货币。
:::

## 7. 规则文件的进阶写法

第 4 节给了一个最小规则文件。这里补充两个进阶技巧，让规则文件真正发挥作用。

**技巧一：分层规则，而不是一个大文件。**

```
项目根/CLAUDE.md          → 所有任务都遵守的硬约束（10~20 行）
子目录/CLAUDE.md          → 仅该模块适用的规则（如"此目录用 asyncio"）
对话中的临时规则          → 本次任务特有，任务结束后不保留
```

分层的目的是**精确控制上下文成本**：处理子目录任务时，只带入相关的那层规则，而不是把整个项目的规范都塞进窗口。

**技巧二：写"触发式规则"，不写"泛泛原则"。**

无效的写法：

```
- 要注意代码质量
- 写健壮的错误处理
```

有效的写法：

```
- 任何涉及 os.remove / unlink / rmtree 的代码，必须先输出 dry-run 计划
- 任何读取文件的代码，必须显式指定 encoding='utf-8'
- 生成测试时，断言必须是具体值，不允许 assert result 这种空断言
```

区别在于：触发式规则有**明确的识别条件**（看到什么函数）和**明确的动作**（做什么），AI 能直接执行；泛泛原则需要 AI 自己解释，解释就可能偏离你的本意。

**技巧三：规则要能被验证。**

写完规则文件后，用一个小任务测试它是否生效：开个新会话，只说"写一个读文件的函数"，看它有没有自动加 `encoding='utf-8'`。如果没有，说明规则没被带入或者写得不够明确，需要调整。这一步很多人跳过，结果规则文件躺在那里从没真正生效过。

## 6. 本课小结与自检

1. 实验 2-1 里，哪类内容占了最多上下文？为什么它们是「低性价比」的？
2. Cursor、Claude Code、Copilot 的核心差别是什么？「自主度越高越好」为什么错？
3. 上下文优先级的 P0~P3 分别是什么？什么时候该开新会话？
4. 规则文件解决哪三个问题？为什么它不能写成百科全书？
5. 同样的指令这次做错了，按本课的经验应该先怀疑什么？

::: details 点击看参考答案
1. 历史对话（20 轮）和无关日志占了 55%，但相关性只有 4 和 1；它们数量大、对当前输出帮助小，挤占了真正该留的 P0 内容，所以性价比最低。
2. 差别在交互范式和主动权：Cursor 是你写它补（可多文件），Claude Code 是代理式读改整个项目，Copilot 是 IDE 内联补全。自主度高意味着要验收的范围更大，小任务用它反而增加审查成本。
3. P0 系统规则/本轮任务/验收标准；P1 项目说明与相关文件；P2 近期 1~3 轮对话；P3 早期对话、日志、废弃方案。对话超 15~20 轮且换题、开始违反旧约束、要处理全新文件时，开新会话并带 3~5 行摘要。
4. 一致性（多会话统一约束）、省 token（不重复写）、可审查（文件化、可版本控制）。它也占上下文，所以只写违反了会出事的硬规则。
5. 先怀疑上下文里混进了噪音（P3 内容稀释了指令），清理或开新会话后再重试，而不是第一时间怪模型或重写指令。
:::

## 7. 下一课提示

下一课我们进入 **提示词与上下文工程基础**：怎么把一条指令写成「结构完整、可验收」的样子？上下文优先级在指令内部怎么体现？以及最常见的四种失败模式长什么样、怎么一轮轮修正。建议你先把本课的 3~5 行「任务状态摘要」习惯用起来，下一课会在此基础上讲迭代方法。
