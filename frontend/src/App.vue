<template>
  <header class="app-header">
    <div class="header-inner">
      <div class="brand">
        <span class="brand-mark">招</span>
        <span>招聘助手</span>
      </div>
      <nav class="nav-tabs">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="nav-tab"
          :class="{ active: activeTab === tab.key }"
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
        </button>
      </nav>
      <div class="header-meta">
        <span>最近抓取：{{ stats.last_crawl_at || '暂无' }}</span>
        <button class="btn btn-primary btn-sm" :disabled="crawling" @click="crawlAll">
          {{ crawling ? '抓取中...' : '立即抓取全部' }}
        </button>
      </div>
    </div>
  </header>

  <main class="container">
    <JobBoard v-if="activeTab === 'jobs'" :refresh-key="refreshKey" @toast="showToast" @changed="loadStats" />
    <SourceManager v-else-if="activeTab === 'sources'" @toast="showToast" @changed="handleChanged" />
    <TaskManager v-else @toast="showToast" @changed="handleChanged" />
  </main>

  <div v-if="toast.text" class="toast" :class="{ error: toast.type === 'error' }">
    {{ toast.text }}
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { api } from './api'
import JobBoard from './components/JobBoard.vue'
import SourceManager from './components/SourceManager.vue'
import TaskManager from './components/TaskManager.vue'

const tabs = [
  { key: 'jobs', label: '岗位广场' },
  { key: 'sources', label: '数据源管理' },
  { key: 'tasks', label: '定时任务' },
]
const activeTab = ref('jobs')
const stats = ref({ total: 0, last_crawl_at: null })
const crawling = ref(false)
const refreshKey = ref(0)
const toast = ref({ text: '', type: 'info' })
let toastTimer = null

function showToast(payload) {
  toast.value = typeof payload === 'string' ? { text: payload, type: 'info' } : payload
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    toast.value = { text: '', type: 'info' }
  }, 4000)
}

async function loadStats() {
  try {
    stats.value = await api.getStats()
  } catch (err) {
    showToast({ text: err.message, type: 'error' })
  }
}

function handleChanged() {
  refreshKey.value += 1
  loadStats()
}

async function crawlAll() {
  crawling.value = true
  try {
    const result = await api.crawlAll()
    showToast({ text: `抓取完成：共 ${result.fetched} 条，新增 ${result.created} 条，更新 ${result.updated} 条`, type: 'info' })
    handleChanged()
  } catch (err) {
    showToast({ text: err.message, type: 'error' })
  } finally {
    crawling.value = false
  }
}

onMounted(loadStats)
</script>
