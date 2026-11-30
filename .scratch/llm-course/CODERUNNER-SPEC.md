# CodeRunner 写作规范（所有 LLM 课程必须遵守）

## 组件用法（唯一合法形式）

```
<CodeRunner label="实验 X-Y：简短标题" encoded="true" code="<BASE64>" />
```

- `code` 必须是**完整 Python 源码的 UTF-8 base64 单行字符串**，不含换行、不含空格。
- 必须有 `encoded="true"`，组件会用 atob 解码。
- 生成方法（写完代码后）：`python -c "import base64;print(base64.b64encode(open('x.py','rb').read()).decode())"`

## 为什么必须这样

`code` 属性里直接写 Python 源码会因为引号、`<`、`\n` 被 Vue/markdown-it 解析而破坏构建或破坏代码。base64 是唯一已验证可靠的传递方式（计算机网络 36 个实验全部通过）。

## 代码要求

1. 每个实验代码必须能在 Python 3.10+ 独立运行，无第三方依赖，输出有意义。
2. 不联网、不调真实 API（Judge0 沙箱无外网/无密钥）；API 调用类实验用 `urllib.request` 的 mock 或本地模拟响应，讲清原理。
3. 不用 input()、不用文件 IO、不长时间监听端口、不 sleep 超过 1 秒。
4. 字符串统一用单引号或双引号均可（base64 后不再有转义问题）。
5. 每课至少 2 个 CodeRunner，代码与课程主题强相关。

## 验证（每课写完必做）

把该课所有 base64 解码成 .py 依次执行，断言 rc=0 且 stdout 非空。全部通过才算完成。
