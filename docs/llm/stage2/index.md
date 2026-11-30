# 阶段2 第1课 · 大模型基础认知：Token、上下文与能力边界

> 你有没有遇到过这样的场景：同一个问题换个说法，模型就答不上来了；或者它一本正经地给出一个根本不存在的函数名、一条查不到出处的事实。这不是模型「坏了」，而是你还没看清它的边界。这一课不谈参数量、不谈训练细节，而是从两个可运行的小实验出发，把「模型到底看到了什么」这件事讲清楚。

## 1. 诊断式开篇：模型真的「懂」你说的每个字吗？

阶段 1 我们已经把环境搭好了。现在假设你写下第一行提示词：

```
请解释什么是 Python 的装饰器。
```

在你看来，这是一句中文；但在模型看来，**它从来没见过「字符」这种东西**。模型看到的只是一串整数——每个整数对应词表里的一个 token。它不知道「装饰器」三个字长什么样，只知道在这串数字的上下文里，下一个最可能出现的数字是哪一个。

**诊断问题**：如果模型只看到数字，那为什么「我们」和「我」「们」分开输入，效果可能不一样？为什么一段话换个词，回答质量就下降？为什么它能流畅地写出一段看起来很专业的引文，却经不起查证？

先别急着背概念。我们跑两个实验：第一个看文本怎么被切成 token，第二个跟着一次推理走完全程。

## 2. 先跑实验：把文本切成 token，看看 BPE 在做什么

<CodeRunner label="实验 2-1：从字符到 token —— 迷你分词器与 BPE 合并思想" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMi0x77ya5LuO5a2X56ym5YiwIHRva2VuIOKAlOKAlCDkuIDkuKrov7fkvaDliIbor43lmajvvIznkIbop6MgQlBFIOWQiOW5tuaAneaDswpWT0NBQiA9IHsKICAgICc8dW5rPic6IDAsICc8cGFkPic6IDEsCiAgICAn5oiRJzogMTAsICfku6wnOiAxMSwgJ+eIsSc6IDEyLCAn5a2mJzogMTMsICfkuaAnOiAxNCwgJ+Wkpyc6IDE1LCAn5qihJzogMTYsICflnosnOiAxNywKICAgICflrabkuaAnOiAyMCwgJ+Wkp+aooeWeiyc6IDIxLCAn5oiR5LusJzogMjIsCiAgICAnSGVsbG8nOiAzMCwgJyB3b3JsZCc6IDMxLCAnISc6IDMyLCAnSGVsbG8gd29ybGQnOiAzMywKfQoKZGVmIHRva2VuaXplX2dyZWVkeSh0ZXh0KToKICAgICIiIuacgOmVv+WMuemFjeS8mOWFiO+8muS7juW3puWIsOWPs+aJvuivjeihqOmHjOiDveWMuemFjeeahOacgOmVv+eJh+autSIiIgogICAgdG9rZW5zID0gW10KICAgIGkgPSAwCiAgICB3aGlsZSBpIDwgbGVuKHRleHQpOgogICAgICAgIG1hdGNoZWQgPSBOb25lCiAgICAgICAgZm9yIGVuZCBpbiByYW5nZShsZW4odGV4dCksIGksIC0xKToKICAgICAgICAgICAgcGllY2UgPSB0ZXh0W2k6ZW5kXQogICAgICAgICAgICBpZiBwaWVjZSBpbiBWT0NBQjoKICAgICAgICAgICAgICAgIG1hdGNoZWQgPSBwaWVjZQogICAgICAgICAgICAgICAgYnJlYWsKICAgICAgICBpZiBtYXRjaGVkOgogICAgICAgICAgICB0b2tlbnMuYXBwZW5kKG1hdGNoZWQpCiAgICAgICAgICAgIGkgKz0gbGVuKG1hdGNoZWQpCiAgICAgICAgZWxzZToKICAgICAgICAgICAgdG9rZW5zLmFwcGVuZCgnPHVuaz4nKQogICAgICAgICAgICBpICs9IDEKICAgIHJldHVybiB0b2tlbnMKCnByaW50KCc9PT0g6K+N6KGo6YeM55qE4oCc5ZCI5bm26K+N4oCdIHZzIOWNleWtl+espiA9PT0nKQpmb3IgcyBpbiBbJ+aIkeS7rOWtpuS5oOWkp+aooeWeiycsICdIZWxsbyB3b3JsZCEnLCAn5aSn5qih5Z6L5a2m5LmgJ106CiAgICB0b2tzID0gdG9rZW5pemVfZ3JlZWR5KHMpCiAgICBpZHMgPSBbVk9DQUIuZ2V0KHQsIDApIGZvciB0IGluIHRva3NdCiAgICBwcmludChmJ+WOn+aWhzoge3N9JykKICAgIHByaW50KGYnICB0b2tlbiDmlbA6IHtsZW4odG9rcyl9ICDluo/liJc6IHt0b2tzfScpCiAgICBwcmludChmJyAgdG9rZW4gaWQ6IHtpZHN9JykKICAgIHByaW50KGYnICDov5jljp86IHsiIi5qb2luKHRva3MpLnJlcGxhY2UoIjx1bms+IiwgIj8iKX0nKQogICAgcHJpbnQoKQoKcHJpbnQoJz09PSDmqKHmi58gQlBF77ya57uf6K6h55u46YK75a2X56ym5a+577yM5ZCI5bm25pyA6auY6aKR55qE5LiA5a+5ID09PScpCmNvcnB1cyA9IFsn5oiR5Lus5a2m5Lmg5aSn5qih5Z6LJywgJ+Wkp+aooeWeiycsICflpKfmqKHlnovlrabkuaAnXQpwYWlycyA9IHt9CmZvciBzIGluIGNvcnB1czoKICAgIGNoYXJzID0gbGlzdChzKQogICAgZm9yIGEsIGIgaW4gemlwKGNoYXJzLCBjaGFyc1sxOl0pOgogICAgICAgIHBhaXJzWyhhLCBiKV0gPSBwYWlycy5nZXQoKGEsIGIpLCAwKSArIDEKcHJpbnQoJ+ebuOmCu+Wtl+espuWvuemikeeOhzonLCBkaWN0KHBhaXJzKSkKYmVzdCA9IG1heChwYWlycywga2V5PXBhaXJzLmdldCkKbWVyZ2VkID0gJycuam9pbihiZXN0KQpwcmludChmJ+acgOmrmOmikSBwYWlyOiB7YmVzdH0gLT4g5ZCI5bm25Li65pawIHRva2VuICJ7bWVyZ2VkfSInKQpmb3IgcyBpbiBjb3JwdXM6CiAgICBwcmludChmJyAge3N9ICAtPiAge3MucmVwbGFjZShtZXJnZWQsICJbIiArIG1lcmdlZCArICJdIil9JykK" />

跑完你会看到三组对比：

| 输入文本 | token 数 | 切分结果 | 直觉上的「字数」 |
|---|---|---|---|
| 我们学习大模型 | 3 | 我们 / 学习 / 大模型 | 7 个字符 |
| Hello world! | 2 | Hello world / ! | 12 个字符 |
| 大模型学习 | 2 | 大模型 / 学习 | 5 个字符 |

**关键发现**：字数和 token 数不是一回事。实验里的词表预先放入了「我们」「学习」「大模型」「Hello world」这些**合并词**，所以分词器用「最长匹配优先」把它们整块切出来。第二部分模拟了 BPE 的核心动作：统计相邻字符对的出现频率，把最高频的一对（这里是「大」「模」）合并成一个新 token。

::: tip BPE 用什么眼光看世界
BPE（Byte-Pair Encoding，字节对编码）的训练过程可以概括成一句话：**从最小单元开始，反复把最常挨在一起的两个单元合并成一个新单元**。它不关心「这个词在字典里是什么意思」，只关心「哪两个片段总是一起出现」。所以高频组合（如 `ing`、`tion`、常见的中文词组）会变成单个 token，低频组合只能拆成多个 token。这解释了为什么同一段内容换个写法，token 数可能差好几倍——也解释了为什么模型对某些「常见说法」理解得更稳。
:::

::: warning 别用 len(text) 估算 token
实验里的计数器是教学用的简化版。真实模型的分词器要复杂得多：英文里 `Hello` 和 ` hello`（带前导空格）可能是两个不同 token；中文一个字通常对应 1 个左右 token，但标点、数字、代码符号的规律又不一样。**任何依赖 token 数的地方（计费、上下文预算、截断）都应该用对应模型官方的分词器去数**，不要用字符数硬估。
:::

## 3. 再跑实验：跟着一次推理走完全程

<CodeRunner label="实验 2-2：一次推理的输入输出链路" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyDlrp7pqowgMi0z77ya5LiA5qyh5o6o55CG55qE5a6M5pW05peF56iL77yI6L6T5YWl5paH5pysIC0+IHRva2VuIC0+IOaooeWeiyAtPiB0b2tlbiAtPiDovpPlh7rmlofmnKzvvIkKVk9DQUIgPSB7CiAgICAnPHBhZD4nOiAwLCAnPGJvcz4nOiAxLCAnPGVvcz4nOiAyLAogICAgJ+S9oCc6IDMsICflpb0nOiA0LCAn77yMJzogNSwgJ+aIkSc6IDYsICfmmK8nOiA3LCAn5YqpJzogOCwgJ+aJiyc6IDksICfjgIInOiAxMCwgJ0FJJzogMTEsCn0KSUQyVE9LID0ge3Y6IGsgZm9yIGssIHYgaW4gVk9DQUIuaXRlbXMoKX0KCmRlZiBlbmNvZGUodGV4dCk6CiAgICBpZHMgPSBbXQogICAgaSA9IDAKICAgIHdoaWxlIGkgPCBsZW4odGV4dCk6CiAgICAgICAgZm9yIGVuZCBpbiByYW5nZShsZW4odGV4dCksIGksIC0xKToKICAgICAgICAgICAgcGllY2UgPSB0ZXh0W2k6ZW5kXQogICAgICAgICAgICBpZiBwaWVjZSBpbiBWT0NBQjoKICAgICAgICAgICAgICAgIGlkcy5hcHBlbmQoVk9DQUJbcGllY2VdKQogICAgICAgICAgICAgICAgaSA9IGVuZAogICAgICAgICAgICAgICAgYnJlYWsKICAgICAgICBlbHNlOgogICAgICAgICAgICBpICs9IDEKICAgIHJldHVybiBpZHMKCmRlZiBkZWNvZGUoaWRzKToKICAgIHJldHVybiAnJy5qb2luKElEMlRPSy5nZXQoaSwgJz8nKSBmb3IgaSBpbiBpZHMgaWYgaSBub3QgaW4gKDEsIDIpKQoKZGVmIGZha2VfbW9kZWwocHJvbXB0X2lkcywgbWF4X25ldz04KToKICAgICMg546p5YW35qih5Z6L77ya6KeE5YiZ5byP5Zue5aSN4oCc5oiR5piv5Yqp5omL44CC4oCd77yM5ryU56S66L6T5Ye65ZCM5qC35pivIHRva2VuIOW6j+WIlwogICAgcmVwbHkgPSBbNiwgNywgOCwgOSwgMTBdCiAgICByZXR1cm4gcmVwbHlbOm1heF9uZXddCgpwcm9tcHQgPSAn5L2g5aW977yMQUknCnBpZHMgPSBlbmNvZGUocHJvbXB0KQpwcmludCgn5q2l6aqkMSDovpPlhaXmlofmnKwgICAgICAgIDonLCBwcm9tcHQpCnByaW50KCfmraXpqqQyIOe8lueggSB0b2tlbiBpZCAgIDonLCBwaWRzLCAn5YWxJywgbGVuKHBpZHMpLCAn5LiqIHRva2VuJykKcHJpbnQoJ+atpemqpDMg5Yqg54m55q6KIHRva2VuICAgIDonLCBbMV0gKyBwaWRzICsgWzJdKQpyaWRzID0gZmFrZV9tb2RlbChwaWRzKQpwcmludCgn5q2l6aqkNCDovpPlh7ogdG9rZW4gaWQgICA6JywgcmlkcykKcHJpbnQoJ+atpemqpDUg6Kej56CB6L6T5Ye65paH5pysICAgIDonLCBkZWNvZGUocmlkcykpCnByaW50KCfmraXpqqQ2IOacrOasoeaOqOeQhiB0b2tlbiDotKbmnKw6JykKcHJpbnQoZicgICDovpPlhaUge2xlbihwaWRzKX0gKyDovpPlh7oge2xlbihyaWRzKX0gPSDlkIjorqEge2xlbihwaWRzKSArIGxlbihyaWRzKX0gdG9rZW4nKQo=" />

实验把一次推理拆成了 6 步，这是你理解后续所有 API 参数的地基：

```
 你的文本              模型内部                    返回给你的文本
 "你好，AI"
     │
     ▼  ① 编码（tokenizer）
 [你, 好, ，, AI]  →  [3, 4, 5, 11]
     │
     ▼  ② 加特殊 token（边界标记）
 [ bos, 3, 4, 5, 11, eos ]
     │
     ▼  ③ 模型推理：根据前面的 token 预测下一个 token
 [6, 7, 8, 9, 10]  ← 每次只吐一个，循环直到结束条件
     │
     ▼  ④ 解码（detokenizer）
 "我是助手。"
     │
     ▼  ⑤ 计费与预算
 输入 4 token + 输出 5 token = 合计 9 token
```

几个容易被忽略的事实：

1. **模型不会「一次性吐出整段话」**。它每次只预测下一个 token，把新 token 拼回输入，再预测下一个。你看到的「流」就是这个循环的副产品（阶段 3 第 2 课会专门讲 SSE）。
2. **输入和输出都算钱**。实验末尾的「token 账本」在真实 API 里对应 `usage.prompt_tokens` / `usage.completion_tokens`。
3. **结束不是因为模型「说完了」**，而是遇到结束标记、达到 `max_tokens`，或触发了停止条件。这直接引出能力边界的话题。

## 4. 讲透原理：token、上下文与能力边界

### 4.1 为什么 token 是应用开发者的一等公民

新手常把 token 当成「内部实现细节」，但作为应用开发者，它直接决定三件事：

| 关注点 | 受 token 影响的具体表现 | 开发动作 |
|---|---|---|
| 成本 | API 按输入/输出 token 分别计价 | 精简 system prompt、避免重复粘贴历史 |
| 容量 | 模型有固定的上下文窗口（context window） | 长对话要截断或摘要（下一课详讲） |
| 效果 | 冷门写法被切成更多碎片，语义更稀疏 | 用模型「熟悉」的表述，关键术语保持一致 |

一句话记住：**token 是模型世界的「字节」，而你是这个世界的物流管理员**。

### 4.2 上下文窗口：模型的「桌面大小」

上下文窗口指模型一次能「同时看到」的 token 上限。可以把它想象成一张办公桌：

```
┌────────────────── 桌面（上下文窗口） ──────────────────┐
│ system 指令  │ 历史对话... │ 当前问题 │ 预留给输出的空间 │
└────────────────────────────────────────────────────────┘
        ↑ 塞得越满，留给回答的空间越小；超出就装不下
```

注意两点：

- 窗口里装的是**输入 + 输出的总和**。你把 8000 token 的历史塞进去，模型最多只能再写剩余额度的回答。
- 「支持 128K 上下文」不等于「128K 之内都记得清楚」。上下文越长，中间部分被注意力「稀释」的现象越明显，这就是常说的「中间丢失」（lost in the middle）。重要信息尽量放在开头或结尾。

### 4.3 幻觉与能力边界：它为什么会「一本正经地胡说」

模型的训练目标是「预测下一个最可能的 token」，而不是「说真话」。当它在训练数据里见过大量某种句式的文本，它就能流畅地生成这种句式——哪怕内容需要查证。这就是幻觉（hallucination）的根源：**流畅度不等于正确度**。

| 现象 | 背后原因 | 应对策略 |
|---|---|---|
| 编造不存在的 API / 书名 | 形似真物的 token 序列概率高 | 要求给出处；用工具/RAG 提供事实依据 |
| 对训练截止后的新事件一问三不知 | 知识来自训练数据快照 | 明确告知时间边界，接入检索 |
| 算术、计数、逻辑推理出错 | token 预测不擅长精确符号运算 | 交给代码执行（function calling） |
| 换个说法就答不上来 | 不同 token 序列落入不同分布 | 保持术语一致，少用生僻改写 |

::: warning 别把「回答自信」当「回答正确」
模型没有内置的「不确定感」指示灯。一段话写得越顺、越详细，越容易让人放松警惕。生产环境里凡是涉及事实、数字、引用的输出，都要有外部校验手段（检索、规则、函数调用或人工复核），不能只靠模型自报。
:::

### 4.4 一次推理的输入输出链路：开发者能插手的四个位置

把实验 2-2 的链路再放大一层，你会看到应用代码能在四个位置施加影响：

1. **编码前**：怎么写 prompt、怎么组织 messages（阶段 3 第 1 课）。
2. **编码后**：是否超窗、要不要截断/压缩（下一课）。
3. **解码时**：temperature、top_p、max_tokens 等采样参数（下一课）。
4. **解码后**：结果校验、格式化、重试（阶段 3）。

这也正是整个课程的设计顺序：**先理解模型看到什么（阶段 2），再学会怎么跟它对话（阶段 3）**。

## 5. 从实验到实战：建立正确的工作心态

- **把模型当成「概率式文本补全器」**，而不是数据库或计算器。凡是需要精确性的事，想办法让它调用工具。
- **给每个 prompt 做 token 预算**：上线前用真实分词器量一遍，别凭感觉。
- **对输出保持验证习惯**：模型的话是「草稿」，你的代码才是「审核员」。

::: tip 记住这组对照
字符是给人看的，token 是给模型看的；上下文窗口是桌面的大小，采样参数是说话的风格；流畅是它的本能，正确是你的责任。
:::

## 5.5 分词器在现实中长什么样：byte-level BPE 与多语言效率

实验 2-1 用的是教学词表，真实分词器要处理的事情复杂得多。现代主流模型普遍采用 **byte-level BPE**：它不直接以 Unicode 字符为起点，而是先把文本编码成 UTF-8 字节，再在字节序列上做合并。这样做有一个巨大好处——**任何文字都能被表示**，不会出现「这个字符词表里没有」的情况。

```
                    byte-level BPE 的视角
  "你好🌍"
     │ UTF-8 编码
     ▼
 [E4 BD A0] [E5 A5 BD] [F0 9F 8C 8D]
     │ 字节对合并（反复合并最高频的相邻字节）
     ▼
 [你] [好] [🌍 的字节片段...]
     │ 映射到词表 id
     ▼
 [token_id_1, token_id_2, token_id_3, ...]
```

这解释了很多让人困惑的现象：

| 现象 | 分词器的视角 | 对你的影响 |
|---|---|---|
| 同一个英文词，前面有没有空格，token 不同 | `Hello` 和 ` Hello` 是两个不同的起始字节串 | prompt 里一个空格的差别可能改变输出 |
| 一个 emoji 占好几个 token | emoji 的 UTF-8 字节多，且训练中出现频率低 | 计费和窗口预算都要留余量 |
| 中文有时比英文更「省 token」 | 高频汉字/词组已被合并成单 token | 不等于「中文一定便宜」，要看具体模型 |
| 代码里的缩进、括号切分很碎 | 符号在训练语料中分布特殊 | 长代码 prompt 的 token 数常常超预期 |

::: tip 把分词器当成「有偏见的压缩器」
BPE 本质上是一种**面向训练语料优化的压缩字典**：常见片段压成 1 个 token，罕见片段拆成好几个。所谓「模型擅长某种语言/某种写法」，很大程度是因为那种写法在训练语料里高频，因而被压得更紧凑、语义更集中。你写 prompt 时保持术语一致、少用生僻改写，本质上是在**顺着分词器的压缩偏好走**。
:::

### 5.5.1 为什么「换个说法」会掉效果

你可能遇到过：同一道题，用 A 表述模型答得很好，换成同义的 B 表述就变差。除了语义本身的微妙差别，还有一个分词层面的原因：

- A 表述里的关键术语恰好是高频合并词 → 一个 token，语义完整。
- B 表述里的同一个概念被拆成 3 个 token → 语义分散在更多位置上，模型需要在更多 token 之间建立关联。

这不是说要「讨好分词器」，而是提醒你：**在提示词里反复变更关键术语的写法是有代价的**。定义好一个术语后，全文保持一致，比追求文采更重要。

## 5.6 预填充与解码：为什么「首字慢、后面快」

如果你用过流式 API，会注意到一个明显现象：按下回车后要等一小会儿才蹦出第一个字，之后字就接连不断地出来。这不是网络问题，而是推理分两个阶段：

```
阶段 ① Prefill（预填充）              阶段 ② Decode（解码）
把整段输入一次性并行计算           逐个生成输出 token
┌───────────────────────┐          ┌───┐ ┌───┐ ┌───┐
│ 所有输入 token 同时算  │          │tok│→│tok│→│tok│→...
│ 耗时 ∝ 输入长度        │          │每次只算一个新 token
└───────────────────────┘          │耗时 ∝ 输出长度
         │                          │靠 KV 缓存避免重算历史
         ▼                          ▼
   第一个 token 出现  ─────────→   后续 token 快速流出
```

**KV 缓存**是关键：解码时模型不需要把前面所有 token 重新算一遍，而是把之前算过的中间结果缓存下来，每次只算新 token 与历史的关联。代价是这份缓存会占用显存，且大小随上下文长度增长——这也是长上下文请求更贵、更慢的原因之一。

| 阶段 | 耗时主要受什么影响 | 你能优化什么 |
|---|---|---|
| Prefill | 输入 token 数 | 精简 system prompt、删掉冗余历史 |
| Decode | 输出 token 数 | 设置合理 `max_tokens`、避免啰嗦的输出格式要求 |
| KV 缓存 | 上下文总长度 | 控制会话历史长度，及时裁剪或摘要 |

::: warning 「上下文很长」是双刃剑
把整本手册塞进 prompt 看似能「让模型知道一切」，但代价是：Prefill 时间变长、KV 缓存吃显存、费用上升，而且中间部分的信息容易被稀释（下一课会讲「中间丢失」）。**给模型的信息越多，不等于它用得越好**。先想清楚「它到底需要什么」，再决定塞多少。
:::

## 5.7 能力边界的四层地图

把模型的能力拆成四层，能帮你判断什么任务该交给它、什么任务必须外挂工具：

```
┌─────────────────────────────────────────────┐
│ 第 4 层：工具与行动                          │
│   查数据库、调 API、执行代码 —— 需要外部系统   │  ← 模型自己做不到
├─────────────────────────────────────────────┤
│ 第 3 层：推理与组合                          │
│   归纳、改写、按格式组织、简单逻辑推导         │  ← 模型的主场
├─────────────────────────────────────────────┤
│ 第 2 层：知识回忆                            │
│   训练数据里的事实、术语、常见流程             │  ← 有截止日期，会记错
├─────────────────────────────────────────────┤
│ 第 1 层：语言生成                            │
│   续写流畅文本、模仿句式、保持语气             │  ← 最稳，但「像」不等于「对」
└─────────────────────────────────────────────┘
```

- **第 1 层几乎不会失手**：让它把一段话改得更正式，它做得很好。
- **第 2 层要打问号**：问它某家公司去年的营收，它可能给出一个很像的数字，但那是「统计上像」而不是「查到的」。
- **第 3 层要拆步骤**：让模型一步到位做复杂推理容易出错，拆成「先列要点→再逐条核对→最后总结」会稳得多。
- **第 4 层必须外挂**：模型没有手，发邮件、下单、查实时数据都要靠 function calling 或检索（阶段 3 第 1 课）。

::: tip 一句话判断任务归属
问自己：「这件事需要**实时/精确/有副作用**吗？」只要有一个答案是「是」，就不要指望模型单独完成——给它工具，或者让代码接手。模型擅长的是第 1、3 层的语言与组织工作。
:::

## 6. 本课小结与自检

你现在应该能回答：

1. 为什么说模型「看不到字符，只看得到 token id」？实验 2-1 里最长匹配和 BPE 合并分别做了什么？
2. 一次推理的输入输出链路有哪几步？为什么输出是一个 token 一个 token 生成的？
3. token 数为什么会影响成本、容量和效果？能用 `len(text)` 代替吗？
4. 上下文窗口里为什么要「预留输出空间」？「支持很长上下文」为什么不等于「全都记得清楚」？
5. 幻觉的根源是什么？面对模型编造的 API 或事实，有哪些应对手段？

<details>
<summary>点击看参考答案</summary>

1. 文本先经 tokenizer 映射成词表里的 token id，模型处理的是整数序列。实验里最长匹配用「先找词表中最长的片段」完成切分；BPE 模拟则统计相邻片段频率，把最高频的一对合并成新 token，从而让常见组合变成单个 token。
2. 链路：文本 → 编码为 token id → 加特殊标记 → 模型逐个预测下一个 token → 解码为文本，并统计输入输出 token。模型每次只预测一个 token，再把它接到序列末尾重复，因此输出天然是逐 token 的。
3. 成本按输入输出 token 分别计、窗口按 token 计、冷门写法切成更多碎片影响语义密度。字符数不等于 token 数（分词规则因模型和语言而异），必须用官方分词器计数。
4. 窗口容量是输入与输出共享的，输入占满就没空间生成回答；长上下文中部信息会被注意力稀释，重要内容应放在首尾。
5. 训练目标是预测高概率 token，而非保证事实正确，所以流畅输出可能不实。应对：要求出处、接入检索/RAG、把精确计算交给函数调用、对关键字段做规则校验或人工复核。

</details>

## 7. 下一课提示

第 2 课《Token 与上下文窗口：从输入到输出的完整旅程》会沿着今天这条链路继续深入：用实验看 temperature 和 top_p 怎么改写「下一个 token」的概率分布，再用一个滑动窗口实验学会在有限上下文里管理多轮对话——这是你写出稳定对话应用的关键一步。
