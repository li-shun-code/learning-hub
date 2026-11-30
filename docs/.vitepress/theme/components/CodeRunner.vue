<script setup lang="ts">
import { ref, computed } from 'vue'

// 在线代码运行器：Judge0 CE 公开实例，无需密钥，浏览器直接调用。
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

const API = 'https://ce.judge0.com/submissions?base64_encoded=false&wait=true'
const LANG_ID = 71 // Python 3.8+

function decodeCode(c: string): string {
  if (!props.encoded) return c
  try {
    const bin = atob(c)
    const bytes = Uint8Array.from(bin, (ch) => ch.charCodeAt(0))
    return new TextDecoder('utf-8').decode(bytes)
  } catch { return c }
}

const source = ref(decodeCode(props.code))
const output = ref('')
const status = ref('')
const error = ref('')
const busy = ref(false)
const showCode = ref(true)

const statusClass = computed(() => {
  if (error.value) return 'err'
  if (status.value === 'Accepted') return 'ok'
  return ''
})

async function run() {
  if (busy.value) return
  busy.value = true
  output.value = ''
  error.value = ''
  status.value = '运行中…'
  try {
    const res = await fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        language_id: LANG_ID,
        source_code: source.value,
        stdin: '',
      }),
    })
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const data = await res.json()
    status.value = data.status?.description ?? '完成'
    const parts: string[] = []
    if (data.compile_output) parts.push(`【编译输出】\n${data.compile_output}`)
    if (data.stderr) parts.push(`【标准错误】\n${data.stderr}`)
    if (data.stdout) parts.push(data.stdout)
    if (data.message) parts.push(`【信息】${data.message}`)
    output.value = parts.join('\n\n') || '（程序没有输出）'
  } catch (e: any) {
    error.value = `运行失败：${e?.message ?? e}。可能是公共实例暂时繁忙或网络受限，请稍后重试。`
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
    <p class="cr-hint">点击「运行」会把代码发送到 Judge0 公共沙箱执行，仅用于教学演示，请勿输入敏感信息。</p>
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
