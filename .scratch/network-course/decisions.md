# 计算机网络课程 · 技术决策

- 在线代码执行：Judge0 CE 公开实例 `https://ce.judge0.com`，实测无需密钥、CORS `*`、`/languages` 返回 71 种语言，Python 提交 `wait=true` 正常返回 stdout。前端直接调用，公共实例有频率限制，适合小练习。
- TTS：浏览器 Web Speech API（`speechSynthesis`），零配置、免费、无上传，中文音色取决于用户系统。做成悬浮朗读按钮，读当前页正文。
- 课程定位：计算机网络详细教程，实验驱动（每段配可在 Judge0 跑的 Python 代码），不是概念罗列。
