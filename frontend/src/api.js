// 统一 API 请求封装
const BASE = '/api'

async function request(path, options = {}) {
  const { method = 'GET', body } = options
  const response = await fetch(`${BASE}${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  })
  const text = await response.text()
  let data = null
  try {
    data = text ? JSON.parse(text) : null
  } catch {
    data = text
  }
  if (!response.ok) {
    const detail = typeof data === 'object' && data?.detail ? data.detail : `请求失败 (${response.status})`
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  return data
}

function query(params) {
  const search = new URLSearchParams()
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== '' && value !== null && value !== undefined) {
      search.set(key, String(value))
    }
  })
  const qs = search.toString()
  return qs ? `?${qs}` : ''
}

export const api = {
  getJobs: (params) => request(`/jobs${query(params)}`),
  getJob: (id) => request(`/jobs/${id}`),
  getStats: () => request('/jobs/stats'),
  getOptions: () => request('/jobs/options'),
  getSources: () => request('/sources'),
  createSource: (data) => request('/sources', { method: 'POST', body: data }),
  updateSource: (id, data) => request(`/sources/${id}`, { method: 'PUT', body: data }),
  deleteSource: (id) => request(`/sources/${id}`, { method: 'DELETE' }),
  crawlSource: (id) => request(`/sources/${id}/crawl`, { method: 'POST' }),
  crawlAll: () => request('/sources/crawl-all', { method: 'POST' }),
  getTasks: () => request('/tasks'),
  createTask: (data) => request('/tasks', { method: 'POST', body: data }),
  updateTask: (id, data) => request(`/tasks/${id}`, { method: 'PUT', body: data }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: 'DELETE' }),
  runTask: (id) => request(`/tasks/${id}/run`, { method: 'POST' }),
  getLogs: (params) => request(`/logs${query(params)}`),
}
