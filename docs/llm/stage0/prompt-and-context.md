# 阶段0 第3课 · 提示词与上下文工程基础

> 一位同学让 AI「写一个统计文本信息的函数」，拿到代码一看：函数确实返回了 dict，但键名是 `a`、`b`、`c`；他让改成 `lines/chars/nonempty`，AI 改了，却又把空文件的处理删了。第三轮他忍不住说「你能不能一次做对？」——AI 回了句抱歉，第四轮仍然漏了边界。
> 问题不在 AI「笨」，而在指令里从来没出现过「验收标准」这四个字。这一课我们把指令当成**可执行的规格说明**来写，并用实验验证：结构化指令 + 迭代收敛，才是稳定的产出路径。

## 1. 先跑实验：好指令是可以被「体检」的

第一个实验把一条失败指令和一条合格指令放在一起，用同一张检查表打分。

<CodeRunner label="实验 3-1：指令结构体检" encoded="true" code="aW1wb3J0IGFzdAoKQkFEID0gJycn5biu5oiR5aSE55CG5LiA5LiL5paH5Lu2JycnCkdPT0QgPSAnJyflhpnkuIDkuKogUHl0aG9uMyDlh73mlbAgc3VtbWFyaXplKHBhdGg6IHN0cikgLT4gZGljdO+8mgotIOWPquWkhOeQhiBVVEYtOCDmlofmnKzvvIznu5/orqHooYzmlbDjgIHlrZfnrKbmlbDjgIHpnZ7nqbrooYzmlbAKLSDlj4LmlbAgcGF0aCDlv4XpobvmmK/lt7LlrZjlnKjmlofku7bvvIzlkKbliJnmipsgRmlsZU5vdEZvdW5kRXJyb3IKLSDkuI3pgJLlvZLnm67lvZXjgIHkuI3ogZTnvZEKLSDov5Tlm54gZGljdCDplK7lm7rlrprkuLogbGluZXMvY2hhcnMvbm9uZW1wdHkKLSDpmYTkuIDmrrUgc2VsZi10ZXN077ya5a+55YaF5a2Y5Lit55qE5a2X56ym5Liy5qih5ouf57uf6K6h5bm2IGFzc2VydCcnJwoKZGVmIGNoZWNrX3N0cnVjdHVyZShwcm9tcHQ6IHN0cikgLT4gZGljdDoKICAgIHJldHVybiB7CiAgICAgICAgJ+inkuiJsuS4juS7u+WKoSc6ICflh73mlbAnIGluIHByb21wdCBvciAn5YaZJyBpbiBwcm9tcHQsCiAgICAgICAgJ+i+k+WFpei+k+WHuuWlkee6pic6ICctPicgaW4gcHJvbXB0IG9yICfov5Tlm54nIGluIHByb21wdCwKICAgICAgICAn6L6555WM5p2h5Lu2JzogJ+WQpuWImScgaW4gcHJvbXB0IG9yICflv4XpobsnIGluIHByb21wdCwKICAgICAgICAn56aB5q2i5LqL6aG5JzogJ+S4jeiBlOe9kScgaW4gcHJvbXB0IG9yICfkuI3pgJLlvZInIGluIHByb21wdCwKICAgICAgICAn6aqM5pS25pa55byPJzogJ2Fzc2VydCcgaW4gcHJvbXB0IG9yICdzZWxmLXRlc3QnIGluIHByb21wdCwKICAgIH0KCnByaW50KCc9PT0g5oyH5Luk57uT5p6E5L2T5qOAID09PScpCmZvciBsYWJlbCwgcCBpbiBbKCflpLHotKXmjIfku6QnLCBCQUQpLCAoJ+WQiOagvOaMh+S7pCcsIEdPT0QpXToKICAgIHIgPSBjaGVja19zdHJ1Y3R1cmUocCkKICAgIHByaW50KGYnXG57bGFiZWx9OiB7c3VtKHIudmFsdWVzKCkpfS81IOmhuemAmui/hycpCiAgICBmb3IgaywgdiBpbiByLml0ZW1zKCk6CiAgICAgICAgcHJpbnQoZicgIHsiT0sgIiBpZiB2IGVsc2UgIi0tICJ9IHtrfScpCgpwcmludCgnXG49PT0g5Li65LuA5LmI44CM6L+U5ZueIGRpY3Qg6ZSu5Zu65a6a44CN5pyJ55So77ya5py65Zmo5Y+v5qCh6aqMID09PScpClNBTVBMRSA9IHsnbGluZXMnOiAzLCAnY2hhcnMnOiAyMCwgJ25vbmVtcHR5JzogMn0KYXNzZXJ0IHNldChTQU1QTEUua2V5cygpKSA9PSB7J2xpbmVzJywgJ2NoYXJzJywgJ25vbmVtcHR5J30KcHJpbnQoJyAgc2VsZi10ZXN0IOmAmui/hzonLCBTQU1QTEUpCg==" />

实验结果很干脆：「帮我处理一下文件」0/5，合格指令 5/5。第二条指令最后那个 `assert set(SAMPLE.keys()) == {...}` 是关键——**你把键名写死在验收条件里，AI 就没有自由发挥的余地**。

::: tip 关键认知
好指令不是「说得更客气」或「写得更长」，而是**把结果变成可验证的契约**。当你能写出 `assert` 来检查输出时，指令就已经从「愿望」升级成了「规格」。
:::

## 2. 好指令的五段结构

把合格指令拆开，它其实有一个稳定的骨架：

```
① 角色与任务   写一个 Python3 函数 summarize(path) -> dict
② 输入契约     path 必须是已存在的 UTF-8 文件
③ 输出契约     返回 dict，键固定为 lines/chars/nonempty
④ 边界与禁止   空文件返回全 0；不递归；不联网
⑤ 验收方式     附 self-test，对内存字符串模拟并 assert
```

| 段落 | 回答的问题 | 缺了会怎样 |
|---|---|---|
| 角色与任务 | 用什么做、做成什么形态 | AI 可能给 shell 脚本、给类、给一段伪代码 |
| 输入契约 | 传什么进来、什么算非法 | 类型猜错，调用方处处兼容 |
| 输出契约 | 返回什么、结构长什么样 | 键名乱、顺序乱，每次都要改调用代码 |
| 边界与禁止 | 极端情况怎么办、哪些事不能做 | 空输入崩、误删文件、偷偷联网 |
| 验收方式 | 怎么判断做对了 | 只能靠肉眼，改一轮坏一处 |

::: warning 「输入输出契约」比「讲道理」有用十倍
新手写指令爱写「请写得健壮一点」「要好好处理边界」。这些词对 AI 几乎无效——「健壮」没有客观标准。换成「path 不存在时抛 FileNotFoundError」「空文件返回 `{'lines':0,...}`」，才是可执行的信息。
:::

## 3. 上下文优先级：指令内部也有层级

上一课讲了上下文窗口的 P0~P3。同一套逻辑放进**一条指令内部**，表现为「哪些话权重更高」：

```
最高权重（必须放）
  ├─ 任务目标（你要什么）
  ├─ 验收标准（怎么算对）
  └─ 硬约束（不能做什么）

中等权重（尽量放）
  ├─ 一个正确样例（输入 → 输出）
  └─ 一个边界样例（空 / 超大 / 异常）

低权重（可省略）
  ├─ 背景故事（「我在做一个项目…」）
  └─ 客套与情绪（「请认真一点」「拜托了」）
```

为什么样例权重高？因为**样例是具体的，形容词是抽象的**。你说「键名要清晰」，AI 猜；你给 `{'lines':3,'chars':20,'nonempty':2}`，AI 直接照着写。

### 3.1 上下文污染：指令里的隐形杀手

还有一种情况：指令本身写得很好，但**窗口里混进了旧内容**。比如你上一轮让它「用 os.listdir」，这一轮改成「用 pathlib」，但没说「忘掉上一轮的实现」——它可能混着用。

处理方式有两种：

1. **显式覆盖**：「忽略上一轮的实现，从零用 pathlib 重写。」
2. **开新会话**：只带这条完整指令 + 规则文件摘要（见上一课）。

::: tip 什么时候用「显式覆盖」，什么时候开新会话？
改动小（一两个点）→ 显式覆盖，省事。
方向变了（换库、换架构、换目标）→ 开新会话，干净。
:::

## 4. 常见失败模式与修正

第二个实验把四种高频失败模式整理成速查表，并模拟了一轮典型的迭代收敛过程。

<CodeRunner label="实验 3-2：失败模式与迭代收敛" encoded="true" code="SVRFUkFUSU9OUyA9IFsKICAgICgn56ysIDEg6L2uJywgJ+WGmeS4gOS4que7n+iuoeW3peWFtycsICfovpPlh7rkuIDloIYgcHJpbnTvvIzmsqHms5XlpI3nlKgnLCAn6KaB5rGC6L+U5ZueIGRpY3QnKSwKICAgICgn56ysIDIg6L2uJywgJ+i/lOWbniBkaWN0IOS9humUruWQjeS5sScsICfosIPnlKjmlrnmr4/mrKHpg73opoHmlLnplK7lkI0nLCAn5Zu65a6a5LiJ5Liq6ZSu5ZCNJyksCiAgICAoJ+esrCAzIOi9ricsICfmsqHlpITnkIbnqbrmlofku7YnLCAn56m65paH5Lu25oqlIFplcm9EaXZpc2lvbkVycm9yJywgJ+epuuaWh+S7tui/lOWbnuWFqCAwJyksCiAgICAoJ+esrCA0IOi9ricsICfliqDkuIrmlq3oqIDoh6rmtYsnLCAn6IO96LeR5LiU6IO96aqMJywgJ+aUtuaVmycpLApdCgpwcmludCgnPT09IOi/reS7o+aUtuaVm+i/h+eoi++8iOaooeaLn++8iT09PScpCmZvciByb3VuZF8sIHByb21wdCwgc3ltcHRvbSwgZml4IGluIElURVJBVElPTlM6CiAgICBwcmludChmJ1xue3JvdW5kX306ICJ7cHJvbXB0fSInKQogICAgcHJpbnQoZicgIOeXh+eKtjoge3N5bXB0b219JykKICAgIHByaW50KGYnICDliqjkvZw6IHtmaXh9JykKCnByaW50KCdcbj09PSDlpLHotKXmqKHlvI/pgJ/mn6XooaggPT09JykKZmFpbHVyZXMgPSBbCiAgICAoJ+aMh+S7pOWkquefrScsICfooaXlhajpnaDnjJwnLCAn6KGl6L6T5YWlL+i+k+WHui/nuqbmnZ8nKSwKICAgICgn5LiA5qyh6KaB5aSq5aSaJywgJ+mhvuatpOWkseW9vCcsICfmi4bmiJAgMyDkuKrlsI/ku7vliqEnKSwKICAgICgn5LiN57uZ5a6a5L6LJywgJ+i+ueeVjOWHuumUmScsICfnu5kgMSDkuKrmraPnoa4gKyAxIOS4qui+ueeVjOagt+S+iycpLAogICAgKCflj6ror7TjgIzkvJjljJbjgI0nLCAn5pS55Ye6IGJ1ZycsICfor7TmuIXkvJjljJblk6rkuKrmjIfmoIcnKSwKXQpwcmludChmJ3si5aSx6LSl5qih5byPIjo8MTJ9eyLooajnjrAiOjwxNn17IuS/ruatoyI6PDI0fScpCnByaW50KCctJyAqIDU0KQpmb3IgYSwgYiwgYyBpbiBmYWlsdXJlczoKICAgIHByaW50KGYne2E6PDEyfXtiOjwxNn17Yzo8MjR9JykK" />

实验里那四轮迭代很典型：

- **第 1 轮**「写个统计工具」→ 一堆 print，没法复用 → 补「返回 dict」
- **第 2 轮**返回 dict 但键名乱 → 补「固定三个键名」
- **第 3 轮**空文件崩了 → 补「空文件返回全 0」
- **第 4 轮**加上断言自测 → 收敛

注意每一轮的修正都是**加一条验收条件**，而不是「你再认真点」。这就是迭代的正确姿势：**把每一轮发现的问题，翻译成一条新的、可验证的约束**。

### 4.1 四种失败模式速查

| 失败模式 | 典型表现 | 修正动作 |
|---|---|---|
| 指令太短 | 补全靠猜，方向全错 | 补输入/输出/约束/验收 |
| 一次要太多 | 顾此失彼，改好 A 坏 B | 拆成 3 个小任务，逐个收敛 |
| 不给样例 | 边界处理全凭想象 | 给 1 个正确 + 1 个边界样例 |
| 只说「优化」 | 自作主张改出 bug | 说清优化哪个指标、哪些不能动 |

::: warning 「优化」是最危险的指令词
「优化一下这段代码」——AI 不知道你要优化速度、可读性还是内存，于是它三样都动一点，结果引入新 bug。改成「把这段 O(n²) 的查找改成字典查找，不改变对外返回值，其他代码不要动」，才是可执行指令。
:::

## 5. 迭代方法论：把修正变成规则

综合上面两个实验，给出一套可以重复使用的迭代方法：

```
第 1 步：写最小完整指令（五段结构，哪怕只有 3 行）
第 2 步：跑 AI 输出，用 assert / 运行结果对照验收条件
第 3 步：发现偏差 → 问自己「缺的是哪一类信息？」
          ├─ 缺输出契约 → 补键名、类型、结构样例
          ├─ 缺边界规则 → 补空/超/异常怎么处理
          ├─ 缺禁止事项 → 补「不要改 X」「不要联网」
          └─ 任务太大  → 拆成两块，先做第一块
第 4 步：把修正追加到指令里（不是替换），形成 v2
第 5 步：重来一遍，直到连续两轮输出一致 → 收敛
```

**「连续两轮一致」是收敛的实用信号。** 如果这一轮和上一轮输出还不一样，说明指令里还有歧义，继续补约束；如果一样了，说明 AI 已经没有自由发挥空间，可以进入人工审查。

### 5.1 让 AI 自己帮你完善指令

还有一个省力的技巧：先让 AI **评审你的指令**，而不是直接执行。

> 指令：「你要做一个 Python3 文本统计函数。在写代码之前，先列出这条需求里模糊的地方，以及你需要我补充的信息。不要写实现。」

这个问法把 AI 从「执行者」临时变成「审稿人」，它往往会指出你没想到的边界（编码问题？符号链接？超大文件？）。把这些答案并进指令，再让它写代码，第一轮质量会明显更高。

## 6. 一个可以直接复用的指令模板

前面讲的五段结构比较抽象，这里给出一个具体模板。你可以把它存成便签，每次写指令时填空：

```
【任务】用 <语言/工具> 实现 <具体功能>，形态为 <函数/脚本/类>

【输入】
- 参数：<名称>、<类型>、<合法范围>
- 前置条件：<文件必须存在 / 数据已排序 / ...>

【输出】
- 返回：<类型与结构，键名/字段写死>
- 示例：输入 <X> → 输出 <Y>

【约束】
- 必须：<用标准库 / 加类型注解 / ...>
- 禁止：<不联网 / 不递归 / 不改其他文件 / ...>
- 边界：<空输入怎么办 / 超限怎么办 / 异常怎么报>

【验收】
- 自测：<给一个具体 assert 或输入输出对照>
- 运行：<跑哪条命令、看什么输出>

【协作方式】
- <只解释不改代码 / 先给计划等确认 / 直接实现>
```

注意最后一个"协作方式"段落——这是第 1 课三种模式的具体落地。很多指令失败不是因为内容不对，而是因为**没说清这一轮到底要 AI 做什么动作**：是要它解释、要它给计划、还是要它直接动手？一句话点明，能避免大量返工。

### 6.1 模板的实战填空

以第 4 课的重命名工具为例，把模板填满：

```
【任务】用 Python3 实现批量重命名，形态为命令行脚本 renamer.py

【输入】参数：一个目录路径（位置参数）；可选 --apply 开关
【输出】打印"旧名 -> 新名"计划；示例：b.txt -> 01.txt [OK]
【约束】必须只用标准库；禁止递归/覆盖/删除；边界：超 99 个报错
【验收】在临时目录造 b.txt/a.txt/c.md，断言计划只含两个 txt 且 b 在前
【协作方式】先只给实现代码和自测，不要运行删改真实文件
```

对比一下"帮我写个重命名工具"——信息密度差了一个数量级，但打字时间只多了两三分钟。这两三分钟，会省掉后面二三十分钟的纠错。

## 7. 更多失败模式：不只是"指令太短"

第 4 节列了四种高频失败模式，这里补充三种更隐蔽的。它们往往出现在"看起来已经写得挺好"的指令里。

### 7.1 样例与规则冲突

你在规则里写"键名用 lines/chars/nonempty"，但在样例里写了 `{'line_count': 3, ...}`。AI 会优先模仿样例（因为样例更具体），结果违反你的规则，你还以为是它没听懂。

**修正**：写完指令后自己通读一遍，专门检查"样例和规则有没有打架"。这是人类比 AI 更擅长的事——发现两处文本的不一致。

### 7.2 隐含的顺序依赖

"先读取文件，统计行数，然后重命名"——如果你把这三点写在三行里，AI 可能生成三个并列的函数，而不是一个有先后顺序的流程。**自然语言里的"然后"很弱，代码里的顺序很强。**

**修正**：用编号或显式动词表达顺序——"步骤 1：读取并统计；步骤 2：基于统计结果生成计划；步骤 3：执行计划"。

### 7.3 负面指令的反弹效应

"不要用 os.listdir"——这句话提到了 `os.listdir`。有些模型在生成时会被这个名词"激活"，反而更容易用它。这不是必然发生，但确实是一个已知现象。

**修正**：把负面指令改成正面指令。"不用 os.listdir"改成"用 pathlib.Path.iterdir()"。告诉它该用什么，比告诉它别用什么更有效。

::: warning 负面指令的正确用法
并不是说"禁止"这类词不该写——安全约束必须用"禁止删除""禁止联网"这类明确措辞。关键是：**当有一个明确的正面替代方案时，优先说正面方案**；只有当强调风险时，才用负面措辞。
:::

## 8. 迭代的终止条件：什么时候该停下来

第 5 节说"连续两轮一致"是收敛信号，这里补充两个同样重要的停止条件。

**条件一：验收测试全绿。** 如果你已经写了完整的测试，测试全过就可以停止迭代，进入人工审查。不要为了让代码"更优雅"而继续让 AI 改——每一轮改动都是一次引入新 bug 的机会。

**条件二：你在重复同样的修正。** 如果你发现自己在第 5 轮和第 7 轮说的是同一句话（"还是要把空文件处理加上"），说明指令修改没有真正生效，或者上下文里混进了旧版本。这时该做的是开新会话重来，而不是第 8 轮再说一遍。

反过来，什么情况下**不该**停：

- 输出"看起来对"但你还没跑过 → 必须跑
- 测试通过但你没检查边界 → 必须查
- AI 主动说"已经完成"但没给你验证方式 → 要求它给

::: tip 一个心智模型
把与 AI 的迭代当成**调试程序**，而不是**许愿**。调试有明确的断点（哪一行输出不符预期）、明确的假设（缺什么信息）、明确的验证（改完再跑）。许愿则是模糊的"再好一点"——没人知道"好一点"是什么，包括 AI。
:::

## 9. 指令工程与上下文工程的分工

这两个词经常被混着用，但它们的分工其实很清楚：

| 维度 | 指令工程（Prompt Engineering） | 上下文工程（Context Engineering） |
|---|---|---|
| 操作对象 | 当前这一条消息 | 模型看到的所有内容 |
| 核心问题 | "这句话怎么写清楚" | "窗口里该放什么、不该放什么" |
| 典型动作 | 补契约、给样例、写验收 | 清历史、开新会话、注入规则文件 |
| 失败症状 | 输出形态不对、键名乱 | 违反旧约束、越聊越偏 |
| 本课对应 | 第 2、6 节 | 第 3 节 + 上一课 |

**区分它们的实际意义在于排查问题**：当输出不对时，如果你只看"这条指令写得够不够清楚"，可能会漏掉真正的病根——窗口里混进了八轮前的旧方案。反过来，如果你只会"开新会话"，却从不把指令写清楚，新会话里照样出错。

一个实用的判断法：**同一个指令，第一次用效果好、后来效果差** → 上下文问题；**不管第几次用，效果都差** → 指令问题。前者清窗口，后者改措辞。

::: tip 两者的交汇点
规则文件是两者的交汇——它既是"上下文"（自动注入到每次对话），又是"指令"（写明了硬约束）。这也是为什么第 2 课强调规则文件要写得触发式、可验证：它同时享受两种工程的收益，也同时承担两种工程的风险（太长浪费上下文，太模糊起不到约束作用）。
:::

## 10. 给初学者的三条务实建议

最后，把这一课最容易被新手忽略的三件事单独拎出来。

**第一，不要追求"一条完美指令"。** 你得接受迭代是常态。第 4 节的四轮收敛过程说明，即使是看起来很完整的指令，也往往要经过两三轮补充才稳定。把精力花在"快速发现偏差 + 精确补充约束"上，比花在"写一条惊天动地的 prompt"上回报更高。

**第二，样例是最好的解释器。** 当你发现形容词不管用时（"要简洁""要健壮""要清晰"），换成一两个具体样例。一个输入输出对照，胜过三段描述性语言。这在第 3 节的优先级排序和第 7.1 节的冲突检查里都强调过。

**第三，把成功的指令存下来。** 你花了四轮迭代才调出一条好指令，不要让它消失在对话历史里。存到一个文件里，标注"适用场景"和"关键约束"，下次遇到同类任务直接改几个词复用。这个"指令库"会随时间复利——这是第 1 课"留痕"习惯在本课的具体落地。

坚持这三条，你会发现自己的指令质量提升得比"背模板"快得多，因为你提升的是**方法**，而不是**记忆**。

## 6. 本课小结与自检

1. 实验 3-1 里，合格指令的五个检查项分别是什么？为什么 `assert` 比「写得健壮」有效？
2. 好指令的五段结构是什么？哪一段最容易被新手忽略？
3. 指令内部的上下文优先级怎么排？为什么样例比形容词权重高？
4. 四种失败模式是什么？「优化」这类词为什么危险？
5. 判断指令「收敛」的实用信号是什么？怎么让 AI 帮你审指令？

::: details 点击看参考答案
1. 角色与任务、输入输出契约、边界条件、禁止事项、验收方式。`assert` 是可执行的客观检查，「健壮」是不可验证的形容词； AI 只能对前者负责。
2. 角色与任务 / 输入契约 / 输出契约 / 边界与禁止 / 验收方式。最容易被忽略的是「输出契约」和「验收方式」——新手往往只说要做什么，不说做成什么样、怎么算对。
3. 最高权重：任务目标、验收标准、硬约束；中等：正确样例与边界样例；最低：背景故事和客套。样例具体、可直接照抄，形容词抽象、只能猜，所以样例权重高。
4. 指令太短、一次要太多、不给样例、只说「优化」。「优化」没指明指标和禁区，AI 会到处改，容易引入 bug。
5. 连续两轮输出一致即为收敛。可以让 AI 先当审稿人：「先列出需求中模糊的地方和需要我补充的信息，不要写实现」，把它的回答并入指令后再执行。
:::

## 7. 下一课提示

下一课是阶段 0 的收官实战：从零用 AI 辅助写一个「批量文件重命名 / 文本统计」小工具。你会完整走一遍**需求拆解 → 指令撰写 → 代码生成 → 审查 → 测试**的闭环，把前三课的工具选择、上下文管理、指令工程全部用上。请带着本课的实验 3-1 检查表和实验 3-2 的迭代方法进入下一课。
