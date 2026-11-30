# 阶段5 第1课 · RAG 检索增强：让模型读懂你的文档

> 问模型公司差旅报销标准，它一本正经地编了一个数字——不是它笨，而是它根本没读过你的员工手册。
> RAG（检索增强生成）解决的就是这个问题：让模型先「翻书」，再「作答」。这一课我们从整体流程出发，跑通一个端到端的极简 RAG，再逐环节拆开讲。

## 1. 诊断式开篇：模型不知道你的文档

大模型有两个先天局限：

1. **知识截止**：训练数据有时间点，之后发生的事它不知道；
2. **私有盲区**：你公司的规章制度、产品手册、内部 wiki，模型从来没见过。

直接问它这些问题，它会怎么做？通常会**编一个看起来合理的答案**——这就是幻觉（hallucination）。对娱乐问答无所谓，对企业应用却是致命的。

两条解决路径：

| 路径 | 做法 | 优点 | 缺点 |
|---|---|---|---|
| 微调（Fine-tuning） | 把知识训练进模型参数 | 响应快、不依赖外挂 | 成本高、更新难、仍会编 |
| RAG | 外挂知识库，用时检索 | 知识可更新、答案可溯源 | 依赖检索质量、多一步延迟 |

对绝大多数「让模型读懂我的文档」的需求，RAG 是性价比最高的选择。

**诊断问题**：RAG 到底怎么把文档变成模型能用的知识？中间有哪些环节，哪个环节最容易掉链子？

## 2. 先跑实验：端到端极简 RAG

<CodeRunner label="实验 5-3：RAG 端到端流程模拟——从文档到带引用的答案" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KcHJpbnQoJz09PSDlrp7pqowgNS0z77yaUkFHIOerr+WIsOerr+a1geeoi+aooeaLn+KAlOKAlOS7juaWh+aho+WIsOW4puW8leeUqOeahOetlOahiCA9PT1cbicpCgppbXBvcnQgcmUKZnJvbSBjb2xsZWN0aW9ucyBpbXBvcnQgQ291bnRlcgppbXBvcnQgbWF0aAoKIyDmqKHmi5/nn6Xor4blupPvvJozIOevh+WIhueJh+aWh+ahowpLQiA9IHsKICAgICdkb2MxI3AwJzogJ+WFrOWPuOW3ruaXheaKpemUgOagh+WHhu+8muS4gOe6v+WfjuW4guS9j+Wuv+avj+aZmuS4iumZkCA1MDAg5YWD77yM5YW25LuW5Z+O5biCIDM1MCDlhYPjgIInLAogICAgJ2RvYzEjcDEnOiAn5Lqk6YCa6LS577ya6auY6ZOB5LqM562J5bqn5YWo6aKd5oql6ZSA77yM5LiA562J5bqn6ZyA5Li7566h5a6h5om544CC5py656Wo57uP5rWO6Iix5YWo6aKd5oql6ZSA44CCJywKICAgICdkb2MyI3AwJzogJ+aKpemUgOa1geeoi++8muWRmOW3peWcqOaciOacq+aPkOS6pOaKpemUgOWNle+8jOmZhOS4iuWPkeelqO+8jOmDqOmXqOe7j+eQhuWuoeaJueWQjui0ouWKoeaJk+asvuOAgicsCiAgICAnZG9jMiNwMSc6ICfmiZPmrL7lkajmnJ/vvJrlrqHmibnpgJrov4flkI4gNSDkuKrlt6XkvZzml6XlhoXliLDotKbjgIInLAogICAgJ2RvYzMjcDAnOiAn5bi46KeB6Zeu6aKY77ya5Y+R56Wo6YGX5aSx6ZyA5o+Q5L6b55S15a2Q54mI5oiW6K+05piO44CC57Sn5oCl5Ye65beu5Y+v5YWI6KGM5YCf5qy+44CCJywKfQoKZGVmIHRva2VuaXplKHRleHQpOgogICAgcmV0dXJuIFt3Lmxvd2VyKCkgZm9yIHcgaW4gcmUuZmluZGFsbChyJ1thLXpBLVowLTldK3xbXHU0ZTAwLVx1OWZmZl17Mn0nLCB0ZXh0KV0KCmRlZiBidWlsZF9pbmRleChrYik6CiAgICBkZnMgPSBDb3VudGVyKCkKICAgIHRvayA9IHt9CiAgICBmb3IgaywgdiBpbiBrYi5pdGVtcygpOgogICAgICAgIHRva1trXSA9IHRva2VuaXplKHYpCiAgICAgICAgZGZzLnVwZGF0ZShzZXQodG9rW2tdKSkKICAgIHJldHVybiB0b2ssIGRmcwoKVE9LLCBERlMgPSBidWlsZF9pbmRleChLQikKTiA9IGxlbihLQikKCmRlZiB2ZWModG9rZW5zKToKICAgIHRmID0gQ291bnRlcih0b2tlbnMpCiAgICByZXR1cm4ge3Q6ICgxICsgbWF0aC5sb2coYykpICogKG1hdGgubG9nKChOKzEpLyhERlMuZ2V0KHQsMCkrMSkpICsgMSkgZm9yIHQsIGMgaW4gdGYuaXRlbXMoKX0KCmRlZiBjb3MoYSwgYik6CiAgICBjb21tb24gPSBzZXQoYSkgJiBzZXQoYikKICAgIG51bSA9IHN1bShhW3RdKmJbdF0gZm9yIHQgaW4gY29tbW9uKQogICAgZGEgPSBtYXRoLnNxcnQoc3VtKHYqdiBmb3IgdiBpbiBhLnZhbHVlcygpKSkKICAgIGRiID0gbWF0aC5zcXJ0KHN1bSh2KnYgZm9yIHYgaW4gYi52YWx1ZXMoKSkpCiAgICByZXR1cm4gbnVtLyhkYSpkYikgaWYgZGEgYW5kIGRiIGVsc2UgMC4wCgojIFJBRyDkupTmraXmtYHnqIsKcXVlcnkgPSAn5LiA57q/5Z+O5biC5L2P5a6/5q+P5pma5pyA5aSa5oql5aSa5bCR77yfJwpwcmludChmJ+eUqOaIt+mXrumimDoge3F1ZXJ5fVxuJykKCnByaW50KCfmraXpqqQxIFvntKLlvJVdIOaWh+aho+W3suWIh+Wdl+W5tuW7uueriyBURi1JREYg5ZCR6YeP5bqTJykKcHJpbnQoZicgIOe0ouW8leWIhueJh+aVsDoge059JykKCnF2ID0gdmVjKHRva2VuaXplKHF1ZXJ5KSkKcmFua2VkID0gc29ydGVkKCgoY29zKHF2LCB2ZWModCkpLCBrKSBmb3IgaywgdCBpbiBUT0suaXRlbXMoKSksIHJldmVyc2U9VHJ1ZSkKdG9wMyA9IHJhbmtlZFs6M10KcHJpbnQoJ1xu5q2l6aqkMiBb5qOA57SiXSDlj6zlm57mnIDnm7jlhbPnmoQgMyDkuKrliIbniYcnKQpmb3Igc2NvcmUsIGsgaW4gdG9wMzoKICAgIHByaW50KGYnICB7c2NvcmU6LjRmfSAge2t9OiB7S0Jba11bOjM2XX0nKQoKY29udGV4dCA9ICdcbicuam9pbihmJ1t7a31dIHtLQltrXX0nIGZvciBfLCBrIGluIHRvcDMpCnByaW50KCdcbuatpemqpDMgW+WinuW8ul0g5ou86KOF5LiK5LiL5paH77yI5L6b5qih5Z6L6ZiF6K+777yJJykKcHJpbnQoJyAgJyArIGNvbnRleHRbOjE2MF0ucmVwbGFjZSgnXG4nLCAnXG4gICcpICsgJyAuLi4nKQoKIyDmqKHmi5/mqKHlnovln7rkuo7kuIrkuIvmlofkvZznrZTvvIjmqKHmnb/mir3lj5bnrZTmoYjvvIkKZGVmIG1vY2tfZ2VuZXJhdGUocSwgY3R4KToKICAgIGlmICfkvY/lrr8nIGluIGN0eCBhbmQgJ+S4gOe6v+WfjuW4gicgaW4gY3R4OgogICAgICAgIHJldHVybiAn5LiA57q/5Z+O5biC5L2P5a6/5q+P5pma5LiK6ZmQIDUwMCDlhYPjgIJb5p2l5rqQOiBkb2MxI3AwXScKICAgIHJldHVybiAn5qC55o2u6LWE5paZ5pyq5om+5Yiw5piO56Gu562U5qGI44CCJwoKYW5zd2VyID0gbW9ja19nZW5lcmF0ZShxdWVyeSwgY29udGV4dCkKcHJpbnQoJ1xu5q2l6aqkNCBb55Sf5oiQXSDmqKHlnovln7rkuo7kuIrkuIvmlofovpPlh7rnrZTmoYgnKQpwcmludChmJyAge2Fuc3dlcn0nKQoKcHJpbnQoJ1xu5q2l6aqkNSBb5rqv5rqQXSDnrZTmoYjmoIfms6jmnaXmupDliIbniYfvvIzlj6/ngrnlh7vlm57mn6Xljp/mlocnKQpyZWYgPSByZS5zZWFyY2gocidcW+adpea6kDogKFteXF1dKylcXScsIGFuc3dlcikKcHJpbnQoZicgIOW8leeUqOWIhueJhzoge3JlZi5ncm91cCgxKSBpZiByZWYgZWxzZSAi5pegIn0nKQpwcmludChmJyAg5Y6f5paHOiB7S0IuZ2V0KHJlZi5ncm91cCgxKSwgIk4vQSIpfScpCgpwcmludCgnXG49PT0g6KaB54K5ID09PScpCnByaW50KCdSQUcgPSDntKLlvJUg4oaSIOajgOe0oiDihpIg5aKe5by6IOKGkiDnlJ/miJAg4oaSIOa6r+a6kOOAguaooeWei+eahOefpeivhuadpeiHquWklumDqOaWh+aho++8jOiAjOmdnuWPguaVsOiusOW/huOAgicpCg==" />

实验完整地走了一遍 RAG 的五个步骤：

```
索引（切块+向量化） → 检索（召回相关块） → 增强（拼装上下文） → 生成（模型作答） → 溯源（标注来源）
```

关键观察：模型的答案「一线城市住宿每晚上限 500 元」其实来自 `doc1#p0`，但我们并没有把这个知识训练进模型——它是从检索到的上下文里读出来的。**这就是开卷考试与闭卷考试的区别**。

::: tip RAG 的核心公式
RAG = 检索（Retrieval）+ 增强（Augmentation）+ 生成（Generation）。检索负责「找资料」，增强负责「把资料塞进提示词」，生成负责「基于资料写答案」。三者缺一不可。
:::

## 3. 讲透原理：RAG 的整体架构

```
离线阶段（建库）                      在线阶段（问答）
┌────────────────────┐              ┌────────────────────┐
│ 原始文档            │              │ 用户问题            │
│   ↓ 清洗            │              │   ↓ 向量化          │
│ 干净文本            │              │ 查询向量            │
│   ↓ 切块            │              │   ↓ 相似度检索      │
│ 文本块 chunks       │              │ 候选块 top-K        │
│   ↓ Embedding       │              │   ↓ 重排序(可选)    │
│ 向量库 + 索引       │◄─────────────│ 精排后的 top-N      │
└────────────────────┘              │   ↓ 拼装提示词      │
                                    │ 上下文 + 问题        │
                                    │   ↓ LLM 生成        │
                                    │ 带引用的答案         │
                                    └────────────────────┘
```

离线阶段把文档「存进去」，在线阶段把答案「取出来」。两个阶段通过向量库连接。

### 3.1 离线阶段：文档入库

1. **文档清洗**：去掉页眉页脚、乱码、重复空白、无关广告；
2. **文本切块（Chunking）**：把长文档切成小块，便于精准检索；
3. **向量化（Embedding）**：用 Embedding 模型把每块文本转成一个向量；
4. **建索引**：把向量存进向量数据库，建立快速检索结构。

### 3.2 在线阶段：检索问答

1. **问题向量化**：用同一个 Embedding 模型把用户问题转成向量；
2. **相似度检索**：在向量库里找与问题向量最接近的文本块；
3. **重排序（Rerank）**：用更精细的模型对候选块重新排序；
4. **上下文拼装**：把 top-N 块拼进提示词，附上问题；
5. **生成与溯源**：模型基于上下文生成答案，并标注来源。

## 4. 文档清洗与切块策略

### 4.1 清洗：垃圾进，垃圾出

向量检索的质量上限由入库文档的质量决定。常见清洗动作：

| 噪声类型 | 处理办法 |
|---|---|
| 页眉页脚页码 | 正则匹配删除 |
| 多余空白/换行 | 合并为单个空格 |
| HTML 标签 | BeautifulSoup 等解析后取文本 |
| 重复内容 | 去重（PDF 转换常见重复段落） |
| 图片中的文字 | OCR 识别后并入文本 |

::: warning 别过度清洗
有些「噪声」其实是有用的结构信息。例如表格的标题行、列表的编号、章节标题，它们帮助模型理解上下文。清洗的目标是去噪声，不是把所有格式都抹平。
:::

### 4.2 切块：决定检索粒度

切块是 RAG 里最容易被低估、却最影响效果的环节。块太大，检索精度低、塞进提示词占空间；块太小，语义不完整、答案被切断。

常见切块策略：

| 策略 | 做法 | 优点 | 缺点 | 适用 |
|---|---|---|---|---|
| 固定长度 | 每 N 字符一块 | 简单 | 可能切断语义 | 格式统一的文档 |
| 按句子/段落 | 以句号为界 | 语义完整 | 块大小不均 | 普通文本 |
| 重叠窗口 | 相邻块重叠一段 | 避免边界丢失 | 有重复存储 | 最常用 |
| 按结构 | 按标题/章节切 | 保留结构 | 依赖文档格式 | Markdown/HTML |
| 语义切块 | 按语义相似度切 | 效果最好 | 实现复杂 | 高要求场景 |

实验 5-1 实现了带重叠的按句切块：

<CodeRunner label="实验 5-1：纯 Python 文本切块 + TF-IDF + 余弦相似度检索" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KcHJpbnQoJz09PSDlrp7pqowgNS0x77ya57qvIFB5dGhvbiDmlofmnKzliIflnZcgKyBURi1JREYgKyDkvZnlvKbnm7jkvLzluqbmo4DntKIgPT09XG4nKQoKaW1wb3J0IHJlCmZyb20gY29sbGVjdGlvbnMgaW1wb3J0IENvdW50ZXIKaW1wb3J0IG1hdGgKCiMg5qih5ouf5Y6f5aeL5paH5qGj77yI5ZCr6ISP5pWw5o2u77ya5aSa5L2Z56m655m944CB6aG155yJ6aG156CB44CB6YeN5aSN56ym5Y+377yJClJBVyA9ICcnJwogIOOAkOS6p+WTgeaJi+WGjMK356ysMemhteOAkSAg5ZCR6YeP5pWw5o2u5bqT5L2/55So5oyH5Y2XCiAgIOWQkemHj+aVsOaNruW6kyDnlKjkuo4g5a2Y5YKoIOmrmOe7tCDlkJHph48g77yM5pSv5oyBIOebuOS8vOW6piDmo4DntKIg44CCCgogIOOAkOS6p+WTgeaJi+WGjMK356ysMumhteOAkQogICDnm7jkvLzluqYg5qOA57SiIOW4uOeUqCDkvZnlvKbnm7jkvLzluqYg44CCUkFHIOezu+e7nyDlhYgg5qOA57SiIOWGjSDnlJ/miJAg44CCCiAgIOS9meW8puebuOS8vOW6piDorqHnrpcg5Lik5LiqIOWQkemHjyDnmoQg5aS56KeSIOOAggoKICDjgJDnrKwz6aG144CRIOmhteiEmu+8muWGhemDqOi1hOaWmQonJycgKiAxCgpkZWYgY2xlYW4odGV4dCk6CiAgICB0ZXh0ID0gcmUuc3ViKHIn44CQW17jgJFdKuesrFxkK+mhtVte44CRXSrjgJEnLCAnJywgdGV4dCkgICMg5Y676aG155yJCiAgICB0ZXh0ID0gcmUuc3ViKHIn6aG16ISaWzrvvJpdLionLCAnJywgdGV4dCkgICAgICAgICAgICAgICMg5Y676aG16ISaCiAgICB0ZXh0ID0gcmUuc3ViKHInXHMrJywgJyAnLCB0ZXh0KS5zdHJpcCgpICAgICAgICAgICAgICMg5ZCI5bm256m655m9CiAgICByZXR1cm4gdGV4dAoKQ0xFQU4gPSBjbGVhbihSQVcpCnByaW50KCctLS0g5riF5rSX5ZCO5paH5pysIC0tLScpCnByaW50KENMRUFOWzoxNjBdLCAnLi4uXG4nKQoKIyAtLS0tIDEuIOWIh+Wdl++8muaMieWPpeWtkOWIh++8jOW4pumHjeWPoO+8iG92ZXJsYXDvvIktLS0tCmRlZiBzcGxpdF9zZW50ZW5jZXModGV4dCk6CiAgICByZXR1cm4gW3Muc3RyaXAoKSBmb3IgcyBpbiByZS5zcGxpdChyJ1vjgILvvIHvvJ9cbl0nLCB0ZXh0KSBpZiBzLnN0cmlwKCldCgpkZWYgY2h1bmsodGV4dCwgc2l6ZT0yLCBvdmVybGFwPTEpOgogICAgc2VudHMgPSBzcGxpdF9zZW50ZW5jZXModGV4dCkKICAgIGNodW5rcyA9IFtdCiAgICBpID0gMAogICAgd2hpbGUgaSA8IGxlbihzZW50cyk6CiAgICAgICAgcGFydCA9IHNlbnRzW2k6aSArIHNpemVdCiAgICAgICAgY2h1bmtzLmFwcGVuZCgnICcuam9pbihwYXJ0KSkKICAgICAgICBpZiBpICsgc2l6ZSA+PSBsZW4oc2VudHMpOgogICAgICAgICAgICBicmVhawogICAgICAgIGkgKz0gc2l6ZSAtIG92ZXJsYXAKICAgIHJldHVybiBjaHVua3MKCkNIVU5LUyA9IGNodW5rKENMRUFOLCBzaXplPTIsIG92ZXJsYXA9MSkKcHJpbnQoJy0tLSDliIflnZfnu5PmnpzvvIhzaXplPTIsIG92ZXJsYXA9Me+8iS0tLScpCmZvciBpLCBjIGluIGVudW1lcmF0ZShDSFVOS1MpOgogICAgcHJpbnQoZicgIFt7aX1dIHtjfScpCnByaW50KCkKCiMgLS0tLSAyLiBURi1JREYg5ZCR6YeP5YyWIC0tLS0KZGVmIHRva2VuaXplKHRleHQpOgogICAgIyDkuK3mlofmjIkgMi1ncmFtIOWIh+WIhu+8jOiLseaWhy/mlbDlrZfmjInljZXor43vvJvnuq/moIflh4blupMKICAgIHRva2VucyA9IFtdCiAgICBmb3Igc2VnIGluIHJlLmZpbmRhbGwocidbXHU0ZTAwLVx1OWZmZl0rfFthLXpBLVowLTldKycsIHRleHQpOgogICAgICAgIGlmICdcdTRlMDAnIDw9IHNlZ1swXSA8PSAnXHU5ZmZmJzoKICAgICAgICAgICAgdG9rZW5zICs9IFtzZWdbaTppKzJdIGZvciBpIGluIHJhbmdlKGxlbihzZWcpLTEpXSBvciBbc2VnXQogICAgICAgIGVsc2U6CiAgICAgICAgICAgIHRva2Vucy5hcHBlbmQoc2VnLmxvd2VyKCkpCiAgICByZXR1cm4gdG9rZW5zCgpET0NTID0gW3Rva2VuaXplKGMpIGZvciBjIGluIENIVU5LU10KZGYgPSBDb3VudGVyKCkKZm9yIGQgaW4gRE9DUzoKICAgIGRmLnVwZGF0ZShzZXQoZCkpCk4gPSBsZW4oRE9DUykKCmRlZiB0ZmlkZih0b2tlbnMpOgogICAgdGYgPSBDb3VudGVyKHRva2VucykKICAgIHZlYyA9IHt9CiAgICBmb3IgdCwgY250IGluIHRmLml0ZW1zKCk6CiAgICAgICAgaWRmID0gbWF0aC5sb2coKE4gKyAxKSAvIChkZi5nZXQodCwgMCkgKyAxKSkgKyAxCiAgICAgICAgdmVjW3RdID0gKDEgKyBtYXRoLmxvZyhjbnQpKSAqIGlkZgogICAgcmV0dXJuIHZlYwoKVkVDcyA9IFt0ZmlkZihkKSBmb3IgZCBpbiBET0NTXQoKZGVmIGNvc2luZShhLCBiKToKICAgIGNvbW1vbiA9IHNldChhKSAmIHNldChiKQogICAgbnVtID0gc3VtKGFbdF0gKiBiW3RdIGZvciB0IGluIGNvbW1vbikKICAgIGRhID0gbWF0aC5zcXJ0KHN1bSh2KnYgZm9yIHYgaW4gYS52YWx1ZXMoKSkpCiAgICBkYiA9IG1hdGguc3FydChzdW0odip2IGZvciB2IGluIGIudmFsdWVzKCkpKQogICAgcmV0dXJuIG51bSAvIChkYSAqIGRiKSBpZiBkYSBhbmQgZGIgZWxzZSAwLjAKCiMgLS0tLSAzLiDmo4DntKIgLS0tLQpRVUVSWSA9ICfku4DkuYjmmK/kvZnlvKbnm7jkvLzluqYnCnF2ID0gdGZpZGYodG9rZW5pemUoUVVFUlkpKQpzY29yZXMgPSBbKGksIGNvc2luZShxdiwgdikpIGZvciBpLCB2IGluIGVudW1lcmF0ZShWRUNzKV0Kc2NvcmVzLnNvcnQoa2V5PWxhbWJkYSB4OiAteFsxXSkKcHJpbnQoZictLS0g5p+l6K+iOiB7UVVFUll9IC0tLScpCmZvciBpLCBzIGluIHNjb3JlczoKICAgIHByaW50KGYnICDnm7jkvLzluqY9e3M6LjRmfSAg5Z2XW3tpfV06IHtDSFVOS1NbaV1bOjUwXX0nKQoKcHJpbnQoKQpwcmludCgnPT09IOimgeeCuSA9PT0nKQpwcmludCgnMS4g5riF5rSX5Y675o6J6aG155yJ6aG16ISa5ZKM5aSa5L2Z56m655m977yM6YG/5YWN5Zmq5aOw6L+b5YWl5ZCR6YeP44CCJykKcHJpbnQoJzIuIOWIh+Wdl+eUqOmHjeWPoOeql+WPo++8jOmYsuatouivreS5ieiiq+WIh+aWreOAgicpCnByaW50KCczLiBURi1JREYgKyDkvZnlvKbnm7jkvLzluqbmmK/nkIbop6MgRW1iZWRkaW5nIOajgOe0oueahOacgOWwj+WPr+i/kOihjOaooeWei+OAgicpCg==" />

重叠（overlap）的作用是：如果一个关键信息正好跨越两个块的边界，重叠部分能保证它在某个块里是完整的。常用参数是块大小 300~800 字、重叠 10%~20%。

::: tip 切块大小怎么定
一个实用起点：块大小 ≈ 模型上下文窗口的 1/10，重叠 ≈ 块大小的 15%。然后用真实问题测试，根据召回效果调整。没有放之四海皆准的数字。
:::

## 5. Embedding：把文本变成向量

### 5.1 什么是 Embedding

Embedding（嵌入）是把文本映射成一个高维向量的技术。语义相近的文本，它们的向量在空间中也相近（比如余弦相似度高）。

```
"猫是一种宠物"  →  [0.12, -0.45, 0.88, ..., 0.33]  (如 768 维)
"猫咪喜欢玩球"  →  [0.15, -0.41, 0.85, ..., 0.30]  ← 与上面接近
"量子计算原理"  →  [-0.72, 0.33, 0.11, ..., -0.56] ← 与上面疏远
```

你不需要理解向量里每个数字的含义——那是模型学出来的。你只需要知道：**向量之间的距离代表语义相似度**。

### 5.2 为什么 Embedding 比关键词检索强

关键词检索（如 BM25）靠词面匹配：查询「汽车」找不到只写了「车辆」的文档。Embedding 靠语义匹配：它能理解「汽车」和「车辆」意思相近，即使字面上不重合。

反过来，Embedding 也有短板：对精确匹配（产品型号、错误码、人名）不如关键词检索。所以实践中常用**混合检索**（下一课详述）。

::: tip 实验里的「伪 Embedding」
实验 5-1 用 TF-IDF 向量模拟 Embedding。真实的 Embedding 是神经网络生成的稠密向量，语义能力远强于 TF-IDF。但两者的检索流程完全一致：文本→向量→余弦相似度→排序。理解流程比记住模型名字更重要。
:::

## 6. 检索、重排序与评估

### 6.1 向量检索的流程

1. 把查询转成向量（用与文档相同的 Embedding 模型）；
2. 计算查询向量与所有文档向量的余弦相似度；
3. 按相似度降序排列，取 top-K；
4. 把 top-K 对应的原文块取出，作为上下文。

向量数据库（如 FAISS、Milvus、Chroma）就是为第 2、3 步做加速的——当文档量达到百万级，暴力计算每次查询的相似度太慢，需要近似最近邻（ANN）算法建索引。

### 6.2 重排序：召回之后精排

Embedding 检索追求「快」和「召回广」，但精度有限。重排序（Rerank）用更精细（也更慢）的模型，对 top-K 候选重新打分，把最相关的排到最前面。这就是经典的「召回 + 精排」两段式架构：

```
全库文档 → [Embedding 粗排] → top-20 候选 → [Rerank 精排] → top-3 → 提示词
  慢但全           快而粗                  慢但准        少而精
```

### 6.3 引用溯源：让答案可核查

RAG 的答案是「基于上下文生成的」，用户有权知道依据是什么。做法：

- 给每个文本块唯一 ID（如 `doc1#p0`）；
- 拼装上下文时带上 ID；
- 在提示词里要求「每个结论后标注来源 ID」；
- 前端把 ID 渲染成可点击的引用链接。

实验 5-3 的输出 `[来源: doc1#p0]` 就是最简形式。溯源不仅增加可信度，还便于排查「答错了是哪一步的问题」。

### 6.4 评估指标：你怎么知道 RAG 好不好

| 指标 | 含义 | 关注环节 |
|---|---|---|
| Recall@K | 前 K 条召回中命中相关文档的比例 | 检索 |
| Precision@K | 前 K 条中相关文档的比例 | 检索 |
| MRR | 第一个相关结果排名倒数的均值 | 排序 |
| NDCG | 考虑相关度分级和位置的排序质量 | 排序 |
| Faithfulness | 答案是否忠实于检索到的上下文 | 生成 |
| Answer Relevancy | 答案是否切题 | 生成 |

评估要分环节：先评估检索（有没有找对文档），再评估生成（有没有用好文档）。如果答案错了但检索对了，问题在生成；如果检索就错了，优化生成没用。


### 6.5 一个完整 RAG 系统的组件清单

把前面的知识落到工程上，一个生产级 RAG 系统通常包含这些组件。理解每个组件的职责，才能在项目里做正确的技术选型：

| 组件 | 职责 | 常见选型 | 关键考量 |
|---|---|---|---|
| 文档加载器 | 读取 PDF/Word/HTML/Markdown | PyMuPDF、python-docx、BeautifulSoup | 保留结构信息，处理扫描件需 OCR |
| 清洗器 | 去噪、规范化 | 正则、自定义规则 | 别过度清洗丢掉标题与表格结构 |
| 切块器 | 长文本切小块 | 递归字符切分、语义切分 | 块大小与重叠需按数据调 |
| Embedding 模型 | 文本转向量 | BGE、OpenAI embeddings、E5 | 中文场景选中文优化的模型 |
| 向量库 | 存储与检索向量 | FAISS、Milvus、Chroma、Qdrant | 数据量小用本地库，大用分布式 |
| 检索器 | 相似度搜索 + 过滤 | 向量检索 + BM25 混合 | 元数据过滤、混合策略 |
| Reranker | 候选精排 | BGE-reranker、Cohere rerank | 延迟预算、候选数 |
| 提示词组装器 | 拼上下文 + 问题 |  Jinja2 模板 | 引用编号、上下文长度上限 |
| LLM | 生成答案 | 任意主流模型 | 强调「依据上下文回答」 |
| 评估模块 | 检索与生成质量监控 | RAGAS、自定义指标 | 建立标注集，持续回归 |

对于学习阶段，你完全可以用纯 Python 字典当「向量库」、用 TF-IDF 当「Embedding」把流程跑通（实验 5-3 就是这么做的）。等理解了数据流，再替换成生产组件，你会清楚每个组件在链路里的位置，而不是被框架牵着走。

### 6.6 RAG 的常见变体

基础 RAG 之上，业界发展出不少变体，了解它们能帮你判断什么时候该升级架构：

- **Self-RAG**：模型自己判断「要不要检索」「检索结果有没有用」「答案是否忠实」，通过特殊 token 做自我反思。适合对答案可靠性要求高的场景；
- **Corrective RAG（CRAG）**：对检索结果先做相关性评估，低质量的触发改写查询或换源检索，避免「垃圾上下文进提示词」；
- **HyDE**：先用模型生成一个「假答案」，再用假答案去检索（假设答案与原文档语义更接近），提升召回；
- **Graph RAG**：把文档抽成知识图谱，检索时沿图结构扩展上下文，适合多跳推理和全局性问题；
- **Agentic RAG**：把检索当成 Agent 可调用的工具，模型自主决定检索几次、检索什么，适合复杂多步问题。

::: warning 不要一上来就追新
这些变体解决的是特定问题。如果你的基础 RAG 准确率只有 60%，大概率是切块、Embedding 模型或检索策略没做好，升级到 Graph RAG 也救不了。**先把基线做扎实，用评估数据驱动迭代**，这是工程的基本纪律。
:::

### 6.7 从实验到项目：下一步做什么

实验 5-3 是一个「玩具级」但完整的 RAG。把它升级成真实项目，可以按这个顺序推进：

1. **替换 Embedding**：用 `sentence-transformers` 的 `BAAI/bge-small-zh` 等中文模型替换 TF-IDF，语义匹配能力会有质的提升；
2. **替换向量库**：用 Chroma 或 FAISS 持久化向量，支持增量更新文档；
3. **加切块策略**：按标题层级切 Markdown、按段落切 PDF，带 15% 重叠；
4. **加混合检索**：一路向量检索 + 一路 BM25，用 RRF 融合；
5. **加 Rerank**：对 top-20 候选做精排，取 top-3 进提示词；
6. **建评估集**：标注 30~50 条问题与相关文档，每次改动都跑一次回归；
7. **加溯源前端**：把答案里的 `[来源: doc1#p0]` 渲染成可点击链接，点击展开原文。

每做一步都跑评估集，记录指标变化。这样你能清楚知道每个组件带来了多少提升，而不是「感觉好像好一点了」。


### 6.8 RAG 与长上下文模型的取舍

有人会问：现在模型上下文窗口动辄 128K、甚至 1M token，把整本文档塞进去不就行了，还要 RAG 吗？

这个问题值得认真回答。长上下文模型确实改变了游戏规则，但没有取代 RAG：

| 维度 | 长上下文全塞 | RAG 检索 |
|---|---|---|
| 成本 | 每次调用都付全部文档的钱 | 只付相关块的钱 |
| 延迟 | 长输入处理慢 | 检索快，输入短 |
| 准确性 | 关键信息可能被「中间迷失」 | 精准定位相关段落 |
| 知识更新 | 需重新组装提示词 | 更新向量库即可 |
| 权限控制 | 难做细粒度过滤 | 检索时可按需过滤 |
| 溯源 | 需模型自己标位置 | 天然带文档 ID |

实证研究显示，即使在长上下文模型上，相关信息位于中部时模型仍容易忽略。RAG 的价值不只是「省 token」，更是「帮模型聚焦」。

**务实的结论**：两者不是二选一。短文档（几页以内）直接塞进长上下文，简单有效；大规模知识库（几百上千页）必须用 RAG。很多系统 hybrid 使用——先用 RAG 检索出相关块，再把几十 K 的相关内容交给长上下文模型，兼顾精度与全局视角。

### 6.9 从演示到生产：工程清单

把玩具 RAG 升级成生产系统，除了技术组件，还有一批工程问题要处理：

- **增量更新**：文档改了一个字，要不要重新向量化整库？好的设计按块 hash 判断，只更新变化的块；
- **版本一致性**：Embedding 模型换版本后，旧向量与新向量不在同一空间，必须全量重建索引；
- **缓存**：热门问题的检索结果和生成答案可以缓存，降低延迟与成本；
- **监控告警**：跟踪平均检索分数、空召回率、用户点踩率，指标异常时告警；
- **降级路径**：向量库挂了怎么办？至少要有基于关键词的兜底检索；
- **合规审计**：记录每次问答检索了哪些文档，满足数据合规要求。

::: warning 别忘了「检索不到」的处理
用户问了一个知识库里根本没有的问题，RAG 系统最诚实的回答是「根据现有资料无法回答」。提示词里必须明确写这条规则，否则模型会拿检索到的半相关文档硬编一个答案。这比直接说不知道更有害。
:::

## 7. 本课小结与自检

你现在应该能回答：

1. RAG 解决模型的哪两个先天局限？相比微调，它的优势是什么？
2. RAG 的五个步骤是什么？离线阶段和在线阶段各做什么？
3. 常见的切块策略有哪些？为什么要用重叠窗口？
4. Embedding 与关键词检索各有什么优劣？为什么语义相近的文本向量也相近？
5. 为什么要做重排序？「召回 + 精排」的两段式架构解决什么问题？
6. 引用溯源怎么做？评估 RAG 为什么要分检索和生成两个环节？

<details>
<summary>点击看参考答案</summary>

1. 知识截止（不知道训练后发生的事）和私有盲区（不知道你的内部文档）。相比微调，RAG 知识可随时更新、答案可溯源、成本低，不需要重新训练模型。
2. 索引（清洗/切块/向量化/建库）、检索（问题向量化+相似度匹配）、增强（拼装上下文）、生成（模型作答）、溯源（标注来源）。离线阶段把文档存进向量库；在线阶段把问题转成向量检索并生成答案。
3. 固定长度、按句/段切、重叠窗口、按结构切、语义切块。重叠保证跨边界的关键信息在某个块里完整，避免被切断导致检索不到。
4. Embedding 靠语义匹配，能理解同义/近义（汽车≈车辆），但对精确匹配（型号、错误码）弱；关键词检索相反。Embedding 模型训练时让语义相近的文本在向量空间中靠近，所以向量距离反映语义相似度。
5. Embedding 检索追求快和召回广但精度有限；Rerank 用更精细的模型对少量候选精排，把最相关的放前面。两段式兼顾「全库覆盖」与「精确定位」，避免在整库上跑慢模型。
6. 给每块唯一 ID，拼上下文时带上，要求模型标注来源，前端渲染成可点击引用。检索和生成是独立环节，分开评估才能定位问题所在：检索错就优化检索，生成错就优化提示词/模型。

</details>

## 8. 下一课提示

这一课我们建立了 RAG 的整体框架。下一课深入两个核心技术点：Embedding 向量到底怎么算相似度、向量检索与混合检索怎么实现、重排序怎么设计。你会用纯 Python 把「切块 → TF-IDF 向量 → 余弦相似度 → 重排」亲手实现一遍。
