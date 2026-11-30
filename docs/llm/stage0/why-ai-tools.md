# 阶段0 第1课 · 为什么先学 AI 编程工具

> 这一课不从「AI 是什么」讲起。我们先看一个真实的事故：一位同学让 AI「帮我整理一下下载文件夹」，AI 给出的脚本跑完之后，文件夹里一半的文件不见了。他只损失了几张截图，但如果那是合同扫描件呢？
> 学完这课，你会明白 AI 工具到底擅长什么、不擅长什么，并建立一套**审查 AI 代码的肌肉记忆**。后面所有课程都建立在这个判断力之上。

## 1. 先跑一个实验：同一件事，三种问法，三种结果

先把实验跑起来。下面这段代码不联网、不调 API，它做一件很朴素的事：**给三条指令打分**，看看什么样的指令能让 AI 一次做对。

<CodeRunner label="实验 1-1：指令质量决定输出质量" encoded="true" code="aW1wb3J0IGpzb24KClRBU0sgPSAn5oqK5LiL6Z2iIDMg5Liq5paH5Lu25ZCN5oyJ5L+u5pS55pel5pyf5YCS5bqP6YeN5ZG95ZCN77yM5L+d55WZ5omp5bGV5ZCNJwoKV1JPTkcgPSAnJyfor7fluK7miJHph43lkb3lkI3mlofku7YnJycKClZBR1VFID0gJycn5biu5oiR5YaZ5Liq6YeN5ZG95ZCN5paH5Lu255qE6ISa5pysJycnCgpHT09EID0gJycn5YaZ5LiA5LiqIFB5dGhvbjMg6ISa5pys77yM5Y+q5L2/55So5qCH5YeG5bqT77yaCui+k+WFpe+8muS4gOS4quaWh+S7tuWkuei3r+W+hO+8iOWRveS7pOihjOWPguaVsO+8iQrooYzkuLrvvJrmioror6Xmlofku7blpLnph4zmiYDmnIkgLnR4dCDmlofku7bmjInkv67mlLnml7bpl7Tku47mlrDliLDml6fmjpLluo/vvIzkvp3mrKHph43lkb3lkI3kuLogMDEudHh044CBMDIudHh04oCm4oCmCue6puadn++8muS4jemAkuW9kuWtkOebruW9leOAgeS4jeimhuebluW3suWtmOWcqOaWh+S7tu+8m+WmguaenOaVsOmHj+i2hei/hyA5OSDlsLHmiqXplJnpgIDlh7rvvJsK6L6T5Ye677ya5omT5Y2w5q+P5LiA5a+5IOaXp+WQjSAtPiDmlrDlkI0nJycKCmRlZiBkaWFnbm9zZShwcm9tcHQ6IHN0cikgLT4gZGljdDoKICAgIGNoZWNrcyA9IHsKICAgICAgICAnaGFzX2xhbmd1YWdlJzogJ1B5dGhvbicgaW4gcHJvbXB0LAogICAgICAgICdoYXNfaW5wdXQnOiAn5ZG95Luk6KGM5Y+C5pWwJyBpbiBwcm9tcHQgb3IgJ+i+k+WFpScgaW4gcHJvbXB0LAogICAgICAgICdoYXNfc2NvcGUnOiAnLnR4dCcgaW4gcHJvbXB0LAogICAgICAgICdoYXNfb3JkZXInOiAn5L+u5pS55pe26Ze0JyBpbiBwcm9tcHQgb3IgJ+WAkuW6jycgaW4gcHJvbXB0LAogICAgICAgICdoYXNfbGltaXQnOiAnOTknIGluIHByb21wdCBvciAn5LiN6KaG55uWJyBpbiBwcm9tcHQsCiAgICAgICAgJ2hhc19vdXRwdXQnOiAn5omT5Y2wJyBpbiBwcm9tcHQgb3IgJ+i+k+WHuicgaW4gcHJvbXB0LAogICAgfQogICAgc2NvcmUgPSBzdW0oY2hlY2tzLnZhbHVlcygpKSAqIDEwMCAvLyBsZW4oY2hlY2tzKQogICAgcmV0dXJuIHsnc2NvcmUnOiBzY29yZSwgJ2NoZWNrcyc6IGNoZWNrcywgJ21pc3NpbmcnOiBbayBmb3IgaywgdiBpbiBjaGVja3MuaXRlbXMoKSBpZiBub3Qgdl19CgpwcmludCgn5Lu75YqhOicsIFRBU0spCnByaW50KCkKZm9yIG5hbWUsIHByb21wdCBpbiBbKCfmqKHns4rmjIfku6QnLCBXUk9ORyksICgn56iN5aW95L2G5LuN5qih57OKJywgVkFHVUUpLCAoJ+WPr+aJp+ihjOaMh+S7pCcsIEdPT0QpXToKICAgIHIgPSBkaWFnbm9zZShwcm9tcHQpCiAgICBwcmludChmJ3tuYW1lOjEyc30gLT4g5Y+v6aqM6K+B5bqmIHtyWyJzY29yZSJdOjNkfSUgIOe8uuWksTogeyIsICIuam9pbihyWyJtaXNzaW5nIl0pIG9yICLml6AifScpCiAgICBwcmludChmJyAgIHsi4oiaIiBpZiByWyJzY29yZSJdID49IDgwIGVsc2UgIsOXIn0gQUkg5LiA5qyh5YGa5a+55qaC546HOiB7IumrmCIgaWYgclsic2NvcmUiXSA+PSA4MCBlbHNlICLkvY7vvIjpnIDopoHmnaXlm57ov73pl67vvIkifScpCg==" />

看到输出了吗？「请帮我重命名文件」得 0 分，「帮我写个重命名文件的脚本」还是 0 分，只有把语言、输入、范围、排序规则、上限、输出全部写清楚的第三条，才是 100 分。

**这就是使用 AI 工具的第一条真相：AI 不是读心术，它是一台「按描述生成」的机器。** 你给的描述里没有的信息，它不会凭空补对——它只会**猜**。而猜错的成本，由你承担。

::: tip 关键认知
这一段实验里最值得记住的不是分数，而是**缺失项列表**。每缺一项，AI 就多一次自由发挥的机会。所谓「用好 AI」，本质上就是**系统性地消灭这些自由发挥的空间**。
:::

## 2. AI 工具能做什么：把「打字」从瓶颈里拿掉

先说清楚它擅长什么，否则你会用错地方。

AI 编程工具真正擅长的，是**把你已经想清楚、但写起来费时的部分快速落地**：

| 任务类型 | AI 擅长程度 | 为什么 |
|---|---|---|
| 写样板代码（CRUD、参数解析、数据类） | 极高 | 模式固定，训练数据海量 |
| 把一种语言翻译成另一种 | 高 | 语法映射是机械工作 |
| 给已有代码写注释、写测试 | 高 | 理解局部意图即可 |
| 解释一段陌生代码在干什么 | 高 | 本质是归纳已有文本 |
| 设计一个从未见过的系统的架构 | 中低 | 缺上下文，容易套模板 |
| 判断一段代码在你的业务里是否正确 | 低 | 它不知道你的业务约束 |
| 估算性能、安全、合规风险 | 低 | 没有运行环境和真实数据 |

注意最后三行——**越靠近「判断」和「约束」，AI 越不可靠**。这不是模型不够聪明，而是这些信息根本不在对话里：你的业务规则、你的数据规模、你的部署环境，AI 一概不知。

所以更准确的说法是：**AI 擅长「生成」，不擅长「负责」。** 生成一段看起来对的代码是它强项；这段代码在你的场景里会不会出事，它是没有能力判断的，那个责任始终在你身上。

## 3. AI 工具不能做什么：三个真实的坑

### 3.1 它不知道「你没说的事」

那位文件夹事故的同学，指令里没有「不能删除文件」。AI 生成的脚本用了 `os.remove` 清理「多余」文件——从它的视角看，这是合理的整理逻辑。它不知道那些「多余」文件是你要留的。

::: warning 最危险的不是报错，是「看起来对」
AI 生成的代码往往语法正确、能跑、输出也像模像样。这种「表面可用」最危险，因为它会降低你的警惕。记住：**能跑 ≠ 正确，正确 ≠ 适合你的场景。**
:::

### 3.2 它会「幻觉」出不存在的 API

让 AI 用一个你不熟的库，它可能一本正经地写出 `library.do_the_thing()`——这个函数根本不存在。代码读起来非常顺畅，因为函数名和上下文太匹配了，你下意识就信了。

**怎么防**：任何你不认识的 API，先查官方文档或本地 `help()`，再决定要不要保留。不要因为「它说得挺像」就放过。

### 3.3 它不会替你运行代码

AI 可以在脑子里「模拟」一段代码会输出什么，但它模拟的结果经常错。尤其是涉及时间、随机、文件路径、编码、并发的代码——**这些都是运行时才确定的事实**。

这就是为什么本课的每一个实验都是「先跑再说」。**你要养成用运行结果纠正 AI 叙述的习惯**，而不是反过来。

## 4. 人机协作的三种模式

把 AI 当成一种工具太笼统了。更实用的做法是按**你与它的分工**分成三种模式：

```
模式 A：AI 当打字员（你主它辅）
  你想清楚 → AI 补全片段 → 你逐行审查 → 合并
  适合：你熟悉的小任务、赶时间、代码片段

模式 B：AI 当搭档（轮流主导）
  你描述目标 → AI 给草案 → 你指出问题 → AI 修订 → 循环
  适合：中等复杂度、需要多轮澄清的任务

模式 C：AI 当实习生（它主你审）
  你给完整需求 → AI 独立产出 → 你写测试验收 → 不合格打回
  适合：边界清晰、可机器验证的任务
```

| 模式 | 你的投入 | AI 的自主度 | 最大风险 | 什么时候用 |
|---|---|---|---|---|
| A 打字员 | 高 | 低 | 补全偏差 | 改一行、写个小函数 |
| B 搭档 | 中 | 中 | 来回跑偏 | 学新东西、需求模糊 |
| C 实习生 | 低（但要验收） | 高 | 验收不足 | 任务可测试、边界清晰 |

::: tip 选模式的诀窍
问自己一个问题：**「我能不能写出测试来判断它做得对不对？」**
能写 → 用模式 C，把力气花在验收上。
不能写 → 退回模式 B，先聊清楚再让它动手。
:::

新手最容易犯的错，是一上来就用模式 C（「帮我做个系统」），又不写测试，结果拿到一堆看似完整、实则处处是坑的代码。**模式不是越自动越好，是要与你的验收能力匹配。**

## 5. 怎么审查 AI 生成的代码：先跑实验

光说「要审查」没用。我们看第二个实验：把两段 AI 风格的代码，用同一套清单过一遍。

<CodeRunner label="实验 1-2：五分钟代码审查清单" encoded="true" code="aW1wb3J0IGRpcwoKZGVmIGh1bWFuX3Jldmlld19mYWN0b3JzKGNvZGU6IHN0cikgLT4gZGljdDoKICAgIHJldHVybiB7CiAgICAgICAgJ2FzdF9wYXJzZSc6ICdhc3QucGFyc2UnIGluIGNvZGUsCiAgICAgICAgJ3BhdGhfdmFsaWRhdGlvbic6ICdQYXRoJyBpbiBjb2RlIG9yICdpc19kaXInIGluIGNvZGUsCiAgICAgICAgJ2NvbGxpc2lvbl9ndWFyZCc6ICdleGlzdHMnIGluIGNvZGUsCiAgICAgICAgJ25vX2RlbGV0ZSc6ICd1bmxpbmsnIG5vdCBpbiBjb2RlIGFuZCAncm10cmVlJyBub3QgaW4gY29kZSwKICAgICAgICAnaGFzX3Rlc3QnOiAnYXNzZXJ0JyBpbiBjb2RlLAogICAgfQoKY2FuZGlkYXRlX2EgPSAnJycKaW1wb3J0IG9zCmZvciBmIGluIG9zLmxpc3RkaXIocGF0aCk6CiAgICBvcy5yZW5hbWUoZiwgbmV3X25hbWUpCicnJwoKY2FuZGlkYXRlX2IgPSAnJycKZnJvbSBwYXRobGliIGltcG9ydCBQYXRoCmltcG9ydCBhc3QKc3JjID0gUGF0aCgneC5weScpLnJlYWRfdGV4dCgpCmFzdC5wYXJzZShzcmMpCmFzc2VydCBQYXRoKCd4LnB5JykuZXhpc3RzKCkKJycnCgpwcmludCgnPT09IEFJIOeUn+aIkOS7o+eggeeahCA1IOmhueWuoeafpea4heWNlSA9PT0nKQpmb3IgbmFtZSwgY29kZSBpbiBbKCflgJnpgIkgQe+8iOeci+S8vOeugOa0ge+8iScsIGNhbmRpZGF0ZV9hKSwgKCflgJnpgIkgQu+8iOaciemYsuaKpO+8iScsIGNhbmRpZGF0ZV9iKV06CiAgICByID0gaHVtYW5fcmV2aWV3X2ZhY3RvcnMoY29kZSkKICAgIHByaW50KGYnXG57bmFtZX06JykKICAgIGZvciBrLCB2IGluIHIuaXRlbXMoKToKICAgICAgICBwcmludChmJyAgW3siUEFTUyIgaWYgdiBlbHNlICJGQUlMIn1dIHtrfScpCiAgICBwcmludCgnICDnu5Porro6JywgJ+WPr+S7peWQiOW5ticgaWYgYWxsKHIudmFsdWVzKCkpIGVsc2UgJ+W/hemhu+aJk+WbnuihpeWFhee6puadnycpCgpwcmludCgnXG49PT0g5Li65LuA5LmI5LiN6IO95Y+q55yL6L6T5Ye65a+55LiN5a+577ya5Y+N57yW6K+R55yL5pys6LSoID09PScpCmRlZiBhZGQoYSwgYik6CiAgICByZXR1cm4gYSArIGIKCmRpcy5kaXMoYWRkKQo=" />

候选 A 只有 1 项通过——它甚至没有检查 `path` 是否存在，直接 `os.listdir(path)` 会抛异常，更没有冲突检查。候选 B 全部通过。

这段代码把审查动作**具体化**成了五个可以问的问题。你不需要记住「审查代码」这句空话，只要每次问自己：

1. **语法能不能过？**（`ast.parse`）
2. **输入有没有校验？**（路径是不是目录、参数是不是合法）
3. **边界有没有防护？**（重名怎么办、空输入怎么办、超限怎么办）
4. **有没有不可逆操作？**（删除、覆盖、移动——出现这些必须加倍小心）
5. **有没有自测？**（哪怕只是几个 `assert`）

实验后半段还做了件有意思的事：用 `dis` 把一个最简单的 `add(a, b)` 反编译成字节码。为什么要放这个？因为**审查的终极目标是理解代码「实际会做什么」，而不是它「看起来要做什么」**。字节码是 Python 真正执行的指令，它不会撒谎。你不必每次都看字节码，但你要建立这种「追究到底层」的意识。

::: warning 审查不是挑错别字
很多人审查 AI 代码只看变量名好不好、注释全不全——这些是次要的。真正要盯的是：**输入校验、边界条件、副作用（删/改文件）、可回滚性**。顺序错了，代码再漂亮也危险。
:::

## 6. 建立你的第一条工作流

把上面的结论收拢成一条可执行的流程，这就是你从今天开始该用的习惯：

```
① 拆任务   把大需求切成 3~5 个能单独验证的小块
② 写指令   每块都写清：语言 / 输入 / 输出 / 约束 / 验收
③ 让 AI 生成  选对协作模式（能写测试就用 C）
④ 先跑再信   运行结果 > AI 的叙述
⑤ 五项审查   语法 / 输入 / 边界 / 副作用 / 自测
⑥ 留痕     把好指令和好代码存成模板，下次复用
```

这条流程里，**第 4 步和第 5 步是你不可替代的价值**。AI 越强，这两步越重要——因为生成变得廉价，判断变得昂贵。

还有一点容易被忽略：**第 6 步的「留痕」会复利**。你今天写清楚的一条指令，下周遇到类似任务时改两个词就能用；你今天总结的一条审查规则，下次能救你一次事故。AI 工具用得熟的人和不熟的人，差距往往不在「会不会问」，而在**有没有沉淀出自己的指令库和检查表**。

## 6. 一个失败案例的完整拆解

前面说了那么多原则，现在把它们用在一个具体事故上。这样你看到的就不是抽象的规则，而是一步步的推理链。

**背景**：一位同学让 AI "帮我清理下载文件夹，把重复的文件删掉"。AI 给出的脚本核心逻辑是：遍历目录，计算每个文件的哈希，哈希相同的保留最新的、删除其余的。

**这段代码的每一处看似合理，其实都是坑**：

```
坑 1：遍历范围没限定
  → AI 用了 Path.home() / 'Downloads'，但如果目录不存在呢？
  → 它没检查，直接迭代，抛 FileNotFoundError

坑 2："保留最新的"依赖修改时间
  → 用户从邮件下载的文件，mtime 可能是今天，内容却是一年前的
  → 结果删掉的可能是真正想留的那份

坑 3：删除操作不可逆
  → 用了 unlink()，没有回收站、没有备份、没有干跑
  → 一旦判断错，文件永久消失

坑 4：哈希相同的判断本身有陷阱
  → 两个不同文件可能内容相同但不是"重复"（比如同名不同版本的配置）
  → 业务上该不该删，AI 不知道
```

**如果用第 1 课的五步流程重构这个需求，应该变成什么样**：

1. **拆任务**：先只做"列出重复文件"，不做删除。确认列表正确后，再加删除功能。
2. **写指令**：明确"只扫描 Downloads 下直接包含的 PDF，不递归；按内容哈希分组；只打印分组结果，不删任何文件"。
3. **选模式**：这是可验证任务（能对照文件列表），可以用模式 C，但要求 AI 只产出报告。
4. **先跑再信**：在临时目录用假文件跑一遍，看输出是否正确。
5. **五项审查**：重点看"有没有不可逆操作"——这版没有删除，安全。

这个案例的教训不是"别让 AI 写删除代码"，而是：**把不可逆操作拆到最后一步，并且单独确认**。AI 生成删除代码并不可怕，可怕的是你没意识到那一步是不可逆的。

::: tip 一个通用的安全原则
任何涉及删除、覆盖、移动、发送（邮件/请求）的操作，都把它单独拆出来，要求 AI 先生成一个"计划"或"预览"，你确认后再执行。这不是不信任 AI，而是**所有工程系统都该有的确认门**——数据库有事务，Git 有 staged，部署有灰度，文件操作也该有干跑。
:::

## 7. 为什么"审查能力"比"提示词技巧"更值钱

课程练到后面，你会发现一个有趣的现象：两个同样使用 AI 的人，水平差距不在"谁更会写 prompt"，而在"谁更能看出输出哪里不对"。

原因很简单。提示词技巧是可以被工具吸收的——现在的 IDE 会自动帮你补全上下文、自动注入项目规则、自动把错误反馈给模型。但**判断输出是否正确**这件事，工具替不了你，因为它需要：

- 你的业务知识（这段代码在我们场景下意味着什么）
- 你的运行环境（这台机器有没有装这个库、编码是什么）
- 你的风险偏好（这个操作出错的代价有多大）

这些东西都不在对话里，只有你知道。

::: warning 警惕"提示词万能论"
市面上很多教程把"写好 prompt"包装成一种魔法，好像存在某种金句能让 AI 瞬间变聪明。实际上，prompt 的作用是把**你已经知道的信息**传给 AI。如果你自己都不知道要什么，再精妙的措辞也没用——AI 无法替你完成"想清楚"这一步。
:::

所以本节课程的顺序是刻意的：**先讲审查（第 1 课），再讲工具（第 2 课），再讲指令（第 3 课）**。如果你反过来，先学一堆提示词模板，你会陷入"背句式"的陷阱——模板能让你感觉专业，但不能让你在代码出错时发现问题。

## 8. 建立你的"AI 使用日志"

最后给一个容易被忽视的建议：**记录你与 AI 的失败交互**。不需要长篇大论，每次遇到一次"AI 做错了"，记三行：

```
日期：2026-xx-xx
指令：（当时写的是什么）
偏差：（它做成了什么，和期望差在哪）
根因：（缺了哪类信息 / 上下文混了什么 / 任务太大）
修正：（补了什么约束后解决）
```

这个日志的价值在于：你会发现自己的失败是**有模式的**。也许你总是忘写"输出契约"，也许你总在不经意间把旧对话带进新任务。找到自己的高频失误，针对性地在规则文件里加一条硬约束，比泛泛地"下次注意"有效得多。

这不是额外的负担——它其实就是第 1 课"六步工作流"里第 6 步"留痕"的具体形式。坚持两周，你会有一份完全属于自己的、比任何网上教程都贴合你的检查表。

## 9. 从"会用"到"用好"的三个判断标准

学到这里，你可能会问：怎么知道自己真的掌握了 AI 工具，而不是停留在"能问出东西"的层面？这里给出三个可以自测的判断标准。

**标准一：你能在拿到输出之前，大致预判 AI 会犯什么错。**

如果你看到一条"遍历目录并重命名"的需求，立刻想到"递归范围、覆盖冲突、不可逆操作"这三个风险点——说明你已经建立了风险直觉。这种直觉来自对 AI 弱点的理解，而不是对工具的熟练。反过来，如果你每次都是拿到代码之后才"咦，这里好像有问题"，说明审查还是被动的。

**标准二：你有一套稳定的、不依赖具体工具的流程。**

工具会换，模型会升级，但"拆任务 → 写规格 → 生成 → 运行 → 审查 → 留痕"这套流程是稳定的。如果你换一个 IDE、换一个模型，工作方法完全不变，说明你学到的是方法而不是按钮操作。这也是本课反复强调"范式比产品重要"的原因。

**标准三：你能清楚说出"哪些事我绝不交给 AI"。**

比如：涉及真实用户数据的删除、生产环境的部署、你没有测试手段的核心算法——这些事你可能让 AI 辅助，但最终决策和执行一定由人把控。能画出这条边界，说明你理解了"AI 擅长生成，不擅长负责"这句话的实际含义。

::: tip 自检小实验
现在合上屏幕，用一句话写下"我绝不交给 AI 的三件事"，并说明为什么。如果你写不出来，说明你对风险边界还没有形成判断——这是下一阶段最值得投入的方向。
:::

## 10. 一个贯穿全课的思维模型：生成与验证分离

如果把这门课压缩成一句话，那就是：**把生成和验证分开**。

```
生成端（AI 擅长）：
  根据描述，快速产出大量的文本 / 代码 / 方案
  特点：快、广、但不知道对错

验证端（人擅长）：
  根据运行环境、业务知识、风险偏好，判断产出是否可用
  特点：慢、窄、但能负责
```

所有具体技巧——结构化指令、上下文管理、审查清单、干跑模式、测试断言——本质上都是在**加强验证端**，或者**降低生成端的自由度**。

这个模型还能解释一个常见困惑："为什么 AI 有时候特别惊艳，有时候特别离谱？"因为生成端是概率性的：当你的描述恰好落在它训练数据的高频模式上，输出就惊艳；当你的需求偏离常规、或者信息不全，它就退化为猜测。**验证端的作用，就是把概率性的输出变成确定性的结果**——跑一次、测一遍、审一轮，不对就打回。

理解这一点，你就不会对 AI 抱有不切实际的期待，也不会因为一次失败就否定它的价值。它是一台强大的生成机器，配上一个可靠的验证流程，才是完整的生产力工具。缺了任何一半，都不成立。

## 7. 本课小结与自检

你现在应该能回答这些问题（答案就在上面的正文和实验里）：

1. 实验 1-1 里，三条指令的分数差异说明了什么？「缺失项」为什么比分数更重要？
2. AI 擅长什么、不擅长什么？为什么说它「擅长生成，不擅长负责」？
3. 三种协作模式分别是什么？选择模式时该问自己哪个问题？
4. 审查 AI 代码的五项检查是什么？为什么「能跑」不等于「正确」？
5. 六步工作流里，哪两步是人的不可替代价值？

::: details 点击看参考答案
1. 指令越具体，AI 自由发挥的空间越小，一次做对的概率越高；缺失项直接指出「哪里没说清」，是改进指令的抓手，而分数只是一个结果指标。
2. AI 擅长生成样板、翻译、解释、写测试；不擅长判断业务正确性、估算风险、知道你没说的约束。因为它只看到对话里的信息，没有你的业务上下文和运行环境，所以不能为结果负责。
3. A 打字员（你主它辅）、B 搭档（轮流主导）、C 实习生（它主你审）。选择时问：「我能不能写出测试判断它做得对不对？」能写用 C，不能写退回 B。
4. 语法能否通过、输入是否校验、边界是否防护、有无不可逆副作用、有无自测。能跑只说明语法和基本路径没问题，不覆盖边界与业务约束，所以不等价于正确。
5. 第 4 步「先跑再信」和第 5 步「五项审查」——它们依赖你的判断力、运行环境和业务知识，是 AI 无法替代的。
:::

## 8. 下一课提示

下一课我们进入 **工具选择与上下文管理**：Cursor、Claude Code、Copilot 到底差在哪？为什么同样的指令在不同工具里效果差很远？以及一个决定成败的概念——**上下文窗口是有限的预算**，你要学会像管钱一样管它。在那之前，建议你把今天实验 1-2 的五条审查规则抄到一个文件里，后面每一课都会用到。
