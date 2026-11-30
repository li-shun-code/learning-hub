# 阶段8 第1课 · 部署、微调与原理进阶

> 这是选学阶段，也是整条路线的「最后一公里」。前面你一直把模型当 API 调用，现在换个视角：如果 API 不够用——要私有化、要更低延迟、要懂你的业务——你该怎么办？
> 这一课回答三组问题：**怎么把模型跑起来**（部署、量化、KV Cache、压测）、**怎么让它更懂你**（SFT / LoRA / RLHF / DPO）、**它内部到底怎么算的**（Transformer、注意力、位置编码）。
> 还是先跑两个实验：一个是容量规划的计算器，一个是注意力的手算演示。跑完再讲原理，你会发现那些吓人的名词背后都是能算明白的账。

## 1. 诊断式开篇：为什么「跑个模型」会爆显存

先看一个真实困惑。你在云平台租了张 24GB 显存的卡，下载了一个 7B 参数的模型，心想「7B 参数用 fp16 存，大约 14GB，肯定够」。结果一跑，加载阶段就 OOM（显存溢出）。

**诊断问题**：显存去哪了？

提示：模型权重只是一部分，还有一块叫 **KV Cache** 的东西会随着对话长度和并发数增长。实验 8-1 就是帮你把这笔账算清楚的。

## 2. 先跑实验：容量计算与注意力手算

### 2.1 实验 8-1：参数量估算 + KV Cache 显存计算

<CodeRunner label="实验 8-1：参数量、KV Cache 与量化收益的容量规划模拟" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIi5a6e6aqMIDgtMe+8muWPguaVsOmHj+S8sOeulyArIEtWIENhY2hlIOaYvuWtmOiuoeeul++8iOmDqOe9suWuuemHj+inhOWIkuaooeaLn++8ieOAgiIiIgpkZWYgZm10X2diKHgpOgogICAgcmV0dXJuIGYne3g6LjJmfSBHQicKCmRlZiBwYXJhbXNfZnJvbV9jb25maWcobGF5ZXJzLCBoaWRkZW4sIGludGVybWVkaWF0ZSwgaGVhZHMsIHZvY2FiLCBoZWFkX2RpbT1Ob25lKToKICAgICIiIuaMieagh+WHhiBUcmFuc2Zvcm1lciDnu5PmnoTkvLDnrpflj4LmlbDph4/vvIjkuI3lkKsgZW1iZWRkaW5nIOWFseS6q+e7huiKgu+8ieOAgiIiIgogICAgaGQgPSBoZWFkX2RpbSBpZiBoZWFkX2RpbSBlbHNlIGhpZGRlbiAvLyBoZWFkcwogICAgYXR0biA9IGxheWVycyAqICg0ICogaGlkZGVuICogaGlkZGVuKQogICAgbWxwID0gbGF5ZXJzICogKDMgKiBoaWRkZW4gKiBpbnRlcm1lZGlhdGUpCiAgICBlbWJlZCA9IHZvY2FiICogaGlkZGVuCiAgICB0b3RhbCA9IGF0dG4gKyBtbHAgKyBlbWJlZAogICAgcmV0dXJuIHsnYXR0ZW50aW9uJzogYXR0biwgJ21scCc6IG1scCwgJ2VtYmVkZGluZyc6IGVtYmVkLCAndG90YWwnOiB0b3RhbH0KCmRlZiBrdl9jYWNoZV9ieXRlcyhsYXllcnMsIGhlYWRzLCBoZWFkX2RpbSwgc2VxX2xlbiwgYmF0Y2gsIHByZWNpc2lvbj0yKToKICAgICIiIktWIENhY2hlID0gMihL5ZKMVikgKiDlsYIgKiDlpLQgKiDlpLTnu7QgKiDluo/liJcgKiDmibnlpKflsI8gKiDmr4/lhYPntKDlrZfoioLjgIIiIiIKICAgIHJldHVybiAyICogbGF5ZXJzICogaGVhZHMgKiBoZWFkX2RpbSAqIHNlcV9sZW4gKiBiYXRjaCAqIHByZWNpc2lvbgoKZGVmIHJlcG9ydChuYW1lLCBjZmcsIHNlcV9sZW4sIGJhdGNoKToKICAgIHAgPSBwYXJhbXNfZnJvbV9jb25maWcoKipjZmcpCiAgICBwcmludChmJ1xuLS0tIHtuYW1lfSAtLS0nKQogICAgcHJpbnQoZiIgIOmFjee9rjogbGF5ZXJzPXtjZmdbJ2xheWVycyddfSBoaWRkZW49e2NmZ1snaGlkZGVuJ119ICIKICAgICAgICAgIGYiaGVhZHM9e2NmZ1snaGVhZHMnXX0gdm9jYWI9e2NmZ1sndm9jYWInXX0iKQogICAgcHJpbnQoZiIgIOazqOaEj+WKm+WPguaVsDoge3BbJ2F0dGVudGlvbiddLzFlOTouMmZ9QiIpCiAgICBwcmludChmIiAgTUxQIOWPguaVsCAgIDoge3BbJ21scCddLzFlOTouMmZ9QiIpCiAgICBwcmludChmIiAgRW1iZWRkaW5nICA6IHtwWydlbWJlZGRpbmcnXS8xZTk6LjJmfUIiKQogICAgcHJpbnQoZiIgIOaAu+WPguaVsOmHjyAgIDoge3BbJ3RvdGFsJ10vMWU5Oi4yZn1CIikKICAgIGhkID0gY2ZnWydoaWRkZW4nXSAvLyBjZmdbJ2hlYWRzJ10KICAgIGt2ID0ga3ZfY2FjaGVfYnl0ZXMoY2ZnWydsYXllcnMnXSwgY2ZnWydoZWFkcyddLCBoZCwgc2VxX2xlbiwgYmF0Y2gpCiAgICB3ZWlnaHRfZnAxNiA9IHBbJ3RvdGFsJ10gKiAyIC8gMWU5CiAgICB3ZWlnaHRfaW50OCA9IHBbJ3RvdGFsJ10gKiAxIC8gMWU5CiAgICBwcmludChmJyAgS1YgQ2FjaGUoIHNlcT17c2VxX2xlbn0sIGJhdGNoPXtiYXRjaH0sIGZwMTYgKToge2ZtdF9nYihrdi8xZTkpfScpCiAgICBwcmludChmJyAg5p2D6YeN5pi+5a2YIGZwMTY6IHtmbXRfZ2Iod2VpZ2h0X2ZwMTYpfSAgaW50ODoge2ZtdF9nYih3ZWlnaHRfaW50OCl9JykKICAgIHByaW50KGYnICDmgLvljaDnlKgoZnAxNuadg+mHjStLVik6IHtmbXRfZ2Iod2VpZ2h0X2ZwMTYgKyBrdi8xZTkpfScpCgppZiBfX25hbWVfXyA9PSAnX19tYWluX18nOgogICAgcHJpbnQoJz0nICogNjApCiAgICBwcmludCgn5a656YeP6KeE5YiS77ya5Y+C5pWw6YePICsgS1YgQ2FjaGUgKyDph4/ljJbmlLbnm4onKQogICAgcHJpbnQoJz0nICogNjApCiAgICBzbWFsbCA9IGRpY3QobGF5ZXJzPTEyLCBoaWRkZW49NzY4LCBpbnRlcm1lZGlhdGU9MzA3MiwgaGVhZHM9MTIsIHZvY2FiPTMyMDAwKQogICAgbGFyZ2UgPSBkaWN0KGxheWVycz0zMiwgaGlkZGVuPTQwOTYsIGludGVybWVkaWF0ZT0xMTAwOCwgaGVhZHM9MzIsIHZvY2FiPTMyMDAwKQogICAgcmVwb3J0KCflsI/mqKHlnosgfjExME0nLCBzbWFsbCwgc2VxX2xlbj0yMDQ4LCBiYXRjaD04KQogICAgcmVwb3J0KCflpKfmqKHlnosgfjdCJywgbGFyZ2UsIHNlcV9sZW49MjA0OCwgYmF0Y2g9OCkKICAgIHJlcG9ydCgn5aSn5qih5Z6LIH43QiDplb/kuIrkuIvmlocnLCBsYXJnZSwgc2VxX2xlbj04MTkyLCBiYXRjaD04KQogICAgcHJpbnQoJ1xu6KeC5a+f77ya5bqP5YiX6ZW/5bqm57+7IDQg5YCN77yMS1YgQ2FjaGUg5Lmf57+7IDQg5YCN77ybJwogICAgICAgICAgJ+mHj+WMluaKiuadg+mHjeaYvuWtmOWHj+WNiu+8jOS9huS4jeWHj+WwjyBLViBDYWNoZeOAgicpCg==" />

实验对比了三种情况：

| 模型 | 序列长度 | 总参数 | KV Cache | fp16 权重 | 总占用 |
|---|---|---|---|---|---|
| 小模型 ~110M | 2048 | 0.14B | 0.60 GB | 0.28 GB | 0.88 GB |
| 大模型 ~7B | 2048 | 6.61B | 8.59 GB | 13.21 GB | 21.80 GB |
| 大模型 ~7B 长上下文 | 8192 | 6.61B | 34.36 GB | 13.21 GB | 47.57 GB |

两段关键观察：

1. **序列长度翻 4 倍（2048 → 8192），KV Cache 也翻 4 倍**（8.59 → 34.36 GB）。长对话 + 高并发是显存杀手。
2. **int8 量化把权重显存减半**（13.21 → 6.61 GB），但**不影响 KV Cache**。所以只靠量化解决不了长上下文的显存问题。

实验里的 `params_from_config` 按标准 Transformer 估算参数量，`kv_cache_bytes` 用公式 `2 × 层数 × 头数 × 头维 × 序列长 × 批大小 × 精度字节`。记住这个公式，部署容量规划全靠它。

把公式再展开理解一遍。系数 2 是 K 和 V 各一份；层数、头数、头维描述的是「每个 token 在每层要存多少向量」；序列长和批大小描述的是「有多少个 token 要存」；最后的精度字节取决于用 fp16（2 字节）还是 int8（1 字节）。任何一项翻倍，KV Cache 就翻倍——这就是为什么长上下文、大并发、深模型都会吃显存。

实验里的参数估算还透露了另一个事实：7B 模型里 MLP 参数占了 4.33B，超过注意力的 2.15B。很多人以为 Transformer 全是注意力，其实**大部分参数在前馈网络（MLP）里**。这解释了为什么剪枝和量化常常对 MLP 下手——它是参数密度最高的地方。

::: warning 估算只是估算
实验的公式做了简化：没算 LayerNorm 的少量参数、没算 GQA（分组查询注意力）对 KV Cache 的大幅缩减、没算激活值占用的显存。GQA 尤其重要——很多新模型让多个查询头共享一组 K/V 头，能把 KV Cache 减少好几倍。所以实验的数字用于建立数量级直觉，真实容量要查模型配置或直接用框架提供的估算工具。
:::

::: tip 为什么 KV Cache 只和 K、V 有关
生成第 N 个 token 时，模型要利用前面所有 token 的注意力信息。如果不缓存，每生成一个新 token 都要把前面所有 token 的 Key/Value 重算一遍，浪费巨大。缓存下来就是 KV Cache——**用显存换速度**。代价就是上面的显存账。
:::

### 2.2 实验 8-2：手算缩放点积注意力与位置编码

<CodeRunner label="实验 8-2：缩放点积注意力矩阵与正弦位置编码直觉" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIiIi5a6e6aqMIDgtMu+8muazqOaEj+WKm+S4juS9jee9rue8lueggeebtOinieKAlOKAlOaJi+eul+e8qeaUvueCueenr+azqOaEj+WKm+efqemYteOAgiIiIgppbXBvcnQgbWF0aAoKZGVmIHNvZnRtYXgoeHMpOgogICAgbSA9IG1heCh4cykKICAgIGV4cHMgPSBbbWF0aC5leHAoeCAtIG0pIGZvciB4IGluIHhzXQogICAgcyA9IHN1bShleHBzKQogICAgcmV0dXJuIFtlIC8gcyBmb3IgZSBpbiBleHBzXQoKVE9LRU5TID0gWyfmiJEnLCAn54ixJywgJ+WtpicsICdBSSddClEgPSBbWzEsIDAsIDBdLCBbMCwgMSwgMF0sIFswLCAwLCAxXSwgWzEsIDEsIDBdXQpLID0gW1sxLCAwLCAwXSwgWzAsIDEsIDBdLCBbMSwgMSwgMF0sIFswLCAwLCAxXV0KZF9rID0gMwoKZGVmIGF0dGVudGlvbihRLCBLLCBtYXNrX2NhdXNhbD1GYWxzZSk6CiAgICBuID0gbGVuKFEpCiAgICBzY29yZXMgPSBbXQogICAgZm9yIGkgaW4gcmFuZ2Uobik6CiAgICAgICAgcm93ID0gW10KICAgICAgICBmb3IgaiBpbiByYW5nZShuKToKICAgICAgICAgICAgaWYgbWFza19jYXVzYWwgYW5kIGogPiBpOgogICAgICAgICAgICAgICAgcm93LmFwcGVuZChmbG9hdCgnLWluZicpKQogICAgICAgICAgICAgICAgY29udGludWUKICAgICAgICAgICAgZG90ID0gc3VtKGEgKiBiIGZvciBhLCBiIGluIHppcChRW2ldLCBLW2pdKSkKICAgICAgICAgICAgcm93LmFwcGVuZChkb3QgLyBtYXRoLnNxcnQoZF9rKSkKICAgICAgICBzY29yZXMuYXBwZW5kKHJvdykKICAgIHdlaWdodHMgPSBbc29mdG1heChyb3cpIGZvciByb3cgaW4gc2NvcmVzXQogICAgcmV0dXJuIHNjb3Jlcywgd2VpZ2h0cwoKZGVmIHNob3codGl0bGUsIHNjb3Jlcywgd2VpZ2h0cyk6CiAgICBwcmludChmJ1xue3RpdGxlfScpCiAgICBwcmludCgnICAnICsgJycuam9pbihmJ3t0Oj44fScgZm9yIHQgaW4gVE9LRU5TKSkKICAgIGZvciBpLCB0b2sgaW4gZW51bWVyYXRlKFRPS0VOUyk6CiAgICAgICAgY2VsbHMgPSAnJy5qb2luKGYne3c6PjguMmZ9JyBmb3IgdyBpbiB3ZWlnaHRzW2ldKQogICAgICAgIHByaW50KGYnICB7dG9rfXtjZWxsc30nKQoKaWYgX19uYW1lX18gPT0gJ19fbWFpbl9fJzoKICAgIHByaW50KCc9JyAqIDU4KQogICAgcHJpbnQoJ+e8qeaUvueCueenr+azqOaEj+WKm++8mnF1ZXJ5IOWvueavj+S4qiBrZXkg55qE55u45YWz5bqm5p2D6YeNJykKICAgIHByaW50KCc9JyAqIDU4KQogICAgcywgdyA9IGF0dGVudGlvbihRLCBLKQogICAgc2hvdygn5Y+M5ZCR5rOo5oSP5Yqb5p2D6YeN77yI5q+P5LiA6KGM5ZKM5Li6IDHvvIknLCBzLCB3KQogICAgczIsIHcyID0gYXR0ZW50aW9uKFEsIEssIG1hc2tfY2F1c2FsPVRydWUpCiAgICBzaG93KCflm6DmnpzmjqnnoIHlkI7vvIjkuI3og73nnIvmnKrmnaUgdG9rZW7vvIknLCBzMiwgdzIpCiAgICBwcmludCgnXG7nvKnmlL7lm6DlrZAgc3FydChkX2spPSUuMmbvvIzpmLLmraLngrnnp6/ov4flpKflr7zoh7Qgc29mdG1heCDppbHlkozjgIInICUgbWF0aC5zcXJ0KGRfaykpCgogICAgcHJpbnQoJ1xuJyArICc9JyAqIDU4KQogICAgcHJpbnQoJ+S9jee9rue8lueggeebtOinie+8mue7meavj+S4quS9jee9ruWKoOS4gOS4quato+W8puWQkemHjycpCiAgICBwcmludCgnPScgKiA1OCkKICAgIGZvciBwb3MgaW4gcmFuZ2UoNCk6CiAgICAgICAgdiA9IFtyb3VuZChtYXRoLnNpbihwb3MgLyAoMTAwMDAgKiogKDIgKiBpIC8gNCkpKSwgMykgZm9yIGkgaW4gcmFuZ2UoMildCiAgICAgICAgcHJpbnQoZicgIOS9jee9riB7cG9zfSAtPiDnvJbnoIHlkJHph48ge3Z9JykKICAgIHByaW50KCdcbuinguWvn++8muS4jeWQjOS9jee9ruWQkemHj+S4jeWQjO+8m+WboOaenOaOqeeggeiuqeesrCBpIOS4qiB0b2tlbiDlj6rkvp3otZbliY0gaSsxIOS4qiB0b2tlbuOAgicpCg==" />

实验用 4 个 token（我爱学 AI）、手工设的 Q/K 向量，算出了注意力权重矩阵。两个观察点：

1. **双向注意力**：每个 token 都能看到所有位置，权重每行和为 1。比如「学」对「AI」的权重最高（0.37）。
2. **因果掩码后**：第 i 行只有前 i+1 个位置有权重，后面的全变 0——因为生成第 i 个 token 时**不能看未来**。这就是 decoder-only 模型（GPT 类）的核心约束。

最后打印了正弦位置编码：不同位置得到不同向量，模型用它区分「我」在第 0 位还是第 100 位。

::: warning 这个实验是玩具规模
真实的注意力维度是几千，token 数是几千到几十万，Q/K/V 是学出来的矩阵而不是手写的。但**计算方式完全一样**：点积 → 除以 √d_k → softmax → 加权求和。看懂了这个 4×4 的矩阵，就看懂了注意力的骨架。
:::

## 3. 讲透原理（一）：部署

### 3.1 部署工具选型

| 工具 | 定位 | 适合场景 |
|---|---|---|
| Ollama | 本地一键跑模型 | 个人开发、离线演示、隐私敏感 |
| vLLM | 高性能推理服务 | 生产环境、高并发、需要 OpenAI 兼容 API |
| llama.cpp | C/C++ 推理，CPU 也能跑 | 边缘设备、资源受限 |
| TensorRT-LLM | NVIDIA 深度优化 | 追求极致延迟吞吐 |

**Ollama** 胜在简单：`ollama run llama3` 一条命令就能对话，适合把模型当本地工具用。**vLLM** 胜在吞吐：它的 PagedAttention 把 KV Cache 像操作系统分页一样管理，显存利用率远高于朴素实现，生产部署的推理服务基本绕不开它。

### 3.2 量化的本质

量化就是**用更少的比特表示权重**：

| 精度 | 每参数字节 | 7B 模型权重 | 特点 |
|---|---|---|---|
| fp16 / bf16 | 2 | ~14 GB | 精度高，显存大 |
| int8 | 1 | ~7 GB | 显存减半，精度略降 |
| int4 | 0.5 | ~3.5 GB | 显存再减半，精度有损失 |

实验 8-1 验证了 int8 的减半效果。量化之所以可行，是因为神经网络权重对精度不那么敏感——用近似值算，结果差别很小。QLoRA 更进一步，把**冻结的基础模型用 4bit 加载**，只训练少量额外参数，让单卡微调大模型成为可能。

::: warning 量化不是免费的
量化会带来精度损失，且不同模型/任务对损失的敏感度不同。上线前要在评测集上对比量化前后的指标，别只看显存降了就高兴。另外量化不减小 KV Cache（实验已验证），长上下文场景要单独考虑。
:::

### 3.3 KV Cache 与压测

实验 8-1 已经把 KV Cache 的账算明白了。这里补两个概念：

- **PagedAttention**（vLLM 的核心）：把 KV Cache 切成固定大小的「页」，按需分配，解决显存碎片和预分配浪费。
- **Continuous Batching**：请求不用等整批都生成完才处理下一个，新请求可以插入正在运行的批次，大幅提高 GPU 利用率。

压测要关注的指标：

| 指标 | 含义 | 关注点 |
|---|---|---|
| TTFT | 首 token 延迟 | 用户感知的「多久开始出字」 |
| TPOT | 每 token 输出时间 | 生成速度 |
| 吞吐 | tokens/秒 | 整体服务能力 |
| P95 延迟 | 95% 请求的延迟 | 长尾体验 |
| 并发数 | 同时处理的请求 | 容量规划依据 |

压测时务必覆盖**长上下文 + 高并发**组合——那是 KV Cache 最容易爆的场景。

怎么读压测结果？先看 TTFT 决定用户感知的「快不快」，再看 TPOT 决定生成过程顺不顺，最后看吞吐高并发下的总体产能。一个常见误区是只测单请求延迟——单请求快不代表服务好，真实流量是几十上百个请求同时在跑，GPU 利用率、显存碎片、批处理策略都会影响整体表现。压测工具（比如针对 OpenAI 兼容接口的各类 benchmark）应该支持可调的并发数和输入/输出长度，这样才能画出「并发数 vs 延迟 vs 吞吐」的曲线，找到服务的拐点。

拐点很重要：在并发到达某个值之前，吞吐随并发线性增长；超过之后延迟陡增、吞吐不再提升甚至下降。生产容量应该留在拐点之前的安全区，而不是压到极限。

::: tip 部署先问三个问题
上线前先问：一，模型规模和配置是什么（决定权重和 KV Cache 账）？二，典型请求的长度和并发是多少（决定显存峰值）？三，能接受多大延迟和多少成本（决定选量化到什么精度、用哪种框架）？这三个问题答清楚，选型和配置基本就定了，剩下的就是压测验证。
:::

## 4. 讲透原理（二）：微调

### 4.1 为什么需要微调

提示词能改变模型「怎么说」，但很难改变模型「懂什么」。当你要它掌握私有知识、输出特定格式、模仿特定语气时，微调更高效。四种路线：

| 方法 | 做什么 | 成本 | 适合 |
|---|---|---|---|
| SFT | 监督微调：用「指令-理想回答」数据训练 | 中 | 让模型学会任务格式和领域知识 |
| LoRA | 冻结原权重，只训练低秩增量矩阵 | 低 | 单卡微调、快速迭代多个版本 |
| RLHF | 人类反馈强化学习：训练奖励模型再优化策略 | 高 | 对齐人类偏好、提升帮助性与安全性 |
| DPO | 直接偏好优化：用「好回答/坏回答」对直接优化 | 中低 | RLHF 的简化替代，不需要单独奖励模型 |

### 4.2 SFT 的数据长什么样

```json
{"instruction": "把这句话翻译成英文", "input": "今天天气很好", "output": "The weather is nice today."}
```

关键不是数量而是**质量**：格式一致、答案准确、覆盖真实场景。垃圾数据会让模型学到垃圾习惯。数据准备往往占微调工作量的 70%。

具体有哪些坑？第一，**答案风格不统一**。同一类问题，有的回答写三段，有的写一句，模型会学得摇摆不定。第二，**数据泄漏**。评测集里的题混进了训练集，指标虚高，上线即翻车。第三，**标注错误**。看似正确的答案里有事实错误，模型会学得一本正经地胡说。第四，**分布单一**。只有简单题，遇到复杂提问就崩。

规避方法说起来朴素但有效：先定一份标注规范，让所有标注者按同一标准写；训练前做去重和冲突检测（同一问题出现不同答案的要人工复核）；严格切分训练/验证/测试集，评测集全程隔离；训练后先在验证集上看曲线，别直接拿测试集调参。微调不像调提示词那样能立刻看到结果，一次训练动辄几十分钟到几小时，**前期把数据做扎实，是唯一能省时间的地方**。

::: warning 微调会遗忘
当模型在单一任务数据上密集训练时，可能会退化其他能力——原本擅长的写作、推理变得生硬。这叫「灾难性遗忘」。缓解办法包括：混合通用数据一起训练、控制学习率和训练轮数、只用小秩的 LoRA 而不是全参数微调。这也是为什么微调后必须在综合评测集上回测，不能只看目标任务的分数。
:::

### 4.3 LoRA 为什么省资源

LoRA 的洞察：微调时权重的**变化量**是低秩的，可以用两个小矩阵相乘近似。原本要更新 `d×d` 个参数，现在只更新 `d×r + r×d` 个（r 远小于 d，比如 8 或 16）。

```text
原始: W (d×d)  ——  要训练 d² 个参数
LoRA: W + B·A   ——  W 冻结，只训 B(r×d) 和 A(d×r)
                     参数量从 d² 降到 2·d·r
```

训练完把 `B·A` 合并回 `W`，推理时没有任何额外开销。这就是为什么你能在一张消费级显卡上微调 7B 模型。

秩 r 是最关键的超参数。r 越小，可训练参数越少、越省显存，但表达能力也越有限；r 越大越接近全参数微调，成本和过拟合风险随之上升。常见起点是 8、16、32，先小后大逐步试。除了 r，还要关注 LoRA 加在哪些层上——通常加在注意力模块的 Q、V 投影上效果不错，但不同任务差异很大，没有放之四海皆准的配置。

QLoRA 在 LoRA 基础上又加了两项优化：把冻结的基础模型用 4bit 量化加载，大幅降低显存；用双量化进一步压缩量化元数据。两者结合，让 7B 甚至 13B 模型在单张消费卡上微调成为现实。代价是训练速度稍慢、实现更复杂，但对个人和小团队来说，这是目前最实用的微调路线。

::: tip 微调的迭代顺序
先跑通一个小规模实验（几百条数据、几百步训练）验证 pipeline 是通的，再逐步扩大数据量和训练轮数。别一上来就跑几十万条——如果数据格式有 bug 或者学习率设错，你会浪费几小时的算力才发现。小步快跑、快速验证，比一次性追求完美高效得多。
:::

::: tip 先 RAG / Prompt，再微调
微调是「最后手段」，不是第一反应。很多需求用好的提示词 + RAG 就能解决，而且迭代快、成本低。只有当「提示词调到头还是不稳定」「需要模型内化大量领域模式」时，才考虑微调。别把微调当知识库用——知识更新快的内容放 RAG，行为模式才适合微调。
:::

### 4.4 RLHF 与 DPO 的直觉

- **RLHF**：收集人类对多个回答的偏好 → 训练一个「奖励模型」给回答打分 → 用强化学习让生成模型学着拿高分。效果好但流程复杂、不稳定。
- **DPO**：跳过显式奖励模型，直接用偏好数据对（chosen / rejected）优化，数学上等价于某种隐式奖励。更简单、更稳定，现在很多开源模型采用。

两者的目标一致：**让模型输出更符合人类偏好**，而不只是「续写得像」。

## 5. 讲透原理（三）：Transformer 内部直觉

### 5.1 一句话理解注意力

注意力做的事：**每个 token 看看别的 token，决定该关注谁，然后把关注到的信息加权混进来**。实验 8-2 的矩阵就是「每个 token 对其他 token 的关注程度」。

公式（缩放点积注意力）：

```
Attention(Q, K, V) = softmax(Q · Kᵀ / √d_k) · V
```

拆开看：

| 步骤 | 直觉 | 对应实验代码 |
|---|---|---|
| Q · Kᵀ | 算「我在找什么」和「你是什么」的匹配度 | `dot / sqrt(d_k)` |
| / √d_k | 防止数值过大导致 softmax 饱和 | `math.sqrt(d_k)` |
| softmax | 把匹配度转成和为 1 的权重 | `softmax(row)` |
| · V | 按权重混合信息 | 实验里打印权重矩阵 |

**Q/K/V 的类比**：Q 是「我在找什么信息」，K 是「我这里有什么信息」的标签，V 是「我实际提供的内容」。先用 Q 和 K 算匹配，再用匹配度去取 V。

用一个生活化的例子把它串起来：你在图书馆找资料（Q=「我要找关于注意力的书」），书脊上的标题和分类编号是 K（每本书的「标签」），书里的内容是 V。你先扫一遍书脊判断哪些相关（Q·K），再按比例从相关书里吸取内容（加权求和 V）。实验 8-2 的矩阵就是这个「扫书脊」的结果——数值越大越相关。

「为什么要除以 √d_k」也值得说清。当向量维度 d_k 很大时，点积的数值会随之变大，softmax 在大数值区变得非常尖锐，梯度很小，训练不稳定。除以 √d_k 把数值拉回合适范围，这是让深层 Transformer 能稳定训练的关键细节之一。实验里 d_k=3 看不出差别，但在 d_k=128 的真实模型里这一步不可或缺。

### 5.2 多头注意力与位置编码

- **多头注意力**：不止一组 Q/K/V，而是多组并行。每个头关注不同角度（语法、语义、位置关系），最后拼接。就像多个读者同时读一句话，各看各的侧重点。
- **位置编码**：注意力本身不区分顺序（它是个「集合操作」），必须显式注入位置信息。实验 8-2 演示的正弦编码是一种经典做法；现在的主流模型更常用 RoPE（旋转位置编码）。
- **因果掩码**：decoder-only 模型用掩码把「未来」的注意力权重置 0，保证生成第 i 个 token 时只看得见前面——实验 8-2 已经演示了。

多头的意义再展开一点。一组注意力只能学一种「关联方式」，而语言里的关系是多重的：代词指代谁、动词和主语怎么配、相邻词怎么组合、长距离依赖怎么连。多头让模型在不同子空间里并行学这些关系，每个头有自己的 Q/K/V 变换，互不干扰。实验里用一个头手算很清爽，真实模型动辄几十个头，但每个头做的事情和实验里一模一样。

位置编码要补一句为什么正弦函数能表示位置。正弦波的不同频率组合起来，能给每个位置生成一个独一无二的向量，而且相邻位置的编码很接近、相距远的差别大——这正好符合我们对「位置」的直觉。RoPE 换了个思路：不把位置向量加起来，而是把 Q、K 按位置旋转一个角度，使得两个 token 的点积天然只包含它们的相对位置信息。无论哪种实现，目的都一样：**让模型知道谁先谁后、隔了多远**。

### 5.3 从输入到输出：一次前向的旅程

```text
输入文本 → 分词 → Token IDs
   → Embedding + 位置编码
   → [多层: 多头自注意力 + 前馈网络 + 残差 + LayerNorm] × N
   → 输出层的 logits
   → softmax → 下一个 token 的概率分布 → 采样/贪心
```

生成是逐个 token 重复这个过程。KV Cache 就是把中间层的 K/V 存下来，避免每生成一个 token 都从头重算——这正是实验 8-1 里那笔显存账的来源。

::: tip 因果掩码和 KV Cache 是同一件事的两面
因果掩码保证「不看未来」，所以历史 token 的 K/V 一旦算出来就不会变——可以安全缓存。如果模型能看到未来（双向注意力），历史表示会随新 token 改变，就没法缓存了。理解这层关系，你就明白为什么 decoder-only 架构既能自回归生成，又能高效用 KV Cache。
:::

## 6. 本课小结与自检

你现在应该能回答：

1. 7B 模型用 fp16 加载约需多大显存？为什么实际运行会 OOM？
2. KV Cache 的大小和哪些因素成正比？量化能减小它吗？
3. Ollama 和 vLLM 各适合什么场景？
4. SFT、LoRA、RLHF、DPO 各自解决什么问题？为什么建议先试 RAG/Prompt？
5. 注意力的 Q、K、V 分别是什么直觉？因果掩码和 KV Cache 有什么关系？

<details>
<summary>点击看参考答案</summary>

1. 约 14GB。因为除了权重还有 KV Cache、激活值、框架开销；长上下文和高并发会让 KV Cache 急剧增长（实验里 7B + 8192 序列占用 47.57GB）。
2. 和层数、头数、头维、序列长度、批大小、精度字节成正比。量化只减权重显存，不减 KV Cache。
3. Ollama 简单，适合本地开发、离线演示、隐私场景；vLLM 高吞吐，PagedAttention + Continuous Batching，适合生产推理服务。
4. SFT 学任务格式和领域知识；LoRA 低成本只训低秩增量；RLHF 用人类反馈对齐偏好；DPO 直接用偏好对优化，比 RLHF 更简单稳定。RAG/Prompt 迭代快、成本低，很多需求就够用，微调应作为最后手段。
5. Q 是「我在找什么」，K 是「我有什么」的标签，V 是实际内容。因果掩码让历史 K/V 不随新 token 变化，因此可以缓存成 KV Cache；两者共同支撑高效的自回归生成。

</details>

## 7. 全路线收尾

到这里，从环境搭建到 Agent、从评测安全到部署微调，整条路线就走完了。回头看，最重要的不是记住某个库的 API，而是建立了三个层次的心智模型：

1. **应用层**：把需求拆成可组合的能力（模型调用、RAG、工具、记忆、评测）。
2. **工程层**：把不确定性框进可管理的结构（状态机、置信区间、监控、安全边界）。
3. **原理层**：理解模型在算什么（注意力、缓存、量化、训练），从而知道它的能力边界在哪。

下一步最好的学习方式，是把前面各阶段的产出串成一个完整项目，然后拿它去解决一个你真正关心的问题。
