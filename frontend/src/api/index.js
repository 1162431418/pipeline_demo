const API_BASE = '/api'

async function request(url, options = {}) {
  const response = await fetch(`${API_BASE}${url}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    },
    ...options
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: '请求失败' }))
    throw new Error(error.detail || '请求失败')
  }

  return response.json()
}

export async function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData
  })

  if (!response.ok) {
    throw new Error('文件上传失败')
  }

  return response.json()
}

export async function saveDataflow(dataflow) {
  return request('/dataflows', {
    method: 'POST',
    body: JSON.stringify(dataflow)
  })
}

export async function getDataflow(dataflowId) {
  return request(`/dataflows/${dataflowId}`)
}

export async function listDataflows() {
  return request('/dataflows')
}

export async function deleteDataflow(dataflowId) {
  return request(`/dataflows/${dataflowId}`, {
    method: 'DELETE'
  })
}

export async function executeDataflow(dataflow) {
  return request('/execute', {
    method: 'POST',
    body: JSON.stringify({ dataflow })
  })
}

export async function listFiles() {
  return request('/files')
}

export async function deleteFile(filename) {
  return request(`/files/${filename}`, {
    method: 'DELETE'
  })
}

export async function previewFile(file) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE}/preview`, {
    method: 'POST',
    body: formData
  })

  if (!response.ok) {
    throw new Error('文件预览失败')
  }

  return response.json()
}

export function downloadFile(filename) {
  window.open(`${API_BASE.replace('/api', '')}/download/${filename}`, '_blank')
}
