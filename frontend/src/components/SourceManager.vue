<template>
  <section>
    <div class="notice">
      内置数据源均直连各招聘官网公开接口，首次启动会自动抓取真实岗位；可通过「立即抓取」更新数据。
      需要新增官网时，可在「编辑配置」中按 provider / json / html 模式填写抓取规则。
    </div>

    <div class="card">
      <div class="section-title">
        <span>数据源（{{ sources.length }}）</span>
        <div class="filter-actions">
          <button class="btn btn-primary btn-sm" @click="openCreate">新增数据源</button>
          <button class="btn btn-sm" @click="refresh">刷新</button>
        </div>
      </div>

      <div v-if="loading" class="empty">加载中...</div>
      <div v-else class="grid-cards">
        <div v-for="source in sources" :key="source.id" class="source-card" :class="{ disabled: !source.enabled }">
          <div class="source-name">
            <span>{{ source.name }}</span>
            <span class="tag" :class="source.enabled ? 'tag-success' : 'tag-gray'">{{ source.enabled ? '已启用' : '已停用' }}</span>
          </div>
          <p class="source-desc">{{ source.description || '暂无说明' }}</p>
          <div class="source-info">
            <span>类别：{{ source.category }} · 模式：{{ source.config?.mode || 'demo' }} · 编码：{{ source.code }}</span>
            <span>最近抓取：{{ source.last_crawl_at || '从未抓取' }}</span>
            <span>
              状态：
              <span :class="source.last_status === 'failed' ? 'tag tag-failed' : 'tag tag-success'">
                {{ source.last_status || '未执行' }}
              </span>
              <span v-if="source.last_message" style="margin-left: 6px">{{ source.last_message }}</span>
            </span>
          </div>
          <div class="source-actions">
            <button class="btn btn-sm btn-primary" :disabled="busyId === source.id" @click="crawl(source)">
              {{ busyId === source.id ? '抓取中...' : '立即抓取' }}
            </button>
            <button class="btn btn-sm" @click="toggleEnabled(source)">{{ source.enabled ? '停用' : '启用' }}</button>
            <button class="btn btn-sm" @click="openEdit(source)">编辑配置</button>
            <button class="btn btn-sm btn-danger" @click="remove(source)">删除</button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="modalOpen" class="modal-mask" @click.self="modalOpen = false">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ editingId ? '编辑数据源' : '新增数据源' }}</h3>
          <button class="btn btn-sm" @click="modalOpen = false">关闭</button>
        </div>
        <div class="form-grid">
          <div class="field">
            <label>名称</label>
            <input v-model="form.name" class="input" placeholder="如：腾讯招聘" />
          </div>
          <div class="field">
            <label>编码（唯一）</label>
            <input v-model="form.code" class="input" :disabled="!!editingId" placeholder="如：tencent_careers" />
          </div>
          <div class="field">
            <label>类别</label>
            <select v-model="form.category" class="select">
              <option value="大厂">大厂</option>
              <option value="国聘网">国聘网</option>
              <option value="事业单位">事业单位</option>
              <option value="其他">其他</option>
            </select>
          </div>
          <div class="field">
            <label>是否启用</label>
            <select v-model="form.enabled" class="select">
              <option :value="true">启用</option>
              <option :value="false">停用</option>
            </select>
          </div>
          <div class="field form-full">
            <label>说明</label>
            <input v-model="form.description" class="input" placeholder="简单描述该数据源" />
          </div>
          <div class="field form-full">
            <label>抓取配置（JSON）</label>
            <textarea v-model="form.configText" class="textarea" spellcheck="false"></textarea>
            <span style="font-size: 12px; color: var(--muted)">
              provider：{"mode":"provider","provider":"tencent","max_pages":2}；
              json：{"mode":"json","url":"...","list_path":"...","field_map":{...}}；
              html：{"mode":"html","url":"...","item_selector":"...","field_map":{...}}
            </span>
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
const sources = ref([])
const loading = ref(false)
const busyId = ref(null)
const saving = ref(false)
const modalOpen = ref(false)
const editingId = ref(null)
const form = reactive({ name: '', code: '', category: '大厂', description: '', enabled: true, configText: '{}' })

async function refresh() {
  loading.value = true
  try {
    sources.value = await api.getSources()
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  Object.assign(form, {
    name: '', code: '', category: '大厂', description: '', enabled: true,
    configText: JSON.stringify({ mode: 'html', url: '', item_selector: '', field_map: {} }, null, 2),
  })
  modalOpen.value = true
}

function openEdit(source) {
  editingId.value = source.id
  Object.assign(form, {
    name: source.name, code: source.code, category: source.category,
    description: source.description, enabled: source.enabled,
    configText: JSON.stringify(source.config || {}, null, 2),
  })
  modalOpen.value = true
}

async function save() {
  let config
  try {
    config = JSON.parse(form.configText)
  } catch {
    emit('toast', { text: '抓取配置不是合法的 JSON', type: 'error' })
    return
  }
  saving.value = true
  try {
    const payload = {
      name: form.name, code: form.code, category: form.category,
      description: form.description, enabled: form.enabled, config,
    }
    if (editingId.value) {
      delete payload.code
      await api.updateSource(editingId.value, payload)
    } else {
      await api.createSource(payload)
    }
    modalOpen.value = false
    emit('toast', { text: '数据源已保存' })
    refresh()
    emit('changed')
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  } finally {
    saving.value = false
  }
}

async function toggleEnabled(source) {
  try {
    await api.updateSource(source.id, { enabled: !source.enabled })
    emit('toast', { text: `已${source.enabled ? '停用' : '启用'}：${source.name}` })
    refresh()
    emit('changed')
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

async function crawl(source) {
  busyId.value = source.id
  try {
    const result = await api.crawlSource(source.id)
    emit('toast', { text: `${source.name}：${result.message}` })
    refresh()
    emit('changed')
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  } finally {
    busyId.value = null
  }
}

async function remove(source) {
  if (!window.confirm(`确定删除数据源「${source.name}」吗？已抓取的历史岗位会保留。`)) return
  try {
    await api.deleteSource(source.id)
    emit('toast', { text: '数据源已删除' })
    refresh()
    emit('changed')
  } catch (err) {
    emit('toast', { text: err.message, type: 'error' })
  }
}

onMounted(refresh)
</script>
