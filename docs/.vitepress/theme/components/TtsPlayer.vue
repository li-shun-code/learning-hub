<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRoute } from 'vitepress'

// 全站朗读：Web Speech API，读当前页正文，零密钥、零上传。
const route = useRoute()

const speaking = ref(false)
const paused = ref(false)
const open = ref(false)
const supported = ref(false)
const rate = ref(1)
const voices = ref<SpeechSynthesisVoice[]>([])
const selectedVoice = ref('')
const text = ref('')

const synth = typeof window !== 'undefined' ? window.speechSynthesis : null

function loadText() {
  const main = document.querySelector('.vp-doc') as HTMLElement | null
  // 去掉可运行代码编辑器的界面文字，只读正文
  const clone = main?.cloneNode(true) as HTMLElement | undefined
  clone?.querySelectorAll('.code-runner, .ai-assistant').forEach((el) => el.remove())
  text.value = (clone?.innerText || '').replace(/\n{3,}/g, '\n\n').trim()
}

function loadVoices() {
  if (!synth) return
  voices.value = synth.getVoices().filter((v) => /zh|cmn/i.test(v.lang) || /Chinese|中文/i.test(v.name))
  if (!voices.value.length) voices.value = synth.getVoices()
  if (!selectedVoice.value && voices.value.length) {
    const prefer = voices.value.find((v) => /zh-CN/i.test(v.lang))
    selectedVoice.value = (prefer ?? voices.value[0]).voiceURI
  }
}

onMounted(() => {
  supported.value = !!synth && 'SpeechSynthesisUtterance' in window
  if (!supported.value) return
  loadText()
  loadVoices()
  synth!.onvoiceschanged = loadVoices
})

watch(() => route.path, () => {
  stop()
  setTimeout(loadText, 200)
})

onBeforeUnmount(() => stop())

function stop() {
  synth?.cancel()
  speaking.value = false
  paused.value = false
}

function toggle() {
  if (!synth || !text.value) return
  if (speaking.value) {
    if (paused.value) { synth.resume(); paused.value = false }
    else { synth.pause(); paused.value = true }
    return
  }
  synth.cancel()
  const utter = new SpeechSynthesisUtterance(text.value.slice(0, 12000))
  const voice = voices.value.find((v) => v.voiceURI === selectedVoice.value)
  if (voice) utter.voice = voice
  utter.lang = voice?.lang || 'zh-CN'
  utter.rate = rate.value
  utter.pitch = 1
  utter.onend = () => { speaking.value = false; paused.value = false }
  utter.onerror = () => { speaking.value = false; paused.value = false }
  synth.speak(utter)
  speaking.value = true
  paused.value = false
}

const label = computed(() => speaking.value ? (paused.value ? '继续' : '暂停') : '朗读')
</script>

<template>
  <div v-if="supported" class="tts-widget">
    <div v-if="open" class="tts-panel">
      <div class="tts-head"><strong>🔊 朗读本页</strong><button @click="open = false">✕</button></div>
      <label class="tts-row">语音
        <select v-model="selectedVoice">
          <option v-for="v in voices" :key="v.voiceURI" :value="v.voiceURI">{{ v.name }} ({{ v.lang }})</option>
        </select>
      </label>
      <label class="tts-row">语速 {{ rate }}x
        <input v-model.number="rate" type="range" min="0.5" max="2" step="0.25" />
      </label>
      <div class="tts-actions">
        <button class="tts-play" @click="toggle">{{ label }}</button>
        <button class="tts-stop" @click="stop">停止</button>
      </div>
      <p class="tts-hint">使用浏览器内置语音，不上传文字；音色取决于你的设备。</p>
    </div>
    <button class="tts-launcher" :title="open ? '收起朗读' : '朗读本页'" @click="open = !open">🔊</button>
  </div>
</template>

<style scoped>
.tts-widget { position: fixed; right: 20px; bottom: 80px; z-index: 999; font-size: 14px; }
.tts-launcher { width: 44px; height: 44px; border: none; border-radius: 50%; background: var(--vp-c-bg-soft); border: 1px solid var(--vp-c-divider); font-size: 18px; cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,.18); }
.tts-panel { width: min(300px, calc(100vw - 32px)); margin-bottom: 10px; padding: 12px; border: 1px solid var(--vp-c-divider); border-radius: 12px; background: var(--vp-c-bg); box-shadow: 0 6px 24px rgba(0,0,0,.2); display: grid; gap: 10px; }
.tts-head { display: flex; justify-content: space-between; align-items: center; }
.tts-head button { border: none; background: transparent; color: var(--vp-c-text-2); cursor: pointer; }
.tts-row { display: grid; gap: 4px; color: var(--vp-c-text-2); font-size: 12px; }
.tts-row select, .tts-row input { width: 100%; padding: 5px; border: 1px solid var(--vp-c-divider); border-radius: 6px; background: var(--vp-c-bg); color: var(--vp-c-text-1); }
.tts-actions { display: flex; gap: 8px; }
.tts-actions button { flex: 1; padding: 7px; border-radius: 6px; cursor: pointer; }
.tts-play { border: none; background: var(--vp-c-brand-1); color: #fff; }
.tts-stop { border: 1px solid var(--vp-c-divider); background: transparent; color: var(--vp-c-text-1); }
.tts-hint { margin: 0; color: var(--vp-c-text-3); font-size: 11px; }
@media (max-width: 767px) { .tts-widget { right: 12px; bottom: 70px; } }
</style>
