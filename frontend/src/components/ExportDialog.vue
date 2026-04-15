<template>
  <el-dialog
    :model-value="visible"
    :title="'导出文档'"
    width="480px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
  >
    <el-form label-position="top">
      <el-form-item label="导出格式">
        <el-radio-group v-model="format" class="format-group">
          <el-radio-button value="excel">
            <el-icon><Document /></el-icon> Excel
          </el-radio-button>
          <el-radio-button value="word">
            <el-icon><Notebook /></el-icon> Word
          </el-radio-button>
          <el-radio-button value="csv">
            <el-icon><Tickets /></el-icon> CSV
          </el-radio-button>
          <el-radio-button value="html">
            <el-icon><Monitor /></el-icon> HTML
          </el-radio-button>
        </el-radio-group>
      </el-form-item>

      <el-form-item label="文件名">
        <el-input v-model="filename" placeholder="请输入文件名" />
      </el-form-item>

      <el-collapse v-model="showAdvanced">
        <el-collapse-item title="高级选项" name="advanced">
          <div class="advanced-options">
            <el-checkbox v-model="options.includeCover">包含封面</el-checkbox>
            <el-checkbox v-model="options.includeTOC">包含目录</el-checkbox>
            <el-checkbox v-model="options.includeHeader">包含页眉</el-checkbox>
            <el-checkbox v-model="options.includeFooter">包含页脚</el-checkbox>
          </div>
        </el-collapse-item>
      </el-collapse>
    </el-form>

    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="exporting" @click="handleExport">确认导出</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { Document, Notebook, Tickets, Monitor } from '@element-plus/icons-vue'
import { useExport } from '@/composables/useExport'

const props = defineProps<{
  visible: boolean
  data?: any[]
  columns?: any[]
  defaultTitle?: string
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'exported', format: string): void
}>()

const { exportData } = useExport()
const format = ref<'excel' | 'csv' | 'word' | 'html'>('excel')
const filename = ref(props.defaultTitle || 'export')
const exporting = ref(false)
const showAdvanced = ref<string[]>([])
const options = reactive({
  includeCover: false,
  includeTOC: false,
  includeHeader: true,
  includeFooter: true,
})

async function handleExport() {
  if (!props.data?.length) {
    return
  }
  exporting.value = true
  try {
    await exportData({
      format: format.value,
      data: props.data,
      columns: props.columns || [],
      title: filename.value,
    })
    emit('exported', format.value)
    emit('update:visible', false)
  } finally {
    exporting.value = false
  }
}
</script>

<style scoped>
.format-group {
  display: flex;
  gap: 8px;
}
.format-group :deep(.el-radio-button__inner) {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.advanced-options {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
</style>
