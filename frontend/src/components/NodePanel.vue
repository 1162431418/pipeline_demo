<template>
  <div class="node-panel">
    <div class="panel-section">
      <h2 class="panel-title">
        <span class="title-icon">📦</span>
        节点面板
      </h2>
      <p class="panel-hint">拖拽节点到画布</p>
      
      <div class="node-category">
        <h3 class="category-title">文件节点</h3>
        <div class="node-list">
          <div
            v-for="node in fileNodes"
            :key="node.type"
            class="node-item file-node"
            draggable="true"
            @dragstart="onDragStart($event, node.type)"
          >
            <span class="node-icon">{{ node.icon }}</span>
            <span class="node-label">{{ node.name }}</span>
          </div>
        </div>
      </div>
      
      <div class="node-category">
        <h3 class="category-title">数据处理节点</h3>
        <div class="node-list">
          <div
            v-for="node in processingNodes"
            :key="node.type"
            class="node-item processing-node"
            draggable="true"
            @dragstart="onDragStart($event, node.type)"
          >
            <span class="node-icon">{{ node.icon }}</span>
            <span class="node-label">{{ node.name }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="panel-section">
      <h2 class="panel-title">
        <span class="title-icon">📖</span>
        使用说明
      </h2>
      <div class="help-list">
        <div class="help-item">1. 从左侧拖拽节点到画布</div>
        <div class="help-item">2. 点击节点查看/编辑属性</div>
        <div class="help-item">3. 拖拽节点右侧圆点连接</div>
        <div class="help-item">4. 点击"执行"运行数据流</div>
      </div>
    </div>
  </div>
</template>

<script setup>
const fileNodes = [
  { type: 'csv_reader', name: '文件读取', icon: '📄' },
  { type: 'csv_writer', name: '文件保存', icon: '💾' }
]

const processingNodes = [
  { type: 'rename_column', name: '重命名列', icon: '✏️' },
  { type: 'drop_column', name: '删除列', icon: '🗑️' },
  { type: 'drop_duplicates', name: '去重', icon: '🔄' },
  { type: 'filter', name: '过滤', icon: '🔍' },
  { type: 'change_dtype', name: '类型转换', icon: '🔢' },
  { type: 'select_columns', name: '选择列', icon: '📋' },
  { type: 'sort', name: '排序', icon: '📊' },
  { type: 'limit', name: '限制行数', icon: '✂️' }
]

function onDragStart(event, nodeType) {
  event.dataTransfer.setData('nodeType', nodeType)
  event.dataTransfer.effectAllowed = 'copy'
}
</script>

<style scoped>
.node-panel {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.panel-section {
  padding: 16px;
  border-bottom: 1px solid #e5e7eb;
}

.panel-section:last-child {
  border-bottom: none;
}

.panel-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.title-icon {
  font-size: 16px;
}

.panel-hint {
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 12px;
}

.node-category {
  margin-bottom: 16px;
}

.node-category:last-child {
  margin-bottom: 0;
}

.category-title {
  font-size: 12px;
  font-weight: 600;
  color: #6b7280;
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.node-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.node-item {
  padding: 10px 12px;
  background-color: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  cursor: grab;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all 0.2s;
  user-select: none;
}

.node-item:hover {
  background-color: #eff6ff;
  border-color: #3b82f6;
  transform: translateX(4px);
}

.node-item:active {
  cursor: grabbing;
}

.file-node:hover {
  background-color: #f0fdf4;
  border-color: #22c55e;
}

.processing-node:hover {
  background-color: #eff6ff;
  border-color: #3b82f6;
}

.node-icon {
  font-size: 16px;
}

.node-label {
  font-size: 13px;
  font-weight: 500;
  color: #374151;
}

.help-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.help-item {
  font-size: 12px;
  color: #6b7280;
  line-height: 1.5;
}
</style>
