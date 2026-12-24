<template>
  <section>
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">岗位总数</div>
        <div class="stat-value primary">{{ stats.total }}</div>
        <div class="stat-sub">当前筛选命中 {{ total }}</div>
      </div>
      <div v-for="category in ['大厂', '国聘网', '事业单位']" :key="category" class="stat-card">
        <div class="stat-label">{{ category }}</div>
        <div class="stat-value">{{ stats.by_category?.[category] || 0 }}</div>
        <div class="stat-sub">个在库岗位</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">最近抓取</div>
        <div class="stat-value" style="font-size: 16px; margin-top: 10px">{{ stats.last_crawl_at || '暂无' }}</div>
        <div class="stat-sub">可在定时任务中配置自动更新</div>
      </div>
    </div>

    <div class="card" style="margin-bottom: 18px">
      <div class="section-title">
        <span>按招聘要求筛选</span>
        <button class="btn btn-sm" @click="resetFilters">重置条件</button>
      </div>
      <div class="filters">
        <div class="field">
          <label>关键词（职位 / 公司 / 描述）</label>
          <input v-model="filters.keyword" class="input" placeholder="如：Java、算法、教师" @keyup.enter="loadJobs(1)" />
        </div>
        <div class="field">
          <label>招聘类别</label>
          <select v-model="filters.category" class="select">
            <option value="">全部类别</option>
            <option v-for="item in options.categories" :key="item" :value="item">{{ item }}</option>
          </select>
        </div>
        <div class="field">
          <label>公司 / 单位</label>
          <select v-model="filters.company" class="select">
            <option value="">全部单位</option>
            <option v-for="item in options.companies" :key="item" :value="item">{{ item }}</option>
          </select>
        </div>
        <div class="field">
          <label>工作地点</label>
          <select v-model="filters.location" class="select">
            <option value="">全部城市</option>
            <option v-for="item in options.locations" :key="item" :value="item">{{ item }}</option>
          </select>
        </div>
        <div class="field">
          <label>岗位学历要求</label>
          <select v-model="filters.education" class="select">
            <option value="">不限要求</option>
            <option v-for="item in options.educations" :key="item" :value="item">{{ item }}</option>
          </select>
        </div>
        <div class="field">
          <label>我的学历（只看可投递）</label>
          <select v-model="filters.my_education" class="select">
            <option value="">不按学历过滤</option>
            <option value="大专">大专</option>
            <option value="本科">本科</option>
            <option value="硕士">硕士</option>
            <option value="博士">博士</option>
          </select>
        </div>
        <div class="field">
          <label>专业要求（多个用逗号分隔）</label>
          <input v-model="filters.major" class="input" placeholder="如：计算机、软件工程" @keyup.enter="loadJobs(1)" />
        </div>
        <div class="field">
          <label>经验要求</label>
          <select v-model="filters.experience" class="select">
            <option value="">不限经验</option>
            <option v-for="item in options.experiences" :key="item" :value="item">{{ item }}</option>
          </select>
        </div>
        <div class="field">
          <label>排序方式</label>
          <select v-model="filters.sort" class="select" @change="loadJobs(1)">
            <option value="publish_date">按发布时间</option>
            <option value="created_at">按入库时间</option>
            <option value="updated_at">按更新时间</option>
            <option value="company">按单位名称</option>
          </select>
        </div>
        <div class="field" style="justify-content: flex-end">
          <div class="filter-actions">
            <button class="btn btn-primary" @click="loadJobs(1)">查询岗位</button>
            <button class="btn" @click="toggleOrder">{{ filters.order === 'desc' ? '降序' : '升序' }}</button>
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="section-title">
        <span>岗位列表</span>
        <span style="font-size: 12px; color: var(--muted)">共 {{ total }} 条</span>
      </div>

      <div v-if="loading" class="empty">加载中...</div>
      <div v-else-if="jobs.length === 0" class="empty">暂无符合条件的岗位，可调整筛选条件或手动抓取</div>
      <div v-else class="job-list">
        <article v-for="job in jobs" :key="job.id" class="job-item">
          <div class="job-head">
            <div>
              <h3 class="job-title">{{ job.title }}</h3>
              <p class="job-company">{{ job.company }}<span v-if="job.department"> · {{ job.department }}</span></p>
            </div>
            <span class="tag" :class="categoryClass(job.category)">{{ job.category || '其他' }}</span>
          </div>
          <div class="job-meta">
            <span v-if="job.location" class="meta-chip">{{ job.location }}</span>
            <span v-if="job.education" class="meta-chip">{{ job.education }}</span>
            <span v-if="job.experience" class="meta-chip">{{ job.experience }}</span>
            <span v-if="job.salary" class="meta-chip salary">{{ job.salary }}</span>
            <span v-if="job.job_type" class="meta-chip">{{ job.job_type }}</span>
            <span v-if="job.major" class="meta-chip">专业：{{ job.major }}</span>
          </div>
          <div class="job-foot">
            <div class="job-tags">
              <span v-for="tag in job.tags" :key="tag" class="tag tag-gray">{{ tag }}</span>
            </div>
            <div style="display: flex; align-items: center; gap: 12px; white-space: nowrap">
              <span>{{ job.publish_date || job.created_at }} · {{ job.source_name }}</span>
              <button class="btn btn-sm" @click="openDetail(job.id)">查看详情</button>
            </div>
          </div>
        </article>
      </div>

      <div class="pagination">
        <button class="btn btn-sm" :disabled="page <= 1" @click="loadJobs(page - 1)">上一页</button>
        <span>第 {{ page }} / {{ totalPages }} 页</span>
        <button class="btn btn-sm" :disabled="page >= totalPages" @click="loadJobs(page + 1)">下一页</button>
      </div>
    </div>

    <div v-if="detail" class="modal-mask" @click.self="detail = null">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ detail.title }}</h3>
          <button class="btn btn-sm" @click="detail = null">关闭</button>
        </div>
        <div class="job-meta" style="margin-top: 0">
          <span class="tag" :class="categoryClass(detail.category)">{{ detail.category }}</span>
          <span v-if="detail.company" class="meta-chip">{{ detail.company }}</span>
          <span v-if="detail.department" class="meta-chip">{{ detail.department }}</span>
          <span v-if="detail.location" class="meta-chip">{{ detail.location }}</span>
          <span v-if="detail.education" class="meta-chip">{{ detail.education }}</span>
          <span v-if="detail.major" class="meta-chip">专业：{{ detail.major }}</span>
          <span v-if="detail.experience" class="meta-chip">{{ detail.experience }}</span>
          <span v-if="detail.salary" class="meta-chip salary">{{ detail.salary }}</span>
          <span v-if="detail.publish_date" class="meta-chip">发布：{{ detail.publish_date }}</span>
        </div>
        <h4 style="margin: 18px 0 8px; font-size: 14px">岗位描述</h4>
        <p style="white-space: pre-wrap; color: #374151">{{ detail.description || '暂无描述' }}</p>
        <div class="job-tags" style="margin-top: 12px">
          <span v-for="tag in detail.tags" :key="tag" class="tag tag-gray">{{ tag }}</span>
        </div>
        <div class="modal-footer">
          <a v-if="detail.url" :href="detail.url" target="_blank" rel="noopener" class="btn btn-primary" style="text-decoration: none">查看原始招聘页</a>
          <button class="btn" @click="detail = null">关闭</button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { api } from '../api'

const props = defineProps({ refreshKey: { type: Number, default: 0 } })
const emit = defineEmits(['toast', 'changed'])

const defaultFilters = () => ({
  keyword: '', category: '', company: '', location: '', education: '',
  my_education: '', major: '', experience: '', sort: 'publish_date', order: 'desc',
})
const filters = reactive(defaultFilters())
const options = ref({ categories: [], companies: [], locations: [], educations: [], experiences: [] })
const stats = ref({ total: 0, by_category: {}, last_crawl_at: null })
const jobs = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(false)
const detail = ref(null)

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

function categoryClass(category) {
  if (category === '大厂') return 'tag-blue'
  if (category === '国聘网') return 'tag-purple'
  if (category === '事业单位') return 'tag-green'
  return 'tag-gray'
}

async function loadOptions() {
  try {
    options.value = await api.getOptions()
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

async function loadStats() {
  try {
    stats.value = await api.getStats()
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

async function loadJobs(targetPage = page.value) {
  loading.value = true
  try {
    const result = await api.getJobs({ ...filters, page: targetPage, page_size: pageSize })
    jobs.value = result.items
    total.value = result.total
    page.value = targetPage
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  Object.assign(filters, defaultFilters())
  loadJobs(1)
}

function toggleOrder() {
  filters.order = filters.order === 'desc' ? 'asc' : 'desc'
  loadJobs(1)
}

async function openDetail(id) {
  try {
    detail.value = await api.getJob(id)
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

function refreshAll() {
  loadOptions()
  loadStats()
  loadJobs(page.value)
  emit('changed')
}

watch(() => props.refreshKey, refreshAll)
onMounted(refreshAll)
</script>
