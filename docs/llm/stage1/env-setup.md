# 阶段1 第1课 · 环境搭建与虚拟环境

> 很多人的第一个 AI 应用不是死在算法上，而是死在「环境」上：教程里 `pip install` 明明成功了，到你这里就报 `ModuleNotFoundError`；或者上周还能跑的项目，这周更新了一个库就全崩了。
> 这一课我们不背命令，而是先跑两个实验，看清解释器、版本、路径、虚拟环境到底是什么。理解了原理，环境搭建就不再是玄学。

## 1. 诊断式开篇：为什么「环境」是 AI 应用的第一道门槛

大模型应用开发和普通脚本有个显著区别：**你几乎一定会依赖第三方库**。

- 调用模型 API 用 `openai` / `anthropic` SDK
- 做数据校验和接口用 `pydantic` / `fastapi`
- 做 RAG 用 `chromadb` / `sentence-transformers`
- 做 Agent 编排用 `langchain` / `llama_index`

这些库不是孤立存在的，它们之间有**版本依赖关系**。例如某个版本的 `fastapi` 要求 `pydantic >= 2.0`，而另一个老项目可能还停在 `pydantic 1.x`。如果你把所有库都装到系统 Python 里，迟早会遇到「拆东墙补西墙」的局面：装好 A 项目，B 项目就坏了。

**诊断问题**：你现在用的 Python 到底是哪一个？它把库装到了哪里？两个项目能不能互不干扰？

先别急着查资料，我们直接跑实验。

## 2. 先跑实验：阅兵你的解释器

<CodeRunner label="实验 1-1：Python 解释器自检与版本比较" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IHN5cwppbXBvcnQgcGxhdGZvcm0KCnByaW50KCc9PT0g5a6e6aqMIDEtMe+8mlB5dGhvbiDop6Pph4rlmajoh6rmo4AgPT09JykKcHJpbnQoJ+ino+mHiuWZqOWPr+aJp+ihjOi3r+W+hCA6Jywgc3lzLmV4ZWN1dGFibGUpCnByaW50KCfniYjmnKzlrZfnrKbkuLIgICAgICAgOicsIHN5cy52ZXJzaW9uLnJlcGxhY2UoJ1xuJywgJyAnKSkKcHJpbnQoJ+S4u+eJiOacrC7mrKHniYjmnKwgICAgOicsIGYne3N5cy52ZXJzaW9uX2luZm8ubWFqb3J9LntzeXMudmVyc2lvbl9pbmZvLm1pbm9yfScpCnByaW50KCfooaXkuIHniYjmnKwgICAgICAgICA6Jywgc3lzLnZlcnNpb25faW5mby5taWNybykKcHJpbnQoJ+eJiOacrOWPkeW4g+e6p+WIqyAgICAgOicsIHN5cy52ZXJzaW9uX2luZm8ucmVsZWFzZWxldmVsKQpwcmludCgn5pON5L2c57O757uf5bmz5Y+wICAgICA6JywgcGxhdGZvcm0ucGxhdGZvcm0oKSkKcHJpbnQoJ+aetuaehCAgICAgICAgICAgICA6JywgcGxhdGZvcm0ubWFjaGluZSgpKQpwcmludCgn5a2X6IqC5bqPICAgICAgICAgICA6Jywgc3lzLmJ5dGVvcmRlcikKcHJpbnQoJ+m7mOiupOe8luegge+8iOi/keS8vO+8iSA6JywgJ3V0Zi04JyBpZiBzeXMuZ2V0ZGVmYXVsdGVuY29kaW5nKCkgPT0gJ3V0Zi04JyBlbHNlIHN5cy5nZXRkZWZhdWx0ZW5jb2RpbmcoKSkKCmN1cnJlbnQgPSAoc3lzLnZlcnNpb25faW5mby5tYWpvciwgc3lzLnZlcnNpb25faW5mby5taW5vcikKbWluaW11bSA9ICgzLCAxMCkKcHJpbnQoKQpwcmludCgnPT09IOeJiOacrOavlOi+g++8mkFJIOW6lOeUqOahhuaetueahOacgOS9juimgeaxgiA9PT0nKQpwcmludChmJ+W9k+WJjeino+mHiuWZqOeJiOacrCAgIDoge2N1cnJlbnRbMF19LntjdXJyZW50WzFdfScpCnByaW50KGYn5pys6Zi25q615pyA5L2O6KaB5rGCICAgOiB7bWluaW11bVswXX0ue21pbmltdW1bMV19JykKaWYgY3VycmVudCA+PSBtaW5pbXVtOgogICAgcHJpbnQoJ+e7k+iuuiAgICAgICAgICAgICA6IOa7oei2s+imgeaxgu+8jOWPr+S7peWuieijhSBweWRhbnRpYyAvIGZhc3RhcGkg562J546w5Luj5bqTJykKZWxzZToKICAgIHByaW50KCfnu5PorrogICAgICAgICAgICAgOiDkuI3mu6HotrPvvIzor7fljYfnuqfliLAgUHl0aG9uIDMuMTAg5Y+K5Lul5LiKJykKCnByaW50KCkKcHJpbnQoJz09PSDniYjmnKzlhYPnu4Tmr5TovoPmvJTnpLogPT09JykKdmVyc2lvbnMgPSBbKDMsIDkpLCAoMywgMTApLCAoMywgMTEpLCAoMywgMTIpLCAoMywgOCldCmZvciB2IGluIHNvcnRlZCh2ZXJzaW9ucyk6CiAgICBmbGFnID0gJ09LJyBpZiB2ID49IG1pbmltdW0gZWxzZSAnVE9PIE9MRCcKICAgIHByaW50KGYnICBQeXRob24ge3ZbMF19Lnt2WzFdfSAgLT4gIHtmbGFnfScpCg==" />

跑完你会看到几个关键数字：

- `sys.executable`：当前正在执行的解释器**完整路径**。你敲的 `python` 到底指向哪儿，它说了算。
- `sys.version_info`：版本信息，实验里拆成了主版本、次版本、补丁版本。
- `platform.platform()`：操作系统信息。
- 版本比较结果：当前版本和 `3.10` 这个门槛比，是 `OK` 还是 `TOO OLD`。

**为什么要 3.10+？** 因为现代 AI 应用栈普遍用到了新语法和类型系统：

- `pydantic v2`、`fastapi` 依赖 `X | Y` 这种联合类型写法（3.10 引入）
- `typing` 模块在 3.10 后大幅简化
- 很多库已经放弃支持 3.8 及以下

::: tip 别把「系统 Python」和「项目 Python」搞混
一台电脑上可以同时存在多个 Python：`/usr/bin/python3`、Anaconda 的 `python`、`pyenv` 管理的版本、项目 `.venv` 里的 `python`。**实验 1-1 里的 `sys.executable` 才是你当前真正在用的那个**。以后遇到「明明装了库却导入失败」，第一件事就是跑它看路径。
:::

## 3. 讲透原理：解释器、标准库、第三方库、虚拟环境

### 3.1 一个 Python 环境由什么组成

把 Python 环境想象成一个**工具箱**：

```
┌─────────────────────────────────────────────┐
│                Python 环境                   │
├─────────────────────────────────────────────┤
│ ① 解释器 (python.exe / python)              │
│    负责读你的 .py 文件并执行                  │
├─────────────────────────────────────────────┤
│ ② 标准库 (stdlib)                           │
│    随解释器一起安装：json / os / re / sys ... │
│    不需要 pip 安装，import 直接用             │
├─────────────────────────────────────────────┤
│ ③ site-packages（第三方库安装位置）           │
│    pip install 的东西都进这里                 │
│    openai / fastapi / pydantic ...           │
└─────────────────────────────────────────────┘
```

`pip install fastapi` 做的所有事情，本质就是：**下载 fastapi 的代码包，解压到某个 site-packages 目录里**。哪个 site-packages？取决于你当前激活的是哪个环境。

### 3.2 虚拟环境到底隔离了什么

虚拟环境（venv）不是装了一个新 Python，而是**复制/链接了解释器，并给它配了一个独立的 site-packages**：

```
系统 Python
└── /usr/lib/python3.12/site-packages/       ← 全局库（尽量不要动）

项目 A: my-llm-app/.venv/
├── bin/python (指向系统解释器)
└── lib/python3.12/site-packages/            ← 只装 A 项目的库
    ├── fastapi==0.115
    └── pydantic==2.9

项目 B: old-scripts/.venv/
├── bin/python (指向系统解释器)
└── lib/python3.12/site-packages/            ← 只装 B 项目的库
    ├── fastapi==0.100
    └── pydantic==1.10
```

两个项目要不同版本的 `pydantic`？没问题，因为它们装在不同的 `.venv` 里，互相看不见。这就是虚拟环境的全部魔法——**一个环境变量（PATH）的切换**。

### 3.3 先跑实验：看看路径是怎么组织的

<CodeRunner label="实验 1-2：解释器路径图谱与项目结构模拟" encoded="true" code="IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KaW1wb3J0IHN5c2NvbmZpZwppbXBvcnQgb3MKCmRlZiBzaG93KHRpdGxlLCBrZXkpOgogICAgdHJ5OgogICAgICAgIHZhbHVlID0gc3lzY29uZmlnLmdldF9wYXRoKGtleSkKICAgIGV4Y2VwdCBFeGNlcHRpb24gYXMgZXhjOgogICAgICAgIHZhbHVlID0gZic85LiN5Y+v55SoOiB7ZXhjfT4nCiAgICBwcmludChmJ3t0aXRsZToyOH0gLT4ge3ZhbHVlfScpCgpwcmludCgnPT09IOWunumqjCAxLTLvvJrop6Pph4rlmajot6/lvoTlm77osLHvvIh2ZW52IOeahOeUseadpe+8iSA9PT0nKQpzaG93KCfnuq8gUHl0aG9uIOW6k+ebruW9lSBwdXJlbGliJywgJ3B1cmVsaWInKQpzaG93KCflubPlj7Dnm7jlhbPlupPnm67lvZUgcGxhdGxpYicsICdwbGF0bGliJykKc2hvdygn6ISa5pysL+WPr+aJp+ihjOaWh+S7tuebruW9lSBzY3JpcHRzJywgJ3NjcmlwdHMnKQpzaG93KCfmoIflh4blupPnm67lvZUgc3RkbGliJywgJ3N0ZGxpYicpCnNob3coJ+WktOaWh+S7tuebruW9lSBpbmNsdWRlJywgJ2luY2x1ZGUnKQpzaG93KCfmlbDmja7nm67lvZUgZGF0YScsICdkYXRhJykKCnByZWZpeCA9IHN5c2NvbmZpZy5nZXRfY29uZmlnX3ZhcigncHJlZml4Jykgb3IgJycKYmFzZV9wcmVmaXggPSBzeXNjb25maWcuZ2V0X2NvbmZpZ192YXIoJ2Jhc2VfcHJlZml4Jykgb3IgJycKcHJpbnQoKQpwcmludChmJ3N5cy5wcmVmaXjvvIjlvZPliY3njq/looPmoLnvvIkgICA6IHtwcmVmaXh9JykKcHJpbnQoZidzeXMuYmFzZV9wcmVmaXjvvIjln7rlh4bnjq/looPvvIk6IHtiYXNlX3ByZWZpeH0nKQpwcmludChmJ+aYr+WQpuWkhOS6jumalOemu+eOr+Wigyh2ZW52KSAgICAgOiB7cHJlZml4ICE9IGJhc2VfcHJlZml4fScpCgpwcmludCgpCnByaW50KCc9PT0g6Lev5b6E5ou85o6l5LiO6KeE6IyD5YyW5ryU56S677yI6Leo5bmz5Y+w5YaZ5rOV77yJID09PScpCnByb2plY3Rfcm9vdCA9IG9zLnBhdGguam9pbignd29ya3NwYWNlJywgJ2xsbS1hcHAnKQpjb25maWdfcGF0aCA9IG9zLnBhdGguam9pbihwcm9qZWN0X3Jvb3QsICdjb25maWcnLCAnc2V0dGluZ3MuanNvbicpCm5vcm1hbGl6ZWQgPSBvcy5wYXRoLm5vcm1wYXRoKGNvbmZpZ19wYXRoKQpwcmludCgn6aG555uu5qC56Lev5b6EICAgICAgIDonLCBwcm9qZWN0X3Jvb3QpCnByaW50KCfphY3nva7ot6/lvoTvvIjmi7zmjqXvvIkgOicsIGNvbmZpZ19wYXRoKQpwcmludCgn6YWN572u6Lev5b6E77yI6KeE6IyD77yJIDonLCBub3JtYWxpemVkKQpwcmludCgn6Lev5b6E5a2Y5Zyo5LiO5ZCmICAgICA6Jywgb3MucGF0aC5leGlzdHMobm9ybWFsaXplZCksICfvvIjmraTlpITku4XmvJTnpLrvvIzkuI3kvp3otZbnnJ/lrp7mlofku7bvvIknKQoKcHJpbnQoKQpwcmludCgnPT09IOS4gOS4qumhueebruW6lOacieeahOebruW9lee7k+aehO+8iOaWh+acrOaooeaLn++8iSA9PT0nKQp0cmVlID0gJycnbGxtLWFwcC8K4pSc4pSA4pSAIC52ZW52LyAgICAgICAgICAgICAgIyDomZrmi5/njq/looPvvIzkuI3mj5DkuqQgR2l0CuKUnOKUgOKUgCBzcmMvCuKUgiAgIOKUnOKUgOKUgCBfX2luaXRfXy5weQrilIIgICDilJzilIDilIAgY29uZmlnLnB5ICAgICAgICMg6K+75Y+W6YWN572uCuKUgiAgIOKUlOKUgOKUgCBwaXBlbGluZS5weSAgICAgIyDosIPnlKjlpKfmqKHlnovnmoTkuJrliqHpgLvovpEK4pSc4pSA4pSAIHRlc3RzLwrilIIgICDilJTilIDilIAgdGVzdF9waXBlbGluZS5weQrilJzilIDilIAgcmVxdWlyZW1lbnRzLnR4dCAgICAjIOS+nei1lua4heWNlQrilJTilIDilIAgUkVBRE1FLm1kJycnCnByaW50KHRyZWUpCg==" />

实验 1-2 用 `sysconfig` 把解释器的「内部地图」打印出来了：

| 路径类别 | 含义 | AI 应用中的角色 |
|---|---|---|
| `stdlib` | 标准库目录 | `json`、`os`、`re`、`sysconfig` 从这里来 |
| `purelib` / `platlib` | 第三方库安装目录 | `pip install` 装的库进这里 |
| `scripts` | 可执行文件目录 | `pip`、`fastapi` 命令行工具在这里 |
| `prefix` / `base_prefix` | 环境根目录 | 两者不等，说明你正处于虚拟环境中 |

**关键判断**：如果 `prefix != base_prefix`，说明你正运行在隔离环境里；相等则是系统环境。实验末尾还演示了用 `os.path.join` 拼路径、用 `os.path.normpath` 规范化路径——这在 AI 应用里很常见：配置文件路径、模型缓存路径、日志路径都要这样拼，不要手写 `/` 或 `\`。

::: warning 路径写法跨平台坑
永远不要写 `config + '/' + 'settings.json'`。Windows 用反斜杠，Linux/macOS 用正斜杠。用 `os.path.join()` 或 `pathlib.Path` 让 Python 自动处理分隔符。实验 1-2 里没用 `pathlib` 是为了保持依赖最少，但你在真实项目里应该优先用 `pathlib`。
:::

### 3.4 一个 AI 项目该长什么样

实验 1-2 最后打印的目录树就是推荐结构：

```
llm-app/
├── .venv/              # 虚拟环境，不提交 Git
├── src/
│   ├── __init__.py
│   ├── config.py       # 读取配置（第4课会讲）
│   └── pipeline.py     # 调用大模型的业务逻辑（第3课会讲函数与模块）
├── tests/
│   └── test_pipeline.py
├── requirements.txt    # 依赖清单
└── README.md
```

为什么把业务代码放 `src/`？因为当项目变大后，测试代码、脚本、配置会混在根目录里。`src/` 把「产品代码」和「周边文件」隔开，后面写 FastAPI 应用时这个结构会让你少走很多弯路。

## 4. 从实验到实战：命令背后的原理

现在我们回头看那些你迟早要敲的命令，理解它们**在改什么状态**：

```bash
# 1. 创建虚拟环境：在 .venv/ 目录里搭一个独立的 site-packages
python -m venv .venv

# 2. 激活：把 .venv/bin（或 .venv\Scripts）放到 PATH 最前面
#    Windows PowerShell:
.venv\Scripts\Activate.ps1
#    Windows CMD:
.venv\Scripts\activate.bat
#    macOS / Linux:
source .venv/bin/activate

# 3. 装包：把库下载到当前环境的 site-packages
pip install fastapi pydantic

# 4. 导出清单：记录当前环境所有包及版本
pip freeze > requirements.txt

# 5. 恢复环境：按清单重装（换电脑 / 部署时用）
pip install -r requirements.txt
```

**验证是否激活成功**：

```bash
where python     # Windows：看当前 python 指向哪
which python     # macOS / Linux
```

路径里出现 `.venv` 就对了。再跑一次实验 1-1，看 `sys.executable` 是不是变了。

::: tip uv：更快的替代方案
[uv](https://docs.astral.sh/uv/) 是 Rust 写的高性能包管理器，创建环境和装包比 `venv + pip` 快一个数量级：

```bash
uv venv                      # 创建 .venv
uv pip install fastapi       # 装包（自动识别 .venv）
```

新手先用 `venv` 把原理跑通，熟练后换 `uv` 提速。原理是一样的——都是「独立 site-packages + PATH 切换」。
:::

::: warning 三个高频翻车点
1. **没激活环境就装包**：库装到了全局，`pip list` 有但项目里 `import` 失败。解决：激活后重装。
2. **PowerShell 执行策略拦截**：激活 `.ps1` 报「禁止运行脚本」。解决：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`。
3. **多个 Python 混淆**：`python` 指向 3.12，`python3` 指向 3.9，或者 Anaconda 的 Python 插一脚。解决：始终用实验 1-1 的 `sys.executable` 确认你用的是哪个。
:::

## 5. 依赖管理：为什么 requirements.txt 不够

`requirements.txt` 只记录了「装了什么」，没记录「为什么装」和「版本为什么这么定」。AI 应用里更推荐用带锁定的依赖管理：

| 方式 | 记录内容 | 适用场景 |
|---|---|---|
| `requirements.txt` | 包名 + 版本（可能带 `==`） | 简单项目、教学 |
| `requirements.in` + `pip-compile` | 顶层依赖 → 编译出完整锁定文件 | 需要可复现构建的团队项目 |
| `pyproject.toml` | 项目元数据 + 依赖声明 + 工具配置 | 现代 Python 项目标准 |
| `uv.lock` / `poetry.lock` | 精确锁定每个依赖的版本和哈希 | 生产部署 |

对阶段 1 来说，掌握 `requirements.txt` 就够。但你要知道一个原则：**开发时可以用 `>=`，交付时必须锁定版本**。因为 AI 生态的库更新极快，`fastapi` 一次大版本升级就可能改掉请求校验的行为。

## 6. 本课小结与自检

你现在应该能回答：

1. 实验 1-1 里 `sys.executable` 告诉你什么？为什么它比 `python --version` 更可靠？
2. 一个 Python 环境由哪三部分组成？`pip install` 到底改了哪一部分？
3. 虚拟环境隔离的本质是什么？为什么能同时存在 `pydantic 1.x` 和 `pydantic 2.x`？
4. `sysconfig` 实验里，判断「当前是否在虚拟环境」的依据是什么？
5. 为什么 AI 应用项目推荐把代码放进 `src/` 目录？

<details>
<summary>点击看参考答案</summary>

1. `sys.executable` 给出当前解释器的完整路径。`python --version` 只告诉你版本，不告诉你用的是哪个解释器；电脑上可能有多个 Python，路径才是唯一标识。
2. 解释器 + 标准库 + site-packages（第三方库）。`pip install` 把库装进当前环境的 site-packages。
3. 虚拟环境提供独立的 site-packages，通过 PATH 切换让 `python` 指向对应环境。两个项目的库在不同目录里，互不冲突。
4. 比较 `sysconfig.get_config_var('prefix')` 和 `base_prefix`：不相等说明在虚拟环境里。
5. 把「产品代码」和测试、脚本、配置等周边文件隔开，项目变大后结构清晰，也便于打包和写测试。

</details>

## 7. 下一课提示

环境已经就绪。第 2 课我们进入 **Python 核心语法（AI 应用视角）**：变量、类型、容器、推导式、切片与文本处理。你会看到 `messages` 列表、请求参数字典、prompt 字符串是怎么用 Python 的基础语法搭出来的——所有大模型应用的输入，本质上都是这些结构。
