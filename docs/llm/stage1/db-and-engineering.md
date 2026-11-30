# 阶段1 第6课 · 数据库与工程习惯

> 上一课我们让函数能通过网络被调用了。但服务一停，所有数据都消失在内存里——这显然不能叫「应用」。这一课我们给你的程序装上记忆：用 `sqlite3` 把数据存下来，用配置管理让同一份代码在不同环境跑，用日志让程序「说话」，用 Git 让改动可追溯。
> 这些内容常被当成「杂活」草草带过，但它们决定了你的项目是「一次性的脚本」还是「能长期维护的系统」。我们依旧先跑实验，从最裸的 SQL 开始。

## 1. 诊断式开篇：为什么「能跑」和「能维护」是两回事

看两段代码：

```python
# 版本 A：能跑
def save_note(title):
    with open('notes.txt', 'a') as f:
        f.write(title + '\n')
```

```python
# 版本 B：能维护
def save_note(db, title: str, tag: str = 'general') -> int:
    cur = db.execute(
        'INSERT INTO note (title, tag) VALUES (?, ?)', (title, tag)
    )
    db.commit()
    return cur.lastrowid
```

版本 A 在小脚本里完全够用，但只要需求稍微复杂——「按标签查」「统计数量」「两个人同时写」「删掉第 3 条」——文本文件的方案就立刻崩塌。你需要手写解析、手写查找、还要自己解决并发写冲突。这些正是数据库几十年来替你解决的问题。

再看工程层面。假设你把模型 API 的密钥直接写在代码第 12 行，然后 `git push` 到公开仓库——几分钟内就会有人用你的额度刷账单。或者你改了三处代码，跑不通了，却记不清是哪一处引入的问题。这些都不是「算法问题」，而是**工程习惯问题**。

**诊断问题**：SQL 到底在做什么？为什么 ORM 动不动就出现在项目里？配置、日志、Git 分别解决什么痛点？

先跑实验，把 SQL 的每一面看清。

## 2. 先跑实验：sqlite3 内存库全链路

<CodeRunner label="实验 6-1：sqlite3 内存库建表、增删改查与事务" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IHNxbGl0ZTMKCnByaW50KCc9PT0g5a6e6aqMIDYtMe+8mnNxbGl0ZTMg5YaF5a2Y5bqT5bu66KGo44CB5aKe5Yig5pS55p+l5LiO5LqL5YqhID09PVxuJykKCmNvbm4gPSBzcWxpdGUzLmNvbm5lY3QoJzptZW1vcnk6JykKY29ubi5yb3dfZmFjdG9yeSA9IHNxbGl0ZTMuUm93Cgpjb25uLmV4ZWN1dGUoJycnCkNSRUFURSBUQUJMRSBub3RlICgKICAgIGlkICAgICAgIElOVEVHRVIgUFJJTUFSWSBLRVkgQVVUT0lOQ1JFTUVOVCwKICAgIHRpdGxlICAgIFRFWFQgICAgTk9UIE5VTEwsCiAgICB0YWcgICAgICBURVhUICAgIERFRkFVTFQgJ3VuY2xhc3NpZmllZCcsCiAgICBzY29yZSAgICBJTlRFR0VSIENIRUNLIChzY29yZSA+PSAwIEFORCBzY29yZSA8PSAxMDApLAogICAgY3JlYXRlZCAgVEVYVCAgICBOT1QgTlVMTAopCicnJykKcHJpbnQoJ1sxXSDlu7rooajlrozmiJA6IG5vdGUoaWQsIHRpdGxlLCB0YWcsIHNjb3JlLCBjcmVhdGVkKScpCgpyb3dzID0gWwogICAgKCdSQUcg5YWl6ZeoJywgICAnbGxtJywgIDk1LCAnMjAyNi0xMS0wMScpLAogICAgKCdGYXN0QVBJIOi3r+eUsScsICd3ZWInLCA4OCwgJzIwMjYtMTEtMDMnKSwKICAgICgnU1FMIOazqOWFpScsICAgJ3NlYycsICA2MCwgJzIwMjYtMTEtMDUnKSwKICAgICgn5ZCR6YeP5pWw5o2u5bqTJywgICdsbG0nLCAgOTIsICcyMDI2LTExLTA3JyksCl0KY29ubi5leGVjdXRlbWFueSgnSU5TRVJUIElOVE8gbm90ZSAodGl0bGUsIHRhZywgc2NvcmUsIGNyZWF0ZWQpIFZBTFVFUyAoPywgPywgPywgPyknLCByb3dzKQpjb25uLmNvbW1pdCgpCnByaW50KGYnWzJdIOaPkuWFpSB7bGVuKHJvd3MpfSDmnaHorrDlvZXvvIxjb21taXQg5bey6JC955uYJykKCnByaW50KCdcblszXSDmn6Xor6Llhajpg6jvvIhTRUxFQ1QgKu+8iScpCmZvciByIGluIGNvbm4uZXhlY3V0ZSgnU0VMRUNUIGlkLCB0aXRsZSwgdGFnLCBzY29yZSBGUk9NIG5vdGUgT1JERVIgQlkgaWQnKToKICAgIHByaW50KGYnICAje3JbImlkIl19ICB7clsidGl0bGUiXTo8MTZ9IHRhZz17clsidGFnIl06PDEyfSBzY29yZT17clsic2NvcmUiXX0nKQoKcHJpbnQoJ1xuWzRdIOadoeS7tuafpeivoiArIOaOkuW6jyArIOmZkOWItu+8iFdIRVJFIC8gT1JERVIgQlkgLyBMSU1JVO+8iScpCmZvciByIGluIGNvbm4uZXhlY3V0ZSgiU0VMRUNUIHRpdGxlLCBzY29yZSBGUk9NIG5vdGUgV0hFUkUgdGFnID0gJ2xsbScgT1JERVIgQlkgc2NvcmUgREVTQyBMSU1JVCAzIik6CiAgICBwcmludChmJyAge3JbInRpdGxlIl06PDE2fSAtPiB7clsic2NvcmUiXX0nKQoKcHJpbnQoJ1xuWzVdIOiBmuWQiOe7n+iuoe+8iENPVU5UIC8gQVZHIC8gTUFY77yJJykKYWdnID0gY29ubi5leGVjdXRlKCdTRUxFQ1QgQ09VTlQoKikgQVMgbiwgQVZHKHNjb3JlKSBBUyBhdmdfcywgTUFYKHNjb3JlKSBBUyBtYXhfcyBGUk9NIG5vdGUnKS5mZXRjaG9uZSgpCnByaW50KGYnICDmgLvmlbA9e2FnZ1sibiJdfSAg5bmz5Z2H5YiGPXthZ2dbImF2Z19zIl06LjFmfSAg5pyA6auY5YiGPXthZ2dbIm1heF9zIl19JykKCnByaW50KCdcbls2XSDliIbnu4TvvIhHUk9VUCBCWe+8iScpCmZvciByIGluIGNvbm4uZXhlY3V0ZSgnU0VMRUNUIHRhZywgQ09VTlQoKikgQVMgbiBGUk9NIG5vdGUgR1JPVVAgQlkgdGFnIE9SREVSIEJZIHRhZycpOgogICAgcHJpbnQoZicgIHRhZz17clsidGFnIl06PDEyfSBjb3VudD17clsibiJdfScpCgpwcmludCgnXG5bN10g5LqL5Yqh5Zue5rua5ryU56S6JykKdHJ5OgogICAgY29ubi5leGVjdXRlKCJVUERBVEUgbm90ZSBTRVQgc2NvcmUgPSBzY29yZSArIDEwIFdIRVJFIHRhZyA9ICdsbG0nIikKICAgIGNvbm4uZXhlY3V0ZSgiSU5TRVJUIElOVE8gbm90ZSAodGl0bGUsIHNjb3JlLCBjcmVhdGVkKSBWQUxVRVMgKCdiYWQgcm93JywgLTUsICcyMDI2LTExLTMwJykiKQogICAgY29ubi5jb21taXQoKQpleGNlcHQgc3FsaXRlMy5JbnRlZ3JpdHlFcnJvciBhcyBlOgogICAgY29ubi5yb2xsYmFjaygpCiAgICBwcmludChmJyAg5o2V6I63IEludGVncml0eUVycm9yOiB7ZX0nKQogICAgcHJpbnQoJyAg5beyIHJvbGxiYWNr77yMc2NvcmUg5pu05paw6KKr5pKk6ZSAJykKCnIgPSBjb25uLmV4ZWN1dGUoIlNFTEVDVCBzY29yZSBGUk9NIG5vdGUgV0hFUkUgdGl0bGUgPSAnUkFHIOWFpemXqCciKS5mZXRjaG9uZSgpCnByaW50KGYnICDlm57mu5rlkI7jgIxSQUcg5YWl6Zeo44CNc2NvcmUgPSB7clsic2NvcmUiXX3vvIjku43mmK8gOTXvvIzor7TmmI7lm57mu5rnlJ/mlYjvvIknKQoKcHJpbnQoJ1xuWzhdIOWPguaVsOWMluafpeivoumYsuazqOWFpea8lOekuicpCnBheWxvYWQgPSAibGxtJyBPUiAnMSc9JzEiCnNhZmUgPSBjb25uLmV4ZWN1dGUoJ1NFTEVDVCBDT1VOVCgqKSBBUyBuIEZST00gbm90ZSBXSEVSRSB0YWcgPSA/JywgKHBheWxvYWQsKSkuZmV0Y2hvbmUoKQpwcmludChmJyAg5oG25oSP5Y+C5pWwID0ge3BheWxvYWQhcn0nKQpwcmludChmJyAg5Y+C5pWw5YyW5p+l6K+i57uT5p6cIG49e3NhZmVbIm4iXX3vvIjkuLogMO+8jOazqOWFpeiiq+aMoeS9j++8iScpCgpjb25uLmNsb3NlKCkKcHJpbnQoJ1xuLS0tIOe7k+iuuiAtLS0nKQpwcmludCgnc3FsaXRlMyDnlKggOm1lbW9yeTog5Y2z5Y+v5b6X5Yiw5a6M5pW0IFNRTCDlvJXmk47vvJvlj4LmlbDljJYgPyDmmK/pmLLms6jlhaXlupXnur/vvJsnKQpwcmludCgnY29tbWl0L3JvbGxiYWNrIOWIkuWumuWOn+WtkOi+ueeVjOKAlOKAlE9STSDlj6rmmK/miorov5nlpZcgU1FMIOWMheijheaIkOWvueixoeaTjeS9nOOAgicpCg==" />

实验 6-1 用 `sqlite3.connect(':memory:')` 创建了一个**只存在于内存里的数据库**——不需要安装任何服务，一行代码就有完整的 SQL 引擎。它依次演示了：

| 步骤 | SQL / 机制 | 对应现实中的需求 |
|---|---|---|
| 建表 | `CREATE TABLE note (...)` | 定义数据结构与约束 |
| 批量插入 | `executemany` + `?` 占位符 | 导入数据、防止注入 |
| 条件查询 | `WHERE tag = 'llm'` | 按条件筛选笔记 |
| 排序限制 | `ORDER BY score DESC LIMIT 3` | 「分数最高的前 N 条」 |
| 聚合 | `COUNT/AVG/MAX` | 统计报表 |
| 分组 | `GROUP BY tag` | 按类别汇总 |
| 事务 | `commit` / `rollback` | 保证一组操作要么全成要么全不成 |
| 防注入 | 参数化查询 | 挡住恶意输入 |

::: tip `:memory:` 的妙用
`:memory:` 让数据库只活在进程内存里，进程结束即消失。这特别适合**测试和教学**——实验 6-1 跑完不留任何文件。真实项目里把连接串换成文件路径（如 `notes.db`）就变成持久化存储，其余代码一个字都不用改。
:::

实验里最值得停下来看的是**事务回滚**那一段。代码先给所有 `llm` 标签的笔记加了 10 分，再插入一条 `score=-5` 的非法记录（违反 `CHECK` 约束）。异常触发后调用 `rollback()`，你会发现「RAG 入门」的分数仍是原来的 95——**加 10 分的操作也被撤销了**。这就是事务的原子性：一组操作绑在一起，失败就整体回退。

::: warning 忘了 commit 是头号新手坑
`sqlite3` 默认不会自动提交。你执行了 `INSERT`，查询也能看到，但程序一退出数据就没了——因为没 `commit()`。养成习惯：写操作后显式 `conn.commit()`，或者用 `with conn:` 上下文自动管理。
:::

### 2.1 参数化查询：不是「拼接字符串」

实验最后一段演示了防注入。如果按字符串拼接：

```python
# 危险！永远别这么写
sql = f"SELECT * FROM note WHERE tag = '{user_input}'"
```

用户传 `llm' OR '1'='1`，SQL 就变成 `WHERE tag = 'llm' OR '1'='1'`——条件恒真，整张表都被读出来。而参数化写法：

```python
conn.execute('SELECT * FROM note WHERE tag = ?', (user_input,))
```

数据库驱动会把 `user_input` **当作纯数据**绑定，不管里面有什么引号或关键字，都不会改变 SQL 结构。实验里恶意参数查出的条数是 0，证明注入被挡住了。**任何来自用户、文件、网络的字符串进 SQL，都必须走参数化。**

## 3. 讲透原理：从 SQL 到 ORM

### 3.1 SQL 是一张表，ORM 是一层翻译

SQL 已经存在了半个世纪，它描述「我要什么数据」而不是「怎么拿」。核心概念对应关系如下：

| 概念 | 例子 | 类比 |
|---|---|---|
| 表 (table) | `note` | 一个 Excel 工作表 |
| 行 (row) | 一条笔记 | 工作表里的一行 |
| 列 (column) | `title`, `tag` | 工作表里的列 |
| 主键 (PK) | `id` | 每行唯一的身份证号 |
| 约束 | `NOT NULL`, `CHECK` | 数据录入规则 |
| 索引 | `CREATE INDEX` | 书的目录，加速查找 |

**ORM**（Object-Relational Mapping，对象关系映射）做的事，就是把「表里的行」映射成「编程语言里的对象」。比如用 SQLAlchemy 风格：

```python
class Note(Base):
    __tablename__ = 'note'
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    tag = Column(String, default='general')

# 用对象操作代替手写 SQL
note = Note(title='ORM 原理', tag='tech')
session.add(note)
session.commit()
print(note.id)  # 自动生成的主键
```

::: tip ORM 和 Pydantic 是同一思路
第 5 课 Pydantic 把「请求数据」声明成带类型的模型；ORM 把「数据库行」声明成带类型的类。两者都是**用声明代替手工检查**。理解了 Pydantic，ORM 就是换了个场景的熟人。
:::

::: warning ORM 不是银弹
ORM 让你少写 SQL，但**不懂 SQL 就用不好 ORM**。当查询变复杂（多表联查、聚合、窗口函数）时，ORM 生成的 SQL 可能很低效，你需要看懂它生成的语句才能优化。所以先学 SQL，再学 ORM——顺序不能反。
:::

### 3.2 工程习惯之一：配置管理

实验 6-2 把配置、日志、Mini-ORM 串在了一起：

<CodeRunner label="实验 6-2：配置管理 + 结构化日志 + 手搓 Mini-ORM" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IG9zCmltcG9ydCBzeXMKaW1wb3J0IGpzb24KaW1wb3J0IGxvZ2dpbmcKZnJvbSBkYXRhY2xhc3NlcyBpbXBvcnQgZGF0YWNsYXNzLCBmaWVsZApmcm9tIHR5cGluZyBpbXBvcnQgRGljdCwgQW55CgpwcmludCgnPT09IOWunumqjCA2LTLvvJrphY3nva7nrqHnkIYgKyDnu5PmnoTljJbml6Xlv5cgKyDmiYvmkJMgTWluaS1PUk0gPT09XG4nKQoKIyAtLS0tLS0tLS0tIDEpIOmFjee9rueuoeeQhu+8mueOr+Wig+WPmOmHjyA+IOm7mOiupOWAvCAtLS0tLS0tLS0tCkBkYXRhY2xhc3MKY2xhc3MgU2V0dGluZ3M6CiAgICBhcHBfbmFtZTogc3RyID0gJ2xsbS1kZW1vJwogICAgZGVidWc6IGJvb2wgPSBGYWxzZQogICAgZGJfcGF0aDogc3RyID0gJzptZW1vcnk6JwogICAgbW9kZWw6IHN0ciA9ICdncHQtNG8tbWluaScKICAgIHRpbWVvdXQ6IGludCA9IDMwCgogICAgQGNsYXNzbWV0aG9kCiAgICBkZWYgZnJvbV9lbnYoY2xzLCBlbnY6IERpY3Rbc3RyLCBzdHJdKToKICAgICAgICByYXcgPSBlbnYuZ2V0KCdBUFBfREVCVUcnLCAnZmFsc2UnKS5sb3dlcigpCiAgICAgICAgdHJ1dGh5ID0gcmF3IGluICgnMScsICd0cnVlJywgJ3llcycsICdvbicpCiAgICAgICAgcmV0dXJuIGNscygKICAgICAgICAgICAgYXBwX25hbWU9ZW52LmdldCgnQVBQX05BTUUnLCBjbHMuYXBwX25hbWUpLAogICAgICAgICAgICBkZWJ1Zz10cnV0aHksCiAgICAgICAgICAgIGRiX3BhdGg9ZW52LmdldCgnQVBQX0RCJywgY2xzLmRiX3BhdGgpLAogICAgICAgICAgICBtb2RlbD1lbnYuZ2V0KCdBUFBfTU9ERUwnLCBjbHMubW9kZWwpLAogICAgICAgICAgICB0aW1lb3V0PWludChlbnYuZ2V0KCdBUFBfVElNRU9VVCcsIGNscy50aW1lb3V0KSksCiAgICAgICAgKQoKY2ZnID0gU2V0dGluZ3MuZnJvbV9lbnYoeydBUFBfTkFNRSc6ICdub3RlLWFwaScsICdBUFBfREVCVUcnOiAndHJ1ZScsICdBUFBfVElNRU9VVCc6ICcxNSd9KQpwcmludCgnWzFdIOmFjee9ruWKoOi9ve+8iOeOr+Wig+WPmOmHj+imhueblum7mOiupOWAvO+8iScpCmZvciBrLCB2IGluIHZhcnMoY2ZnKS5pdGVtcygpOgogICAgcHJpbnQoZicgIHtrOjEwfSA9IHt2IXJ9JykKCiMgLS0tLS0tLS0tLSAyKSDnu5PmnoTljJbml6Xlv5cgLS0tLS0tLS0tLQpjbGFzcyBKc29uRm9ybWF0dGVyKGxvZ2dpbmcuRm9ybWF0dGVyKToKICAgIGRlZiBmb3JtYXQoc2VsZiwgcmVjb3JkKToKICAgICAgICByZXR1cm4ganNvbi5kdW1wcyh7CiAgICAgICAgICAgICdsZXZlbCc6IHJlY29yZC5sZXZlbG5hbWUsCiAgICAgICAgICAgICdsb2dnZXInOiByZWNvcmQubmFtZSwKICAgICAgICAgICAgJ21zZyc6IHJlY29yZC5nZXRNZXNzYWdlKCksCiAgICAgICAgfSwgZW5zdXJlX2FzY2lpPUZhbHNlKQoKbG9nZ2VyID0gbG9nZ2luZy5nZXRMb2dnZXIoJ2RlbW8nKQpsb2dnZXIuc2V0TGV2ZWwobG9nZ2luZy5ERUJVRykKbG9nZ2VyLmhhbmRsZXJzLmNsZWFyKCkKaCA9IGxvZ2dpbmcuU3RyZWFtSGFuZGxlcihzeXMuc3Rkb3V0KQpoLnNldEZvcm1hdHRlcihKc29uRm9ybWF0dGVyKCkpCmxvZ2dlci5hZGRIYW5kbGVyKGgpCgpwcmludCgnXG5bMl0g57uT5p6E5YyW5pel5b+X77yISlNPTiDooYzvvIzkvr/kuo7mnLrlmajph4fpm4bvvIknKQpsb2dnZXIuaW5mbygn5pyN5Yqh5ZCv5YqoJywgZXh0cmE9e30pCmxvZ2dlci53YXJuaW5nKCfotoXml7bph43or5UnLCBleHRyYT17fSkKbG9nZ2VyLmRlYnVnKCfosIPor5Xkv6Hmga8nLCBleHRyYT17fSkKCiMgLS0tLS0tLS0tLSAzKSBNaW5pLU9STe+8mueUqCBkaWN0IOaooeaLn+ihqOaYoOWwhCAtLS0tLS0tLS0tCkBkYXRhY2xhc3MKY2xhc3MgTm90ZToKICAgIGlkOiBpbnQKICAgIHRpdGxlOiBzdHIKICAgIHRhZzogc3RyID0gJ2dlbmVyYWwnCiAgICB0YWdzOiBsaXN0ID0gZmllbGQoZGVmYXVsdF9mYWN0b3J5PWxpc3QpCgpjbGFzcyBNaW5pT1JNOgogICAgZGVmIF9faW5pdF9fKHNlbGYpOgogICAgICAgIHNlbGYuX3N0b3JlID0ge30KCiAgICBkZWYgc2F2ZShzZWxmLCBub3RlKToKICAgICAgICBzZWxmLl9zdG9yZVtub3RlLmlkXSA9IG5vdGUKICAgICAgICByZXR1cm4gbm90ZQoKICAgIGRlZiBnZXQoc2VsZiwgaWQpOgogICAgICAgIHJldHVybiBzZWxmLl9zdG9yZS5nZXQoaWQpCgogICAgZGVmIGFsbChzZWxmKToKICAgICAgICByZXR1cm4gbGlzdChzZWxmLl9zdG9yZS52YWx1ZXMoKSkKCiAgICBkZWYgdG9fZGljdChzZWxmLCBub3RlKToKICAgICAgICByZXR1cm4geydpZCc6IG5vdGUuaWQsICd0aXRsZSc6IG5vdGUudGl0bGUsICd0YWcnOiBub3RlLnRhZ30KCm9ybSA9IE1pbmlPUk0oKQpvcm0uc2F2ZShOb3RlKDEsICdPUk0g5Y6f55CGJywgJ3RlY2gnKSkKb3JtLnNhdmUoTm90ZSgyLCAn5pel5b+X6KeE6IyDJywgJ2VuZ2luZWVyaW5nJykpCm9ybS5zYXZlKE5vdGUoMywgJ+mFjee9ruWIhuWxgicsICdlbmdpbmVlcmluZycpKQoKcHJpbnQoJ1xuWzNdIE1pbmktT1JNIOaTjeS9nCcpCnByaW50KGYnICBnZXQoMikgLT4ge29ybS50b19kaWN0KG9ybS5nZXQoMikpfScpCnByaW50KGYnICBjb3VudCAgLT4ge2xlbihvcm0uYWxsKCkpfScpCnByaW50KGYnICBhbGwgICAgLT4ge1tvcm0udG9fZGljdChuKSBmb3IgbiBpbiBvcm0uYWxsKCldfScpCgpwcmludCgnXG5bNF0g5o6o6I2Q6aG555uu57uT5p6EJykKdHJlZSA9ICcnJ3RleHQtY2xpLwrilJzilIDilIAgc3JjLwrilIIgICDilJzilIDilIAgX19pbml0X18ucHkK4pSCICAg4pSc4pSA4pSAIGNvbmZpZy5weSAgICAgICAjIOmFjee9ru+8mlNldHRpbmdzLmZyb21fZW52KCkK4pSCICAg4pSc4pSA4pSAIGxvZ2dlci5weSAgICAgICAjIOaXpeW/l++8mkpzb25Gb3JtYXR0ZXIK4pSCICAg4pSc4pSA4pSAIG1vZGVscy5weSAgICAgICAjIOaVsOaNruaooeWei++8mkBkYXRhY2xhc3MK4pSCICAg4pSc4pSA4pSAIHJlcG9zaXRvcnkucHkgICAjIOWtmOWPluWxgu+8mk1pbmlPUk0gLyBzcWxpdGUzCuKUgiAgIOKUlOKUgOKUgCBzZXJ2aWNlLnB5ICAgICAgIyDkuJrliqHpgLvovpHvvJrnvJbmjpLkuIrpnaLlh6DlsYIK4pSc4pSA4pSAIHRlc3RzLwrilIIgICDilJTilIDilIAgdGVzdF9zZXJ2aWNlLnB5CuKUnOKUgOKUgCAuZW52LmV4YW1wbGUK4pSc4pSA4pSAIHJlcXVpcmVtZW50cy50eHQK4pSU4pSA4pSAIFJFQURNRS5tZCcnJwpwcmludCh0cmVlKQoKcHJpbnQoJ1xuLS0tIOe7k+iuuiAtLS0nKQpwcmludCgn6YWN572u5YiG5bGC6YG/5YWN56Gs57yW56CB77yb57uT5p6E5YyW5pel5b+X6K6p5py65Zmo5Y+v6K+777ybT1JNIOaKiuOAjOihqOihjOOAjeWPmOOAjOWvueixoeOAje+8jCcpCnByaW50KCfkvYblupXlsYLku43mmK8gU1FM4oCU4oCU55CG6Kej5Y6f55CG5omN6IO955So5aW95Lu75L2VIE9STeOAgicpCg==" />

第一段演示了配置分层。核心原则是：**默认值写在代码里，环境差异交给环境变量**。

```python
@dataclass
class Settings:
    app_name: str = 'llm-demo'
    debug: bool = False
    model: str = 'gpt-4o-mini'

    @classmethod
    def from_env(cls, env):
        return cls(
            app_name=env.get('APP_NAME', cls.app_name),
            debug=env.get('APP_DEBUG', 'false').lower() in ('1', 'true', 'yes'),
            model=env.get('APP_MODEL', cls.model),
        )
```

这样同一份代码：本地开发用默认模型，生产环境设 `APP_MODEL=gpt-4o` 就切到更强的模型，测试环境设 `APP_DEBUG=true` 打开详细日志。**密钥、数据库地址、模型名称永远不要硬编码在源码里**——它们属于环境，不属于代码。

```mermaid
flowchart LR
    A[代码默认值] --> C[Settings 对象]
    B[环境变量 / .env] --> C
    C --> D[应用各模块读取 cfg.xxx]
    D --> E{环境不同?}
    E -->|改环境变量| F[无需改代码即可切换]
```

::: warning `.env` 文件要进 `.gitignore`
把密钥写进 `.env` 文件比写进代码好，但如果 `.env` 被提交到 Git，风险一样。务必在 `.gitignore` 里加上 `.env`，只提交 `.env.example`（里面放占位符，不放真实值）。
:::

### 3.3 工程习惯之二：结构化日志

`print()` 是最原始的日志。问题在于：它不可分级、不可过滤、没有时间戳，线上排查时毫无用处。实验 6-2 第二段用 `logging` + 自定义 `JsonFormatter` 输出了 JSON 行：

```json
{"level": "INFO", "logger": "demo", "msg": "服务启动"}
{"level": "WARNING", "logger": "demo", "msg": "超时重试"}
```

每一行都是合法 JSON。为什么这很重要？因为生产环境的日志会被 ELK、Loki 这类系统采集，**结构化日志可以直接按字段查询**：「找出过去一小时所有 level=ERROR 且 model=gpt-4o 的记录」。而 `print` 出来的纯文本只能靠正则硬猜。

日志级别的使用约定：

| 级别 | 用途 | 例子 |
|---|---|---|
| DEBUG | 开发期细节 | 「请求体是 {...}」 |
| INFO | 正常流程节点 | 「服务启动」「笔记已保存」 |
| WARNING | 可恢复的异常 | 「API 超时，准备重试」 |
| ERROR | 需要关注的错误 | 「模型调用失败」 |
| CRITICAL | 致命错误 | 「数据库无法连接」 |

::: tip 日志里别打敏感信息
Authorization 头、API 密钥、用户密码绝不能进日志。实验 5-1 里我们把 `Bearer demo-token` 打成 `Bearer ***`，就是这个道理。日志往往被更多人看到，且长期留存。
:::

### 3.4 工程习惯之三：Git 与项目结构

Git 解决的是「时间机器」问题：每次提交都是一个快照，改坏了可以回到过去，多人协作不会互相覆盖。三个最该养成的习惯：

```bash
git status          # 随时知道改了什么
git add . && git commit -m "feat: 添加笔记数据库层"   # 小步提交，说明清楚
git log --oneline   # 看清历史脉络
```

**提交信息要有意义**。"update"、"fix bug" 这种等于没写；好的信息像 `feat: 新增摘要接口` 或 `fix: 修复空文本校验`，一眼知道改了什么。

实验 6-2 最后打印了推荐的项目结构：

```
text-cli/
├── src/
│   ├── __init__.py
│   ├── config.py       # 配置：Settings.from_env()
│   ├── logger.py       # 日志：JsonFormatter
│   ├── models.py       # 数据模型：@dataclass
│   ├── repository.py   # 存取层：sqlite3 / ORM
│   └── service.py      # 业务逻辑：编排上面几层
├── tests/
│   └── test_service.py
├── .env.example        # 配置模板（无真实密钥）
├── .gitignore          # 排除 .env、__pycache__、.venv
├── requirements.txt
└── README.md
```

**分层的核心思想**：`service.py` 只管业务规则，不关心数据是从 SQLite 还是 API 来的；`repository.py` 只管存取，不关心业务规则。这样换数据库时只动 repository，改业务逻辑时只动 service。第 7 课的综合项目会完整走一遍这个结构。

## 4. 把三层串起来：一个带存储的接口

现在把第 5 课的接口和第 6 课的数据库连起来：

```python
# repository.py
import sqlite3

def init_db(path='notes.db'):
    conn = sqlite3.connect(path)
    conn.execute('''CREATE TABLE IF NOT EXISTS note
                    (id INTEGER PRIMARY KEY, title TEXT NOT NULL, tag TEXT)''')
    conn.commit()
    return conn

def add_note(conn, title, tag):
    cur = conn.execute('INSERT INTO note (title, tag) VALUES (?, ?)', (title, tag))
    conn.commit()
    return cur.lastrowid

# main.py（FastAPI 部分）
from fastapi import FastAPI
from pydantic import BaseModel
from repository import add_note

app = FastAPI()
conn = init_db()

class NoteIn(BaseModel):
    title: str
    tag: str = 'general'

@app.post('/notes')
async def create_note(payload: NoteIn):
    note_id = add_note(conn, payload.title, payload.tag)
    return {'id': note_id, 'title': payload.title}
```

注意 `repository.py` 里完全没有 FastAPI 的影子——它只管数据。`main.py` 里没有 SQL——它只管把请求翻译成调用。**分开之后，两边都能独立测试**。

::: warning 生产环境别用全局连接
示例里用全局 `conn` 是为了简单。真实项目要考虑连接池、线程安全、连接生命周期（FastAPI 的依赖注入 + yield 是标准做法）。阶段 1 先理解分层，细节后续课程会补。
:::

## 5. 常见误区清单

1. **用字符串拼接 SQL** → 注入漏洞，必须参数化。
2. **写操作忘了 commit** → 数据看似写入，进程一退就没了。
3. **把密钥硬编码或提交 `.env`** → 安全事故，用环境变量 + `.gitignore`。
4. **在 `async def` 里用同步 sqlite3 长事务** → 阻塞事件循环，重活丢线程池。
5. **所有代码堆在一个文件里** → 改一处牵一发动全身，按职责分层。

## 6. 本课小结与自检

你现在应该能回答：

1. 为什么说 `:memory:` 的 sqlite3 适合学习和测试？换成持久化只需改什么？
2. 参数化查询为什么能防注入？字符串拼接为什么危险？
3. 事务的原子性在实验 6-1 里是怎么体现的？
4. ORM 和 Pydantic 在思路上有什么共同点？为什么先学 SQL 再学 ORM？
5. 配置、日志、Git 分别解决什么问题？项目分层的收益是什么？

<details>
<summary>点击看参考答案</summary>

1. `:memory:` 无需安装服务、不留文件、每次运行都是干净状态。持久化只需把连接串换成文件路径，其余 SQL 代码不变。
2. 参数化把用户输入当纯数据绑定到 `?` 占位符，不改变 SQL 结构；拼接会让输入里的引号/关键字变成 SQL 语法的一部分。
3. 加 10 分和插入非法记录在同一事务里，后者失败触发 rollback，前者也被撤销——一组操作全成或全不成。
4. 都用「声明式模型 + 类型」代替手工检查与转换。ORM 生成的 SQL 需要 SQL 知识才能审查和优化，故先学 SQL。
5. 配置让同一代码适应不同环境且不泄露密钥；日志让程序状态可分级、可机器查询；Git 让改动可追溯可回滚。分层让各模块独立变化、独立测试。

</details>


## 8. SQL 进阶：索引、联表与事务隔离

实验 6-1 覆盖了 SQL 的基础操作。真实项目里你还会遇到三个绕不开的话题。

### 8.1 索引：用空间换时间

没有索引时，数据库查找一条记录要扫描整张表（全表扫描）。数据量小时无所谓，百万行时就是灾难。索引相当于书末的「关键词索引页」——按某个字段建好有序结构后，查找变成二分定位。

```python
conn.execute('CREATE INDEX idx_note_tag ON note(tag)')
conn.execute('CREATE INDEX idx_note_score_tag ON note(score, tag)')
```

但索引不是越多越好：

| 收益 | 代价 |
|---|---|
| 查询变快（WHERE / ORDER BY 命中索引时） | 占用额外磁盘空间 |
| 排序、分组加速 | 每次 INSERT/UPDATE/DELETE 都要维护索引，写变慢 |

::: tip 什么时候建索引
对「经常出现在 WHERE、ORDER BY、JOIN 条件里」的字段建索引。对很少查询、但频繁更新的字段别建。用 `EXPLAIN QUERY PLAN SELECT ...` 看 SQLite 是否真的用上了索引——别凭感觉。
:::

### 8.2 联表查询：别把数据都塞进一张表

假设除了笔记，还要记录标签的中文说明。规范做法是建两张表，用外键关联：

```python
conn.execute('''CREATE TABLE tag_info (
    name TEXT PRIMARY KEY,
    description TEXT
)''')
conn.executemany('INSERT INTO tag_info VALUES (?, ?)', [
    ('llm', '大模型相关'), ('web', 'Web 开发'), ('sec', '安全')
])

# JOIN：把两张表按关联字段拼起来
for r in conn.execute('''SELECT n.title, t.description
                         FROM note n JOIN tag_info t ON n.tag = t.name'''):
    print(f'  {r["title"]} -> {r["description"]}')
```

**范式化**（把数据拆到多张表）避免重复存储，保证一致性。但联表有成本，有时故意把常用字段冗余到主表里（反范式化）来换查询速度。这是工程权衡，没有绝对答案。

::: warning 外键默认不开启
SQLite 的外键约束默认关闭，要显式 `conn.execute('PRAGMA foreign_keys = ON')` 才生效。很多人以为建了 `REFERENCES` 就有约束，结果删了主表记录子表还留着脏数据。
:::

### 8.3 事务隔离：并发写入的隐形陷阱

事务的四大特性（ACID）：

| 特性 | 含义 | 实验 6-1 的体现 |
|---|---|---|
| 原子性 A | 全成或全不成 | rollback 撤销了加 10 分 |
| 一致性 C | 数据始终满足约束 | CHECK 挡住了 score=-5 |
| 隔离性 I | 并发事务互不干扰 | 单连接演示中未体现 |
| 持久性 D | 提交后写入不掉 | commit 后关连接再开仍在 |

隔离性在多线程/多进程场景才显现。SQLite 用文件锁实现，并发写会抛 `database is locked`。生产环境要么用连接池控制并发，要么换 PostgreSQL 这类真正支持并发写的数据库。

## 9. 工程习惯进阶：纪律带来自由

### 9.1 代码审查（Code Review）为什么值得

自己写的代码自己看不出问题——这是认知规律，不是能力问题。让别人（或让 AI）读一遍，常能发现：

- 命名不清（`data`、`temp`、`obj` 这类无意义名字）
- 隐藏的边界 bug（空列表、None、零除）
- 过度设计（三行能写完的逻辑包了五层）
- 安全问题（SQL 拼接、密钥泄露）

Git 的 Pull Request 机制天然支持审查：你开一个分支改完，发起 PR，别人评论通过后合并。**小步提交 + 及时 PR** 让每次审查的改动量可控。

### 9.2 类型标注：给未来的自己和工具看

```python
def process(text: str, max_len: int = 50) -> dict[str, object]:
    ...
```

类型标注有三个收益：

1. **编辑器补全**：IDE 知道 `text` 是字符串，能提示 `.split()` 等方法。
2. **静态检查**：`mypy` / `pyright` 能在运行前发现「把字符串传给要整数的参数」这类错误。
3. **文档作用**：函数签名自解释，不用翻实现就知道怎么调用。

实验 6-2 里用了 `@dataclass` 和类型注解，第 5 课的 Pydantic 更是把类型注解变成校验规则。**现代 Python 项目默认该写类型标注**——它是成本最低的质量提升手段。

### 9.3 依赖锁定：为什么 `requirements.txt` 不够

AI 生态更新极快。`fastapi` 一次大版本升级可能改变请求校验行为，`pydantic` v1 到 v2 更是破坏性变更。如果你写 `fastapi>=0.100`，今天装的可能是 0.115，三个月后变成 1.0，行为不同——线上就出问题。

| 文件 | 作用 | 何时用 |
|---|---|---|
| `requirements.txt` | 列出包名 + 版本 | 简单项目，写 `fastapi==0.115.0` 精确锁定 |
| `pyproject.toml` | 项目元数据 + 依赖声明 + 工具配置 | 现代项目标准，一条命令装好 |
| `uv.lock` / `poetry.lock` | 精确锁定每个依赖及其传递依赖 | 团队/生产，保证所有人环境一致 |

::: warning 开发用 `>=`，交付必须 `==`
开发阶段用 `>=` 方便试新特性；但交付、部署、提交到仓库时，一定要锁定精确版本。否则「在我机器上能跑」会成为团队的噩梦。
:::

### 9.4 `.gitignore`：别让垃圾进仓库

一个典型的 Python 项目 `.gitignore`：

```
.venv/              # 虚拟环境（巨大且机器相关）
__pycache__/        # 编译缓存
*.pyc               # 字节码
.env                # 密钥！绝对不能提交
*.db                # 本地数据库
.pytest_cache/      # 测试缓存
.DS_Store           # macOS 系统文件
```

**被 Git 跟踪过的文件，加入 `.gitignore` 也不会停止跟踪**——要先 `git rm --cached .env` 移除索引。这个细节坑过很多人：以为加了忽略就安全，结果密钥早就在历史里了。


## 10. 把工程习惯变成肌肉记忆：一张日常清单

知道原则和真正做到之间，差的是**重复到成为习惯**。下面这张清单建议你贴在桌前，每次提交代码前扫一遍。它不追求完美，只追求「不出低级错误」。

### 10.1 写代码时

- **命名说人话**：`user_count` 比 `n` 好，`is_valid` 比 `flag` 好。代码读的次数远多于写的次数。
- **函数只干一件事**：如果一个函数名里出现「并」或「和」，考虑拆成两个。
- **别重复自己**：同样的逻辑写第三遍时，就该抽成函数。这叫 DRY（Don't Repeat Yourself）原则。
- **先写能跑的最简版本**：别一上来搭五层抽象。先让最笨的版本跑通，再逐步改进。

### 10.2 提交前

| 检查项 | 一句话标准 |
|---|---|
| 测试 | 相关测试跑过且全绿 |
| 密钥 | 代码和 `.env` 里没有真实密钥 |
| 调试残留 | 没有注释掉的旧代码、没有临时 `print('here1')` |
| 提交信息 | 别人能看懂这次改了什么 |
| 依赖 | 新增依赖已加进 `requirements.txt` 并锁定版本 |

### 10.3 出问题时的排查顺序

1. **看清报错原文**：不要只看最后一行，往上翻找第一个 Traceback 起点。
2. **确认环境**：跑 `sys.executable` 和 `pip show 包名`，排除「装错环境」。
3. **最小化复现**：把问题代码抽到一个几行的小脚本里，去掉所有无关逻辑。
4. **查状态**：数据库看数据是否真的写进去了（`SELECT` 一下），配置看环境变量是否真的生效（`print` 一下 Settings）。
5. **改一处，验一次**：别同时改五个地方再跑——你不知道是哪个修好的。

::: tip 把「排查过程」写进 README
你踩过的每一个坑，都是未来用户的 FAQ。遇到一个不直观的问题（比如 Windows 上的激活脚本执行策略），解决后在 README 里加一节「常见问题」。半年后你会感谢自己。
:::

### 10.4 工具箱推荐（按阶段引入）

| 阶段 | 工具 | 解决什么 |
|---|---|---|
| 第 6 课现在 | `sqlite3` + `logging` + `os.environ` | 持久化、可观测、可配置 |
| 稍微熟练 | `pytest` + `black` + `ruff` | 更强大的测试、自动格式化、静态检查 |
| 团队协作 | Git + PR + `pre-commit` | 审查、自动化检查 |
| 项目变大 | `pydantic-settings` + `SQLAlchemy` + `uv` | 类型化配置、成熟 ORM、快速依赖管理 |

不要一次全上。**每引入一个新工具，先问它解决什么痛点**——没有痛点的工具只会增加复杂度。阶段 1 的目标是把 fundamentals 练扎实，工具是锦上添花。

## 7. 下一课提示

工具箱已经齐了：接口、数据库、配置、日志、测试（第 4 课学过函数与模块）。第 7 课我们会把这些串成一个完整的小项目——一个「文本处理 CLI + HTTP 接口」的双入口应用。你会亲历从需求拆解到实现、测试、自检清单的全过程，把阶段 1 的所有知识点焊在一起。
