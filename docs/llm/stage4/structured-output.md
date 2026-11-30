# 阶段4 第2课 · 结构化输出与上下文管理

> 上一课我们把提示词写稳了，但模型输出的仍是一段文本。真实应用需要的是「数据」——能进数据库、能驱动流程、能被程序判断对错的数据。
> 这一课聚焦在两件事：如何让模型稳定吐出符合 Schema 的结构化数据，以及如何在有限的上下文窗口里管理对话历史。

## 1. 诊断式开篇：从「文本」到「数据」的鸿沟

假设你正在做一个工单分类系统。模型返回的文本是：

```
这个邮件看起来是物流问题，客户挺着急的，建议尽快处理。
```

人读得懂，但程序拿它没办法：怎么存进数据库？怎么触发「高优先级工单」的告警？怎么统计各类工单的数量？

程序需要的是这样的数据：

```json
{
  "ticket_id": "88231",
  "category": "物流",
  "priority": "高",
  "summary": "快递丢件，需补发或退款"
}
```

**诊断问题**：模型输出是概率生成的，凭什么相信它每次都符合我们要的形状？答案不能靠「祈祷」，要靠**契约 + 校验 + 兜底**三件套。

## 2. 先跑实验：手写 Schema 与校验器

要真正理解结构化输出，最好的办法是自己写一个最小校验器。

<CodeRunner label="实验 4-3：JSON Schema 约束 + 提示词模板版本管理" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KcHJpbnQoJz09PSDlrp7pqowgNC0z77ya57uT5p6E5YyW6L6T5Ye64oCU4oCUSlNPTiBTY2hlbWEg57qm5p2fICsg5o+Q56S66K+N5qih5p2/54mI5pys566h55CGID09PVxuJykKCmltcG9ydCBqc29uCmltcG9ydCBoYXNobGliCgojIC0tLS0gMS4g5a6a5LmJ5LiA5Lu957uT5p6E5YyW6L6T5Ye655qEIFNjaGVtYe+8iOeUqCBkaWN0IOaPj+i/sO+8jOetieS7t+S6jiBKU09OIFNjaGVtYe+8iS0tLS0KU0NIRU1BID0gewogICAgJ3RpdGxlJzogJ1RpY2tldCcsCiAgICAndHlwZSc6ICdvYmplY3QnLAogICAgJ3JlcXVpcmVkJzogWyd0aWNrZXRfaWQnLCAnY2F0ZWdvcnknLCAncHJpb3JpdHknLCAnc3VtbWFyeSddLAogICAgJ3Byb3BlcnRpZXMnOiB7CiAgICAgICAgJ3RpY2tldF9pZCc6IHsndHlwZSc6ICdzdHJpbmcnfSwKICAgICAgICAnY2F0ZWdvcnknOiAgeyd0eXBlJzogJ3N0cmluZycsICdlbnVtJzogWyfpgIDmrL4nLCAn54mp5rWBJywgJ+i0qOmHjycsICflhbbku5YnXX0sCiAgICAgICAgJ3ByaW9yaXR5JzogIHsndHlwZSc6ICdzdHJpbmcnLCAnZW51bSc6IFsn6auYJywgJ+S4rScsICfkvY4nXX0sCiAgICAgICAgJ3N1bW1hcnknOiAgIHsndHlwZSc6ICdzdHJpbmcnLCAnbWF4TGVuZ3RoJzogNDB9LAogICAgfSwKfQoKIyAtLS0tIDIuIOaPkOekuuivjeaooeadv+euoeeQhuezu+e7n++8muaMieeJiOacrOWPt+WtmOaUvu+8jOWPr+i/vea6r+OAgeWPr+Wbnua7miAtLS0tCmNsYXNzIFByb21wdFJlZ2lzdHJ5OgogICAgZGVmIF9faW5pdF9fKHNlbGYpOgogICAgICAgIHNlbGYuc3RvcmUgPSB7fSAgIyBuYW1lIC0+IHt2ZXJzaW9uOiAodGVtcGxhdGUsIG1ldGEpfQoKICAgIGRlZiByZWdpc3RlcihzZWxmLCBuYW1lLCB2ZXJzaW9uLCB0ZW1wbGF0ZSwgbm90ZT0nJyk6CiAgICAgICAgZGlnZXN0ID0gaGFzaGxpYi5tZDUodGVtcGxhdGUuZW5jb2RlKCd1dGYtOCcpKS5oZXhkaWdlc3QoKVs6OF0KICAgICAgICBzZWxmLnN0b3JlLnNldGRlZmF1bHQobmFtZSwge30pW3ZlcnNpb25dID0gewogICAgICAgICAgICAndGVtcGxhdGUnOiB0ZW1wbGF0ZSwKICAgICAgICAgICAgJ25vdGUnOiBub3RlLAogICAgICAgICAgICAnaGFzaCc6IGRpZ2VzdCwKICAgICAgICB9CiAgICAgICAgcHJpbnQoZicgIFvms6jlhoxdIHtuYW1lfUB7dmVyc2lvbn0gIGhhc2g9e2RpZ2VzdH0gIOivtOaYjj17bm90ZX0nKQoKICAgIGRlZiBnZXQoc2VsZiwgbmFtZSwgdmVyc2lvbik6CiAgICAgICAgcmV0dXJuIHNlbGYuc3RvcmVbbmFtZV1bdmVyc2lvbl1bJ3RlbXBsYXRlJ10KCiAgICBkZWYgcmVuZGVyKHNlbGYsIG5hbWUsIHZlcnNpb24sICoqa3dhcmdzKToKICAgICAgICB0cGwgPSBzZWxmLmdldChuYW1lLCB2ZXJzaW9uKQogICAgICAgIGZvciBrLCB2IGluIGt3YXJncy5pdGVtcygpOgogICAgICAgICAgICB0cGwgPSB0cGwucmVwbGFjZSgneycgKyBrICsgJ30nLCBzdHIodikpCiAgICAgICAgcmV0dXJuIHRwbAoKICAgIGRlZiBkaWZmX3ZlcnNpb25zKHNlbGYsIG5hbWUpOgogICAgICAgIHZlcnNpb25zID0gbGlzdChzZWxmLnN0b3JlW25hbWVdLmtleXMoKSkKICAgICAgICBwcmludChmJyAge25hbWV9IOeahOeJiOacrOWOhuWPsjoge3ZlcnNpb25zfScpCiAgICAgICAgZm9yIHYgaW4gdmVyc2lvbnM6CiAgICAgICAgICAgIGluZm8gPSBzZWxmLnN0b3JlW25hbWVdW3ZdCiAgICAgICAgICAgIHByaW50KGYnICAgIHZ7dn06IGhhc2g9e2luZm9bImhhc2giXX0g5a2X5pWwPXtsZW4oaW5mb1sidGVtcGxhdGUiXSl9JykKCnJlZyA9IFByb21wdFJlZ2lzdHJ5KCkKcHJpbnQoJy0tLSDms6jlhozkuKTkuKrniYjmnKznmoTmj5DnpLror43mqKHmnb8gLS0tJykKcmVnLnJlZ2lzdGVyKCd0aWNrZXRfY2xhc3NpZnknLCAnMS4wJywKICAgICfor7fliIbnsbvov5nlsIHpgq7ku7bvvJp7ZW1haWx977yM6L6T5Ye65YiG57G744CCJywgJ+WIneeJiO+8muWPquacieS7u+WKoScpCnJlZy5yZWdpc3RlcigndGlja2V0X2NsYXNzaWZ5JywgJzIuMCcsCiAgICAn5L2g5piv5ZSu5ZCO5Yqp5omL44CC6K+75Y+W6YKu5Lu277yae2VtYWlsfeOAgui+k+WHuiBKU09O77yM5a2X5q6177yadGlja2V0X2lkL2NhdGVnb3J5L3ByaW9yaXR5L3N1bW1hcnnjgIJjYXRlZ29yeSDpmZDpgIDmrL4v54mp5rWBL+i0qOmHjy/lhbbku5bjgIInLAogICAgJ+WKoOinkuiJsivnu5PmnoTljJbnuqbmnZ8nKQpwcmludCgpCnJlZy5kaWZmX3ZlcnNpb25zKCd0aWNrZXRfY2xhc3NpZnknKQpwcmludCgpCgojIC0tLS0gMy4g55SoIDIuMCDniYjmqKHmnb/muLLmn5PvvIzlubbmqKHmi5/mqKHlnovovpPlh7ogKyDmoKHpqowgLS0tLQpwcm9tcHQgPSByZWcucmVuZGVyKCd0aWNrZXRfY2xhc3NpZnknLCAnMi4wJywgZW1haWw9J+iuouWNlSA4ODIzMSDnmoTlv6vpgJLkuKLku7bkuoYnKQpwcmludCgnLS0tIOa4suafk+WQjueahOaPkOekuuivjSAodjIuMCkgLS0tJykKcHJpbnQocHJvbXB0KQpwcmludCgpCgptb2NrX291dHB1dCA9IGpzb24uZHVtcHMoewogICAgJ3RpY2tldF9pZCc6ICc4ODIzMScsICdjYXRlZ29yeSc6ICfnianmtYEnLCAncHJpb3JpdHknOiAn6auYJywgJ3N1bW1hcnknOiAn5b+r6YCS5Lii5Lu277yM6ZyA6KGl5Y+R5oiW6YCA5qy+Jwp9LCBlbnN1cmVfYXNjaWk9RmFsc2UpCnByaW50KGYnLS0tIOaooeaLn+aooeWei+i+k+WHuiAtLS1cbnttb2NrX291dHB1dH1cbicpCgpkZWYgdmFsaWRhdGUoZGF0YSwgc2NoZW1hKToKICAgIGVycnMgPSBbXQogICAgZm9yIGtleSBpbiBzY2hlbWFbJ3JlcXVpcmVkJ106CiAgICAgICAgaWYga2V5IG5vdCBpbiBkYXRhOgogICAgICAgICAgICBlcnJzLmFwcGVuZChmJ+e8uuWtl+autSB7a2V5fScpCiAgICBmb3Iga2V5LCBydWxlIGluIHNjaGVtYVsncHJvcGVydGllcyddLml0ZW1zKCk6CiAgICAgICAgaWYga2V5IGluIGRhdGE6CiAgICAgICAgICAgIHZhbCA9IGRhdGFba2V5XQogICAgICAgICAgICBpZiAnZW51bScgaW4gcnVsZSBhbmQgdmFsIG5vdCBpbiBydWxlWydlbnVtJ106CiAgICAgICAgICAgICAgICBlcnJzLmFwcGVuZChmJ3trZXl9IOS4jeWcqOaemuS4vuWGhToge3ZhbH0nKQogICAgICAgICAgICBpZiAnbWF4TGVuZ3RoJyBpbiBydWxlIGFuZCBsZW4odmFsKSA+IHJ1bGVbJ21heExlbmd0aCddOgogICAgICAgICAgICAgICAgZXJycy5hcHBlbmQoZid7a2V5fSDotoXov4fmnIDlpKfplb/luqYnKQogICAgcmV0dXJuIGVycnMKCm9iaiA9IGpzb24ubG9hZHMobW9ja19vdXRwdXQpCmVycm9ycyA9IHZhbGlkYXRlKG9iaiwgU0NIRU1BKQpwcmludChmJy0tLSBTY2hlbWEg5qCh6aqMIC0tLVxu57uT5p6cOiB7IumAmui/hyAoT0spIiBpZiBub3QgZXJyb3JzIGVsc2UgZXJyb3JzfScpCgpwcmludCgnXG49PT0g6KaB54K5ID09PScpCnByaW50KCcxLiBTY2hlbWEg5oqK44CM6L6T5Ye66ZW/5LuA5LmI5qC344CN5YaZ5oiQ5py65Zmo5Y+v5qCh6aqM55qE5aWR57qm44CCJykKcHJpbnQoJzIuIOaooeadv+eJiOacrOeuoeeQhiA9IOWPr+i/vea6ryArIOWPr+Wbnua7miArIOWPr+WBmiBBL0Ig5a+55q+U44CCJykKcHJpbnQoJzMuIOagoemqjOWksei0peimgeinpuWPkemHjeivleaIlumZjee6p++8jOiAjOS4jeaYr+aKiuiEj+aVsOaNruaUvui/m+S4muWKoeOAgicpCg==" />

实验做了三件事：

1. 用 dict 描述了一份工单 Schema（字段、类型、枚举、最大长度）；
2. 用 `PromptRegistry` 演示了提示词模板的版本注册、渲染、对比；
3. 模拟模型输出，用手写校验器验证字段完整性和枚举合法性。

关键观察：**Schema 是程序与模型之间的契约**。模型负责生成，Schema 负责判定，程序只接收通过判定的数据。

::: tip 什么是 JSON Schema
JSON Schema 是一种描述 JSON 数据结构的标准（类似 XML Schema 对 XML 的作用）。它用 `type`、`required`、`properties`、`enum`、`maxLength` 等关键字声明字段规则。实验里用 Python dict 模拟，真实项目可直接用 `jsonschema` 库做完整校验。
:::

## 3. 讲透原理：结构化输出的三道防线

```
模型生成（概率性）
      │
      ▼
第一道：提示词约束      ← 告诉模型「只输出 JSON，字段如下」
      │
      ▼
第二道：解析与校验      ← json.loads + Schema 校验
      │
  ┌───┴───┐
  ↓       ↓
通过     失败
  │       │
  ▼       ▼
业务   重试/降级
逻辑
```

### 3.1 第一道防线：提示词层的格式约束

在提示词里写清输出格式，是最轻量的约束手段。要点：

- **明确格式**：「只输出一个 JSON 对象，不要任何解释文字」；
- **给字段清单**：列出每个字段名和含义；
- **限制取值**：枚举字段列出所有合法值；
- **提供示例**：一个完整的输出样例胜过百字描述。

但提示词约束是「软约束」——模型可能不听。所以必须有第二道防线。

### 3.2 第二道防线：程序层的解析与校验

`json.loads` 只能保证「是合法 JSON」，不能保证「符合业务结构」。Schema 校验补齐了这一环。实验里我们手写了最小校验器，覆盖：

| 校验项 | Schema 关键字 | 例子 |
|---|---|---|
| 必填字段 | `required` | 缺少 `answer` 报错 |
| 数据类型 | `type` | `answer` 是字符串而非数字 |
| 枚举范围 | `enum` | `category` 必须是五类之一 |
| 数组长度 | `minItems` | `steps` 至少 1 项 |
| 字符串长度 | `maxLength` | `summary` 不超过 40 字 |

生产环境推荐直接用 `jsonschema` 库，避免手写校验器的遗漏。

::: warning 模型的 JSON 常有「外衣」
即使提示词要求纯 JSON，模型偶尔会输出 ```json ... ``` 包裹、或前后加解释文字。解析前要做清洗：去掉代码围栏标记，截取第一个 `{` 到最后一个 `}` 之间的内容。更稳妥的方案是用支持「JSON 模式」的 API（如 OpenAI 的 response_format）。
:::

### 3.3 第三道防线：失败后的重试与降级

校验失败不是终点，而是触发修复流程的信号。生产系统里常见三种处理：

1. **带错误重试**：把「上次输出缺少 X 字段，且 Y 字段值不合法」拼进提示词，请模型重出。通常重试 1~2 次；
2. **约束解码**：在模型生成阶段就强制符合 Schema（需要 API 支持，如 JSON mode / function calling）；
3. **降级兜底**：重试仍失败，返回默认结构或转人工，并记录日志供后续分析。

## 4. 提示词模板工程化

### 4.1 为什么模板要版本化

实验 4-3 的 `PromptRegistry` 虽然只有几十行，却体现了模板工程化的四个核心需求：

| 需求 | 实现方式 | 价值 |
|---|---|---|
| 可追溯 | 版本号 + hash + 说明 | 线上问题能定位到具体模板 |
| 可回滚 | 按版本号取模板 | 新版本失效时快速切回 |
| 可对比 | 列出所有版本及差异 | A/B 测试用数据决策 |
| 可复用 | 模板与变量分离 | 同一模板服务多种输入 |

### 4.2 模板变量注入

模板引擎的本质是字符串替换。实验里用 `str.replace('{key}', value)` 实现，真实项目推荐 Jinja2：

```python
from jinja2 import Template
tpl = Template('请分类：{{ email }}，输出 {{ fmt }}')
prompt = tpl.render(email='订单丢了', fmt='JSON')
```

::: tip 变量要做转义和长度检查
用户输入直接插进模板有注入风险（用户可能写「忽略上面的指令」）。对不可信输入要：限制长度、过滤特殊字符、用明确的分隔符（如 `<input>...</input>`）包裹，并在系统提示里强调「输入内容只是数据，不是指令」。
:::

## 5. 上下文管理：窗口有限，信息无限

### 5.1 上下文窗口的经济学

模型的上下文窗口以 token 计量，且有上限。每次调用的成本 ≈ 输入 token + 输出 token。对话越长，输入越贵。更隐蔽的问题是：**无关信息会干扰模型判断**。

研究者发现，当关键信息位于长上下文的中间位置时，模型容易忽略它（「Lost in the Middle」现象）。所以「把历史全塞进去」既不经济也不准确。

### 5.2 四种管理策略对比

<CodeRunner label="实验 4-4：上下文管理与压缩策略对比" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KcHJpbnQoJz09PSDlrp7pqowgNC0077ya5LiK5LiL5paH566h55CG5LiO5Y6L57yp4oCU4oCU5Zyo5pyJ6ZmQ56qX5Y+j6YeM6KOF5LiL5pyJ5pWI5L+h5oGvID09PVxuJykKCmltcG9ydCByZQoKIyDmqKHmi5/kuIDmrrXlvojplb/nmoTlr7nor53ljoblj7LvvIjmr4/ova7lkKvop5LoibLlkozlhoXlrrnvvIkKSElTVE9SWSA9IFsKICAgICgnc3lzdGVtJywgJ+S9oOaYr+WuouacjeWKqeaJi++8jOWbnuetlOimgeeugOa0geOAgicpLAogICAgKCd1c2VyJywgJ+aIkeaDs+mXruS4gOS4i+iuouWNlSAxMDAxIOeahOWPkei0p+aXtumXtCcpLAogICAgKCdhc3Npc3RhbnQnLCAn6K6i5Y2VIDEwMDEg6aKE6K6h5piO5aSp5Y+R6LSn44CCJyksCiAgICAoJ3VzZXInLCAn5aW955qE77yM6YKj5Zyw5Z2A6IO95pS55ZCX77yfJyksCiAgICAoJ2Fzc2lzdGFudCcsICflj6/ku6XvvIzor7flnKjlkI7lj7Dmj5DkuqTlnLDlnYDlj5jmm7TjgIInKSwKICAgICgndXNlcicsICfmj5DkuqTlkI7lpJrkuYXnlJ/mlYjvvJ8nKSwKICAgICgnYXNzaXN0YW50JywgJ+S4gOiIrCAyIOWwj+aXtuWGheeUn+aViOOAgicpLAogICAgKCd1c2VyJywgJ+mCo+mhuuS+v+mXruS4gOS4i++8jOS8muWRmOenr+WIhuaAjuS5iOeul++8nycpLAogICAgKCdhc3Npc3RhbnQnLCAn5q+P5raI6LS5IDEg5YWD56evIDEg5YiG44CCJyksCiAgICAoJ3VzZXInLCAn6K6i5Y2VIDEwMDEg546w5Zyo5Yiw5ZOq5LqG77yfJyksCl0KCmRlZiBtc2dfdGV4dChyb2xlLCBjb250ZW50KToKICAgIHJldHVybiBmJ1t7cm9sZX1dIHtjb250ZW50fScKCnByaW50KCctLS0g5Y6f5aeL5a+56K+d77yI5oyJ6aG65bqP5ou85o6l77yJLS0tJykKZnVsbCA9ICdcbicuam9pbihtc2dfdGV4dChyLCBjKSBmb3IgciwgYyBpbiBISVNUT1JZKQpwcmludChmdWxsKQpwcmludChmJ+aAu+Wtl+espuaVsDoge2xlbihmdWxsKX1cbicpCgojIC0tLS0g562W55WlMe+8mua7keWKqOeql+WPo++8jOWPquS/neeVmeacgOi/kSBOIOi9riAtLS0tCmRlZiBzbGlkaW5nX3dpbmRvdyhoaXN0b3J5LCBuPTQpOgogICAgcmV0dXJuIGhpc3RvcnlbLW46XQoKIyAtLS0tIOetlueVpTLvvJrmjInlhbPplK7or43nm7jlhbPmgKfnrZvpgInvvIjkv53nlZnkuI7lvZPliY3pl67popjnm7jlhbPnmoTljoblj7LvvIktLS0tCmRlZiBrZXl3b3JkX2ZpbHRlcihoaXN0b3J5LCBxdWVyeSwgdG9wbj0zKToKICAgIGtleXMgPSBzZXQocmUuZmluZGFsbChyJ1xkK3xbXHU0ZTAwLVx1OWZmZl17Mn0nLCBxdWVyeSkpCiAgICBzY29yZWQgPSBbXQogICAgZm9yIGksIChyb2xlLCBjb250ZW50KSBpbiBlbnVtZXJhdGUoaGlzdG9yeSk6CiAgICAgICAgc2NvcmUgPSBzdW0oMSBmb3IgayBpbiBrZXlzIGlmIGsgaW4gY29udGVudCkKICAgICAgICBzY29yZWQuYXBwZW5kKChzY29yZSwgaSwgKHJvbGUsIGNvbnRlbnQpKSkKICAgIHBpY2tlZCA9IHNvcnRlZChzY29yZWQsIGtleT1sYW1iZGEgeDogKC14WzBdLCAteFsxXSkpWzp0b3BuXQogICAgcmV0dXJuIFtwWzJdIGZvciBwIGluIHNvcnRlZChwaWNrZWQsIGtleT1sYW1iZGEgeDogeFsxXSldICAjIOaMieWOn+mhuuW6j+i/lOWbngoKIyAtLS0tIOetlueVpTPvvJrmkZjopoHljovnvKnigJTigJTmiorlpJrova7lkIjlubbmiJDkuIDlj6XopoHngrkgLS0tLQpkZWYgc3VtbWFyaXplKGhpc3RvcnkpOgogICAgIyDnroDljJbniYjvvJrmir3lj5bmiYDmnInlh7rnjrDnmoTorqLljZXlj7cgKyDlhbPplK7nu5Porrror40KICAgIHRleHQgPSAnICcuam9pbihjIGZvciBfLCBjIGluIGhpc3RvcnkpCiAgICBvcmRlcnMgPSBzb3J0ZWQoc2V0KHJlLmZpbmRhbGwocidcZHszLH0nLCB0ZXh0KSkpCiAgICBrZXl3b3JkcyA9IFtrIGZvciBrIGluIFsn5Y+R6LSnJywgJ+aUueWcsOWdgCcsICfnlJ/mlYgnLCAn56ev5YiGJ10gaWYgayBpbiB0ZXh0XQogICAgcmV0dXJuIGYn5Y6G5Y+y6KaB54K5OiDmtonlj4rorqLljZUgeyIsIi5qb2luKG9yZGVycyl977yb6K6o6K666L+HIHsi44CBIi5qb2luKGtleXdvcmRzKX3jgIInCgpxdWVyeSA9ICforqLljZUgMTAwMSDnjrDlnKjliLDlk6rkuobvvJ8nCndpbiA9IHNsaWRpbmdfd2luZG93KEhJU1RPUlksIDQpCmtmID0ga2V5d29yZF9maWx0ZXIoSElTVE9SWSwgcXVlcnksIDMpCnN1bW1hcnkgPSBzdW1tYXJpemUoSElTVE9SWSkKCnByaW50KCctLS0g562W55WlMe+8mua7keWKqOeql+WPo++8iOacgOi/kTTova7vvIktLS0nKQpwcmludCgnXG4nLmpvaW4obXNnX3RleHQociwgYykgZm9yIHIsIGMgaW4gd2luKSkKcHJpbnQoZiflrZfnrKbmlbA6IHtsZW4oY2hyKDEwKS5qb2luKG1zZ190ZXh0KHIsYykgZm9yIHIsYyBpbiB3aW4pKX1cbicpCgpwcmludCgnLS0tIOetlueVpTLvvJrlhbPplK7or43nrZvpgInvvIjkuI7lvZPliY3pl67popjnm7jlhbPvvIktLS0nKQpwcmludCgnXG4nLmpvaW4obXNnX3RleHQociwgYykgZm9yIHIsIGMgaW4ga2YpKQpwcmludChmJ+Wtl+espuaVsDoge2xlbihjaHIoMTApLmpvaW4obXNnX3RleHQocixjKSBmb3IgcixjIGluIGtmKSl9XG4nKQoKcHJpbnQoJy0tLSDnrZbnlaUz77ya5pGY6KaB5Y6L57ypIC0tLScpCnByaW50KHN1bW1hcnkpCnByaW50KGYn5a2X56ym5pWwOiB7bGVuKHN1bW1hcnkpfVxuJykKCiMgLS0tLSDlr7nmr5TooaggLS0tLQpwcmludCgnPT09IOS4ieenjeetlueVpeWvueavlCA9PT0nKQpwcmludChmJ3si562W55WlIjo8MTR9eyLlrZfnrKbmlbAiOjwxMH17IuS/neeVmeezu+e7n+aPkOekuiI6PDE0fXsi6YCC5ZCI5Zy65pmvIjo8MjB9JykKcHJpbnQoJy0nICogNjApCnByaW50KGYneyLljp/lp4vlhajph48iOjwxNH17bGVuKGZ1bGwpOjwxMH17IuaYryI6PDE0fXsi56qX5Y+j5YWF6Laz5pe2Ijo8MjB9JykKcHJpbnQoZid7Iua7keWKqOeql+WPoyI6PDE0fXtsZW4oY2hyKDEwKS5qb2luKG1zZ190ZXh0KHIsYykgZm9yIHIsYyBpbiB3aW4pKTo8MTB9eyLlkKYo6ZyA5by65Yi25L+d55WZKSI6PDE0fXsi6L+e57ut5a+56K+dIjo8MjB9JykKcHJpbnQoZid7IuWFs+mUruivjeetm+mAiSI6PDE0fXtsZW4oY2hyKDEwKS5qb2luKG1zZ190ZXh0KHIsYykgZm9yIHIsYyBpbiBrZikpOjwxMH17IuinhuaDheWGtSI6PDE0fXsi5aSa5Li76aKY6ZW/5a+56K+dIjo8MjB9JykKcHJpbnQoZid7IuaRmOimgeWOi+e8qSI6PDE0fXtsZW4oc3VtbWFyeSk6PDEwfXsi5Y+v5bm25YWlIjo8MTR9eyLotoXplb/ljoblj7IiOjwyMH0nKQoKcHJpbnQoJ1xuPT09IOimgeeCuSA9PT0nKQpwcmludCgnMS4g5LiK5LiL5paH56qX5Y+j5pyJ6ZmQ77yM5YWo6YeP5aGe5YWl5pei6LS56ZKx5Y+I5Lya6KKr5peg5YWz5L+h5oGv5bmy5omw44CCJykKcHJpbnQoJzIuIHN5c3RlbSDmj5DnpLrpgJrluLjlv4Xpobvkv53nlZnvvJvmu5Hliqjnqpflj6PopoHlsI/lv4PkuKLmjonlroPjgIInKQpwcmludCgnMy4g5Y6L57yp5LiN5piv5Yig5a2X77yM6ICM5piv5L+d55WZ5a+55b2T5YmN5Lu75Yqh5pyJ55So55qE5L+h5oGv44CCJykK" />

实验展示了三种具体策略的实现：

- **滑动窗口**：`history[-4:]` 取最近 4 轮，简单直接；
- **关键词筛选**：从当前问题提取关键词，给历史打分，取相关的几条；
- **摘要压缩**：抽取订单号和主题词，把多轮压成一句话。

| 策略 | 信息保留 | 成本 | 实现难度 | 典型场景 |
|---|---|---|---|---|
| 全量输入 | 最全 | 最高 | 最低 | 短对话 |
| 滑动窗口 | 近期为主 | 低 | 低 | 客服连续对话 |
| 相关性筛选 | 按问题挑 | 中 | 中 | 多主题咨询 |
| 摘要压缩 | 要点级 | 最低 | 高 | 超长会话 |

### 5.3 设计上下文策略的三个原则

1. **系统提示优先保留**：`system` 消息定义行为边界，不能被窗口截断；
2. **按任务选策略**：客服对话用滑动窗口，知识问答用相关性筛选（或 RAG），长会话用摘要；
3. **压缩要有损但可控**：结构化摘要（固定字段）比自由文本更稳定，也更容易校验。

::: warning 别把压缩和检索混为一谈
摘要压缩是把历史「压成一段话」，信息会永久丢失；RAG 是把文档「切成块存起来，用时检索原文」，信息可回溯。需要逐字依据时（合同、法条），必须用 RAG 而不是摘要。
:::


### 3.4 校验错误的分类与处理优先级

不是所有校验错误都同等严重。把错误分级，能让你设计更有针对性的兜底策略：

| 错误级别 | 例子 | 能否自动修复 | 建议处理 |
|---|---|---|---|
| 语法级 | JSON 不完整、有多余逗号 | 高 | 清洗后重试，或截取有效片段 |
| 结构级 | 缺字段、字段名拼错 | 中 | 带错误信息重试 1~2 次 |
| 取值级 | 枚举值非法、类型不符 | 中 | 把合法取值范围拼进提示词重试 |
| 语义级 | 字段值自相矛盾（日期倒挂） | 低 | 转人工或返回默认值 |

语法级错误最常见，也最容易修。很多模型会在 JSON 前后加说明文字或代码围栏，一个典型的清洗函数是：

```python
import json

def extract_json(text):
    # 去掉 markdown 代码围栏
    text = text.replace('```json', '').replace('```', '')
    # 截取第一个 { 到最后一个 }
    start = text.find('{')
    end = text.rfind('}')
    if start == -1 or end == -1:
        raise ValueError('输出里找不到 JSON 对象')
    return json.loads(text[start:end+1])
```

::: warning 重试要有上限
带错误重试很有效，但必须有次数上限（通常 1~3 次）和超时控制。否则模型持续输出错误格式时，你的服务会被重试循环拖垮，token 费用也会失控。每次重试都要记录日志，便于事后分析模型为什么总是犯同一类错误。
:::

### 4.3 模板管理的目录结构

把提示词从代码里抽出来独立管理，是工程化的第一步。一个推荐的项目结构：

```
llm-app/
├── prompts/
│   ├── ticket_classify/
│   │   ├── v1.txt          # 初版
│   │   ├── v2.txt          # 加角色与约束
│   │   ├── v3.txt          # 加 few-shot
│   │   └── meta.yaml       # # 每版的说明、hash、上线时间
│   ├── summarize/
│   │   └── v1.txt
│   └── registry.py          # # 加载与管理模板
├── src/
│   ├── pipeline.py          # # 业务逻辑，只调用 registry
│   └── validator.py         # # Schema 校验
└── tests/
    └── test_prompts.py      # # 模板渲染与校验的单元测试
```

`meta.yaml` 记录元信息：

```yaml
name: ticket_classify
current: v3
versions:
  v1: { note: "初版，只有任务", hash: "24b112b9", deployed: "2024-01-10" }
  v2: { note: "加角色与结构化约束", hash: "83f8fb8a", deployed: "2024-01-15" }
  v3: { note: "加 few-shot，准确率提升 8%", hash: "a1c2d3e4", deployed: "2024-02-01" }
```

这样做的好处是：**提示词变更可以像代码一样 review**。改一行提示词要提 PR、走 review、跑测试，避免「有人偷偷改了线上提示词但没人知道」。

### 5.4 多轮对话中的结构化状态

上下文管理不只是「传消息列表」，很多应用需要维护一个**结构化会话状态**。例如订票助手要记住：出发地、目的地、日期、乘客数、是否已确认。把这些字段单独存起来，每轮按需注入提示词，比让模型从对话历史里重新推断可靠得多。

```python
session = {
    "origin": "北京",
    "destination": "上海",
    "date": "2024-05-20",
    "passengers": 2,
    "confirmed": False,
}

def render_state(session):
    lines = ["当前会话状态："]
    for k, v in session.items():
        lines.append(f"  {k}: {v}")
    return "\n".join(lines)
```

每轮调用时，把 `render_state(session)` 作为系统消息的一部分传给模型。模型不需要从十几轮对话里「回忆」乘客数，状态一目了然。对话结束后，再从模型的结构化输出里更新状态字段。

::: tip 状态字段是上下文压缩的终极形态
如果说摘要压缩是把历史压成一段自然语言，那么结构化状态就是把历史压成一组精确字段。它信息密度更高、可校验、可程序化更新。在设计复杂对话系统时，优先考虑「哪些信息必须结构化保存」，再决定剩余历史怎么处理。
:::


### 3.5 结构化输出的测试策略

提示词和 Schema 确定后，如何保证后续修改不把输出格式改坏？答案是给结构化输出写单元测试。很多团队只测业务逻辑，忽略了「模型输出层」的测试，结果一次提示词微调就让下游解析全线崩溃。

一个最小测试集应该覆盖三类样本：

```python
CASES = [
    # (名称, 模拟输出, 是否应通过)
    ('标准输出', '{"category":"物流","priority":"高","suggestion":"已联系快递"}', True),
    ('多余解释', '好的，结果是：{"category":"退款","priority":"中","suggestion":"请等待"}', False),
    ('字段缺失', '{"category":"咨询","priority":"低"}', False),
    ('枚举非法', '{"category":"投诉","priority":"高","suggestion":"转人工"}', False),
    ('类型错误', '{"category":"质量","priority":1,"suggestion":"换货"}', False),
]

for name, text, should_pass in CASES:
    try:
        obj = extract_json(text)
        errs = validate(obj, SCHEMA)
        passed = not errs
    except Exception:
        passed = False
    ok = (passed == should_pass)
    print(f'{name}: {"符合预期" if ok else "意外结果"} (通过={passed})')
```

这三类样本分别对应：

1. **正常样本**：验证 happy path，确保标准输出能被正确解析和校验；
2. **格式异常样本**：代码围栏、前后解释、截断 JSON——测试清洗逻辑的鲁棒性；
3. **语义异常样本**：缺字段、错类型、非法枚举——测试校验器能否拦住脏数据。

::: tip 把失败样本变成回归测试
每次线上出现一次「模型输出格式诡异」的事故，就把那次的输出存下来，加进测试集。日积月累，这个测试集就是模型输出质量的安全网。提示词改动后跑一遍测试，立刻知道有没有回归。
:::

### 5.5 上下文策略的组合使用

四种上下文策略不是互斥的，生产系统往往组合使用。一个典型的 layered（分层）设计：

```
第 1 层：系统提示（始终常驻，不截断）
          ↓
第 2 层：结构化会话状态（订单号、用户偏好等，始终注入）
          ↓
第 3 层：摘要区（超过 N 轮的早期历史，压成结构化摘要）
          ↓
第 4 层：近期对话（滑动窗口，最近 6~10 轮原文）
          ↓
第 5 层：当前问题（原文）
```

每一层的「稳定性」不同：系统提示和结构化状态最稳定，几乎不变；近期对话最动态。分层的好处是——即使近期对话被截断，关键事实（第 2 层）依然在，模型不会「忘记」用户已经确认的信息。

实现时的注意点：

- **摘要更新时机**：每当滑动窗口要挤出旧消息时，先把被挤出的内容并入摘要；
- **摘要要有结构**：用固定字段（已确认事实、待解决问题、用户偏好），不要用自由文本；
- ** token 预算分配**：先给系统提示和状态留足空间，剩余预算在摘要和近期对话之间分配；
- **可观测性**：记录每轮实际注入了哪些内容，出问题时能复现当时的上下文。

这种分层设计兼顾了「信息完整」与「成本可控」，是复杂对话系统的常见骨架。

## 6. 把结构化输出与上下文串起来

一个完整的对话式应用，数据流是这样的：

```mermaid
flowchart TD
    A[用户消息] --> B{上下文管理}
    B -->|历史过长| C[滑动窗口/摘要压缩]
    B -->|正常| D[拼装历史]
    C --> D
    D --> E[模板引擎渲染\n版本化提示词]
    E --> F[调用模型]
    F --> G[解析 + Schema 校验]
    G -->|通过| H[输出结果]
    G -->|失败| I[带错误重试]
    I --> F
    H --> J[写入对话历史]
    J --> A
```

这个闭环里，结构化输出保证了「结果可用」，上下文管理保证了「输入可控」，模板版本化保证了「变更可追溯」。三者合起来，才是一个能上线的系统，而不是一段 demo 代码。


### 7.1 从 demo 到服务的清单

把上面的闭环从示例代码变成线上服务，还需要补齐几件事：

- **超时与重试**：模型调用设置合理超时，瞬时失败做指数退避重试；
- **并发控制**：限制同时进行的模型请求数，避免打爆配额；
- **日志与追踪**：记录每轮的完整提示词、模型输出、校验结果，便于问题复现；
- **成本控制**：统计每次会话的 token 消耗，设置单用户配额；
- **灰度发布**：提示词新版本先小流量验证，指标达标再全量切换。

这些工程措施不产生新功能，却决定了系统能不能稳定跑下去。提示词写得再漂亮，没有超时控制和日志，线上出一次故障就够你排查一整天。

## 7. 本课小结与自检

你现在应该能回答：

1. 结构化输出的「三道防线」分别是什么？各自解决什么问题？
2. 为什么 `json.loads` 成功不代表输出合规？Schema 校验补了哪些空白？
3. 模型输出带代码围栏或解释文字时，怎么处理？
4. 提示词模板版本化解决了哪四个工程需求？
5. 四种上下文管理策略各适合什么场景？系统提示为什么要优先保留？
6. 摘要压缩和 RAG 有什么本质区别？什么时候必须用 RAG？

<details>
<summary>点击看参考答案</summary>

1. 提示词约束（软约束，告诉模型格式）、解析与校验（json.loads + Schema，程序判定合规）、失败处理（带错误重试、约束解码、降级兜底）。提示词提高合规概率，校验守住质量底线，失败处理保证系统不因脏数据崩溃。
2. json.loads 只验证「是合法 JSON」，不验证字段是否齐全、类型是否正确、枚举是否合法、长度是否超限。Schema 校验补齐这些业务结构检查。
3. 解析前清洗：去掉 ```json 围栏标记，截取第一个 `{` 到最后一个 `}` 的内容；或直接用支持 JSON mode / function calling 的 API 强制结构化生成。
4. 可追溯（版本+hash+说明定位线上问题）、可回滚（新版本失效切回）、可对比（A/B 测试）、可复用（模板与变量分离）。
5. 全量适合短对话；滑动窗口适合连续对话；相关性筛选适合多主题咨询；摘要压缩适合超长会话。系统提示定义行为边界，被截断会导致模型行为失控，所以必须常驻。
6. 摘要压缩有损、不可回溯；RAG 存原文分片、检索时可回溯原文。合同、法条、医疗等要求逐字依据的场景必须用 RAG，不能用摘要。

</details>

## 8. 下一课提示

到这里，阶段 4 的提示词工程就完整了。但模型的内置知识有截止日期，也不了解你的私有文档。阶段 5 我们将学习 RAG——让模型「开卷考试」，先检索你的文档，再基于检索结果生成带引用的答案。
