<script setup lang="ts">
import { ref, computed, onBeforeUnmount } from 'vue'

// 在线代码运行器：Pyodide 在浏览器内运行 Python（WASM），无需 API、密钥、CORS 或外网沙箱。
const props = withDefaults(defineProps<{
  code: string
  label?: string
  language?: string
  encoded?: boolean
}>(), {
  label: '动手实验',
  language: 'Python 3',
  encoded: false,
})

function decodeCode(c: string): string {
  if (!props.encoded) return c
  try {
    const bin = atob(c)
    const bytes = Uint8Array.from(bin, (ch) => ch.charCodeAt(0))
    return new TextDecoder('utf-8').decode(bytes)
  } catch { return c }
}

const PYODIDE_JS = 'https://cdn.jsdelivr.net/pyodide/v0.27.2/full/pyodide.js'
let pyodide: any = null
let loading: Promise<any> | null = null

function loadPyodide(): Promise<any> {
  if (pyodide) return Promise.resolve(pyodide)
  if (loading) return loading
  loading = new Promise((resolve, reject) => {
    const s = document.createElement('script')
    s.src = PYODIDE_JS
    s.onload = async () => {
      try {
        // @ts-ignore 动态加载的全局函数
        pyodide = await window.loadPyodide({ indexURL: 'https://cdn.jsdelivr.net/pyodide/v0.27.2/full/' })
        resolve(pyodide)
      } catch (e) { reject(e) }
    }
    s.onerror = () => reject(new Error('加载 Pyodide 脚本失败'))
    document.head.appendChild(s)
  })
  return loading
}

const source = ref(decodeCode(props.code))
const output = ref('')
const status = ref('')
const error = ref('')
const busy = ref(false)
const showCode = ref(true)

const statusClass = computed(() => {
  if (error.value) return 'err'
  if (status.value.includes('完成')) return 'ok'
  return ''
})

async function run() {
  if (busy.value) return
  busy.value = true
  output.value = ''
  error.value = ''
  status.value = '正在加载 Python 运行环境…'

  try {
    const py = await loadPyodide()
    status.value = '运行中…'
    // 用 StringIO 捕获 stdout/stderr，避免依赖 print 的底层实现
    py.globals.set('__code__', source.value)
    const result = await py.runPythonAsync(`
import sys, io
_buf = io.StringIO()
_old = sys.stdout
sys.stdout = _buf
try:
    exec(__code__, {'__name__': '__main__'})
except BaseException:
    import traceback
    traceback.print_exc(file=_buf)
finally:
    sys.stdout = _old
_buf.getvalue()
`)
    output.value = String(result || '').trim() || '（程序没有输出）'
    status.value = '运行完成'
  } catch (e: any) {
    error.value = `运行失败：${e?.message ?? e}。请检查代码，或稍后重试（首次运行需要下载 Python 运行环境）。`
    status.value = '失败'
  } finally {
    busy.value = false
  }
}

function reset() {
  source.value = decodeCode(props.code)
  output.value = ''
  status.value = ''
  error.value = ''
}
onBeforeUnmount(() => { output.value = '' })
</script>

<template>
  <div class="code-runner">
    <div class="cr-head">
      <strong>🧪 {{ label }}</strong>
      <div class="cr-actions">
        <span class="cr-lang">{{ language }}</span>
        <button class="cr-mini" @click="showCode = !showCode">{{ showCode ? '收起代码' : '展开代码' }}</button>
        <button class="cr-mini" @click="reset">重置</button>
        <button class="cr-run" :disabled="busy" @click="run">{{ busy ? '运行中…' : '▶ 运行' }}</button>
      </div>
    </div>

    <textarea v-if="showCode" v-model="source" class="cr-code" spellcheck="false" rows="12" />

    <div v-if="status || output || error" class="cr-result">
      <div class="cr-status" :class="statusClass">{{ status }}</div>
      <pre v-if="output" class="cr-output">{{ output }}</pre>
      <div v-if="error" class="cr-error">{{ error }}</div>
    </div>
    <p class="cr-hint">点击「运行」会在你的浏览器里用 Pyodide 直接执行 Python（首次会加载运行环境），代码不会上传到任何服务器。</p>
  </div>
</template>

<style scoped>
.code-runner { margin: 24px 0; border: 1px solid var(--vp-c-divider); border-radius: 12px; overflow: hidden; background: var(--vp-c-bg-soft); }
.cr-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 9px 12px; border-bottom: 1px solid var(--vp-c-divider); }
.cr-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.cr-lang { color: var(--vp-c-text-2); font-size: 12px; }
.cr-mini { border: 1px solid var(--vp-c-divider); border-radius: 6px; background: transparent; color: var(--vp-c-text-2); padding: 4px 8px; font-size: 12px; cursor: pointer; }
.cr-mini:hover { color: var(--vp-c-brand-1); border-color: var(--vp-c-brand-1); }
.cr-run { border: none; border-radius: 6px; background: var(--vp-c-brand-1); color: #fff; padding: 5px 13px; font-size: 13px; cursor: pointer; }
.cr-run:disabled { opacity: .5; cursor: not-allowed; }
.cr-code { display: block; width: 100%; box-sizing: border-box; margin: 0; padding: 12px 14px; border: none; resize: vertical; background: var(--vp-code-block-bg, var(--vp-c-bg)); color: var(--vp-c-text-1); font-family: var(--vp-font-family-mono, ui-monospace, monospace); font-size: 14px; line-height: 1.6; outline: none; }
.cr-result { border-top: 1px solid var(--vp-c-divider); padding: 10px 14px; }
.cr-status { font-size: 12px; color: var(--vp-c-text-2); margin-bottom: 6px; }
.cr-status.ok { color: #16a34a; }
.cr-status.err { color: #dc2626; }
.cr-output { margin: 0; padding: 10px; border-radius: 6px; background: var(--vp-code-block-bg, var(--vp-c-bg)); white-space: pre-wrap; word-break: break-word; font-size: 14px; line-height: 1.6; }
.cr-error { color: #dc2626; font-size: 13px; }
.cr-hint { margin: 0; padding: 8px 14px; color: var(--vp-c-text-3); font-size: 11px; border-top: 1px solid var(--vp-c-divider); }
@media (max-width: 767px) { .cr-lang { display: none; } .cr-code { font-size: 15px; } }
</style>
