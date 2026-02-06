<template>
  <div
    class="canvas"
    ref="canvasRef"
    @dragover.prevent
    @drop="onDrop"
    @click="onCanvasClick"
    @mousemove="onMouseMove"
    @mouseup="onMouseUp"
  >
    <svg class="connections-svg">
      <defs>
        <marker
          id="arrowhead"
          markerWidth="10"
          markerHeight="7"
          refX="9"
          refY="3.5"
          orient="auto"
        >
          <polygon points="0 0, 10 3.5, 0 7" fill="#94a3b8" />
        </marker>
      </defs>

      <path
        v-for="conn in connections"
        :key="conn.id"
        :d="getConnectionPath(conn)"
        class="connection-line"
        @click.stop="deleteConnection(conn.id)"
      />

      <path
        v-if="tempConnection"
        :d="tempConnectionPath"
        class="temp-connection-line"
      />
    </svg>

    <div
      v-for="node in nodes"
      :key="node.id"
      class="node"
      :class="{ selected: selectedNodeId === node.id }"
      :style="{ left: node.position.x + 'px', top: node.position.y + 'px' }"
      @mousedown.stop="startDrag($event, node)"
      @click.stop="onNodeClick(node)"
    >
      <div
        v-if="node.type !== 'csv_reader'"
        class="connect-point input-point"
        @mousedown.stop="startConnection(node, 'input')"
        @mouseup.stop="endConnection(node)"
      ></div>

      <div class="node-header" :class="getNodeHeaderClass(node.type)">
        <span class="node-icon">{{ getNodeIcon(node.type) }}</span>
        <span class="node-name">{{ node.name }}</span>
      </div>

      <div class="node-body">
        <span class="node-preview">{{ getNodePreview(node) }}</span>
      </div>

      <div
        v-if="node.type !== 'csv_writer'"
        class="connect-point output-point"
        @mousedown.stop="startConnection(node, 'output')"
      ></div>

      <button
        class="node-delete"
        @click.stop="deleteNode(node.id)"
      >
        ×
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  nodes: { type: Array, default: () => [] },
  connections: { type: Array, default: () => [] }
})

const emit = defineEmits([
  'update:nodes',
  'update:connections',
  'select-node',
  'delete-node',
  'update-node-position',
  'add-node'
])

const canvasRef = ref(null)
const selectedNodeId = ref(null)
const dragging = ref(null)
const dragOffset = ref({ x: 0, y: 0 })

const tempConnection = ref(null)
const mousePos = ref({ x: 0, y: 0 })

const NODE_WIDTH = 160
const NODE_HEIGHT = 80
const POINT_RADIUS = 6

function getConnectionPath(conn) {
  const sourceNode = props.nodes.find(n => n.id === conn.source)
  const targetNode = props.nodes.find(n => n.id === conn.target)

  if (!sourceNode || !targetNode) return ''

  const sourceX = sourceNode.position.x + NODE_WIDTH
  const sourceY = sourceNode.position.y + NODE_HEIGHT / 2
  const targetX = targetNode.position.x
  const targetY = targetNode.position.y + NODE_HEIGHT / 2

  const deltaX = targetX - sourceX
  const controlOffset = Math.min(Math.abs(deltaX) / 2, 100)

  const cp1x = sourceX + controlOffset
  const cp1y = sourceY
  const cp2x = targetX - controlOffset
  const cp2y = targetY

  return `M ${sourceX} ${sourceY} C ${cp1x} ${cp1y}, ${cp2x} ${cp2y}, ${targetX} ${targetY}`
}

const tempConnectionPath = computed(() => {
  if (!tempConnection.value) return ''

  const sourceNode = props.nodes.find(n => n.id === tempConnection.value.sourceId)
  if (!sourceNode) return ''

  const sourceX = sourceNode.position.x + NODE_WIDTH
  const sourceY = sourceNode.position.y + NODE_HEIGHT / 2
  const targetX = mousePos.value.x
  const targetY = mousePos.value.y

  const deltaX = targetX - sourceX
  const controlOffset = Math.min(Math.abs(deltaX) / 2, 100)

  const cp1x = sourceX + controlOffset
  const cp1y = sourceY
  const cp2x = targetX - controlOffset
  const cp2y = targetY

  return `M ${sourceX} ${sourceY} C ${cp1x} ${cp1y}, ${cp2x} ${cp2y}, ${targetX} ${targetY}`
})

function getNodeIcon(type) {
  const icons = {
    csv_reader: '📄',
    csv_writer: '💾',
    rename_column: '✏️',
    drop_column: '🗑️',
    drop_duplicates: '🔄',
    filter: '🔍',
    change_dtype: '🔢',
    select_columns: '📋',
    sort: '📊',
    limit: '✂️'
  }
  return icons[type] || '📦'
}

function getNodeHeaderClass(type) {
  const classes = {
    csv_reader: 'bg-blue',
    csv_writer: 'bg-emerald',
    rename_column: 'bg-yellow',
    drop_column: 'bg-red',
    drop_duplicates: 'bg-green',
    filter: 'bg-purple',
    change_dtype: 'bg-indigo',
    select_columns: 'bg-cyan',
    sort: 'bg-orange',
    limit: 'bg-pink'
  }
  return classes[type] || 'bg-gray'
}

function getNodePreview(node) {
  if (node.type === 'csv_reader') {
    if (node.config.file_path) {
      const filename = node.config.file_path.split(/[/\\]/).pop()
      return filename
    }
    return '未设置文件'
  }
  if (node.type === 'csv_writer') {
    return node.config.filename ? node.config.filename : '未设置文件名'
  }
  if (node.type === 'rename_column') {
    return Object.keys(node.config.renames || {}).length + ' 个重命名'
  }
  if (node.type === 'drop_column') {
    return (node.config.columns || []).length + ' 个列'
  }
  if (node.type === 'filter') {
    return (node.config.conditions || []).length + ' 个条件'
  }
  return '点击编辑'
}

function onDrop(event) {
  const nodeType = event.dataTransfer.getData('nodeType')
  if (nodeType) {
    const rect = canvasRef.value.getBoundingClientRect()
    const position = {
      x: event.clientX - rect.left - NODE_WIDTH / 2,
      y: event.clientY - rect.top - NODE_HEIGHT / 2
    }
    emit('add-node', nodeType, position)
  }
}

function onCanvasClick(event) {
  if (event.target === canvasRef.value || event.target.classList.contains('connections-svg')) {
    selectedNodeId.value = null
    emit('select-node', null)
  }
}

function onNodeClick(node) {
  selectedNodeId.value = node.id
  emit('select-node', node)
}

function startDrag(event, node) {
  if (event.button !== 0) return

  dragging.value = node
  const rect = event.currentTarget.getBoundingClientRect()
  dragOffset.value = {
    x: event.clientX - rect.left,
    y: event.clientY - rect.top
  }

  document.addEventListener('mousemove', onDrag)
  document.addEventListener('mouseup', stopDrag)
}

function onDrag(event) {
  if (!dragging.value) return

  const rect = canvasRef.value.getBoundingClientRect()
  const newPosition = {
    x: event.clientX - rect.left - dragOffset.value.x,
    y: event.clientY - rect.top - dragOffset.value.y
  }

  const updatedNode = { ...dragging.value, position: newPosition }
  const newNodes = props.nodes.map(n => n.id === updatedNode.id ? updatedNode : n)
  emit('update:nodes', newNodes)
}

function stopDrag() {
  dragging.value = null
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
}

function startConnection(node, type) {
  if (type === 'output') {
    tempConnection.value = { sourceId: node.id }
    document.addEventListener('mousemove', onTempConnectionMove)
    document.addEventListener('mouseup', stopTempConnection)
  }
}

function onTempConnectionMove(event) {
  const rect = canvasRef.value.getBoundingClientRect()
  mousePos.value = {
    x: event.clientX - rect.left,
    y: event.clientY - rect.top
  }
}

function stopTempConnection() {
  tempConnection.value = null
  document.removeEventListener('mousemove', onTempConnectionMove)
  document.removeEventListener('mouseup', stopTempConnection)
}

function endConnection(node) {
  if (tempConnection.value && tempConnection.value.sourceId !== node.id) {
    const exists = props.connections.find(
      c => c.source === tempConnection.value.sourceId && c.target === node.id
    )
    if (!exists) {
      const newConnections = [
        ...props.connections,
        { id: `conn_${Date.now()}`, source: tempConnection.value.sourceId, target: node.id }
      ]
      emit('update:connections', newConnections)
    }
  }
}

function onMouseMove(event) {
  if (tempConnection.value) {
    const rect = canvasRef.value.getBoundingClientRect()
    mousePos.value = {
      x: event.clientX - rect.left,
      y: event.clientY - rect.top
    }
  }
}

function onMouseUp() {
  if (tempConnection.value) {
    stopTempConnection()
  }
}

function deleteNode(nodeId) {
  emit('delete-node', nodeId)
}

function deleteConnection(connId) {
  const newConnections = props.connections.filter(c => c.id !== connId)
  emit('update:connections', newConnections)
}

onUnmounted(() => {
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
  document.removeEventListener('mousemove', onTempConnectionMove)
  document.removeEventListener('mouseup', stopTempConnection)
})
</script>

<style scoped>
.canvas {
  width: 100%;
  height: 100%;
  background-color: #f9fafb;
  background-image:
    linear-gradient(rgba(200, 200, 200, 0.3) 1px, transparent 1px),
    linear-gradient(90deg, rgba(200, 200, 200, 0.3) 1px, transparent 1px);
  background-size: 20px 20px;
  overflow: hidden;
  position: relative;
}

.connections-svg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.connection-line {
  stroke: #94a3b8;
  stroke-width: 2;
  fill: none;
  pointer-events: auto;
  cursor: pointer;
  transition: stroke 0.2s;
}

.connection-line:hover {
  stroke: #ef4444;
  stroke-width: 3;
}

.temp-connection-line {
  stroke: #3b82f6;
  stroke-width: 2;
  fill: none;
  stroke-dasharray: 8, 4;
}

.node {
  position: absolute;
  width: 160px;
  min-height: 80px;
  background-color: white;
  border-radius: 10px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  border: 2px solid #e5e7eb;
  cursor: move;
  user-select: none;
  transition: box-shadow 0.2s, border-color 0.2s;
  z-index: 1;
  overflow: visible;
}

.node:hover {
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
}

.node.selected {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2), 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.node-header {
  padding: 8px 12px;
  border-bottom: 1px solid #e5e7eb;
  font-weight: 500;
  font-size: 13px;
  border-top-left-radius: 8px;
  border-top-right-radius: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.node-icon {
  font-size: 14px;
}

.node-name {
  font-size: 12px;
}

.node-body {
  padding: 10px 12px;
  font-size: 11px;
  color: #6b7280;
  min-height: 30px;
}

.node-preview {
  display: block;
}

.connect-point {
  position: absolute;
  width: 12px;
  height: 12px;
  background-color: #9ca3af;
  border: 2px solid white;
  border-radius: 50%;
  cursor: pointer;
  transition: transform 0.2s, background-color 0.2s;
  z-index: 10;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.connect-point:hover {
  transform: scale(1.3);
  background-color: #3b82f6;
}

.input-point {
  left: -6px;
  top: 50%;
  transform: translateY(-50%);
}

.input-point:hover {
  transform: translateY(-50%) scale(1.3);
}

.output-point {
  right: -6px;
  top: 50%;
  transform: translateY(-50%);
}

.output-point:hover {
  transform: translateY(-50%) scale(1.3);
}

.node-delete {
  position: absolute;
  width: 20px;
  height: 20px;
  background-color: #ef4444;
  color: white;
  border: none;
  border-radius: 50%;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  top: -8px;
  right: -8px;
  opacity: 0;
  transition: opacity 0.2s, background-color 0.2s;
  z-index: 20;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.node:hover .node-delete {
  opacity: 1;
}

.node-delete:hover {
  background-color: #dc2626;
}

.bg-blue { background-color: #dbeafe; color: #1e40af; }
.bg-emerald { background-color: #d1fae5; color: #065f46; }
.bg-yellow { background-color: #fef9c3; color: #854d0e; }
.bg-red { background-color: #fee2e2; color: #991b1b; }
.bg-green { background-color: #dcfce7; color: #166534; }
.bg-purple { background-color: #f3e8ff; color: #6b21a8; }
.bg-indigo { background-color: #e0e7ff; color: #3730a3; }
.bg-cyan { background-color: #cffafe; color: #155e75; }
.bg-orange { background-color: #ffedd5; color: #9a3412; }
.bg-pink { background-color: #fce7f3; color: #9d174d; }
.bg-gray { background-color: #f3f4f6; color: #374151; }
</style>
