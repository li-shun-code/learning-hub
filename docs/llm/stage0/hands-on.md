# 阶段0 第4课 · 实战：用 AI 辅助写一个 Python 小工具

> 前三课讲的都是判断力和方法，这一课我们把它们变成产物。任务是写一个「批量文件重命名 / 文本统计」命令行小工具——小到 40 行能写完，又足以暴露 AI 生成代码的典型坑：范围失控、覆盖冲突、不可逆操作、没有测试。
> 我们会完整走一遍：**需求拆解 → 指令撰写 → 代码审查 → 测试验证**。每一步都用实验跑给你看，不用「大概」「应该」这样的词。

## 1. 先跑实验：把一句话需求拆成可验收清单

第一位同学在对话框里写的是「帮我写个重命名文件的工具」。结果 AI 给了他一个递归遍历整个磁盘、直接 `os.rename` 覆盖目标文件的脚本。他差点把项目里的源文件全改成序号。

问题出在哪？**「重命名文件」这句话里，至少藏着 7 个没说清的决策点**：处理哪些文件？递不递归？按什么排序？新名字叫什么？超量怎么办？重名怎么办？直接改还是先看计划？

第一个实验把一段合格的需求指令拆开，并自动检查它的验收点是否齐全。

<CodeRunner label="实验 4-1：需求拆解与验收点检查" encoded="true" code="aW1wb3J0IGFzdApmcm9tIHBhdGhsaWIgaW1wb3J0IFBhdGgKClBST01QVCA9ICcnJ+WGmeS4gOS4qiBQeXRob24zIOWRveS7pOihjOW3peWFtyByZW5hbWVyLnB577yaCjEuIOeUqOazlTogcHl0aG9uIHJlbmFtZXIucHkgPOebruW9lT4KMi4g5Y+q5aSE55CG6K+l55uu5b2V5LiL55u05o6l5YyF5ZCr55qEIC50eHQg5paH5Lu277yI5LiN6YCS5b2S77yJCjMuIOaMieS/ruaUueaXtumXtOS7juaWsOWIsOaXp+aOkuW6jwo0LiDph43lkb3lkI3kuLogMDEudHh0LCAwMi50eHQgLi4u77yM6Iul6LaF6L+HIDk5IOS4quaKpemUmemAgOWHugo1LiDoi6Xnm67moIflkI3lt7LlrZjlnKjkuJTkuI3mmK/mnKzmrKHopoHmlLnnmoTmlofku7bvvIzot7Pov4flubborablkYoKNi4g5YWI5omT5Y2w6K6h5YiS77yI5penLT7mlrDvvInvvIzkuI3lrp7pmYXmlLnliqjvvJvliqAgLS1hcHBseSDmiY3miafooYwKNy4g5Y+q55So5qCH5YeG5bqTJycnCgpwcmludCgnPT09IOmcgOaxguaLhuino++8muS4gOWPpeivnSAtPiDlj6/pqozmlLbmuIXljZUgPT09JykKZm9yIGksIGxpbmUgaW4gZW51bWVyYXRlKFBST01QVC5zcGxpdCgnXG4nKVsxOl0sIDEpOgogICAgcHJpbnQoZicgIHtpfS4ge2xpbmUuc3RyaXAoKX0nKQoKcHJpbnQoJ1xuPT09IOS7juaMh+S7pOmHjOaKveWHuumqjOaUtueCue+8iOiHquWKqO+8iT09PScpCnJ1bGVzID0gewogICAgJ+agh+WHhuW6kyc6ICfmoIflh4blupMnIGluIFBST01QVCwKICAgICfkuI3pgJLlvZInOiAn5LiN6YCS5b2SJyBpbiBQUk9NUFQsCiAgICAn5LiK6ZmQOTknOiAnOTknIGluIFBST01QVCwKICAgICflhrLnqoHmo4Dmn6UnOiAn5bey5a2Y5ZyoJyBpbiBQUk9NUFQsCiAgICAn5bmy6LeR5LyY5YWIJzogJy0tYXBwbHknIGluIFBST01QVCwKICAgICfmnInmjpLluo8nOiAn5o6S5bqPJyBpbiBQUk9NUFQsCn0KZm9yIGssIHYgaW4gcnVsZXMuaXRlbXMoKToKICAgIHByaW50KGYnICBbeyJQQVNTIiBpZiB2IGVsc2UgIkZBSUwifV0ge2t9JykKYXNzZXJ0IGFsbChydWxlcy52YWx1ZXMoKSksICfpnIDmsYLnvLrpobknCnByaW50KCdcbuWFqOmDqOmqjOaUtueCueWPr+acuuWZqOajgOafpe+8jOmcgOaxguaLhuino+WujOaIkOOAgicpCg==" />

七条需求，六个验收点全部通过。这就是第 3 课说的「把愿望写成规格」——注意其中第 6 条：**先打印计划，加 `--apply` 才真正执行**。这是整个工具最重要的安全设计，后面你会看到它怎么救场。

::: tip 关键认知
需求拆解的目的不是「写得更详细」，而是**把决策点从 AI 手里拿回自己手里**。每一条「没说清」，最终都会变成 AI 的一个自由发挥，而自由发挥的方向你控制不了。
:::

## 2. 需求拆解的完整清单

把原型工具的 7 条需求展开成「决策点 → 我们的选择 → 理由」：

| 决策点 | 我们的选择 | 为什么 |
|---|---|---|
| 处理什么 | 只看当前目录直接包含的 `.txt` | 不递归，避免误伤子目录 |
| 排序依据 | 修改时间从新到旧 | `st_mtime` 是标准库直接给的 |
| 新名字 | `01.txt`、`02.txt`… | 两位补零，超过 99 报错，结构简单 |
| 数量上限 | 99 | 防止意外处理海量文件 |
| 冲突处理 | 目标已存在且不是自己 → 跳过并警告 | 绝不静默覆盖 |
| 执行方式 | 默认干跑，加 `--apply` 才改 | 可逆性：先看再动手 |
| 依赖 | 只用标准库 | 不联网、无第三方依赖 |

::: warning 为什么「默认干跑」是必须的
AI 生成的文件操作代码，最容易出的致命 bug 就是**覆盖**。一旦目标名和已有文件撞上，`os.rename` 在 Windows 上直接失败，在 Linux 上静默覆盖。默认干跑让你在执行前看到完整计划，相当于给不可逆操作加了一道确认门。
:::

## 3. 撰写完整指令：把清单变成提示词

有了上面的清单，指令就可以写得非常具体。下面这条指令就是直接喂给 AI 的：

```
写一个 Python3 命令行工具 renamer.py：
1. 用法: python renamer.py <目录>
2. 只处理该目录下直接包含的 .txt 文件（不递归）
3. 按修改时间从新到旧排序
4. 重命名为 01.txt, 02.txt ...，若超过 99 个报错退出
5. 若目标名已存在且不是本次要改的文件，跳过并警告
6. 先打印计划（旧->新），不实际改动；加 --apply 才执行
7. 只用标准库
8. 附 self-test：在临时目录造 3 个文件，断言排序与冲突判断正确
```

注意它完全符合第 3 课的五段结构：角色与任务（第 1 条）、输入契约（第 2 条）、输出契约（第 4、6 条）、边界与禁止（第 3、5、7 条）、验收方式（第 8 条）。

### 3.1 指令里的「反幻觉」设计

第 7 条「只用标准库」和第 5 条「跳过并警告」看似啰嗦，实则针对 AI 的两个典型毛病：

- **幻觉 API**：你不限制依赖，它可能 import 一个不存在的第三方库；限制之后它只能用 `pathlib`、`os` 这些真实存在的模块。
- **静默覆盖**：你不说「跳过并警告」，它可能写 `if target.exists(): target.unlink()`——直接删掉，因为「这样才能完成重命名」。

## 4. 代码审查：先跑再看，不靠肉眼猜

AI 返回代码之后，按第 1 课的五项审查清单过一遍。但比清单更重要的是**跑起来**。第二个实验用 `tempfile` 造了一个隔离的临时目录，直接执行 AI 风格的实现，验证它的核心逻辑。

<CodeRunner label="实验 4-2：在隔离目录里验证重命名逻辑" encoded="true" code="aW1wb3J0IG9zCmZyb20gcGF0aGxpYiBpbXBvcnQgUGF0aAppbXBvcnQgdGVtcGZpbGUKCmRlZiBwbGFuX3JlbmFtZXMoZm9sZGVyOiBzdHIsIGxpbWl0OiBpbnQgPSA5OSkgLT4gbGlzdDoKICAgIHAgPSBQYXRoKGZvbGRlcikKICAgIGlmIG5vdCBwLmlzX2RpcigpOgogICAgICAgIHJhaXNlIE5vdEFEaXJlY3RvcnlFcnJvcihmb2xkZXIpCiAgICBmaWxlcyA9IFtmIGZvciBmIGluIHAuaXRlcmRpcigpIGlmIGYuaXNfZmlsZSgpIGFuZCBmLnN1ZmZpeC5sb3dlcigpID09ICcudHh0J10KICAgIGZpbGVzLnNvcnQoa2V5PWxhbWJkYSBmOiBmLnN0YXQoKS5zdF9tdGltZSwgcmV2ZXJzZT1UcnVlKQogICAgaWYgbGVuKGZpbGVzKSA+IGxpbWl0OgogICAgICAgIHJhaXNlIFZhbHVlRXJyb3IoZid0b28gbWFueSBmaWxlczoge2xlbihmaWxlcyl9JykKICAgIGV4aXN0aW5nID0ge2YubmFtZSBmb3IgZiBpbiBwLml0ZXJkaXIoKX0KICAgIHBsYW4gPSBbXQogICAgZm9yIGksIGYgaW4gZW51bWVyYXRlKGZpbGVzLCAxKToKICAgICAgICBuZXcgPSBmJ3tpOjAyZH0udHh0JwogICAgICAgIGlmIG5ldyBpbiBleGlzdGluZyBhbmQgbmV3ICE9IGYubmFtZToKICAgICAgICAgICAgcGxhbi5hcHBlbmQoKGYubmFtZSwgbmV3LCAnU0tJUChleGlzdHMpJykpCiAgICAgICAgZWxzZToKICAgICAgICAgICAgcGxhbi5hcHBlbmQoKGYubmFtZSwgbmV3LCAnT0snKSkKICAgIHJldHVybiBwbGFuCgp3aXRoIHRlbXBmaWxlLlRlbXBvcmFyeURpcmVjdG9yeSgpIGFzIGQ6CiAgICBmb2xkZXIgPSBQYXRoKGQpCiAgICBmb3IgbmFtZSwgY29udGVudCBpbiBbKCdiLnR4dCcsICdiYmInKSwgKCdhLnR4dCcsICdhYWEnKSwgKCdjLm1kJywgJ2lnbm9yZWQnKV06CiAgICAgICAgKGZvbGRlciAvIG5hbWUpLndyaXRlX3RleHQoY29udGVudCwgZW5jb2Rpbmc9J3V0Zi04JykKICAgIG9zLnV0aW1lKGZvbGRlciAvICdhLnR4dCcsICgxLCAxKSkKICAgIG9zLnV0aW1lKGZvbGRlciAvICdiLnR4dCcsICgyLCAyKSkKICAgIHBsYW4gPSBwbGFuX3JlbmFtZXMoc3RyKGZvbGRlcikpCiAgICBwcmludCgnPT09IOW5sui3keiuoeWIku+8iOS4jeaUueWKqO+8iT09PScpCiAgICBmb3Igb2xkLCBuZXcsIHN0YXR1cyBpbiBwbGFuOgogICAgICAgIHByaW50KGYnICB7b2xkfSAtPiB7bmV3fSAgW3tzdGF0dXN9XScpCiAgICBhc3NlcnQgW3hbMF0gZm9yIHggaW4gcGxhbl0gPT0gWydiLnR4dCcsICdhLnR4dCddCiAgICBhc3NlcnQgYWxsKHhbMl0gPT0gJ09LJyBmb3IgeCBpbiBwbGFuKQogICAgcHJpbnQoJ1xu5rWL6K+V6YCa6L+HOiDlj6rpgIkgLnR4dOOAgeaMiSBtdGltZSDlgJLluo/jgIHlv73nlaUgLm1k44CB5peg5Yay56qB44CCJykK" />

输出证明了几件事：

1. `b.txt` 排在 `a.txt` 前面——因为我们用 `os.utime` 把 b 的修改时间设得更晚，**排序逻辑真的按 mtime 工作**，不是按字母。
2. `c.md` 完全没出现在计划里——**文件类型过滤正确**。
3. 所有条目标记 `[OK]`，没有冲突——**因为没有同名目标文件**。
4. 断言通过——测试是**机器验证**的，不是肉眼看输出「好像对」。

::: warning 这个实验故意没做的事
它没有真正调用 `os.rename`。这是刻意的设计：**验证计划（plan）比验证执行（apply）安全得多**。真正的 `--apply` 逻辑只是对这份计划做一次循环，但那一步必须在你确认计划之后才跑。把「生成计划」和「执行计划」拆成两个函数，是处理文件操作时最值得养成的习惯。
:::

### 4.1 审查时重点盯什么

对 AI 生成的文件操作代码，四项必查：

| 检查项 | 看什么 | 本次实现 |
|---|---|---|
| 范围 | 有没有递归？后缀判断对不对？ | `p.iterdir()` 不递归；`suffix.lower()=='.txt'` |
| 排序 | 用的哪个字段？方向对不对？ | `st_mtime`，`reverse=True` |
| 冲突 | 目标存在时怎么处理？ | 标记 `SKIP(exists)`，不覆盖 |
| 回滚 | 能不能先看计划？ | `plan_renames` 只返回列表，不落盘 |

如果 AI 给的代码少了其中任何一项，打回重做时**明确告诉它缺哪一条**，而不是说「再改改」。

## 5. 完整实现：把实验代码拼成工具

把实验 4-2 的 `plan_renames` 加上命令行解析和 `--apply` 分支，就是完整工具。关键部分如下（这与实验代码同构，可直接运行）：

```python
# renamer.py 核心结构（示意）
import argparse
from pathlib import Path

def plan_renames(folder: str, limit: int = 99) -> list[tuple[str, str, str]]:
    p = Path(folder)
    if not p.is_dir():
        raise NotADirectoryError(folder)
    files = [f for f in p.iterdir()
             if f.is_file() and f.suffix.lower() == '.txt']
    files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    if len(files) > limit:
        raise ValueError(f'too many files: {len(files)}')
    existing = {f.name for f in p.iterdir()}
    plan = []
    for i, f in enumerate(files, 1):
        new = f'{i:02d}.txt'
        status = 'SKIP(exists)' if new in existing and new != f.name else 'OK'
        plan.append((f.name, new, status))
    return plan

# main(): 解析 <目录> 与 --apply；先打印 plan，只有 --apply 才 os.rename
```

### 5.1 文本统计的扩展

同样的模式可以扩展到文本统计：写一个 `summarize(path) -> dict`，返回 `{'lines':…, 'chars':…, 'nonempty':…}`。指令里要写清（第 3 课的实验 3-1 已经演示过）：UTF-8 读取、空文件返回全 0、键名固定、附 self-test。把两个函数放进同一个脚本，用 `argparse` 的子命令切换，就是一个真正可用的小工具箱。

::: tip 从「能跑」到「能用」的差距
实验代码证明了核心逻辑对，但要真正在命令行用，还差：参数解析、错误提示、退出码、--help 文本。这些「壳」代码 AI 写起来很快，但你要检查**它有没有偷偷改变核心逻辑**——每次让它「加个命令行参数」，都重新跑一遍实验 4-2 的断言。
:::

## 6. 测试清单：交付前跑这五条

| # | 测试场景 | 期望结果 |
|---|---|---|
| 1 | 目录里有 b.txt（新）、a.txt（旧）、c.md | 计划只含 b/a，b 在前 |
| 2 | 已存在 01.txt 且不是待改文件 | 该条标记 `SKIP(exists)` |
| 3 | 超过 99 个 .txt | 抛 `ValueError`，不生成计划 |
| 4 | 传入的不是目录 | 抛 `NotADirectoryError` |
| 5 | 不加 `--apply` 运行 | 文件系统中文件名不变 |

第 5 条最容易被忘。验证方法：跑完之后 `os.listdir` 对照原始列表，确认没变。

::: warning 测试也要审查
如果你让 AI「顺便写个测试」，它有时会写出只验证「函数返回了东西」的空测试。检查标准很简单：**测试里有没有断言具体的值？** 实验 4-2 里 `assert [x[0] for x in plan] == ['b.txt', 'a.txt']` 就是具体值，而 `assert plan` 不是。
:::

## 6. 完整代码逐段精读

实验 4-2 已经验证了核心逻辑，这里把完整工具的代码逐段拆开，说明每一段"为什么这么写"，以及 AI 在这一段最容易犯什么错。

### 6.1 输入校验段

```python
p = Path(folder)
if not p.is_dir():
    raise NotADirectoryError(folder)
```

**为什么不用 `if not p.exists()`**：因为路径存在但可能是文件，后续 `iterdir()` 会抛 `NotADirectoryError`。直接检查 `is_dir()` 更准确。

**AI 常见错误**：省略这个检查，让异常在 `iterdir()` 时才抛出，错误信息指向内部实现而不是用户输入。好的校验应该在**入口处**失败，并给出与用户相关的信息。

### 6.2 文件筛选段

```python
files = [f for f in p.iterdir()
         if f.is_file() and f.suffix.lower() == '.txt']
```

**三个细节**：`iterdir()` 不递归（符合需求）；`is_file()` 排除子目录；`suffix.lower()` 让 `.TXT` 也能匹配。

**AI 常见错误**：用 `p.rglob('*.txt')` 递归了整个子树；或者忘了 `is_file()`，把同名目录也当作文件处理。审查时盯住这两个点。

### 6.3 排序与上限段

```python
files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
if len(files) > limit:
    raise ValueError(f'too many files: {len(files)}')
```

**为什么先排序再检查上限**：逻辑上先确定"要处理哪些"，再判断"数量是否可接受"。顺序反过来也没错，但先排序能让你在错误信息里带上排序后的文件名，更利于排查。

**AI 常见错误**：用文件名排序而不是 mtime；或者用 `st_ctime`（在 Windows 上是创建时间，在 Linux 上是元数据修改时间，语义不一致）。`st_mtime` 才是跨平台语义一致的"修改时间"。

### 6.4 冲突检测段

```python
existing = {f.name for f in p.iterdir()}
...
status = 'SKIP(exists)' if new in existing and new != f.name else 'OK'
```

**为什么要用集合**：`in` 对集合是 O(1)，对列表是 O(n)。文件多时差别明显。

**`new != f.name` 这个条件为什么重要**：如果某个文件本来就叫 `01.txt`，排序后又排在第一个，它的目标名就是它自己——这不是冲突，不该跳过。少了这个判断，原本正确的文件会被误标为冲突。

**AI 常见错误**：直接 `if (p / new).exists(): continue`——漏掉了"目标就是自己"的情况，导致合法文件被跳过。

## 7. 从"能跑"到"产品化"的差距

实验 4-2 和上面的代码证明了核心逻辑正确，但要真正作为一个命令行工具交付，还差几层壳。这部分 AI 写起来很快，但你要检查它有没有偷偷改变核心逻辑。

### 7.1 命令行参数

```python
import argparse

def main():
    parser = argparse.ArgumentParser(description='按修改时间批量重命名 txt 文件')
    parser.add_argument('folder', help='目标目录')
    parser.add_argument('--apply', action='store_true',
                        help='实际执行重命名（默认只打印计划）')
    args = parser.parse_args()

    plan = plan_renames(args.folder)
    for old, new, status in plan:
        print(f'{old} -> {new}  [{status}]')

    if not args.apply:
        print('\n这是干跑模式，加 --apply 才会真正执行。')
        return
    # 这里才调用 os.rename，且只处理 status == 'OK' 的条目
```

**审查重点**：确认 `--apply` 默认关闭（没有 `action='store_true'` 之外的默认值陷阱）；确认执行分支里过滤了 `SKIP(exists)` 的条目——**跳过就意味着跳过，不能到了执行阶段又自作主张覆盖**。

### 7.2 错误处理与退出码

一个好的命令行工具应该用退出码表达结果：0 成功、1 用户错误（参数不对）、2 运行时错误（文件被占用等）。AI 生成的代码往往把异常直接抛到用户脸上，堆栈信息一大片。

**指令里要写清**："捕获 `NotADirectoryError` 和 `ValueError`，打印一行中文错误后 `sys.exit(1)`；其他异常保留堆栈。" 不写这句话，AI 默认不处理。

### 7.3 文本统计的合并

把第 3 课的 `summarize` 函数加进来，用 `argparse` 子命令切换：

```
python toolbox.py rename <目录> [--apply]
python toolbox.py stats <文件>
```

两个功能共用一套错误处理风格。这里有个协作技巧：**先分别让 AI 写两个独立脚本，各自测试通过后，再让它合并**。合并时只做结构调整（加子命令解析），不改核心逻辑。合并后重新跑两个原始测试，确认没回归。

::: warning 合并是 bug 高发区
把两段都能跑的代码合在一起，AI 很容易在调整缩进、改函数名时引入错误。最稳妥的做法是：合并前后各跑一次完整测试，对比结果。不要让 AI "顺便优化一下"——合并和重构分开做。
:::

## 8. 验收清单的最终版

把本课散落各处的检查点收拢成一张最终清单，交付前逐条对照：

| # | 类别 | 检查项 | 方法 |
|---|---|---|---|
| 1 | 范围 | 不递归、只处理 .txt | 放一个子目录和 .md 文件，确认不出现在计划里 |
| 2 | 排序 | 按 mtime 倒序 | 用 `os.utime` 造时间差，确认顺序 |
| 3 | 上限 | 超 99 报错 | 循环造 100 个文件，确认抛 ValueError |
| 4 | 冲突 | 目标已存在则跳过 | 预置 01.txt，确认标记 SKIP |
| 5 | 自空 | 目标是自己不跳过 | 让 01.txt 排第一，确认标记 OK |
| 6 | 安全 | 干跑不改文件 | 不加 --apply 跑，前后 listdir 对照 |
| 7 | 执行 | --apply 只改 OK 项 | 检查 SKIP 项文件名未变 |
| 8 | 编码 | 读文本显式 utf-8 | 搜代码里有没有 `encoding=` |
| 9 | 错误 | 非目录给友好提示 | 传一个文件路径，确认不是堆栈 |
| 10 | 测试 | 断言具体值 | 检查测试里有没有 `assert plan[0][0] == 'b.txt'` 这类断言 |

这张清单本身就是第 1 课"五项审查"在文件操作场景下的具体化。你可以把它复制到自己的检查表文件里，下次遇到类似任务直接复用。

## 9. 人机协作在这一课里的完整映射

回头看第 1 课讲的三种协作模式，这一课的实战正好覆盖了其中两种：

**模式 B（搭档）用在需求拆解和指令撰写阶段。**

你没有直接说"帮我写个脚本"，而是先把 7 个决策点想清楚，再写成结构化指令。这个过程里，AI 扮演的是"审稿人"——你可以先让它指出需求里模糊的地方（第 3 课的技巧），再补进去。这个来回是典型的人类主导、AI 辅助的搭档模式。

**模式 C（实习生）用在代码生成和测试阶段。**

当指令足够具体、验收标准足够明确时，你可以让 AI 独立产出实现，然后用实验 4-2 的断言来验收。这一步的关键是你**事先有了测试手段**——没有测试，模式 C 就退化成"生成完就信"，那正是事故的温床。

::: tip 为什么这一课没用模式 A（打字员）
因为任务规模超出了"片段补全"的范畴：涉及入口校验、文件遍历、排序、冲突检测、命令行参数，是一个完整的小系统。模式 A 适合你在写的过程中补全一两行，不适合"从零搭一个工具"。选错模式会导致你不断接受 AI 的局部建议，却没人负责整体结构。
:::

## 10. 进一步练习：把工具扩展到文本统计

如果你已经走完了上面的流程，给自己加一个挑战：用同样的六步法，扩展一个 `stats` 子命令，统计一个文本文件的行数、字符数和非空行数。

按下面的顺序做，每一步都对应本课的某个环节：

```
① 需求拆解：列出决策点
   - 编码？→ UTF-8，显式指定
   - 空文件？→ 返回全 0，不报错
   - 键名？→ lines / chars / nonempty，写死
   - 超长行？→ 按字符数统计，不截断
   - 输出？→ 返回 dict，由调用方决定怎么打印

② 写指令：套用第 3 课的五段结构
   - 别忘了"附 self-test，用内存字符串模拟并 assert"

③ 生成：让 AI 给出函数 + 自测

④ 审查：重点看编码是否显式、空文件是否处理、键名是否固定

⑤ 测试：跑自测，再传一个真实文件看输出

⑥ 合并：把它和 renamer 合成一个多子命令工具，合并前后各跑一次全部测试
```

这个练习的价值在于**复用方法而不是复用代码**。你第二次走这个流程时会明显感觉更顺——不是因为你更聪明了，而是因为"拆需求 → 写规格 → 验证"这套动作已经变成了肌肉记忆。这正是阶段 0 想要给你的东西。

::: warning 扩展时的常见回归
合并两个功能后，最容易出现的问题是"改 A 的时候碰坏了 B"。避免的方法只有一个：**每次合并后立即重跑原有的全部测试**。不要相信"我只是加了个子命令，不会影响原来的逻辑"——AI 在调整代码结构时经常会顺手"优化"它觉得不好的地方。
:::

## 7. 本课小结与自检

1. 实验 4-1 把一句话需求拆成了几条？为什么「默认干跑」是最重要的安全设计？
2. 撰写工具指令时，五段结构分别对应哪几条需求？
3. 实验 4-2 为什么故意不调用 `os.rename`？拆开「计划」和「执行」的好处是什么？
4. 审查文件操作代码时，四项必查是什么？
5. 交付前的五条测试里，哪条最容易被忘？怎么验证它？

::: details 点击看参考答案
1. 拆成 7 条需求、6 个机器可检查的验收点。默认干跑让操作可逆：先看完整计划，确认无误后才用 `--apply` 执行，避免误覆盖不可逆。
2. 角色与任务对应第 1 条；输入契约对应第 2 条；输出契约对应第 4、6 条；边界与禁止对应第 3、5、7 条；验收方式对应 self-test 那条。
3. 因为验证计划比验证执行安全——执行会改文件系统，出错难恢复；拆开后可以人工确认计划，且测试只依赖 plan 的返回值，不产生副作用。
4. 范围（递归/后缀）、排序（字段/方向）、冲突（目标存在怎么办）、回滚（能否先看计划）。
5. 第 5 条「不加 `--apply` 时文件系统不变」最容易被忘。方法是运行前后用 `os.listdir` 对照文件名列表，确认完全一致。
:::

## 8. 阶段 0 结业提示

四课走完，你手上应该有三样东西：**第 1 课的五项审查清单、第 2 课的上下文管理习惯、第 3 课的结构化指令模板**，再加上今天这个能跑的小工具。它们合起来就是「大模型应用开发」的入场券——不是你会调 API 了，而是你**知道怎么让 AI 可靠地帮你产出代码，并且能为结果负责**。

下一阶段我们将进入真正的「大模型应用」：把模型当作程序里的一个组件，学会调用、编排、评估它的输出。你会发现，今天练的判断力和验收能力，在那里会以另一种形式反复出现。
