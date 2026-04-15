<template>
  <div class="table-editor-toolbar">
    <div class="toolbar-row toolbar-top">
      <div class="toolbar-left">
        <span class="toolbar-label">模板</span>
        <el-select
          v-model="selectedTemplate"
          placeholder="请选择模板"
          size="small"
          style="width: 220px"
          :disabled="readonly"
          @change="handleTemplateChange"
        >
          <el-option
            v-for="tpl in templates"
            :key="tpl.id"
            :label="tpl.name"
            :value="tpl.id"
          />
        </el-select>
      </div>

      <div class="toolbar-center">
        <div class="save-status" :class="`status-${saveStatus}`">
          <el-icon v-if="saveStatus === 'saved'" class="status-icon"><CircleCheck /></el-icon>
          <el-icon v-else-if="saveStatus === 'saving'" class="status-icon loading"><Loading /></el-icon>
          <el-icon v-else-if="saveStatus === 'unsaved'" class="status-icon"><WarningFilled /></el-icon>
          <el-icon v-else class="status-icon"><CircleClose /></el-icon>
          <span class="status-text">{{ statusText }}</span>
        </div>

        <el-divider direction="vertical" />

        <span class="stat-item">行数：<strong>{{ totalRows }}</strong></span>
        <span v-if="selectedRowCount > 1" class="stat-item">
          已选中：<strong>{{ selectedRowCount }}</strong>
        </span>
        <span v-if="validationErrors.length > 0" class="stat-item error-stat">
          <el-icon><WarningFilled /></el-icon>
          <strong>{{ validationErrors.length }}</strong> 个校验问题
        </span>
      </div>

      <div class="toolbar-right">
        <el-button size="small" type="primary" @click="$emit('add-rows')">
          <el-icon><Plus /></el-icon>
          添加行
        </el-button>
      </div>
    </div>

    <div class="toolbar-row toolbar-bottom">
      <div class="btn-group">
        <el-button-group>
          <el-button
            size="small"
            :disabled="undoStack.length === 0"
            title="撤销"
            @click="$emit('undo')"
          >
            <el-icon><RefreshLeft /></el-icon>
          </el-button>
          <el-button
            size="small"
            :disabled="redoStack.length === 0"
            title="重做"
            @click="$emit('redo')"
          >
            <el-icon><RefreshRight /></el-icon>
          </el-button>
        </el-button-group>

        <el-divider direction="vertical" />

        <el-button-group>
          <el-button size="small" title="复制" @click="$emit('copy')">
            <el-icon><DocumentCopy /></el-icon>
          </el-button>
          <el-button size="small" title="粘贴" @click="$emit('paste')">
            <el-icon><Document /></el-icon>
          </el-button>
        </el-button-group>

        <el-divider direction="vertical" />

        <el-button size="small" title="查找替换" @click="$emit('find')">
          <el-icon><Search /></el-icon>
        </el-button>

        <el-button size="small" title="批量填充" @click="$emit('fill')">
          <el-icon><Grid /></el-icon>
          填充
        </el-button>

        <el-dropdown trigger="click" @command="handleClearCommand">
          <el-button size="small" title="清空数据">
            <el-icon><Delete /></el-icon>
            清空
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="clear-cells">清空选中内容</el-dropdown-item>
              <el-dropdown-item command="clear-rows">清空整行</el-dropdown-item>
              <el-dropdown-item command="clear-cols">清空整列</el-dropdown-item>
              <el-dropdown-item command="clear-all">清空整个文档</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>

        <el-divider direction="vertical" />

        <el-dropdown trigger="click" @command="handleImportExport">
          <el-button size="small">
            导入 / 导出
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="import-csv">
                <el-icon><Upload /></el-icon>
                导入 CSV
              </el-dropdown-item>
              <el-dropdown-item command="export-csv">
                <el-icon><Download /></el-icon>
                导出 CSV
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>

        <el-divider direction="vertical" />

        <el-button
          size="small"
          type="success"
          :loading="saveStatus === 'saving'"
          @click="$emit('manual-save')"
        >
          <el-icon><Promotion /></el-icon>
          保存
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import {
  ArrowDown,
  CircleCheck,
  CircleClose,
  Delete,
  Document,
  DocumentCopy,
  Download,
  Grid,
  Loading,
  Plus,
  Promotion,
  RefreshLeft,
  RefreshRight,
  Search,
  Upload,
  WarningFilled,
} from '@element-plus/icons-vue'
import { templateApi } from '@/api/template'
import type { TemplateItem } from '@/types/template'
import type { SaveStatus } from './types'

const props = defineProps<{
  templateId: number | string
  saveStatus: SaveStatus
  totalRows: number
  selectedRowCount: number
  undoStack: any[]
  redoStack: any[]
  validationErrors: any[]
  readonly?: boolean
}>()

const emit = defineEmits<{
  (e: 'add-rows'): void
  (e: 'undo'): void
  (e: 'redo'): void
  (e: 'copy'): void
  (e: 'paste'): void
  (e: 'find'): void
  (e: 'fill'): void
  (e: 'clear-cells'): void
  (e: 'clear-rows'): void
  (e: 'clear-cols'): void
  (e: 'clear-all'): void
  (e: 'manual-save'): void
  (e: 'import-csv', file: File): void
  (e: 'export-csv'): void
  (e: 'template-change', id: number): void
}>()

const templates = ref<TemplateItem[]>([])
const selectedTemplate = ref<number | string>(props.templateId)

const statusText = computed(() => {
  switch (props.saveStatus) {
    case 'saved':
      return '已保存'
    case 'saving':
      return '保存中...'
    case 'unsaved':
      return '有未保存的修改'
    case 'error':
      return '保存失败'
    default:
      return ''
  }
})

watch(
  () => props.templateId,
  (value) => {
    selectedTemplate.value = value
  }
)

onMounted(async () => {
  try {
    const res = await templateApi.list({ pageSize: 100 })
    templates.value = res.items
  } catch (error) {
    console.error('加载模板失败:', error)
  }
})

function handleTemplateChange(value: number | string) {
  emit('template-change', Number(value))
}

function handleImportExport(command: string) {
  if (command === 'export-csv') {
    emit('export-csv')
    return
  }

  const input = document.createElement('input')
  input.type = 'file'
  input.accept = '.csv,.txt'
  input.onchange = (event: Event) => {
    const target = event.target as HTMLInputElement
    const file = target.files?.[0]
    if (file) {
      emit('import-csv', file)
    }
  }
  input.click()
}

function handleClearCommand(command: string) {
  if (command === 'clear-cells') {
    emit('clear-cells')
    return
  }
  if (command === 'clear-rows') {
    emit('clear-rows')
    return
  }
  if (command === 'clear-cols') {
    emit('clear-cols')
    return
  }
  if (command === 'clear-all') {
    emit('clear-all')
  }
}
</script>

<style scoped>
.table-editor-toolbar {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 10px 16px;
  background: #fafbfc;
  border-bottom: 1px solid #ebeef5;
  flex-shrink: 0;
}

.toolbar-row {
  display: flex;
  align-items: center;
}

.toolbar-top {
  justify-content: space-between;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.toolbar-label {
  font-size: 13px;
  color: #606266;
  font-weight: 500;
  white-space: nowrap;
}

.toolbar-center {
  display: flex;
  align-items: center;
  gap: 12px;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.toolbar-bottom {
  display: flex;
  justify-content: flex-start;
}

.btn-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.save-status {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  transition: all 0.3s;
}

.status-saved {
  color: #67c23a;
  background: #f0f9eb;
}

.status-saving {
  color: #409eff;
  background: #ecf5ff;
}

.status-unsaved {
  color: #e6a23c;
  background: #fdf6ec;
}

.status-error {
  color: #f56c6c;
  background: #fef0f0;
}

.status-icon {
  font-size: 14px;
}

.status-icon.loading {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

.stat-item {
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
}

.stat-item strong {
  color: #303133;
}

.error-stat {
  color: #f56c6c;
  display: flex;
  align-items: center;
  gap: 2px;
}

.error-stat strong {
  color: #f56c6c;
}

:deep(.el-divider--vertical) {
  margin: 0 4px;
}

:deep(.el-button-group .el-button) {
  padding-left: 8px;
  padding-right: 8px;
}
</style>
