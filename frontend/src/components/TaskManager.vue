<template>
  <section>
    <div class="card" style="margin-bottom: 18px">
      <div class="section-title">
        <span>定时任务（{{ tasks.length }}）</span>
        <div class="filter-actions">
          <button class="btn btn-primary btn-sm" @click="openCreate">新建任务</button>
          <button class="btn btn-sm" @click="refresh">刷新</button>
        </div>
      </div>

      <div v-if="loading" class="empty">加载中...</div>
      <div v-else-if="tasks.length === 0" class="empty">暂无定时任务</div>
      <div v-else class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>任务名称</th>
              <th>触发规则</th>
              <th>目标数据源</th>
              <th>状态</th>
              <th>上次执行 / 下次执行</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="task in tasks" :key="task.id">
              <td><strong>{{ task.name }}</strong></td>
              <td>
                <template v-if="task.trigger_type === 'cron'">
                  Cron：<code>{{ task.cron_expr }}</code>（每天定时）
                </template>
                <template v-else>每 {{ task.interval_minutes }} 分钟</template>
              </td>
              <td>{{ sourceNames(task.source_ids) }}</td>
              <td>
                <span class="tag" :class="task.enabled ? 'tag-success' : 'tag-gray'">
                  {{ task.enabled ? '运行中' : '已停用' }}
                </span>
              </td>
              <td>
                <div>上次：{{ task.last_run_at || '未执行' }}</div>
                <div>下次：{{ task.next_run_at || '未排程' }}</div>
              </td>
              <td>
                <div class="filter-actions">
                  <button class="btn btn-sm btn-primary" :disabled="busyId === task.id" @click="runNow(task)">
                    {{ busyId === task.id ? '执行中...' : '立即执行' }}
                  </button>
                  <button class="btn btn-sm" @click="toggleEnabled(task)">{{ task.enabled ? '停用' : '启用' }}</button>
                  <button class="btn btn-sm" @click="openEdit(task)">编辑</button>
                  <button class="btn btn-sm btn-danger" @click="remove(task)">删除</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="section-title">
        <span>执行日志</span>
        <button class="btn btn-sm" @click="loadLogs">刷新日志</button>
      </div>
      <div v-if="logs.length === 0" class="empty">暂无执行记录</div>
      <div v-else class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>完成时间</th>
              <th>来源 / 任务</th>
              <th>状态</th>
              <th>抓取 / 新增 / 更新</th>
              <th>详情</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in logs" :key="log.id">
              <td style="white-space: nowrap">{{ log.finished_at }}</td>
              <td>{{ log.source_name }}</td>
              <td>
                <span class="tag" :class="log.status === 'failed' ? 'tag-failed' : 'tag-success'">
                  {{ log.status === 'failed' ? '失败' : '成功' }}
                </span>
              </td>
              <td style="white-space: nowrap">{{ log.fetched_count }} / {{ log.new_count }} / {{ log.updated_count }}</td>
              <td style="max-width: 520px; word-break: break-all">{{ log.message }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="modalOpen" class="modal-mask" @click.self="modalOpen = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ editingId ? '编辑定时任务' : '新建定时任务' }}</h3>
          <button class="btn btn-sm" @click="modalOpen = false">关闭</button>
        </div>
        <div class="form-grid">
          <div class="field form-full">
            <label>任务名称</label>
            <input v-model="form.name" class="input" placeholder="如：每日上午抓取" />
          </div>
          <div class="field">
            <label>触发方式</label>
            <select v-model="form.trigger_type" class="select">
              <option value="cron">Cron 定时</option>
              <option value="interval">固定间隔</option>
            </select>
          </div>
          <div class="field">
            <label v-if="form.trigger_type === 'cron'">Cron 表达式（分 时 日 月 周）</label>
            <label v-else>间隔分钟数</label>
            <input v-if="form.trigger_type === 'cron'" v-model="form.cron_expr" class="input" placeholder="0 9 * * *" />
            <input v-else v-model.number="form.interval_minutes" type="number" min="1" class="input" />
          </div>
          <div class="field">
            <label>启用状态</label>
            <select v-model="form.enabled" class="select">
              <option :value="true">启用</option>
              <option :value="false">停用</option>
            </select>
          </div>
          <div class="field form-full">
            <label>目标数据源（不选表示所有已启用数据源）</label>
            <div style="display: flex; flex-wrap: wrap; gap: 10px; padding: 8px 0">
              <label v-for="source in sources" :key="source.id" style="display: flex; align-items: center; gap: 4px; font-size: 13px">
                <input v-model="form.source_ids" type="checkbox" :value="source.id" />
                {{ source.name }}
              </label>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn" @click="modalOpen = false">取消</button>
          <button class="btn btn-primary" :disabled="saving" @click="save">{{ saving ? '保存中...' : '保存' }}</button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api } from '../api'

const emit = defineEmits(['toast', 'changed'])
const tasks = ref([])
const sources = ref([])
const logs = ref([])
const loading = ref(false)
const busyId = ref(null)
const saving = ref(false)
const modalOpen = ref(false)
const editingId = ref(null)
const form = reactive({
  name: '', trigger_type: 'cron', cron_expr: '0 9 * * *',
  interval_minutes: 60, enabled: true, source_ids: [],
})

function sourceNames(ids) {
  if (!ids || ids.length === 0) return '全部已启用数据源'
  return ids.map((id) => sources.value.find((s) => s.id === id)?.name || `#${id}`).join('、')
}

async function refresh() {
  loading.value = true
  try {
    const [taskList, sourceList] = await Promise.all([api.getTasks(), api.getSources()])
    tasks.value = taskList
    sources.value = sourceList
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  } finally {
    loading.value = false
  }
}

async function loadLogs() {
  try {
    logs.value = await api.getLogs({ limit: 50 })
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

function openCreate() {
  editingId.value = null
  Object.assign(form, {
    name: '', trigger_type: 'cron', cron_expr: '0 9 * * *',
    interval_minutes: 60, enabled: true, source_ids: [],
  })
  modalOpen.value = true
}

function openEdit(task) {
  editingId.value = task.id
  Object.assign(form, {
    name: task.name, trigger_type: task.trigger_type, cron_expr: task.cron_expr,
    interval_minutes: task.interval_minutes, enabled: task.enabled,
    source_ids: [...(task.source_ids || [])],
  })
  modalOpen.value = true
}

async function save() {
  saving.value = true
  try {
    const payload = { ...form }
    if (editingId.value) {
      await api.updateTask(editingId.value, payload)
    } else {
      await api.createTask(payload)
    }
    modalOpen.value = false
    emit('toast', { text: '定时任务已保存' })
    refresh()
    emit('changed')
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  } finally {
    saving.value = false
  }
}

async function toggleEnabled(task) {
  try {
    await api.updateTask(task.id, { enabled: !task.enabled })
    emit('toast', { text: `任务已${task.enabled ? '停用' : '启用'}` })
    refresh()
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

async function runNow(task) {
  busyId.value = task.id
  try {
    const result = await api.runTask(task.id)
    emit('toast', { text: `执行完成：抓取 ${result.fetched} 条，新增 ${result.created} 条，更新 ${result.updated} 条` })
    refresh()
    loadLogs()
    emit('changed')
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  } finally {
    busyId.value = null
  }
}

async function remove(task) {
  if (!window.confirm(`确定删除定时任务「${task.name}」吗？`)) return
  try {
    await api.deleteTask(task.id)
    emit('toast', { text: '任务已删除' })
    refresh()
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

onMounted(() => {
  refresh()
  loadLogs()
})
</script>
