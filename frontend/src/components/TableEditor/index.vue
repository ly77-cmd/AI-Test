<template>
  <div class="table-editor-container" :class="{ 'readonly-mode': readonly }">
    <Toolbar
      :template-id="templateId"
      :save-status="saveStatus"
      :total-rows="totalRows"
      :selected-row-count="selectedRowCount"
      :undo-stack="undoStack"
      :redo-stack="redoStack"
      :validation-errors="validationErrors"
      :readonly="readonly"
      @add-rows="handleAddRows"
      @undo="handleUndo"
      @redo="handleRedo"
      @copy="handleCopy"
      @paste="handlePaste"
      @find="showFindDialog = true"
      @fill="showFillDialog = true"
      @clear-cells="handleClearCells"
      @clear-rows="handleClearRows"
      @clear-cols="handleClearCols"
      @clear-all="handleClearAll"
      @manual-save="handleManualSave"
      @import-csv="handleImportCSV"
      @export-csv="handleExportCSV"
      @template-change="handleTemplateChange"
    />

    <div class="table-wrapper">
      <HotTable
        :ref="setHotRef"
        :settings="getHotSettings() as any"
        class="hot-table-instance"
      />
    </div>

    <transition name="slide-up">
      <div v-if="hasUnsavedChanges && saveStatus !== 'saving'" class="save-indicator">
        <el-icon><WarningFilled /></el-icon>
        <span>检测到未保存修改，将在 30 秒后自动保存。</span>
        <el-button size="small" type="primary" text @click="handleManualSave">立即保存</el-button>
      </div>
    </transition>

    <FindReplaceDialog
      v-model="showFindDialog"
      ref="findReplaceDialogRef"
      @find-next="handleFindNext"
      @replace-one="handleReplaceOne"
      @replace-all="handleReplaceAll"
    />

    <FillDialog
      v-model="showFillDialog"
      :selection="selection"
      @confirm="handleFillConfirm"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { WarningFilled } from '@element-plus/icons-vue'
import { HotTable } from '@handsontable/vue3'
import { registerAllModules } from 'handsontable/registry'
import 'handsontable/styles/handsontable.css'

import Toolbar from './Toolbar.vue'
import FindReplaceDialog from './FindReplaceDialog.vue'
import FillDialog from './FillDialog.vue'
import { useTableEditor } from '@/composables/useTableEditor'
import type { TableEditorProps } from './types'

registerAllModules()

const props = withDefaults(defineProps<TableEditorProps>(), {
  readonly: false,
  height: '100%',
  minRows: 20,
})

const emit = defineEmits<{
  (e: 'data-change', changes: any[]): void
  (e: 'selection-change', coords: any): void
  (e: 'save-complete', data: any[][]): void
  (e: 'validation-error', error: any): void
  (e: 'template-change', id: number): void
}>()

const showFindDialog = ref(false)
const showFillDialog = ref(false)
const findReplaceDialogRef = ref<InstanceType<typeof FindReplaceDialog> | null>(null)

const {
  hotRef,
  hasUnsavedChanges,
  saveStatus,
  selection,
  undoStack,
  redoStack,
  validationErrors,
  totalRows,
  selectedRowCount,
  getHotInstance,
  getData,
  appendRows,
  copySelection,
  pasteData,
  undo,
  redo,
  clearSelectedCells,
  clearSelectedRows,
  clearSelectedColumns,
  clearAllCells,
  findAllMatches,
  replaceAllMatches,
  exportToFile,
  importFromCSV,
  autoSave,
  getHotSettings,
} = useTableEditor(props)

watch(hasUnsavedChanges, (value) => {
  if (value) {
    emit('data-change', getData())
  }
})

watch(
  () => ({ ...selection }),
  (coords) => {
    emit('selection-change', coords)
  },
  { deep: true }
)

watch(validationErrors, (errors) => {
  if (errors.length > 0) {
    emit('validation-error', errors[0])
  }
})

function setHotRef(instance: unknown) {
  hotRef.value = instance
}

function handleAddRows() {
  appendRows(5)
}

function handleUndo() {
  undo()
}

function handleRedo() {
  redo()
}

function handleCopy() {
  copySelection()
}

async function handlePaste() {
  await pasteData()
}

function handleClearCells() {
  const count = clearSelectedCells()
  if (count > 0) {
    ElMessage.success(`已清空 ${count} 个单元格`)
    return
  }
  ElMessage.warning('请先选中要清空的单元格')
}

function handleClearRows() {
  const count = clearSelectedRows()
  if (count > 0) {
    ElMessage.success(`已清空 ${count} 行内容`)
    return
  }
  ElMessage.warning('请先选中要清空的行')
}

function handleClearCols() {
  const count = clearSelectedColumns()
  if (count > 0) {
    ElMessage.success(`已清空 ${count} 列内容`)
    return
  }
  ElMessage.warning('请先选中要清空的列')
}

function handleClearAll() {
  const count = clearAllCells()
  if (count > 0) {
    ElMessage.success(`已清空整个文档，共处理 ${count} 个单元格`)
    return
  }
  ElMessage.warning('当前文档没有可清空的内容')
}

async function handleManualSave() {
  const saved = await autoSave()
  if (saved) {
    emit('save-complete', getData())
  }
}

function handleImportCSV(file: File) {
  const reader = new FileReader()
  reader.onload = (event) => {
    const text = event.target?.result as string
    if (!text) {
      return
    }
    importFromCSV(text)
    ElMessage.success('CSV 导入成功')
  }
  reader.readAsText(file)
}

function handleExportCSV() {
  exportToFile(`testcases_${new Date().toISOString().slice(0, 10)}.csv`)
  ElMessage.success('CSV 导出成功')
}

async function handleTemplateChange(newTemplateId: number) {
  if (hasUnsavedChanges.value) {
    try {
      await ElMessageBox.confirm(
        '切换模板会丢失表格中未保存的修改，是否继续？',
        '确认切换模板',
        {
          confirmButtonText: '切换模板',
          cancelButtonText: '取消',
          type: 'warning',
        }
      )
    } catch {
      return
    }
  }

  emit('template-change', newTemplateId)
}

function handleFindNext(findText: string, options: any) {
  const matches = findAllMatches(findText, options)
  findReplaceDialogRef.value?.setMatchCount(matches.length)

  if (matches.length > 0) {
    getHotInstance()?.selectCell(matches[0].row, matches[0].col)
  }
}

function handleReplaceOne(findText: string, replaceText: string, options: any) {
  const count = replaceAllMatches(findText, replaceText, options)
  findReplaceDialogRef.value?.setReplacedCount(count)
  findReplaceDialogRef.value?.setMatchCount(findAllMatches(findText, options).length)
}

function handleReplaceAll(findText: string, replaceText: string, options: any) {
  const count = replaceAllMatches(findText, replaceText, options)
  findReplaceDialogRef.value?.setReplacedCount(count)
  findReplaceDialogRef.value?.setMatchCount(0)
  ElMessage.success(`已替换 ${count} 个单元格`)
}

function handleFillConfirm(values: any[][]) {
  const instance = getHotInstance()
  if (!instance) {
    return
  }

  values.forEach(([row, col, value]) => {
    instance.setDataAtCell(row, col, value)
  })

  ElMessage.success(`已填充 ${values.length} 个单元格`)
}

defineExpose({
  save: handleManualSave,
  getData,
})
</script>

<style scoped>
.table-editor-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  border: 1px solid var(--border-color, #dcdfe6);
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
}

.table-wrapper {
  flex: 1;
  overflow: auto;
  position: relative;
}

.hot-table-instance {
  width: 100%;
  height: 100%;
}

.table-editor-container.readonly-mode .hot-table-instance {
  opacity: 0.85;
}

.save-indicator {
  position: sticky;
  bottom: 0;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: linear-gradient(135deg, #fdf6ec 0%, #faecd8 100%);
  color: #e6a23c;
  font-size: 13px;
  font-weight: 500;
  z-index: 10;
  box-shadow: 0 -2px 8px rgba(230, 162, 60, 0.15);
}

.save-indicator .el-button {
  margin-left: auto;
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: transform 0.3s ease, opacity 0.3s ease;
}

.slide-up-enter-from,
.slide-up-leave-to {
  transform: translateY(100%);
  opacity: 0;
}

:deep(.handsontable) {
  font-size: 14px !important;
  font-family: inherit;
}

:deep(.handsontable td) {
  padding: 4px 8px !important;
  line-height: 1.5 !important;
  border-color: #ebeef5 !important;
}

:deep(.handsontable th) {
  background: #f5f7fa !important;
  color: #303133 !important;
  font-weight: 600 !important;
  font-size: 13px !important;
  border-color: #ebeef5 !important;
}

:deep(.handsontable td.htInvalid) {
  background-color: #fef0f0 !important;
  border-color: #f56c6c !important;
}

:deep(.handsontable td.current) {
  background-color: #ecf5ff !important;
  outline: 2px solid #409eff !important;
  outline-offset: -1px;
}

:deep(.handsontable td.area) {
  background-color: #d9ecff !important;
}

:deep(.handsontable tbody tr:hover td) {
  background-color: #f5f7fa;
}

:deep(.handsontable tbody tr:hover td.current) {
  background-color: #ecf5ff;
}

:deep(.handsontable tbody tr:hover td.area) {
  background-color: #d9ecff;
}

:deep(.handsontable .htContextMenu .ht_master .htCore table) {
  font-size: 13px;
}

:deep(.handsontable .htContextMenu table tr:hover td) {
  background-color: #ecf5ff !important;
}

:deep(.handsontable .colHeader) {
  cursor: default;
}

:deep(.handsontable .rowHeader) {
  cursor: default;
  color: #909399;
  font-size: 12px;
}
</style>
