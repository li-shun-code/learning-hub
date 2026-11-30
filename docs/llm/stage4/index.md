# 阶段4 第1课 · 提示词工程：从"能跑"到"稳定"

> 同一个需求，有人写一句话模型就懂了，有人写了三页模型还是乱答。差别往往不在模型，而在提示词。
> 这一课我们不谈玄学，先用实验看清「一句话提示词」和「结构化提示词」的差距，再逐层拆开提示词的结构、Few-shot 与思维链，最后建立一套可复用的工程方法。

## 1. 诊断式开篇：你的提示词为什么不稳定

很多人在模型应用开发初期都经历过类似的困惑：

- 在本地调试时回答得好好的，一换用户输入就开始胡说；
- 想让模型输出 JSON，它却偶尔多写一句「好的，这是结果：」；
- 同一段提示词，今天输出格式 A，明天输出格式 B；
- 提示词越改越长，效果反而越来越差。

这些现象的根因通常不是「模型不行」，而是**提示词本身的不确定性**。一句「帮我处理一下」包含了太多隐含假设：模型不知道自己扮演什么角色、输出给谁看、用什么格式、边界在哪里。模型只能猜，猜对了是运气，猜错了是常态。

**诊断问题**：一条提示词到底有哪些成分在决定输出质量？我们能不能像写函数签名一样，把输入输出契约写清楚？

先跑实验，用同一批邮件对比两种提示词的效果。

## 2. 先跑实验：一句话提示词 vs 结构化提示词

<CodeRunner label="实验 4-1：同一个需求，两种提示词，两种结果" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IGpzb24KCnByaW50KCc9PT0g5a6e6aqMIDQtMe+8muWQjOS4gOS4qumcgOaxgu+8jOS4pOenjeaPkOekuuivje+8jOS4pOenjee7k+aenCA9PT1cbicpCgpUQVNLID0gJ+aKiueUqOaIt+eahOWUruWQjumCruS7tuWIhuexu++8jOW5tue7meWHuuS8mOWFiOe6pycKCmJhZF9wcm9tcHQgPSAn5biu5oiR5aSE55CG6L+Z5bCB6YKu5Lu277yae2VtYWlsfScKCmdvb2RfcHJvbXB0ID0gJycnIyDop5LoibIK5L2g5piv5LiA5ZCN55S15ZWG5ZSu5ZCO5bel5Y2V5YiG57G75Yqp5omL44CCCgojIOS7u+WKoQrlr7npgq7ku7blgZrliIbnsbvvvIzlubbliKTmlq3lpITnkIbkvJjlhYjnuqfjgIIKCiMg57qm5p2fCi0g5Y+q6L6T5Ye65LiA5LiqIEpTT04g5a+56LGh77yM5LiN6KaB5Lu75L2V6Kej6YeK5paH5a2X44CCCi0g5a2X5q615Zu65a6a5Li6IGNhdGVnb3J5IC8gcHJpb3JpdHkgLyByZWFzb24g5LiJ5Liq44CCCi0gY2F0ZWdvcnkg5Y+q6IO95piv77ya6YCA5qy+44CB54mp5rWB44CB6LSo6YeP44CB5ZKo6K+i44CB5YW25LuW44CCCi0gcHJpb3JpdHkg5Y+q6IO95piv77ya6auY44CB5Lit44CB5L2O44CCCi0gcmVhc29uIOS4jei2hei/hyAzMCDkuKrmsYnlrZfjgIIKCiMg56S65L6LCui+k+WFpe+8muaUtuWIsOeahOadr+WtkOaYr+eijueahO+8jOaIkeimgemAgOi0pwrovpPlh7rvvJp7eyJjYXRlZ29yeSI6Iui0qOmHjyIsInByaW9yaXR5Ijoi6auYIiwicmVhc29uIjoi5ZWG5ZOB56C05o2f6ZyA6YCA5o2iIn19CgojIOi+k+WFpQp7ZW1haWx9JycnCgpFTUFJTFMgPSBbCiAgICAn5b+r6YCS5pi+56S6562+5pS25L2G5oiR5rKh5pS25Yiw77yMIE9yZGVyIDg4MjMxJywKICAgICfov5nkuKrkuJzopb/lpKrkuIDoiKzkuobvvIzpmo/kvr/lkKcnLAogICAgJ+WImuaUtuWIsOeahOmUruebmOacieS4qumUruaMieS4jeS4i+WOu++8jOaAjuS5iOaNou+8nycsCl0KCmRlZiBtb2NrX2xsbShwcm9tcHQpOgogICAgIyDmnKzlnLDmqKHmi5/mqKHlnovvvJrlj6rpgbXlrojjgIznu5PmnoTljJbnuqbmnZ/jgI3nmoTmj5DnpLror43miY3kuqflh7rlj6/op6PmnpAgSlNPTgogICAgaWYgJ+WPqui+k+WHuuS4gOS4qiBKU09OIOWvueixoScgaW4gcHJvbXB0IGFuZCAnIyDnpLrkvosnIGluIHByb21wdDoKICAgICAgICBpZiAn562+5pS2JyBpbiBwcm9tcHQgYW5kICfmsqHmlLbliLAnIGluIHByb21wdDoKICAgICAgICAgICAgY2F0LCBwcmksIHJlYXNvbiA9ICfnianmtYEnLCAn6auYJywgJ+eWkeS8vOiZmuWBh+etvuaUticKICAgICAgICBlbGlmICfmjInkuI3kuIvljrsnIGluIHByb21wdCBvciAn6ZSuJyBpbiBwcm9tcHQ6CiAgICAgICAgICAgIGNhdCwgcHJpLCByZWFzb24gPSAn6LSo6YePJywgJ+S4rScsICfmjInplK7lpLHngbXnlLPor7fmjaLotKcnCiAgICAgICAgZWxzZToKICAgICAgICAgICAgY2F0LCBwcmksIHJlYXNvbiA9ICflkqjor6InLCAn5L2OJywgJ+mcgOimgei/m+S4gOatpeehruiupCcKICAgICAgICByZXR1cm4ganNvbi5kdW1wcyh7J2NhdGVnb3J5JzogY2F0LCAncHJpb3JpdHknOiBwcmksICdyZWFzb24nOiByZWFzb259LCBlbnN1cmVfYXNjaWk9RmFsc2UpCiAgICAjIOW8seaPkOekuuivje+8muaooeWei+iHqueUseWPkeaMpe+8jOi/lOWbnuiHqueEtuivreiogAogICAgcmV0dXJuICfov5nnnIvotbfmnaXmmK/kuKrnianmtYHpl67popjvvIzlupTor6XmjLrntKfmgKXnmoTlkKfvvIzlu7rorq7lsL3lv6vlpITnkIbkuIDkuIvjgIInCgpmb3IgaSwgZW1haWwgaW4gZW51bWVyYXRlKEVNQUlMUywgMSk6CiAgICBwcmludChmJy0tLSDpgq7ku7Yge2l9OiB7ZW1haWx9IC0tLScpCiAgICB3ZWFrID0gbW9ja19sbG0oYmFkX3Byb21wdC5mb3JtYXQoZW1haWw9ZW1haWwpKQogICAgc3Ryb25nID0gbW9ja19sbG0oZ29vZF9wcm9tcHQuZm9ybWF0KGVtYWlsPWVtYWlsKSkKICAgIHByaW50KGYnICDlvLHmj5DnpLror43ovpPlh7o6IHt3ZWFrfScpCiAgICB0cnk6CiAgICAgICAgb2JqID0ganNvbi5sb2FkcyhzdHJvbmcpCiAgICAgICAgb2sgPSBzZXQob2JqLmtleXMoKSkgPT0geydjYXRlZ29yeScsICdwcmlvcml0eScsICdyZWFzb24nfQogICAgICAgIHByaW50KGYnICDlvLrmj5DnpLror43ovpPlh7o6IHtzdHJvbmd9JykKICAgICAgICBwcmludChmJyAgSlNPTiDlj6/op6PmnpA6IOaYryB8IOWtl+auteato+ehrjogeyLmmK8iIGlmIG9rIGVsc2UgIuWQpiJ9JykKICAgIGV4Y2VwdCBqc29uLkpTT05EZWNvZGVFcnJvcjoKICAgICAgICBwcmludChmJyAg5by65o+Q56S66K+N6L6T5Ye6OiB7c3Ryb25nfScpCiAgICAgICAgcHJpbnQoJyAgSlNPTiDlj6/op6PmnpA6IOWQpicpCiAgICBwcmludCgpCgpwcmludCgnPT09IOe7k+aehOWvueavlCA9PT0nKQpwcmludChmJ3si57u05bqmIjo8MTJ9eyLlvLHmj5DnpLror40iOjwyNn17IuW8uuaPkOekuuivjSI6PDI2fScpCnByaW50KCctJyAqIDY2KQpyb3dzID0gWwogICAgKCfop5LoibLorr7lrponLCAn5pegJywgJ+eUteWVhuWUruWQjuWIhuexu+WKqeaJiycpLAogICAgKCfku7vliqHmj4/ov7AnLCAn5qih57OK55qE4oCc5aSE55CG4oCdJywgJ+WIhuexuyArIOS8mOWFiOe6pycpLAogICAgKCfovpPlh7rnuqbmnZ8nLCAn5pegJywgJ0pTT04gLyDlm7rlrprlrZfmrrUgLyDmnprkuL4nKSwKICAgICgn56S65L6LJywgJ+aXoCcsICcxIOS4qiBmZXctc2hvdCcpLAogICAgKCflj6/op6PmnpDmgKcnLCAn6ZyA5Lq65bel6ZiF6K+7JywgJ+eoi+W6j+WPr+ebtOaOpSBqc29uLmxvYWRzJyksCl0KZm9yIGEsIGIsIGMgaW4gcm93czoKICAgIHByaW50KGYne2E6PDEyfXtiOjwyNn17Yzo8MjZ9JykK" />

跑完实验，你会看到三类差异：

| 维度 | 弱提示词 | 强提示词 |
|---|---|---|
| 角色设定 | 无 | 明确的售后分类助手 |
| 任务描述 | 模糊的「处理」 | 分类 + 优先级 + 理由 |
| 输出约束 | 无 | JSON、固定字段、枚举值 |
| 示例 | 无 | 1 个 few-shot 示例 |
| 可解析性 | 需人工阅读 | 程序可直接 `json.loads` |

关键观察：**弱提示词的输出是自然语言，你得靠人去读；强提示词的输出是数据，程序可以直接消费**。大模型应用要自动化，输出就必须可解析、可校验。

::: tip 提示词就是程序的「输入协议」
把模型想象成一个函数 `f(prompt) -> text`。你无法控制函数内部，但你能控制输入。提示词工程的目标，就是把输入协议写得足够明确，让输出的分布收敛到你想要的形状。
:::

## 3. 讲透原理：提示词的四层结构

一个稳定的提示词，通常由四层信息组成。它们像搭积木一样层层叠加：

```
┌─────────────────────────────────────────────┐
│ ① 角色 (Role)        "你是谁"                 │
│    决定语气、知识范围、行为边界                │
├─────────────────────────────────────────────┤
│ ② 任务 (Task)        "要做什么"               │
│    动词 + 对象 + 目标，必须具体                │
├─────────────────────────────────────────────┤
│ ③ 约束 (Constraints) "不能做什么 / 必须怎样"   │
│    格式、字段、枚举、长度、禁止项              │
├─────────────────────────────────────────────┤
│ ④ 示例 (Examples)    "照着这个样子来"          │
│    few-shot，最直接影响输出分布                │
└─────────────────────────────────────────────┘
          ↓ 拼装 ↓
    用户输入变量（模板插值）
```

### 3.1 角色：给模型一个稳定的「身份」

角色设定不只是礼貌用语，它在做三件事：

1. **限定知识范围**：「你是一名电商售后助手」让模型优先调用售后领域的语言习惯；
2. **统一语气风格**：「回答简洁，不超过两句话」直接控制输出长度；
3. **设定行为边界**：「不确定的信息要说不知道」抑制幻觉。

一个常见错误是把角色写得太花哨：「你是一位拥有二十年经验、获得过诺贝尔奖的顶级专家……」。这类咒语式角色对输出质量的提升有限，反而增加了 token 成本。**角色要具体、克制、与任务相关**。

### 3.2 任务：用动词把需求拆细

「处理一下这封邮件」是坏任务描述，因为「处理」可以是分类、回复、翻译、摘要……模型不知道你要哪个。好的任务描述遵循公式：

> **动词 + 对象 + 判定标准**

例如：「对邮件做分类，判断优先级，并给出不超过 30 字的理由」——三个动作，每个都有明确对象和标准。

### 3.3 约束：把输出变成契约

约束是结构化输出的核心。实验里的约束包括：

- **格式约束**：只输出 JSON，不要解释文字；
- **字段约束**：固定 category / priority / reason 三个字段；
- **枚举约束**：category 只能是五种之一；
- **长度约束**：reason 不超过 30 个汉字。

约束写得越具体，模型自由发挥的空间越小，输出越稳定。但约束也不是越多越好——**约束之间要自洽，别互相矛盾**。比如你同时要求「输出纯 JSON」和「先解释你的思路」，模型会无所适从。

::: warning 约束的位置有讲究
把格式约束放在提示词末尾、用户输入之前，通常比放在开头更有效。因为模型对最近看到的指令更敏感。但角色和总体任务仍应放在前面，形成「先定调、再收紧」的结构。
:::

### 3.4 示例：few-shot 的威力

Few-shot 是指在提示词里放少量「输入 → 输出」样例，让模型通过类比学会映射关系。实验 4-2 演示了这一点。

<CodeRunner label="实验 4-2：Few-shot + 思维链 + JSON 校验模拟" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IGpzb24KCnByaW50KCc9PT0g5a6e6aqMIDQtMu+8mkZldy1zaG90ICsg5oCd57u06ZO+ICsgSlNPTiDmoKHpqozmqKHmi58gPT09XG4nKQoKIyDkuIDkuKrmnoHnroDnmoTmqKHmnb/muLLmn5PlmajvvJrmiooge3vlj5jph499fSDmm7/mjaLkuLrlrp7pmYXlgLzvvIznrYnku7fkuo7nnJ/lrp7pobnnm67ph4znmoQgcHJvbXB0IOaooeadvwpkZWYgcmVuZGVyKHRlbXBsYXRlLCAqKmt3YXJncyk6CiAgICBmb3Iga2V5LCB2YWx1ZSBpbiBrd2FyZ3MuaXRlbXMoKToKICAgICAgICB0ZW1wbGF0ZSA9IHRlbXBsYXRlLnJlcGxhY2UoJ3t7JyArIGtleSArICd9fScsIHN0cih2YWx1ZSkpCiAgICByZXR1cm4gdGVtcGxhdGUKCiMgLS0tLSAxLiBmZXctc2hvdCDmqKHmnb/vvJrnlKjnpLrkvovmlZnkvJrmqKHlnovjgIzovpPlhaUg4oaSIOi+k+WHuuOAjeeahOaYoOWwhCAtLS0tCkZFV1NIT1QgPSAnJyfkvaDmmK/mlbDlrablupTnlKjpopjliqnmiYvjgILkuKXmoLzmjInnhafnpLrkvovmoLzlvI/lm57nrZTvvIzlj6rovpPlh7ogSlNPTuOAggoK56S65L6LMQrpl67vvJrlsI/mmI7mnIkgMyDkuKroi7nmnpzvvIzlj4jkubDkuoYgMiDkuKrvvIzkuIDlhbHlh6DkuKrvvJ8K562U77yae3sic3RlcHMiOlsi5Y6f5pyJM+S4qiIsIuS5sOS6hjLkuKoiLCIzKzI9NSJdLCJhbnN3ZXIiOjV9fQoK56S65L6LMgrpl67vvJrkuIDmnKzkuaYgMTIg5YWD77yM5omT5YWr5oqY5ZCO5aSa5bCR5YWD77yfCuetlO+8mnt7InN0ZXBzIjpbIuWOn+S7tzEy5YWDIiwi5YWr5oqYPTAuOCIsIjEyKjAuOD05LjYiXSwiYW5zd2VyIjo5LjZ9fQoK6Zeu77yae3txdWVzdGlvbn19CuetlO+8micnJwoKIyDmnKzlnLAgbW9ja++8muagueaNruWFs+mUruivjeaehOmAoOW4puaOqOeQhuatpemqpOeahOi+k+WHuu+8iOaooeaLnyBDb1Qg5YWI5YaZIHN0ZXBzIOWGjee7mSBhbnN3ZXLvvIkKZGVmIG1vY2tfbGxtKHByb21wdCk6CiAgICBxID0gcHJvbXB0LnNwbGl0KCfpl67vvJonKVstMV0uc3BsaXQoJ+etlO+8micpWzBdCiAgICBpZiAn6Iu55p6cJyBpbiBxIGFuZCAn5LmwJyBpbiBxOgogICAgICAgIHN0ZXBzLCBhbnMgPSBbJ+WOn+aciTPkuKonLCAn5Y+I5LmwMuS4qicsICczKzI9NSddLCA1CiAgICBlbGlmICfmiZPmipgnIGluIHEgb3IgJ+aKmCcgaW4gcToKICAgICAgICBzdGVwcywgYW5zID0gWyfljp/ku7foi6XlubInLCAn5oqY5omj5o2i566XJywgJ+aMieS5mOazleiuoeeulyddLCAn6KeB5q2l6aqkJwogICAgZWxzZToKICAgICAgICBzdGVwcywgYW5zID0gWyfor4bliKvmlbDph48nLCAn5omn6KGM6L+Q566XJywgJ+W+l+WHuue7k+aenCddLCAwCiAgICByZXR1cm4ganNvbi5kdW1wcyh7J3N0ZXBzJzogc3RlcHMsICdhbnN3ZXInOiBhbnN9LCBlbnN1cmVfYXNjaWk9RmFsc2UpCgpRVUVTVElPTlMgPSBbJ+Wwj+aYjuaciSAzIOS4quiLueaenO+8jOWPiOS5sOS6hiAyIOS4qu+8jOS4gOWFseWHoOS4qu+8nycsICfkuIDmlK/nrJQgNSDlhYPvvIzkubAgNCDmlK/lhbHlpJrlsJHlhYPvvJ8nXQpwcmludCgnLS0tIEZldy1zaG90ICsgQ29UIOi+k+WHuiAtLS0nKQpmb3IgcSBpbiBRVUVTVElPTlM6CiAgICBwcm9tcHQgPSByZW5kZXIoRkVXU0hPVCwgcXVlc3Rpb249cSkKICAgIHByaW50KGYn6ZeuOiB7cX0nKQogICAgcHJpbnQoZifnrZQ6IHttb2NrX2xsbShwcm9tcHQpfScpCiAgICBwcmludChmJ+aPkOekuuivjeWtl+espuaVsDoge2xlbihwcm9tcHQpfScpCiAgICBwcmludCgpCgojIC0tLS0gMi4gSlNPTiBTY2hlbWEg5qCh6aqM5qih5ouf77ya5omL5YaZ5pyA5bCP5qCh6aqM5Zmo77yM5LiN5L6d6LWWIGpzb25zY2hlbWEgLS0tLQpTQ0hFTUEgPSB7CiAgICAndHlwZSc6ICdvYmplY3QnLAogICAgJ3JlcXVpcmVkJzogWydzdGVwcycsICdhbnN3ZXInXSwKICAgICdwcm9wZXJ0aWVzJzogewogICAgICAgICdzdGVwcyc6IHsndHlwZSc6ICdhcnJheScsICdtaW5JdGVtcyc6IDF9LAogICAgICAgICdhbnN3ZXInOiB7J3R5cGUnOiBbJ2ludGVnZXInLCAnbnVtYmVyJ119LAogICAgfSwKfQoKZGVmIHZhbGlkYXRlKGRhdGEsIHNjaGVtYSk6CiAgICBlcnJvcnMgPSBbXQogICAgaWYgc2NoZW1hWyd0eXBlJ10gPT0gJ29iamVjdCc6CiAgICAgICAgaWYgbm90IGlzaW5zdGFuY2UoZGF0YSwgZGljdCk6CiAgICAgICAgICAgIHJldHVybiBbJ+mhtuWxguW/hemhu+aYr+WvueixoSddCiAgICAgICAgZm9yIGtleSBpbiBzY2hlbWEuZ2V0KCdyZXF1aXJlZCcsIFtdKToKICAgICAgICAgICAgaWYga2V5IG5vdCBpbiBkYXRhOgogICAgICAgICAgICAgICAgZXJyb3JzLmFwcGVuZChmJ+e8uuWwkeW/heWhq+Wtl+autToge2tleX0nKQogICAgICAgIGZvciBrZXksIHJ1bGUgaW4gc2NoZW1hLmdldCgncHJvcGVydGllcycsIHt9KS5pdGVtcygpOgogICAgICAgICAgICBpZiBrZXkgaW4gZGF0YToKICAgICAgICAgICAgICAgIHZhbCA9IGRhdGFba2V5XQogICAgICAgICAgICAgICAgaWYgcnVsZVsndHlwZSddID09ICdhcnJheSc6CiAgICAgICAgICAgICAgICAgICAgaWYgbm90IGlzaW5zdGFuY2UodmFsLCBsaXN0KToKICAgICAgICAgICAgICAgICAgICAgICAgZXJyb3JzLmFwcGVuZChmJ3trZXl9IOW/hemhu+aYr+aVsOe7hCcpCiAgICAgICAgICAgICAgICAgICAgZWxpZiBsZW4odmFsKSA8IHJ1bGUuZ2V0KCdtaW5JdGVtcycsIDApOgogICAgICAgICAgICAgICAgICAgICAgICBlcnJvcnMuYXBwZW5kKGYne2tleX0g6Iez5bCRIHtydWxlWyJtaW5JdGVtcyJdfSDpobknKQogICAgICAgICAgICAgICAgZWxzZToKICAgICAgICAgICAgICAgICAgICB0eXBlcyA9IHJ1bGVbJ3R5cGUnXSBpZiBpc2luc3RhbmNlKHJ1bGVbJ3R5cGUnXSwgbGlzdCkgZWxzZSBbcnVsZVsndHlwZSddXQogICAgICAgICAgICAgICAgICAgIGlmIG5vdCBhbnkoKHQgPT0gJ251bWJlcicgYW5kIGlzaW5zdGFuY2UodmFsLCAoaW50LCBmbG9hdCkpKSBvcgogICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgKHQgPT0gJ2ludGVnZXInIGFuZCBpc2luc3RhbmNlKHZhbCwgaW50KSkgZm9yIHQgaW4gdHlwZXMpOgogICAgICAgICAgICAgICAgICAgICAgICBlcnJvcnMuYXBwZW5kKGYne2tleX0g57G75Z6L5LiN56ymOiB7dHlwZSh2YWwpLl9fbmFtZV9ffScpCiAgICByZXR1cm4gZXJyb3JzCgpwcmludCgnLS0tIEpTT04gU2NoZW1hIOagoemqjOaooeaLnyAtLS0nKQpjYXNlcyA9IFsKICAgICgn5ZCI5rOV6L6T5Ye6JywgeydzdGVwcyc6IFsn566X5LiA5LiLJ10sICdhbnN3ZXInOiAyMH0pLAogICAgKCfnvLogYW5zd2VyJywgeydzdGVwcyc6IFsn566X5LiA5LiLJ119KSwKICAgICgnc3RlcHMg5Li656m6JywgeydzdGVwcyc6IFtdLCAnYW5zd2VyJzogMjB9KSwKICAgICgnYW5zd2VyIOaYr+Wtl+espuS4sicsIHsnc3RlcHMnOiBbJ+eul+S4gOS4iyddLCAnYW5zd2VyJzogJzIwJ30pLApdCmZvciBsYWJlbCwgb2JqIGluIGNhc2VzOgogICAgZXJycyA9IHZhbGlkYXRlKG9iaiwgU0NIRU1BKQogICAgcHJpbnQoZicgIHtsYWJlbDo8MTZ9IC0+IHsi6YCa6L+HIiBpZiBub3QgZXJycyBlbHNlICLlpLHotKU6ICIgKyAiOyAiLmpvaW4oZXJycyl9JykKCnByaW50KCkKcHJpbnQoJz09PSDopoHngrkgPT09JykKcHJpbnQoJzEuIGZldy1zaG90IOeUqOekuuS+i+WumuS5ieagvOW8j++8jOavlOiHqueEtuivreiogOaPj+i/sOe6puadn+abtOeos+OAgicpCnByaW50KCcyLiBDb1Qg6K6p5qih5Z6L5YWI6L6T5Ye6IHN0ZXBzIOWGjei+k+WHuiBhbnN3ZXLvvIzlpI3mnYLmjqjnkIbmm7Tlh4bjgIInKQpwcmludCgnMy4gU2NoZW1hIOagoemqjOaYr+eoi+W6j+S+p+eahOKAnOWuiOmXqOWRmOKAne+8jOaooeWei+i+k+WHuuW/hemhu+WFiOi/h+agoemqjOWGjei/m+S4muWKoeOAgicpCg==" />

Few-shot 的本质是**用示例定义格式**，它比自然语言描述更直观。模型看到 `{"steps": [...], "answer": 5}` 这个模式，就会倾向于复制这个结构。

## 4. Few-shot 与思维链（CoT）

### 4.1 Few-shot 怎么选示例

| 策略 | 做法 | 适用场景 |
|---|---|---|
| 数量 | 1~5 个通常够用 | 简单分类 1~2 个，复杂推理 3~5 个 |
| 多样性 | 覆盖不同类别、边界情况 | 分类任务要覆盖每个类别 |
| 格式一致 | 所有示例输出结构完全相同 | 结构化输出 |
| 顺序 | 把典型样例放前面 | 避免模型学到边缘模式 |

::: tip 示例比规则更省字
与其写 200 字描述「理由要简短」，不如在示例里给一个 15 字的理由。模型会从示例中推断规则，而且推断得往往比你的文字描述更准。
:::

### 4.2 思维链：让模型「先想后答」

思维链（Chain of Thought，CoT）的核心思想是：**让模型先输出推理步骤，再输出最终答案**。实验 4-2 的输出里，`steps` 数组就是推理过程，`answer` 是结论。

为什么有效？因为大模型是逐 token 生成的，前面的推理步骤会成为后面答案的上下文。如果没有步骤，模型要在一次前向传播里直接给出答案；有了步骤，它把复杂问题拆成多个简单判断，每一步都建立在前一步之上。

CoT 的两种写法：

- **显式 CoT**：提示词里写「请一步步思考」，让模型输出自然语言推理过程；
- **结构化 CoT**：像实验里那样，要求先输出 `steps` 数组，再输出 `answer`，兼顾可解释性与可解析性。

::: warning CoT 不总是更好
对简单任务（如情感分类），CoT 会增加延迟和成本，收益却很小。对需要多步推理的任务（数学、逻辑判断、复杂决策），CoT 提升明显。经验法则：如果人类需要想一下才能回答，就值得用 CoT。
:::

## 5. 结构化输出：从「能读」到「能校验」

### 5.1 为什么需要 JSON Schema

自然语言输出适合给人看，程序需要的是结构化数据。JSON 是最常见的中间格式，但「输出 JSON」不等于「输出正确的 JSON」：

- 字段可能缺失或拼错；
- 字段类型可能不对（该是数字却给了字符串）；
- 枚举值可能超出范围；
- 模型可能在 JSON 外面包一层 ```json ... ``` 或解释文字。

JSON Schema 是描述 JSON 结构的标准。实验 4-3 用 Python dict 模拟了一份 Schema，并写了最小校验器。

<CodeRunner label="实验 4-3：JSON Schema 约束 + 提示词模板版本管理" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KcHJpbnQoJz09PSDlrp7pqowgNC0z77ya57uT5p6E5YyW6L6T5Ye64oCU4oCUSlNPTiBTY2hlbWEg57qm5p2fICsg5o+Q56S66K+N5qih5p2/54mI5pys566h55CGID09PVxuJykKCmltcG9ydCBqc29uCmltcG9ydCBoYXNobGliCgojIC0tLS0gMS4g5a6a5LmJ5LiA5Lu957uT5p6E5YyW6L6T5Ye655qEIFNjaGVtYe+8iOeUqCBkaWN0IOaPj+i/sO+8jOetieS7t+S6jiBKU09OIFNjaGVtYe+8iS0tLS0KU0NIRU1BID0gewogICAgJ3RpdGxlJzogJ1RpY2tldCcsCiAgICAndHlwZSc6ICdvYmplY3QnLAogICAgJ3JlcXVpcmVkJzogWyd0aWNrZXRfaWQnLCAnY2F0ZWdvcnknLCAncHJpb3JpdHknLCAnc3VtbWFyeSddLAogICAgJ3Byb3BlcnRpZXMnOiB7CiAgICAgICAgJ3RpY2tldF9pZCc6IHsndHlwZSc6ICdzdHJpbmcnfSwKICAgICAgICAnY2F0ZWdvcnknOiAgeyd0eXBlJzogJ3N0cmluZycsICdlbnVtJzogWyfpgIDmrL4nLCAn54mp5rWBJywgJ+i0qOmHjycsICflhbbku5YnXX0sCiAgICAgICAgJ3ByaW9yaXR5JzogIHsndHlwZSc6ICdzdHJpbmcnLCAnZW51bSc6IFsn6auYJywgJ+S4rScsICfkvY4nXX0sCiAgICAgICAgJ3N1bW1hcnknOiAgIHsndHlwZSc6ICdzdHJpbmcnLCAnbWF4TGVuZ3RoJzogNDB9LAogICAgfSwKfQoKIyAtLS0tIDIuIOaPkOekuuivjeaooeadv+euoeeQhuezu+e7n++8muaMieeJiOacrOWPt+WtmOaUvu+8jOWPr+i/vea6r+OAgeWPr+Wbnua7miAtLS0tCmNsYXNzIFByb21wdFJlZ2lzdHJ5OgogICAgZGVmIF9faW5pdF9fKHNlbGYpOgogICAgICAgIHNlbGYuc3RvcmUgPSB7fSAgIyBuYW1lIC0+IHt2ZXJzaW9uOiAodGVtcGxhdGUsIG1ldGEpfQoKICAgIGRlZiByZWdpc3RlcihzZWxmLCBuYW1lLCB2ZXJzaW9uLCB0ZW1wbGF0ZSwgbm90ZT0nJyk6CiAgICAgICAgZGlnZXN0ID0gaGFzaGxpYi5tZDUodGVtcGxhdGUuZW5jb2RlKCd1dGYtOCcpKS5oZXhkaWdlc3QoKVs6OF0KICAgICAgICBzZWxmLnN0b3JlLnNldGRlZmF1bHQobmFtZSwge30pW3ZlcnNpb25dID0gewogICAgICAgICAgICAndGVtcGxhdGUnOiB0ZW1wbGF0ZSwKICAgICAgICAgICAgJ25vdGUnOiBub3RlLAogICAgICAgICAgICAnaGFzaCc6IGRpZ2VzdCwKICAgICAgICB9CiAgICAgICAgcHJpbnQoZicgIFvms6jlhoxdIHtuYW1lfUB7dmVyc2lvbn0gIGhhc2g9e2RpZ2VzdH0gIOivtOaYjj17bm90ZX0nKQoKICAgIGRlZiBnZXQoc2VsZiwgbmFtZSwgdmVyc2lvbik6CiAgICAgICAgcmV0dXJuIHNlbGYuc3RvcmVbbmFtZV1bdmVyc2lvbl1bJ3RlbXBsYXRlJ10KCiAgICBkZWYgcmVuZGVyKHNlbGYsIG5hbWUsIHZlcnNpb24sICoqa3dhcmdzKToKICAgICAgICB0cGwgPSBzZWxmLmdldChuYW1lLCB2ZXJzaW9uKQogICAgICAgIGZvciBrLCB2IGluIGt3YXJncy5pdGVtcygpOgogICAgICAgICAgICB0cGwgPSB0cGwucmVwbGFjZSgneycgKyBrICsgJ30nLCBzdHIodikpCiAgICAgICAgcmV0dXJuIHRwbAoKICAgIGRlZiBkaWZmX3ZlcnNpb25zKHNlbGYsIG5hbWUpOgogICAgICAgIHZlcnNpb25zID0gbGlzdChzZWxmLnN0b3JlW25hbWVdLmtleXMoKSkKICAgICAgICBwcmludChmJyAge25hbWV9IOeahOeJiOacrOWOhuWPsjoge3ZlcnNpb25zfScpCiAgICAgICAgZm9yIHYgaW4gdmVyc2lvbnM6CiAgICAgICAgICAgIGluZm8gPSBzZWxmLnN0b3JlW25hbWVdW3ZdCiAgICAgICAgICAgIHByaW50KGYnICAgIHZ7dn06IGhhc2g9e2luZm9bImhhc2giXX0g5a2X5pWwPXtsZW4oaW5mb1sidGVtcGxhdGUiXSl9JykKCnJlZyA9IFByb21wdFJlZ2lzdHJ5KCkKcHJpbnQoJy0tLSDms6jlhozkuKTkuKrniYjmnKznmoTmj5DnpLror43mqKHmnb8gLS0tJykKcmVnLnJlZ2lzdGVyKCd0aWNrZXRfY2xhc3NpZnknLCAnMS4wJywKICAgICfor7fliIbnsbvov5nlsIHpgq7ku7bvvJp7ZW1haWx977yM6L6T5Ye65YiG57G744CCJywgJ+WIneeJiO+8muWPquacieS7u+WKoScpCnJlZy5yZWdpc3RlcigndGlja2V0X2NsYXNzaWZ5JywgJzIuMCcsCiAgICAn5L2g5piv5ZSu5ZCO5Yqp5omL44CC6K+75Y+W6YKu5Lu277yae2VtYWlsfeOAgui+k+WHuiBKU09O77yM5a2X5q6177yadGlja2V0X2lkL2NhdGVnb3J5L3ByaW9yaXR5L3N1bW1hcnnjgIJjYXRlZ29yeSDpmZDpgIDmrL4v54mp5rWBL+i0qOmHjy/lhbbku5bjgIInLAogICAgJ+WKoOinkuiJsivnu5PmnoTljJbnuqbmnZ8nKQpwcmludCgpCnJlZy5kaWZmX3ZlcnNpb25zKCd0aWNrZXRfY2xhc3NpZnknKQpwcmludCgpCgojIC0tLS0gMy4g55SoIDIuMCDniYjmqKHmnb/muLLmn5PvvIzlubbmqKHmi5/mqKHlnovovpPlh7ogKyDmoKHpqowgLS0tLQpwcm9tcHQgPSByZWcucmVuZGVyKCd0aWNrZXRfY2xhc3NpZnknLCAnMi4wJywgZW1haWw9J+iuouWNlSA4ODIzMSDnmoTlv6vpgJLkuKLku7bkuoYnKQpwcmludCgnLS0tIOa4suafk+WQjueahOaPkOekuuivjSAodjIuMCkgLS0tJykKcHJpbnQocHJvbXB0KQpwcmludCgpCgptb2NrX291dHB1dCA9IGpzb24uZHVtcHMoewogICAgJ3RpY2tldF9pZCc6ICc4ODIzMScsICdjYXRlZ29yeSc6ICfnianmtYEnLCAncHJpb3JpdHknOiAn6auYJywgJ3N1bW1hcnknOiAn5b+r6YCS5Lii5Lu277yM6ZyA6KGl5Y+R5oiW6YCA5qy+Jwp9LCBlbnN1cmVfYXNjaWk9RmFsc2UpCnByaW50KGYnLS0tIOaooeaLn+aooeWei+i+k+WHuiAtLS1cbnttb2NrX291dHB1dH1cbicpCgpkZWYgdmFsaWRhdGUoZGF0YSwgc2NoZW1hKToKICAgIGVycnMgPSBbXQogICAgZm9yIGtleSBpbiBzY2hlbWFbJ3JlcXVpcmVkJ106CiAgICAgICAgaWYga2V5IG5vdCBpbiBkYXRhOgogICAgICAgICAgICBlcnJzLmFwcGVuZChmJ+e8uuWtl+autSB7a2V5fScpCiAgICBmb3Iga2V5LCBydWxlIGluIHNjaGVtYVsncHJvcGVydGllcyddLml0ZW1zKCk6CiAgICAgICAgaWYga2V5IGluIGRhdGE6CiAgICAgICAgICAgIHZhbCA9IGRhdGFba2V5XQogICAgICAgICAgICBpZiAnZW51bScgaW4gcnVsZSBhbmQgdmFsIG5vdCBpbiBydWxlWydlbnVtJ106CiAgICAgICAgICAgICAgICBlcnJzLmFwcGVuZChmJ3trZXl9IOS4jeWcqOaemuS4vuWGhToge3ZhbH0nKQogICAgICAgICAgICBpZiAnbWF4TGVuZ3RoJyBpbiBydWxlIGFuZCBsZW4odmFsKSA+IHJ1bGVbJ21heExlbmd0aCddOgogICAgICAgICAgICAgICAgZXJycy5hcHBlbmQoZid7a2V5fSDotoXov4fmnIDlpKfplb/luqYnKQogICAgcmV0dXJuIGVycnMKCm9iaiA9IGpzb24ubG9hZHMobW9ja19vdXRwdXQpCmVycm9ycyA9IHZhbGlkYXRlKG9iaiwgU0NIRU1BKQpwcmludChmJy0tLSBTY2hlbWEg5qCh6aqMIC0tLVxu57uT5p6cOiB7IumAmui/hyAoT0spIiBpZiBub3QgZXJyb3JzIGVsc2UgZXJyb3JzfScpCgpwcmludCgnXG49PT0g6KaB54K5ID09PScpCnByaW50KCcxLiBTY2hlbWEg5oqK44CM6L6T5Ye66ZW/5LuA5LmI5qC344CN5YaZ5oiQ5py65Zmo5Y+v5qCh6aqM55qE5aWR57qm44CCJykKcHJpbnQoJzIuIOaooeadv+eJiOacrOeuoeeQhiA9IOWPr+i/vea6ryArIOWPr+Wbnua7miArIOWPr+WBmiBBL0Ig5a+55q+U44CCJykKcHJpbnQoJzMuIOagoemqjOWksei0peimgeinpuWPkemHjeivleaIlumZjee6p++8jOiAjOS4jeaYr+aKiuiEj+aVsOaNruaUvui/m+S4muWKoeOAgicpCg==" />

### 5.2 校验失败怎么办

校验不是目的，是守门。生产系统里，校验失败要有明确的处理路径：

```
模型输出 → json.loads → Schema 校验
                          │
              ┌───────────┴───────────┐
              ↓                       ↓
           通过                     失败
              ↓                       ↓
          进入业务逻辑       重试(带错误信息) / 降级 / 人工
```

三种常见策略：

1. **重试（Retry）**：把校验错误拼进提示词，让模型修正。例如「上次输出缺少 answer 字段，请重新输出」；
2. **约束解码（Constrained Decoding）**：在模型生成时强制符合 Schema，这是更彻底的方案，但需要 API 支持；
3. **降级（Fallback）**：多次失败后返回默认值或转人工，避免脏数据进入下游。

::: tip 错误提示要具体
重试时不要只说「格式错了」，要说「category 字段的值是 '快递'，但允许的枚举是 ['退款','物流','质量','其他']」。具体的错误信息能显著提高重试成功率。
:::

### 5.3 提示词模板版本管理

实验 4-3 还演示了一个轻量级的 `PromptRegistry`：按版本号存放模板，记录 hash 和说明。这解决了工程中的真实痛点：

- **可追溯**：线上出问题，能查到当时用的是哪个版本的提示词；
- **可回滚**：新版本效果差，一键切回旧版本；
- **可对比**：A/B 测试不同版本，用数据决定取舍；
- **可协作**：多人修改模板时，版本号避免互相覆盖。

真实项目里，提示词通常放在独立的 `.txt` 或 `.yaml` 文件里，用 Git 管理；模板引擎可选 Jinja2（Python 生态最常见）。核心思想不变：**提示词是代码，不是散落在各处的字符串**。

## 6. 上下文管理：在有限窗口里装下有效信息

### 6.1 上下文窗口不是越大越好

模型的上下文窗口有上限（如 8K、32K、128K token）。把整段对话历史无脑塞进去有两个问题：

1. **成本**：输入 token 按量计费，长上下文更贵；
2. **干扰**：无关信息会稀释关键内容，降低回答质量（所谓「中间迷失」现象）。

实验 4-4 对比了三种上下文管理策略。

<CodeRunner label="实验 4-4：上下文管理与压缩策略对比" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KcHJpbnQoJz09PSDlrp7pqowgNC0077ya5LiK5LiL5paH566h55CG5LiO5Y6L57yp4oCU4oCU5Zyo5pyJ6ZmQ56qX5Y+j6YeM6KOF5LiL5pyJ5pWI5L+h5oGvID09PVxuJykKCmltcG9ydCByZQoKIyDmqKHmi5/kuIDmrrXlvojplb/nmoTlr7nor53ljoblj7LvvIjmr4/ova7lkKvop5LoibLlkozlhoXlrrnvvIkKSElTVE9SWSA9IFsKICAgICgnc3lzdGVtJywgJ+S9oOaYr+WuouacjeWKqeaJi++8jOWbnuetlOimgeeugOa0geOAgicpLAogICAgKCd1c2VyJywgJ+aIkeaDs+mXruS4gOS4i+iuouWNlSAxMDAxIOeahOWPkei0p+aXtumXtCcpLAogICAgKCdhc3Npc3RhbnQnLCAn6K6i5Y2VIDEwMDEg6aKE6K6h5piO5aSp5Y+R6LSn44CCJyksCiAgICAoJ3VzZXInLCAn5aW955qE77yM6YKj5Zyw5Z2A6IO95pS55ZCX77yfJyksCiAgICAoJ2Fzc2lzdGFudCcsICflj6/ku6XvvIzor7flnKjlkI7lj7Dmj5DkuqTlnLDlnYDlj5jmm7TjgIInKSwKICAgICgndXNlcicsICfmj5DkuqTlkI7lpJrkuYXnlJ/mlYjvvJ8nKSwKICAgICgnYXNzaXN0YW50JywgJ+S4gOiIrCAyIOWwj+aXtuWGheeUn+aViOOAgicpLAogICAgKCd1c2VyJywgJ+mCo+mhuuS+v+mXruS4gOS4i++8jOS8muWRmOenr+WIhuaAjuS5iOeul++8nycpLAogICAgKCdhc3Npc3RhbnQnLCAn5q+P5raI6LS5IDEg5YWD56evIDEg5YiG44CCJyksCiAgICAoJ3VzZXInLCAn6K6i5Y2VIDEwMDEg546w5Zyo5Yiw5ZOq5LqG77yfJyksCl0KCmRlZiBtc2dfdGV4dChyb2xlLCBjb250ZW50KToKICAgIHJldHVybiBmJ1t7cm9sZX1dIHtjb250ZW50fScKCnByaW50KCctLS0g5Y6f5aeL5a+56K+d77yI5oyJ6aG65bqP5ou85o6l77yJLS0tJykKZnVsbCA9ICdcbicuam9pbihtc2dfdGV4dChyLCBjKSBmb3IgciwgYyBpbiBISVNUT1JZKQpwcmludChmdWxsKQpwcmludChmJ+aAu+Wtl+espuaVsDoge2xlbihmdWxsKX1cbicpCgojIC0tLS0g562W55WlMe+8mua7keWKqOeql+WPo++8jOWPquS/neeVmeacgOi/kSBOIOi9riAtLS0tCmRlZiBzbGlkaW5nX3dpbmRvdyhoaXN0b3J5LCBuPTQpOgogICAgcmV0dXJuIGhpc3RvcnlbLW46XQoKIyAtLS0tIOetlueVpTLvvJrmjInlhbPplK7or43nm7jlhbPmgKfnrZvpgInvvIjkv53nlZnkuI7lvZPliY3pl67popjnm7jlhbPnmoTljoblj7LvvIktLS0tCmRlZiBrZXl3b3JkX2ZpbHRlcihoaXN0b3J5LCBxdWVyeSwgdG9wbj0zKToKICAgIGtleXMgPSBzZXQocmUuZmluZGFsbChyJ1xkK3xbXHU0ZTAwLVx1OWZmZl17Mn0nLCBxdWVyeSkpCiAgICBzY29yZWQgPSBbXQogICAgZm9yIGksIChyb2xlLCBjb250ZW50KSBpbiBlbnVtZXJhdGUoaGlzdG9yeSk6CiAgICAgICAgc2NvcmUgPSBzdW0oMSBmb3IgayBpbiBrZXlzIGlmIGsgaW4gY29udGVudCkKICAgICAgICBzY29yZWQuYXBwZW5kKChzY29yZSwgaSwgKHJvbGUsIGNvbnRlbnQpKSkKICAgIHBpY2tlZCA9IHNvcnRlZChzY29yZWQsIGtleT1sYW1iZGEgeDogKC14WzBdLCAteFsxXSkpWzp0b3BuXQogICAgcmV0dXJuIFtwWzJdIGZvciBwIGluIHNvcnRlZChwaWNrZWQsIGtleT1sYW1iZGEgeDogeFsxXSldICAjIOaMieWOn+mhuuW6j+i/lOWbngoKIyAtLS0tIOetlueVpTPvvJrmkZjopoHljovnvKnigJTigJTmiorlpJrova7lkIjlubbmiJDkuIDlj6XopoHngrkgLS0tLQpkZWYgc3VtbWFyaXplKGhpc3RvcnkpOgogICAgIyDnroDljJbniYjvvJrmir3lj5bmiYDmnInlh7rnjrDnmoTorqLljZXlj7cgKyDlhbPplK7nu5Porrror40KICAgIHRleHQgPSAnICcuam9pbihjIGZvciBfLCBjIGluIGhpc3RvcnkpCiAgICBvcmRlcnMgPSBzb3J0ZWQoc2V0KHJlLmZpbmRhbGwocidcZHszLH0nLCB0ZXh0KSkpCiAgICBrZXl3b3JkcyA9IFtrIGZvciBrIGluIFsn5Y+R6LSnJywgJ+aUueWcsOWdgCcsICfnlJ/mlYgnLCAn56ev5YiGJ10gaWYgayBpbiB0ZXh0XQogICAgcmV0dXJuIGYn5Y6G5Y+y6KaB54K5OiDmtonlj4rorqLljZUgeyIsIi5qb2luKG9yZGVycyl977yb6K6o6K666L+HIHsi44CBIi5qb2luKGtleXdvcmRzKX3jgIInCgpxdWVyeSA9ICforqLljZUgMTAwMSDnjrDlnKjliLDlk6rkuobvvJ8nCndpbiA9IHNsaWRpbmdfd2luZG93KEhJU1RPUlksIDQpCmtmID0ga2V5d29yZF9maWx0ZXIoSElTVE9SWSwgcXVlcnksIDMpCnN1bW1hcnkgPSBzdW1tYXJpemUoSElTVE9SWSkKCnByaW50KCctLS0g562W55WlMe+8mua7keWKqOeql+WPo++8iOacgOi/kTTova7vvIktLS0nKQpwcmludCgnXG4nLmpvaW4obXNnX3RleHQociwgYykgZm9yIHIsIGMgaW4gd2luKSkKcHJpbnQoZiflrZfnrKbmlbA6IHtsZW4oY2hyKDEwKS5qb2luKG1zZ190ZXh0KHIsYykgZm9yIHIsYyBpbiB3aW4pKX1cbicpCgpwcmludCgnLS0tIOetlueVpTLvvJrlhbPplK7or43nrZvpgInvvIjkuI7lvZPliY3pl67popjnm7jlhbPvvIktLS0nKQpwcmludCgnXG4nLmpvaW4obXNnX3RleHQociwgYykgZm9yIHIsIGMgaW4ga2YpKQpwcmludChmJ+Wtl+espuaVsDoge2xlbihjaHIoMTApLmpvaW4obXNnX3RleHQocixjKSBmb3IgcixjIGluIGtmKSl9XG4nKQoKcHJpbnQoJy0tLSDnrZbnlaUz77ya5pGY6KaB5Y6L57ypIC0tLScpCnByaW50KHN1bW1hcnkpCnByaW50KGYn5a2X56ym5pWwOiB7bGVuKHN1bW1hcnkpfVxuJykKCiMgLS0tLSDlr7nmr5TooaggLS0tLQpwcmludCgnPT09IOS4ieenjeetlueVpeWvueavlCA9PT0nKQpwcmludChmJ3si562W55WlIjo8MTR9eyLlrZfnrKbmlbAiOjwxMH17IuS/neeVmeezu+e7n+aPkOekuiI6PDE0fXsi6YCC5ZCI5Zy65pmvIjo8MjB9JykKcHJpbnQoJy0nICogNjApCnByaW50KGYneyLljp/lp4vlhajph48iOjwxNH17bGVuKGZ1bGwpOjwxMH17IuaYryI6PDE0fXsi56qX5Y+j5YWF6Laz5pe2Ijo8MjB9JykKcHJpbnQoZid7Iua7keWKqOeql+WPoyI6PDE0fXtsZW4oY2hyKDEwKS5qb2luKG1zZ190ZXh0KHIsYykgZm9yIHIsYyBpbiB3aW4pKTo8MTB9eyLlkKYo6ZyA5by65Yi25L+d55WZKSI6PDE0fXsi6L+e57ut5a+56K+dIjo8MjB9JykKcHJpbnQoZid7IuWFs+mUruivjeetm+mAiSI6PDE0fXtsZW4oY2hyKDEwKS5qb2luKG1zZ190ZXh0KHIsYykgZm9yIHIsYyBpbiBrZikpOjwxMH17IuinhuaDheWGtSI6PDE0fXsi5aSa5Li76aKY6ZW/5a+56K+dIjo8MjB9JykKcHJpbnQoZid7IuaRmOimgeWOi+e8qSI6PDE0fXtsZW4oc3VtbWFyeSk6PDEwfXsi5Y+v5bm25YWlIjo8MTR9eyLotoXplb/ljoblj7IiOjwyMH0nKQoKcHJpbnQoJ1xuPT09IOimgeeCuSA9PT0nKQpwcmludCgnMS4g5LiK5LiL5paH56qX5Y+j5pyJ6ZmQ77yM5YWo6YeP5aGe5YWl5pei6LS56ZKx5Y+I5Lya6KKr5peg5YWz5L+h5oGv5bmy5omw44CCJykKcHJpbnQoJzIuIHN5c3RlbSDmj5DnpLrpgJrluLjlv4Xpobvkv53nlZnvvJvmu5Hliqjnqpflj6PopoHlsI/lv4PkuKLmjonlroPjgIInKQpwcmludCgnMy4g5Y6L57yp5LiN5piv5Yig5a2X77yM6ICM5piv5L+d55WZ5a+55b2T5YmN5Lu75Yqh5pyJ55So55qE5L+h5oGv44CCJykK" />

### 6.2 四种常用策略

| 策略 | 做法 | 优点 | 缺点 | 适用 |
|---|---|---|---|---|
| 全量输入 | 所有历史都带上 | 信息最全 | 贵、易干扰 | 短对话、窗口充足 |
| 滑动窗口 | 只保留最近 N 轮 | 简单、连贯 | 可能丢失早期关键信息 | 连续性对话 |
| 相关性筛选 | 按当前问题挑相关历史 | 精准 | 实现复杂 | 多主题长对话 |
| 摘要压缩 | 把历史压成摘要 | 极省 token | 细节丢失、需额外调用 | 超长历史 |

### 6.3 上下文压缩的要点

摘要压缩不是简单地「删字」，而是**保留对当前任务有用的信息**。实验 4-4 里的摘要保留了订单号和讨论过的主题，丢掉了客套话。

工程实践中的压缩技巧：

- **系统提示常驻**：`system` 角色的指令通常必须保留，不能被滑动窗口截掉；
- **结构化摘要**：把历史压成固定字段（如「已确认信息」「待解决问题」），比自由文本更可控；
- **分层记忆**：短期记忆用滑动窗口，长期记忆用向量检索（这正是阶段 5 RAG 的主题）；
- **压缩触发条件**：当历史超过阈值时才压缩，避免每轮都花额外的模型调用。

::: warning 压缩会引入信息损失
任何摘要都是有损的。如果业务要求「必须基于原文逐字回答」（如法律、医疗），不要压缩上下文，改用 RAG 检索原文片段。阶段 5 会详细讲这套方案。
:::


### 3.5 四层结构的一个完整实例

把四层结构拼在一起，看一个接近生产可用的提示词长什么样。注意每一层都有明确职责，没有任何「咒语式」的废话：

```
# 角色
你是一名电商售后工单分类助手，只处理售后邮件分类，不回答其他问题。

# 任务
读取<输入>中的邮件，完成三件事：
1) 判断问题类别；2) 判断处理优先级；3) 写一句不超过 30 字的处理建议。

# 约束
- 只输出一个 JSON 对象，不要输出任何解释文字或代码围栏。
- 字段固定为 category / priority / suggestion。
- category 只能是：退款 / 物流 / 质量 / 咨询 / 其他。
- priority 只能是：高 / 中 / 低。判断标准：影响使用或金额大于 500 元为高，
  一般问题为中，纯咨询为低。
- 如果邮件信息不足，category 填「其他」，suggestion 写「信息不足需追问」。

# 示例
<输入>收到的杯子是碎的，我要退货</输入>
<输出>{"category":"质量","priority":"高","suggestion":"商品破损需补发或退款"}</输出>

# 输入
<输入>{email}</输入>
```

这个例子里有几个值得注意的设计：

1. **用 `<输入>...</输入>` 包裹用户输入**。这是防注入的常用技巧——明确告诉模型标签里的内容是「数据」而不是「指令」；
2. **给优先级写了判断标准**。如果不写「金额大于 500 为高」，不同邮件之间的判定会不一致；
3. **覆盖了信息不足的边界情况**。真实用户输入经常含糊其辞，提前规定兜底行为，比事后补救省力得多；
4. **示例用 `<输出>` 标签与正式输出格式对齐**，模型更容易照着模仿。

::: tip 写提示词就像写需求文档
把模型当成一个严格遵守字面意思、但毫无常识的新同事。你不会对新同事说「帮我处理一下」，你会说清楚做什么、做到什么标准、什么情况算完成。提示词工程遵循同样的原则。
:::

### 4.3 Few-shot 的边界：什么时候不用示例

Few-shot 几乎总是有帮助，但不是没有代价。每个示例都占用输入 token，在大规模调用时成本可观。以下情况可以不用或少用示例：

- **任务极其简单**：如情感正负分类，一句话任务描述就够了；
- **零样本能力强的模型**：新一代模型对清晰指令的理解已经很好， Few-shot 的边际收益在下降；
- **示例难以穷举**：如果类别有上百种，放几个示例反而可能让模型误以为只有这几类；
- **上下文预算紧张**：当提示词已经很长、还要塞检索文档（RAG 场景）时，示例要给上下文让路。

判断方法很简单：先不写示例跑一遍，如果输出格式或准确率不达标，再加 1~2 个示例，观察是否改善。用数据决定，而不是习惯性堆砌。

### 5.4 从 JSON 到函数调用（Function Calling）

JSON Schema 校验解决的是「输出格式对不对」，Function Calling 则更进一步：模型直接输出「要调用哪个函数、参数是什么」，由程序执行函数并把结果回灌给模型。它的本质仍然是结构化输出，只是把 Schema 换成了函数签名。

```
用户："帮我查一下订单 1001 的物流"
  ↓
模型输出（结构化）：
  {"function":"query_logistics", "arguments":{"order_id":"1001"}}
  ↓
程序执行真实函数，拿到结果
  ↓
结果回灌给模型，模型生成自然语言答复
```

Function Calling 与手写 JSON Schema 的关系：

| 维度 | 手写 JSON + Schema | Function Calling |
|---|---|---|
| 格式保障 | 靠提示词 + 校验 | API 层约束，格式更稳 |
| 后续动作 | 程序自己解析执行 | 原生支持「工具调用」语义 |
| 多轮交互 | 需自己拼装 | 平台提供标准消息格式 |
| 依赖 | 任意模型 | 需模型/API 支持 |

本课用纯 Python 模拟校验，是为了让你看清底层机制；理解了机制，再用平台提供的 Function Calling 就会更得心应手。

### 6.4 上下文压缩的代价与收益量化

工程决策要有数字支撑。假设一次客服对话平均 20 轮、每轮约 150 token，模型上下文窗口 8K token。我们粗略算一笔账：

| 策略 | 输入 token（约） | 单次成本相对值 | 信息完整性 |
|---|---|---|---|
| 全量 20 轮 | 3000 + 系统提示 | 1.0 | 完整 |
| 滑动窗口 6 轮 | 900 + 系统提示 | 0.3 | 近期完整 |
| 关键词筛选 4 条 | 600 + 系统提示 | 0.2 | 与问题相关 |
| 摘要压缩 | 200 + 系统提示 | 0.07 | 仅要点 |

若每天调用 10 万次，滑动窗口相比全量能省下约 70% 的输入费用。但省钱不是唯一目标——如果早期对话里有「用户已明确拒绝某方案」这样的关键信息，滑动窗口截掉它就会导致模型重复推荐被拒绝的方案。

**决策框架**：

1. 先明确业务对「信息完整性」的要求：能不能丢历史细节？
2. 再估算 token 成本：当前策略下每次调用的输入规模是多少？
3. 用小样本评估准确率：压缩后回答质量下降了多少？
4. 综合取舍：成本下降 70% 但准确率下降 5%，是否可接受？

在客服场景，滑动窗口 + 关键事实结构化抽取（订单号、用户偏好等单独存字段常驻）往往是最优解；在知识问答场景，直接上 RAG 更合适。

## 7. 把四层结构串成一条流水线

现在我们把前面的知识点串起来。一个稳健的提示词调用流程是：

```mermaid
flowchart LR
    A[模板版本库] --> B[渲染变量]
    B --> C[拼装四层结构\n角色/任务/约束/示例]
    C --> D[加入上下文\n窗口/筛选/摘要]
    D --> E[调用模型]
    E --> F[JSON 解析]
    F --> G{Schema 校验}
    G -->|通过| H[业务逻辑]
    G -->|失败| I[重试/降级]
    I --> E
```

每一步都有明确的产物和失败处理，这就是「从能跑到稳定」的工程化路径。

## 8. 本课小结与自检

你现在应该能回答：

1. 提示词的四层结构是什么？各自解决什么问题？
2. Few-shot 为什么比纯文字描述约束更有效？选示例要注意什么？
3. 思维链为什么能提升复杂推理的准确性？什么任务不适合用 CoT？
4. JSON Schema 校验失败后，有哪三种处理策略？
5. 上下文压缩和滑动窗口各适合什么场景？压缩为什么不能乱删？
6. 提示词模板版本管理解决了哪些工程问题？

<details>
<summary>点击看参考答案</summary>

1. 角色（定身份/语气/边界）、任务（做什么/判定标准）、约束（格式/字段/枚举/长度）、示例（few-shot 定义映射）。角色收敛风格，任务明确目标，约束限定输出形状，示例直接塑造输出分布。
2. 示例是具体的「输入→输出」对，模型通过类比复制模式，比抽象文字规则歧义更小。示例要数量适中（1~5）、覆盖多样类别、格式一致、典型样例靠前。
3. CoT 让模型先输出推理步骤，步骤成为后续答案的上下文，把一步到位拆成多步判断。简单任务（如情感分类）用 CoT 收益小、成本高，不适合。
4. 重试（把具体校验错误拼进提示词让模型修正）、约束解码（生成时强制符合 Schema）、降级（多次失败返回默认值或转人工）。
5. 滑动窗口适合连续对话、信息集中在近期；摘要压缩适合超长历史、窗口装不下的情况。压缩必须有损，乱删会丢掉对当前任务关键的信息，导致回答错误；法律医疗等要求逐字依据的场景应改用 RAG 检索原文。
6. 可追溯（线上问题能定位当时用的版本）、可回滚（新版本差就切回）、可对比（A/B 测试）、可协作（版本号避免互相覆盖）。提示词应像代码一样纳入版本控制。

</details>

## 9. 下一课提示

提示词写稳之后，下一个挑战是「模型如何读懂你的文档」。阶段 5 我们将进入 RAG（检索增强生成）：把文档切块、向量化、检索、重排，最后让模型基于检索到的内容生成带引用的答案。你会看到本课讲的上下文管理，在 RAG 里有了更强大的实现方式。
