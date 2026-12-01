import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'
import fs from 'node:fs'
import path from 'node:path'

// 从生成好的讲义文件中读取真实标题，保证侧边栏与正文一致
const LECTURE_TITLES: string[] = Array.from({ length: 56 }, (_, i) => {
  const num = String(i + 1).padStart(2, '0')
  const file = path.resolve(process.cwd(), `docs/dsa/lectures/${num}.md`)
  if (!fs.existsSync(file)) return `第 ${i + 1} 讲`
  const firstLine = fs.readFileSync(file, 'utf8').split('\n')[0]
  return firstLine.replace(/^#\s*\d+\s*/, '').trim() || `第 ${i + 1} 讲`
})

const HARNESS_TITLES: string[] = Array.from({ length: 12 }, (_, i) => {
  const num = String(i + 1).padStart(2, '0')
  const file = path.resolve(process.cwd(), `docs/harness/chapters/${num}.md`)
  if (!fs.existsSync(file)) return `第 ${i + 1} 章`
  const firstLine = fs.readFileSync(file, 'utf8').split('\n')[0]
  return firstLine.replace(/^#\s*/, '').trim() || `第 ${i + 1} 章`
})

const NETWORK_TITLES: string[] = Array.from({ length: 12 }, (_, i) => {
  const num = String(i + 1).padStart(2, '0')
  const file = path.resolve(process.cwd(), `docs/network/lessons/${num}.md`)
  if (!fs.existsSync(file)) return `第 ${i + 1} 课`
  const firstLine = fs.readFileSync(file, 'utf8').split('\n')[0]
  return firstLine.replace(/^#\s*/, '').trim() || `第 ${i + 1} 课`
})

const LOGIC_TITLES: string[] = Array.from({ length: 21 }, (_, i) => {
  const num = String(i + 1).padStart(2, '0')
  const file = path.resolve(process.cwd(), `docs/logic/chapters/${num}.md`)
  if (!fs.existsSync(file)) return `第 ${i + 1} 篇`
  const firstLine = fs.readFileSync(file, 'utf8').split('\n')[0]
  return firstLine.replace(/^#\s*/, '').trim() || `第 ${i + 1} 篇`
})

// 站点共享配置
// https://vitepress.dev/reference/site-config
export default withMermaid(defineConfig({
  title: '学习中心 · Learning Hub',
  description: '一个通用的学习站点：大模型应用开发、图解数据结构与算法，以及更多主题',
  lang: 'zh-CN',
  lastUpdated: true,
  cleanUrls: true,
  base: '/learning-hub/',

  head: [
    ['meta', { name: 'theme-color', content: '#fbfaf8', media: '(prefers-color-scheme: light)' }],
    ['meta', { name: 'theme-color', content: '#16181c', media: '(prefers-color-scheme: dark)' }],
    ['meta', { name: 'og:type', content: 'website' }],
    ['meta', { name: 'viewport', content: 'width=device-width, initial-scale=1, viewport-fit=cover' }],
  ],

  // 代码高亮用内置配色，底色由主题样式接管
  markdown: {
    theme: {
      light: 'github-light',
      dark: 'github-dark',
    },
  },

  // Teek 主题作为第三方包引入时，VitePress 的 dist 内部导入没有写扩展名，
  // Node 原生 ESM 无法解析。让它走 Vite 打包（noExternal）即可正常构建。
  vite: {
    ssr: {
      noExternal: ['vitepress-theme-teek'],
    },
  },

  themeConfig: {
    // https://vitepress.dev/reference/default-theme-config
    logo: '/logo.svg',

    nav: [
      { text: '首页', link: '/' },
      { text: '大模型应用开发', link: '/llm/' },
      { text: '图解数据结构与算法', link: '/dsa/' },
      { text: 'Claude Code 实战', link: '/harness/' },
      { text: '一次消息的旅程', link: '/harness-course/' },
      { text: '计算机网络', link: '/network/' },
      { text: '逻辑学导论', link: '/logic/' },
    ],

    // 按路径前缀显示不同侧边栏，让每个模块有独立导航
    sidebar: {
      '/llm/': [
        {
          text: '大模型模块',
          items: [
            { text: '模块首页', link: '/llm/' },
            { text: '完整学习路线', link: '/llm/roadmap' },
          ],
        },
        {
          text: '阶段 0 · AI 编程工具上手',
          items: [
            { text: '总览', link: '/llm/stage0/' },
            { text: '1. 为什么先学 AI 工具', link: '/llm/stage0/why-ai-tools' },
            { text: '2. 工具选择与环境', link: '/llm/stage0/tools-setup' },
            { text: '3. 提示词与上下文管理', link: '/llm/stage0/prompt-and-context' },
            { text: '4. 实战：AI 辅助写小工具', link: '/llm/stage0/hands-on' },
          ],
        },
        {
          text: '阶段 1 · Python 与工程基础',
          items: [
            { text: '总览', link: '/llm/stage1/' },
            { text: '1. 环境搭建与虚拟环境', link: '/llm/stage1/env-setup' },
            { text: '2. Python 核心语法', link: '/llm/stage1/python-basics' },
            { text: '3. 函数、模块与面向对象', link: '/llm/stage1/functions-modules-oop' },
            { text: '4. 文件、JSON 与异常处理', link: '/llm/stage1/files-json-errors' },
            { text: '5. FastAPI 接口开发', link: '/llm/stage1/fastapi' },
            { text: '6. 数据库与工程习惯', link: '/llm/stage1/db-and-engineering' },
            { text: '7. 阶段实战与自测', link: '/llm/stage1/project-and-checklist' },
          ],
        },
        {
          text: '阶段 2 · 大模型基础认知',
          items: [
            { text: '1. 大模型基础认知', link: '/llm/stage2/' },
            { text: '2. Token 与上下文窗口', link: '/llm/stage2/token-and-context' },
          ],
        },
        {
          text: '阶段 3 · 大模型 API 开发',
          items: [
            { text: '1. API 开发与多轮对话', link: '/llm/stage3/' },
            { text: '2. 流式输出与多模型接入', link: '/llm/stage3/streaming-and-multi-provider' },
          ],
        },
        {
          text: '阶段 4 · 提示词与上下文工程',
          items: [
            { text: '1. 提示词工程', link: '/llm/stage4/' },
            { text: '2. 结构化输出与上下文管理', link: '/llm/stage4/structured-output' },
          ],
        },
        {
          text: '阶段 5 · RAG 检索增强',
          items: [
            { text: '1. RAG 整体流程', link: '/llm/stage5/' },
            { text: '2. Embedding 与向量检索', link: '/llm/stage5/embeddings-and-retrieval' },
          ],
        },
        {
          text: '阶段 6 · Agent 智能体',
          items: [
            { text: '1. Agent：从聊天到行动', link: '/llm/stage6/' },
            { text: '2. 工具调用、记忆与多智能体', link: '/llm/stage6/tools-and-memory' },
          ],
        },
        {
          text: '阶段 7 · 评测、可观测与安全',
          items: [
            { text: '1. 评测、可观测与安全', link: '/llm/stage7/' },
          ],
        },
        {
          text: '阶段 8 · 部署、微调与原理进阶',
          items: [
            { text: '1. 部署、微调与原理进阶', link: '/llm/stage8/' },
          ],
        },
      ],
      '/dsa/': [
        {
          text: '图解数据结构与算法 · 56 讲',
          items: [
            { text: '模块首页', link: '/dsa/' },
            { text: '学习路线', link: '/dsa/roadmap' },
          ],
        },
        ...Array.from({ length: 56 }, (_, i) => {
          const n = i + 1
          const num = String(n).padStart(2, '0')
          const title = LECTURE_TITLES[n - 1]
          return {
            text: `${num} ${title}`,
            link: `/dsa/lectures/${num}`,
            collapsed: true,
          }
        }),
      ],
      '/network/': [
        {
          text: '计算机网络 · 详细教程',
          items: [
            { text: '课程首页', link: '/network/' },
          ],
        },
        ...Array.from({ length: 12 }, (_, i) => {
          const n = i + 1
          const num = String(n).padStart(2, '0')
          return {
            text: NETWORK_TITLES[n - 1] || `第 ${n} 课`,
            link: `/network/lessons/${num}`,
            collapsed: true,
          }
        }),
      ],
      '/harness/': [
        {
          text: 'Claude Code 实战 · Harness 工程之道',
          items: [
            { text: '模块首页', link: '/harness/' },
          ],
        },
        ...Array.from({ length: 12 }, (_, i) => {
          const n = i + 1
          const num = String(n).padStart(2, '0')
          return {
            text: HARNESS_TITLES[n - 1],
            link: `/harness/chapters/${num}`,
            collapsed: true,
          }
        }),
      ],
      '/logic/': [
        {
          text: '逻辑学导论 · 第 15 版',
          items: [
            { text: '模块首页', link: '/logic/' },
          ],
        },
        ...Array.from({ length: 21 }, (_, i) => {
          const n = i + 1
          const num = String(n).padStart(2, '0')
          return {
            text: LOGIC_TITLES[n - 1],
            link: `/logic/chapters/${num}`,
            collapsed: true,
          }
        }),
      ],
    },

    socialLinks: [
      { icon: 'github', link: 'https://github.com/li-shun-code/learning-hub' },
    ],

    search: {
      provider: 'local',
    },

    footer: {
      message: '基于 VitePress 构建 · 持续更新中',
      copyright: 'Copyright © 2026 li-shun-code',
    },

    outline: {
      level: [2, 3],
      label: '本页目录',
    },

    docFooter: {
      prev: '上一篇',
      next: '下一篇',
    },

    // ---------- Teek 主题配置 ----------
    // 本站在手机上阅读为主，这里的重点是正文排版与读者可控的布局切换，
    // 博客向的功能（评论、友链、文章列表、打赏等）一律关闭。
    teekTheme: true,
    // 保留 VitePress 原生首页风格，不启用 Teek 的博客首页
    teekHome: false,
    vpHome: true,
    // 正文尺寸：默认档，配合下面的布局切换使用
    themeSize: 'default',
    // 阅读时自动把标题写进地址栏，方便分享定位
    anchorScroll: true,
    // 回到顶部按钮（Teek 读的是 .enabled，必须写成对象）
    backTop: {
      enabled: true,
      content: 'progress',
    },

    themeEnhance: {
      enabled: true,
      position: 'top',
      // 读者可自行切换布局与正文宽度；默认「原始布局」，保持阅读列宽
      layoutSwitch: {
        defaultMode: 'original',
        // 正文最大宽度默认 90%，避免宽屏上一行过长
        defaultDocMaxWidth: 90,
      },
      // 主题色默认跟随 VitePress 品牌色，不在移动端显示切换器
      themeColor: {
        disabledInMobile: true,
      },
      spotlight: {
        // 聚光灯会压暗非当前段落，长时间阅读容易疲劳，默认关闭
        defaultValue: false,
      },
    },

    // 代码块：超出 700px 自动折叠，手机上看长代码更清爽
    codeBlock: {
      enabled: true,
      collapseHeight: 700,
      langTextTransform: 'none',
    },

    // 面包屑有助于在多层章节里确认位置
    breadcrumb: {
      enabled: true,
      showCurrentName: false,
      separator: '/',
    },
  },
}))
