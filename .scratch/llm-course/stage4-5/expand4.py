# -*- coding: utf-8 -*-
import io
P = r'E:\code\project\python-study\.scratch\llm-course\stage4-5\gen_docs.py'
src = io.open(P, encoding='utf-8').read()
add = r'''
### 7.1 从 demo 到服务的清单

把上面的闭环从示例代码变成线上服务，还需要补齐几件事：

- **超时与重试**：模型调用设置合理超时，瞬时失败做指数退避重试；
- **并发控制**：限制同时进行的模型请求数，避免打爆配额；
- **日志与追踪**：记录每轮的完整提示词、模型输出、校验结果，便于问题复现；
- **成本控制**：统计每次会话的 token 消耗，设置单用户配额；
- **灰度发布**：提示词新版本先小流量验证，指标达标再全量切换。

这些工程措施不产生新功能，却决定了系统能不能稳定跑下去。提示词写得再漂亮，没有超时控制和日志，线上出一次故障就够你排查一整天。
'''
anchor = '\n## 7. 本课小结与自检\n\n你现在应该能回答：\n\n1. 结构化输出的「三道防线」分别是什么？'
assert src.count(anchor) == 1
src = src.replace(anchor, '\n' + add + anchor, 1)
io.open(P, 'w', encoding='utf-8').write(src)
print('added final section')
