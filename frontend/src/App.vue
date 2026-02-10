<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-content">
        <h1 class="app-title">
          <span class="title-icon">🔗</span>
          数据流编排工具
        </h1>
        <div class="header-actions">
          <button
            class="btn btn-blue"
            @click="openSaveModal"
            :disabled="saving || nodes.length === 0"
          >
            <span v-if="saving">保存中...</span>
            <span v-else>💾 保存</span>
          </button>
          <button
            class="btn btn-purple"
            @click="openLoadModal"
          >
            📂 加载
          </button>
          <button
            class="btn btn-danger"
            @click="confirmClearCanvas"
            :disabled="nodes.length === 0"
          >
            🗑️ 清除
          </button>
          <button
            class="btn btn-success"
            @click="executeDataflow"
            :disabled="executing"
          >
            <span v-if="executing">执行中...</span>
            <span v-else>▶️ 执行</span>
          </button>
        </div>
      </div>
    </header>

    <main class="app-main">
      <aside class="sidebar">
        <NodePanel />
      </aside>

      <div class="canvas-container">
        <DataFlowCanvas
          ref="canvasRef"
          :nodes="nodes"
          :connections="connections"
          @update:nodes="updateNodes"
          @update:connections="updateConnections"
          @select-node="selectNode"
          @delete-node="deleteNode"
          @update-node-position="updateNodePosition"
          @add-node="onAddNode"
        />
      </div>

      <aside class="property-panel">
        <NodeProperties
          v-if="selectedNode"
          :node="selectedNode"
          @update:node="updateSelectedNode"
          @close="selectedNode = null"
        />
        <div v-else class="empty-panel">
          <div class="empty-icon">👆</div>
          <p>点击节点查看属性</p>
        </div>
      </aside>
    </main>

    <div v-if="notification.show" class="notification" :class="notification.type">
      {{ notification.message }}
    </div>

    <div v-if="showSaveModal" class="modal-overlay" @click.self="showSaveModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>保存工作流</h3>
          <button class="modal-close" @click="showSaveModal = false">×</button>
        </div>
        <div class="modal-body">
          <label class="form-label">请输入文件名：</label>
          <input
            v-model="dataflowName"
            type="text"
            class="form-input"
            placeholder="例如：user_analysis"
            @keyup.enter="confirmSave"
          />
          <p class="form-hint">文件将保存为 .json 格式</p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-gray" @click="showSaveModal = false">取消</button>
          <button class="btn btn-blue" @click="confirmSave" :disabled="!dataflowName.trim()">
            💾 保存
          </button>
        </div>
      </div>
    </div>

    <div v-if="showLoadModal" class="modal-overlay" @click="showLoadModal = false">
      <div class="modal modal-large" @click.stop>
        <div class="modal-header">
          <h3>加载工作流</h3>
          <button class="modal-close" @click="showLoadModal = false">×</button>
        </div>
        <div class="modal-body">
          <div class="upload-area" @click="triggerFileInput" @dragover.prevent @drop.prevent="handleFileDrop">
            <input
              ref="fileInputRef"
              type="file"
              accept=".json"
              style="display: none"
              @change="handleFileSelect"
            />
            <div class="upload-icon">📁</div>
            <p class="upload-text">点击或拖拽上传 JSON 文件</p>
              <p class="upload-hint">支持 .json 格式</p>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showClearModal" class="modal-overlay" @click.self="showClearModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>清除确认</h3>
          <button class="modal-close" @click="showClearModal = false">×</button>
        </div>
        <div class="modal-body">
          <p class="clear-warning">⚠️ 确定要清除画布上的所有节点和连接吗？</p>
          <p class="clear-hint">此操作无法撤销。</p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-gray" @click="showClearModal = false">取消</button>
          <button class="btn btn-danger" @click="clearCanvas">确认清除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import NodePanel from './components/NodePanel.vue'
import DataFlowCanvas from './components/DataFlowCanvas.vue'
import NodeProperties from './components/NodeProperties.vue'
import { executeDataflow as apiExecuteDataflow } from './api'

const canvasRef = ref(null)
const nodes = ref([])
const connections = ref([])
const selectedNode = ref(null)
const saving = ref(false)
const executing = ref(false)
const notification = reactive({ show: false, message: '', type: 'success' })

const showSaveModal = ref(false)
const showLoadModal = ref(false)
const showClearModal = ref(false)
const dataflowName = ref('')
const fileInputRef = ref(null)

function showNotification(message, type = 'success') {
  notification.message = message
  notification.type = type
  notification.show = true
  setTimeout(() => { notification.show = false }, 3000)
}

function addNode(nodeType, position) {
  const newNode = {
    id: `node_${Date.now()}`,
    type: nodeType,
    name: getNodeName(nodeType),
    position: { x: position.x, y: position.y },
    config: getDefaultConfig(nodeType)
  }
  nodes.value.push(newNode)
  return newNode
}

function getNodeName(type) {
  const names = {
    csv_reader: '文件读取',
    csv_writer: '文件保存',
    rename_column: '重命名列',
    drop_column: '删除列',
    drop_duplicates: '去重',
    filter: '过滤',
    change_dtype: '类型转换',
    select_columns: '选择列',
    sort: '排序',
    limit: '限制行数'
  }
  return names[type] || '未知节点'
}

function getDefaultConfig(type) {
  const configs = {
    csv_reader: { file_path: '', encoding: 'utf-8' },
    csv_writer: { filename: '' },
    rename_column: { renames: {} },
    drop_column: { columns: [] },
    drop_duplicates: { columns: null },
    filter: { conditions: [] },
    change_dtype: { dtype_mappings: {} },
    select_columns: { columns: [] },
    sort: { sort_columns: [], ascending: true },
    limit: { limit: 100 }
  }
  return configs[type] || {}
}

function onAddNode(nodeType, position) {
  addNode(nodeType, position)
}

function updateNodes(newNodes) {
  nodes.value = newNodes
}

function updateConnections(newConnections) {
  connections.value = newConnections
}

function selectNode(node) {
  selectedNode.value = node
}

function deleteNode(nodeId) {
  nodes.value = nodes.value.filter(n => n.id !== nodeId)
  connections.value = connections.value.filter(c => c.source !== nodeId && c.target !== nodeId)
  if (selectedNode.value?.id === nodeId) {
    selectedNode.value = null
  }
}

function updateNodePosition(nodeId, position) {
  const node = nodes.value.find(n => n.id === nodeId)
  if (node) {
    node.position = position
  }
}

function updateSelectedNode(updatedNode) {
  const index = nodes.value.findIndex(n => n.id === updatedNode.id)
  if (index !== -1) {
    nodes.value[index] = updatedNode
    selectedNode.value = updatedNode
  }
}

function openSaveModal() {
  if (nodes.value.length === 0) {
    showNotification('请先添加节点', 'error')
    return
  }
  dataflowName.value = ''
  showSaveModal.value = true
}

const NODE_DEFINITIONS = {
  csv_reader: {
    inputs: [{ id: 'input', label: '输入', type: 'any' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  csv_writer: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'any' }]
  },
  rename_column: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  drop_column: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  drop_duplicates: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  filter: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  change_dtype: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  select_columns: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  sort: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  },
  limit: {
    inputs: [{ id: 'input', label: '输入', type: 'DataFrame' }],
    outputs: [{ id: 'output', label: '输出', type: 'DataFrame' }]
  }
}

async function confirmSave() {
  if (!dataflowName.value.trim()) {
    showNotification('请输入文件名', 'error')
    return
  }

  showSaveModal.value = false
  saving.value = true
  try {
    const dataflow = {
      name: dataflowName.value.trim(),
      nodes: nodes.value.map(n => ({
        id: n.id,
        type: n.type,
        name: n.name,
        position: n.position,
        config: n.config,
        inputs: NODE_DEFINITIONS[n.type]?.inputs || [],
        outputs: NODE_DEFINITIONS[n.type]?.outputs || []
      })),
      connections: connections.value.map(c => ({
        source: { nodeId: c.source, portId: 'output' },
        target: { nodeId: c.target, portId: 'input' }
      }))
    }

    const jsonStr = JSON.stringify(dataflow, null, 2)
    const blob = new Blob([jsonStr], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${dataflowName.value.trim()}.json`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)

    showNotification('保存成功！文件: ' + dataflowName.value.trim() + '.json')
  } catch (error) {
    showNotification('保存失败: ' + error.message, 'error')
  } finally {
    saving.value = false
  }
}

function openLoadModal() {
  showLoadModal.value = true
}

function confirmClearCanvas() {
  if (nodes.value.length > 0) {
    showClearModal.value = true
  }
}

function clearCanvas() {
  showClearModal.value = false
  nodes.value = []
  connections.value = []
  selectedNode.value = null
  showNotification('画布已清除')
}

function triggerFileInput() {
  fileInputRef.value?.click()
}

function handleFileSelect(event) {
  const file = event.target.files?.[0]
  if (file) {
    loadDataflowFromFile(file)
  }
}

function handleFileDrop(event) {
  const file = event.dataTransfer.files?.[0]
  if (file && file.name.endsWith('.json')) {
    loadDataflowFromFile(file)
  } else {
    showNotification('请上传 JSON 文件', 'error')
  }
}

function loadDataflowFromFile(file) {
  showLoadModal.value = false
  const reader = new FileReader()
  reader.onload = (e) => {
    try {
      const dataflow = JSON.parse(e.target?.result)

      if (!dataflow.nodes || !Array.isArray(dataflow.nodes)) {
        throw new Error('无效的工作流文件')
      }

      nodes.value = dataflow.nodes.map(n => ({
        id: n.id || `node_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        type: n.type,
        name: n.name || getNodeName(n.type),
        position: n.position || { x: 100, y: 100 },
        config: n.config || {}
      }))

      connections.value = (dataflow.connections || []).map(c => {
        if (c.source.nodeId) {
          return { source: c.source.nodeId, target: c.target.nodeId }
        }
        return { source: c.source, target: c.target }
      })

      selectedNode.value = null

      showNotification('加载成功！工作流: ' + (dataflow.name || file.name))
    } catch (error) {
      showNotification('加载失败: ' + (error.message || '文件格式错误'), 'error')
    }
  }
  reader.readAsText(file)
}

async function executeDataflow() {
  if (nodes.value.length === 0) {
    showNotification('请先添加节点', 'error')
    return
  }

  executing.value = true
  try {
    const dataflow = {
      nodes: nodes.value.map(n => ({
        id: n.id,
        type: n.type,
        config: n.config
      })),
      connections: connections.value.map(c => ({
        source: c.source,
        target: c.target
      }))
    }

    const result = await apiExecuteDataflow(dataflow)

    if (result.success) {
      showNotification('执行成功！')

      if (result.output_file) {
        window.open(`/download/${result.output_file}`, '_blank')
      }
    } else {
      showNotification('执行失败', 'error')
    }
  } catch (error) {
    showNotification('执行失败: ' + error.message, 'error')
  } finally {
    executing.value = false
  }
}
</script>

<style scoped>
.app-container {
  width: 100vw;
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.app-header {
  background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
  color: white;
  padding: 16px 24px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  flex-shrink: 0;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.app-title {
  font-size: 20px;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-icon {
  font-size: 24px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-blue {
  background-color: #3b82f6;
  color: white;
}

.btn-blue:hover:not(:disabled) {
  background-color: #2563eb;
}

.btn-success {
  background-color: #22c55e;
  color: white;
}

.btn-success:hover:not(:disabled) {
  background-color: #16a34a;
}

.app-main {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar {
  width: 256px;
  background-color: white;
  border-right: 1px solid #e5e7eb;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.canvas-container {
  flex: 1;
  overflow: hidden;
  position: relative;
}

.property-panel {
  width: 320px;
  background-color: white;
  border-left: 1px solid #e5e7eb;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.empty-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  padding: 24px;
  text-align: center;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.notification {
  position: fixed;
  bottom: 16px;
  right: 16px;
  padding: 12px 20px;
  border-radius: 8px;
  color: white;
  font-weight: 500;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
  z-index: 1000;
  animation: slideIn 0.3s ease;
}

.notification-success {
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
}

.notification-error {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
}

@keyframes slideIn {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 12px;
  width: 400px;
  max-width: 90%;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
}

.modal-large {
  width: 500px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #e5e7eb;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.modal-close {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #9ca3af;
  line-height: 1;
}

.modal-close:hover {
  color: #374151;
}

.modal-body {
  padding: 20px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 20px;
  border-top: 1px solid #e5e7eb;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #374151;
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.form-input:focus {
  border-color: #3b82f6;
}

.form-hint {
  margin-top: 8px;
  font-size: 12px;
  color: #6b7280;
}

.btn-gray {
  background-color: #6b7280;
  color: white;
}

.btn-gray:hover {
  background-color: #4b5563;
}

.btn-purple {
  background-color: #8b5cf6;
  color: white;
}

.btn-purple:hover:not(:disabled) {
  background-color: #7c3aed;
}

.btn-danger {
  background-color: #ef4444;
  color: white;
}

.btn-danger:hover:not(:disabled) {
  background-color: #dc2626;
}

.clear-warning {
  font-size: 16px;
  font-weight: 500;
  color: #374151;
  margin: 0 0 8px 0;
}

.clear-hint {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.upload-area {
  border: 2px dashed #d1d5db;
  border-radius: 12px;
  padding: 48px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-area:hover {
  border-color: #3b82f6;
  background-color: #f0f7ff;
}

.upload-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.upload-text {
  font-size: 16px;
  font-weight: 500;
  color: #374151;
  margin: 0 0 8px 0;
}

.upload-hint {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}
</style>
