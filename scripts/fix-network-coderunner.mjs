// 彻底方案：把所有 CodeRunner 的 code 属性改成 base64 编码。
// 组件里用 atob + UTF-8 解码还原原始 Python 源码，彻底绕开 Vue 属性里的 " < \n 冲突。
import fs from 'node:fs'
import path from 'node:path'

const DIR = path.resolve('docs/network/lessons')
let fixed = 0

for (const file of fs.readdirSync(DIR).filter((f) => f.endsWith('.md'))) {
  const full = path.join(DIR, file)
  let text = fs.readFileSync(full, 'utf8')
  // 归一化全角
  text = text.replace(/＜/g, '<').replace(/＞/g, '>')
  // 若上一轮的 &#10;/&lt;/&quot; 已编码，先解回来
  text = text.replace(/&#10;/g, '\n').replace(/&lt;/g, '<').replace(/&quot;/g, '"').replace(/&amp;/g, '&')

  const out = []
  let i = 0
  let changed = false
  while (i < text.length) {
    const start = text.indexOf('<CodeRunner', i)
    if (start === -1) { out.push(text.slice(i)); break }
    out.push(text.slice(i, start))

    const codeStart = text.indexOf(' code="', start)
    const tagEnd = text.indexOf('/>', start)
    if (codeStart === -1 || tagEnd === -1 || tagEnd < codeStart) {
      out.push(text.slice(start, start + 11)); i = start + 11; continue
    }
    const valStart = codeStart + 7
    let endQuote = -1
    for (let k = tagEnd - 1; k >= valStart; k--) {
      if (text[k] === '"') { endQuote = k; break }
    }
    if (endQuote === -1) { out.push(text.slice(start, start + 11)); i = start + 11; continue }

    let raw = text.slice(valStart, endQuote)
    // 若已经是 base64（上次跑过），跳过
    if (/^[A-Za-z0-9+/=]+$/.test(raw) && raw.length > 40) { i = endQuote + 1; continue }
    // 上一步把真实换行写成了字面 \n：还原为真换行
    raw = raw.replace(/\\n/g, '\n')
    const b64 = Buffer.from(raw, 'utf8').toString('base64')
    const replaced = ' code="' + b64 + '" encoded="true'
    // 替换包含 " code=\"" 起始到 endQuote 的片段
    out.pop() // 去掉刚才 push 的 text.slice(start, valStart)
    out.push(text.slice(start, codeStart), replaced)
    changed = true
    i = endQuote + 1
  }
  if (changed) { fs.writeFileSync(full, out.join('')); fixed++; console.log('b64', file) }
}
console.log(JSON.stringify({ fixed }))
