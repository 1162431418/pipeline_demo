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
            @click="saveDataflow"
            :disabled="saving"
          >
            <span v-if="saving">保存中...</span>
            <span v-else>💾 保存</span>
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
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import NodePanel from './components/NodePanel.vue'
import DataFlowCanvas from './components/DataFlowCanvas.vue'
import NodeProperties from './components/NodeProperties.vue'
import { saveDataflow as apiSaveDataflow, executeDataflow as apiExecuteDataflow } from './api'

const canvasRef = ref(null)
const nodes = ref([])
const connections = ref([])
const selectedNode = ref(null)
const saving = ref(false)
const executing = ref(false)
const notification = reactive({ show: false, message: '', type: 'success' })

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

async function saveDataflow() {
  if (nodes.value.length === 0) {
    showNotification('请先添加节点', 'error')
    return
  }

  saving.value = true
  try {
    const dataflow = {
      name: `数据流_${new Date().toLocaleString()}`,
      nodes: nodes.value.map(n => ({
        id: n.id,
        type: n.type,
        name: n.name,
        position: n.position,
        config: n.config
      })),
      connections: connections.value.map(c => ({
        source: c.source,
        target: c.target
      }))
    }

    const result = await apiSaveDataflow(dataflow)
    showNotification('保存成功！数据流ID: ' + result.id)
  } catch (error) {
    showNotification('保存失败: ' + error.message, 'error')
  } finally {
    saving.value = false
  }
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
</style>
