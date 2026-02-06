<template>
  <div class="properties-panel">
    <div class="panel-header">
      <div class="header-title">
        <span class="node-icon">{{ getNodeIcon(node.type) }}</span>
        <span class="node-name">{{ node.name }}</span>
      </div>
      <button class="close-btn" @click="$emit('close')">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
        </svg>
      </button>
    </div>
    <p class="node-type">{{ getNodeTypeName(node.type) }}</p>

    <div class="panel-content">
      <template v-if="node.type === 'csv_reader'">
        <div class="form-section">
          <label class="form-label">CSV文件</label>
          <div class="file-upload">
            <input
              type="file"
              accept=".csv"
              @change="onFileChange"
              class="file-input"
              id="file-input"
            />
            <label for="file-input" class="file-label">
              <svg style="width:16px;height:16px" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"></path>
              </svg>
              <span style="font-size:12px">{{ localNode.config.file_path ? '更换' : '选择文件' }}</span>
            </label>
          </div>
          <p v-if="localNode.config.file_path" class="file-name">
            <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
            </svg>
            {{ localNode.config.file_path.split('/').pop().split('\\').pop() }}
          </p>
        </div>

          <div v-if="localNode.config.file_path" class="preview-section">
            <div class="preview-header">
              <h3 class="preview-title">数据预览</h3>
              <button
                class="preview-btn"
                :disabled="previewLoading"
                @click="loadPreview"
              >
                <svg style="width:14px;height:14px;margin-right:4px;vertical-align:middle" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path>
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path>
                </svg>
                {{ previewLoading ? '...' : '预览' }}
              </button>
            </div>

          <div v-if="previewData" class="data-preview">
            <div class="schema-info">
              <div class="schema-badge">
                <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
                </svg>
                {{ previewData.columns.length }} 列 · {{ previewData.rows }} 行
              </div>
            </div>

            <div class="columns-preview">
              <h4 class="columns-title">列信息</h4>
              <div class="columns-grid">
                <div v-for="col in previewData.columns" :key="col.name" class="column-item">
                  <span class="column-name">{{ col.name }}</span>
                  <span class="column-type" :class="'type-' + col.dtype.toLowerCase()">{{ col.dtype }}</span>
                </div>
              </div>
            </div>

            <div class="table-wrapper">
              <table class="preview-table">
                <thead>
                  <tr>
                    <th v-for="col in previewData.columns" :key="col.name" class="th-col">
                      {{ col.name }}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, index) in previewData.preview" :key="index" class="table-row">
                    <td v-for="col in previewData.columns" :key="col.name" class="table-cell">
                      {{ row[col.name] ?? '-' }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </template>

      <template v-if="node.type === 'rename_column'">
        <div class="form-section">
          <label class="form-label">列重命名</label>
          <div class="rename-list">
            <div v-for="(newName, oldName) in localNode.config.renames" :key="oldName" class="rename-item">
              <span class="rename-old">{{ oldName }}</span>
              <svg class="w-4 h-4 rename-arrow" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path>
              </svg>
              <span class="rename-new">{{ newName }}</span>
              <button class="remove-btn" @click="removeRename(oldName)">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                </svg>
              </button>
            </div>
          </div>
          <div class="add-rename">
            <input v-model="renameOldName" type="text" placeholder="原列名" class="add-input" />
            <input v-model="renameNewName" type="text" placeholder="新列名" class="add-input" />
            <button class="add-btn" @click="addRename">添加</button>
          </div>
        </div>
      </template>

      <template v-if="node.type === 'drop_column'">
        <div class="form-section">
          <label class="form-label">要删除的列</label>
          <div class="tag-list">
            <span v-for="col in localNode.config.columns" :key="col" class="tag tag-red">
              {{ col }}
              <button @click="removeColumn(col)" class="tag-remove">×</button>
            </span>
          </div>
          <input v-model="newColumnName" type="text" placeholder="输入列名后按回车" class="add-input" @keyup.enter="addColumn" />
        </div>
      </template>

      <template v-if="node.type === 'drop_duplicates'">
        <div class="form-section">
          <label class="form-label">去重依据列（留空则基于所有列）</label>
          <div class="tag-list">
            <span v-for="col in (localNode.config.columns || [])" :key="col" class="tag tag-green">
              {{ col }}
              <button @click="removeDuplicateColumn(col)" class="tag-remove">×</button>
            </span>
          </div>
          <input v-model="duplicateColumnName" type="text" placeholder="输入列名后按回车" class="add-input" @keyup.enter="addDuplicateColumn" />
        </div>
      </template>

      <template v-if="node.type === 'filter'">
        <div class="form-section">
          <label class="form-label">过滤条件</label>
          <div class="condition-list">
            <div v-for="(condition, index) in localNode.config.conditions" :key="index" class="condition-item">
              <input v-model="condition.column" type="text" placeholder="列名" class="condition-input" />
              <select v-model="condition.operator" class="condition-select">
                <option value="==">等于</option>
                <option value="!=">不等于</option>
                <option value=">">大于</option>
                <option value="<">小于</option>
                <option value=">=">大于等于</option>
                <option value="<=">小于等于</option>
                <option value="contains">包含</option>
                <option value="startswith">开头是</option>
                <option value="endswith">结尾是</option>
              </select>
              <input v-model="condition.value" type="text" placeholder="值" class="condition-input" />
              <button class="remove-btn" @click="removeCondition(index)">×</button>
            </div>
          </div>
          <button class="add-condition-btn" @click="addCondition">+ 添加条件</button>
        </div>
      </template>

      <template v-if="node.type === 'change_dtype'">
        <div class="form-section">
          <label class="form-label">类型转换</label>
          <div class="dtype-list">
            <div v-for="(dtype, column) in localNode.config.dtype_mappings" :key="column" class="dtype-item">
              <span class="dtype-column">{{ column }}</span>
              <span class="dtype-arrow">→</span>
              <select v-model="localNode.config.dtype_mappings[column]" class="dtype-select">
                <option value="int">整数</option>
                <option value="float">浮点数</option>
                <option value="str">字符串</option>
                <option value="bool">布尔值</option>
                <option value="datetime">日期时间</option>
              </select>
              <button class="remove-btn" @click="removeDtype(column)">×</button>
            </div>
          </div>
          <div class="add-dtype">
            <input v-model="dtypeColumn" type="text" placeholder="列名" class="add-input" />
            <select v-model="dtypeValue" class="add-select">
              <option value="int">整数</option>
              <option value="float">浮点数</option>
              <option value="str">字符串</option>
              <option value="bool">布尔值</option>
              <option value="datetime">日期时间</option>
            </select>
            <button class="add-btn" @click="addDtype">添加</button>
          </div>
        </div>
      </template>

      <template v-if="node.type === 'select_columns'">
        <div class="form-section">
          <label class="form-label">要保留的列</label>
          <div class="tag-list">
            <span v-for="col in localNode.config.columns" :key="col" class="tag tag-cyan">
              {{ col }}
              <button @click="removeSelectColumn(col)" class="tag-remove">×</button>
            </span>
          </div>
          <input v-model="selectColumnName" type="text" placeholder="输入列名后按回车" class="add-input" @keyup.enter="addSelectColumn" />
        </div>
      </template>

      <template v-if="node.type === 'sort'">
        <div class="form-section">
          <label class="form-label">排序列（逗号分隔）</label>
          <input v-model="localNode.config.sort_columns" type="text" placeholder="例如: name, age" class="add-input" />
          <label class="checkbox-label">
            <input v-model="localNode.config.ascending" type="checkbox" class="checkbox" />
            <span>升序排列</span>
          </label>
        </div>
      </template>

      <template v-if="node.type === 'limit'">
        <div class="form-section">
          <label class="form-label">限制行数</label>
          <input v-model.number="localNode.config.limit" type="number" min="1" class="add-input" />
        </div>
      </template>

      <template v-if="node.type === 'csv_writer'">
        <div class="form-section">
          <label class="form-label">输出文件名</label>
          <input v-model="localNode.config.filename" type="text" placeholder="例如: result.csv" class="add-input" />
          <p class="form-hint">保存处理后的数据到CSV文件</p>
        </div>
      </template>
    </div>

    <div class="panel-footer">
      <button class="save-btn" @click="saveChanges">
        保存
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  node: { type: Object, required: true }
})

const emit = defineEmits(['update:node', 'close'])

const localNode = ref(JSON.parse(JSON.stringify(props.node)))

const renameOldName = ref('')
const renameNewName = ref('')
const newColumnName = ref('')
const duplicateColumnName = ref('')
const selectColumnName = ref('')
const dtypeColumn = ref('')
const dtypeValue = ref('str')

const previewData = ref(null)
const previewLoading = ref(false)

watch(() => props.node, (newVal) => {
  localNode.value = JSON.parse(JSON.stringify(newVal))
}, { deep: true })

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

function getNodeTypeName(type) {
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
  return names[type] || '未知类型'
}

async function onFileChange(event) {
  const file = event.target.files[0]
  if (file) {
    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      })
      const result = await response.json()
      localNode.value.config.file_path = result.file_path
      previewData.value = null
    } catch (error) {
      console.error('上传失败:', error)
    }
  }
}

async function loadPreview() {
  if (!localNode.value.config.file_path) return

  previewLoading.value = true
  try {
    const formData = new FormData()
    formData.append('path', localNode.value.config.file_path)

    const response = await fetch('/api/preview/path', {
      method: 'POST',
      body: formData
    })
    if (!response.ok) {
      throw new Error(await response.text())
    }
    const result = await response.json()
    previewData.value = result
  } catch (error) {
    console.error('预览失败:', error)
  } finally {
    previewLoading.value = false
  }
}

function addRename() {
  if (renameOldName.value && renameNewName.value) {
    localNode.value.config.renames = localNode.value.config.renames || {}
    localNode.value.config.renames[renameOldName.value] = renameNewName.value
    renameOldName.value = ''
    renameNewName.value = ''
  }
}

function removeRename(oldName) {
  delete localNode.value.config.renames[oldName]
}

function addColumn() {
  if (newColumnName.value) {
    localNode.value.config.columns = localNode.value.config.columns || []
    if (!localNode.value.config.columns.includes(newColumnName.value)) {
      localNode.value.config.columns.push(newColumnName.value)
    }
    newColumnName.value = ''
  }
}

function removeColumn(col) {
  localNode.value.config.columns = localNode.value.config.columns.filter(c => c !== col)
}

function addDuplicateColumn() {
  if (duplicateColumnName.value) {
    localNode.value.config.columns = localNode.value.config.columns || []
    if (!localNode.value.config.columns.includes(duplicateColumnName.value)) {
      localNode.value.config.columns.push(duplicateColumnName.value)
    }
    duplicateColumnName.value = ''
  }
}

function removeDuplicateColumn(col) {
  localNode.value.config.columns = localNode.value.config.columns.filter(c => c !== col)
}

function addCondition() {
  localNode.value.config.conditions = localNode.value.config.conditions || []
  localNode.value.config.conditions.push({
    column: '',
    operator: '==',
    value: ''
  })
}

function removeCondition(index) {
  localNode.value.config.conditions.splice(index, 1)
}

function addSelectColumn() {
  if (selectColumnName.value) {
    localNode.value.config.columns = localNode.value.config.columns || []
    if (!localNode.value.config.columns.includes(selectColumnName.value)) {
      localNode.value.config.columns.push(selectColumnName.value)
    }
    selectColumnName.value = ''
  }
}

function removeSelectColumn(col) {
  localNode.value.config.columns = localNode.value.config.columns.filter(c => c !== col)
}

function addDtype() {
  if (dtypeColumn.value) {
    localNode.value.config.dtype_mappings = localNode.value.config.dtype_mappings || {}
    localNode.value.config.dtype_mappings[dtypeColumn.value] = dtypeValue.value
    dtypeColumn.value = ''
  }
}

function removeDtype(column) {
  delete localNode.value.config.dtype_mappings[column]
}

function saveChanges() {
  emit('update:node', localNode.value)
}
</script>

<style scoped>
.properties-panel {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fafbfc;
}

.panel-header {
  padding: 12px 16px 8px;
  border-bottom: 1px solid #e8eaed;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.node-icon {
  font-size: 22px;
}

.node-name {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a2e;
}

.close-btn {
  color: #9ca3af;
  transition: color 0.2s;
}

.close-btn:hover {
  color: #4b5563;
}

.node-type {
  padding: 0 16px 12px;
  font-size: 12px;
  color: #6b7280;
}

.panel-content {
  flex: 1;
  overflow-y: auto;
  padding: 0 16px;
}

.form-section {
  margin-bottom: 16px;
}

.form-label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 10px;
}

.form-hint {
  font-size: 12px;
  color: #9ca3af;
  margin-top: 6px;
}

.file-upload {
  position: relative;
}

.file-input {
  position: absolute;
  width: 0.1px;
  height: 0.1px;
  opacity: 0;
  overflow: hidden;
  z-index: -1;
}

.file-label {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  cursor: pointer;
  color: #374151;
  font-size: 12px;
  gap: 4px;
  transition: all 0.2s;
}

.file-label:hover {
  border-color: #3b82f6;
  color: #3b82f6;
  background: #eff6ff;
}

.file-name {
  display: inline-flex;
  align-items: center;
  margin-top: 6px;
  padding: 4px 8px;
  background: #ecfdf5;
  border-radius: 4px;
  color: #059669;
  font-size: 11px;
}

.preview-section {
  margin-top: 20px;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.preview-title {
  font-size: 15px;
  font-weight: 600;
  color: #1a1a2e;
}

.preview-btn {
  padding: 4px 12px;
  background: #6366f1;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.2s;
}

.preview-btn:hover {
  background: #4f46e5;
}

.preview-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.data-preview {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.schema-info {
  padding: 12px 16px;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-bottom: 1px solid #bae6fd;
}

.schema-badge {
  display: inline-flex;
  align-items: center;
  font-size: 13px;
  color: #0369a1;
  font-weight: 500;
}

.columns-preview {
  padding: 16px;
  border-bottom: 1px solid #f3f4f6;
}

.columns-title {
  font-size: 12px;
  font-weight: 600;
  color: #6b7280;
  margin-bottom: 10px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.columns-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.column-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: #f8fafc;
  border-radius: 6px;
  font-size: 13px;
}

.column-name {
  color: #1e293b;
  font-weight: 500;
}

.column-type {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}

.type-int, .type-integer {
  background: #dbeafe;
  color: #1d4ed8;
}

.type-float, .type-double {
  background: #dcfce7;
  color: #16a34a;
}

.type-str, .type-string, .type-object {
  background: #fef3c7;
  color: #d97706;
}

.type-bool, .type-boolean {
  background: #f3e8ff;
  color: #7c3aed;
}

.type-datetime, .type-date {
  background: #fce7f3;
  color: #db2777;
}

.table-wrapper {
  overflow-x: auto;
}

.preview-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.th-col {
  padding: 12px 16px;
  background: #f8fafc;
  color: #475569;
  font-weight: 600;
  text-align: left;
  white-space: nowrap;
  border-bottom: 1px solid #e2e8f0;
}

.table-row:nth-child(even) {
  background: #fafbfc;
}

.table-cell {
  padding: 10px 16px;
  color: #334155;
  border-bottom: 1px solid #f1f5f9;
  white-space: nowrap;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
}

.tag-red {
  background: #fee2e2;
  color: #dc2626;
}

.tag-green {
  background: #dcfce7;
  color: #16a34a;
}

.tag-cyan {
  background: #cffafe;
  color: #0891b2;
}

.tag-remove {
  font-size: 14px;
  opacity: 0.7;
  transition: opacity 0.2s;
}

.tag-remove:hover {
  opacity: 1;
}

.add-input {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.2s;
}

.add-input:focus {
  outline: none;
  border-color: #3b82f6;
}

.add-btn, .add-condition-btn {
  padding: 10px 20px;
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.add-btn:hover, .add-condition-btn:hover {
  transform: translateY(-1px);
}

.add-condition-btn {
  width: 100%;
  margin-top: 12px;
}

.add-rename, .add-dtype {
  display: flex;
  gap: 8px;
  margin-top: 12px;
}

.add-rename .add-input, .add-dtype .add-input {
  flex: 1;
}

.add-select {
  padding: 10px 14px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  background: white;
}

.rename-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.rename-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: #fef9c3;
  border-radius: 8px;
  font-size: 13px;
}

.rename-old {
  color: #92400e;
  font-weight: 500;
}

.rename-arrow {
  color: #d97706;
}

.rename-new {
  color: #166534;
  font-weight: 500;
}

.remove-btn {
  margin-left: auto;
  padding: 4px 8px;
  background: #fee2e2;
  color: #dc2626;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;
}

.remove-btn:hover {
  background: #fecaca;
}

.condition-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 12px;
}

.condition-item {
  display: flex;
  gap: 8px;
}

.condition-input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 13px;
}

.condition-select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 13px;
  background: white;
}

.dtype-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.dtype-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: #e0e7ff;
  border-radius: 8px;
  font-size: 13px;
}

.dtype-column {
  color: #3730a3;
  font-weight: 500;
}

.dtype-arrow {
  color: #6366f1;
}

.dtype-select {
  flex: 1;
  padding: 6px 10px;
  border: 1px solid #c7d2fe;
  border-radius: 6px;
  font-size: 13px;
  background: white;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
  font-size: 14px;
  color: #4b5563;
  cursor: pointer;
}

.checkbox {
  width: 18px;
  height: 18px;
  accent-color: #3b82f6;
}

.panel-footer {
  padding: 12px 16px;
  border-top: 1px solid #e8eaed;
  margin-top: auto;
}

.save-btn {
  width: 100%;
  padding: 6px 12px;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.15s;
}

.save-btn:hover {
  background: #2563eb;
}

.save-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 10px rgba(59, 130, 246, 0.4);
}

.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
