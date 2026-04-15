<template>
  <el-dialog
    v-model="visible"
    title="填充选区"
    width="420px"
    :close-on-click-modal="false"
    append-to-body
    destroy-on-close
  >
    <div class="fill-dialog-body">
      <div class="selection-info">
        <el-icon><InfoFilled /></el-icon>
        <span>当前选区：{{ selectionInfo }}</span>
      </div>

      <el-form label-position="top">
        <el-form-item label="填充值">
          <el-input
            v-model="fillValue"
            type="textarea"
            :rows="3"
            placeholder="请输入要填充的内容"
            resize="vertical"
          />
        </el-form-item>

        <el-form-item label="填充方式">
          <el-radio-group v-model="fillMode">
            <el-radio value="same">相同内容</el-radio>
            <el-radio value="sequence">递增序列</el-radio>
            <el-radio value="custom">自定义模式</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item v-if="fillMode === 'sequence'" label="序列设置">
          <div class="seq-config">
            <span>起始值</span>
            <el-input-number
              v-model="seqStart"
              :min="-999999"
              :max="999999"
              size="small"
              controls-position="right"
              style="width: 120px"
            />
            <span>步长</span>
            <el-input-number
              v-model="seqStep"
              :min="1"
              :max="1000"
              size="small"
              controls-position="right"
              style="width: 100px"
            />
          </div>
        </el-form-item>

        <el-form-item v-if="fillMode === 'custom'" label="自定义模式">
          <el-input
            v-model="customPattern"
            placeholder='例如："测试_{row}_{col}" 或 "{index}"'
          />
          <div class="pattern-hint">
            可用变量：{row}、{col}、{index}
          </div>
        </el-form-item>
      </el-form>
    </div>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :disabled="isSubmitDisabled" @click="handleFill">
        开始填充
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { InfoFilled } from '@element-plus/icons-vue'
import type { SelectionCoords } from './types'

const props = defineProps<{
  modelValue: boolean
  selection: SelectionCoords
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', val: boolean): void
  (e: 'confirm', values: any[][]): void
}>()

const visible = ref(false)
const fillValue = ref('')
const fillMode = ref<'same' | 'sequence' | 'custom'>('same')
const seqStart = ref(1)
const seqStep = ref(1)
const customPattern = ref('')

const selectionInfo = computed(() => {
  const s = props.selection
  const rowCount = Math.abs(s.endRow - s.startRow) + 1
  const colCount = Math.abs(s.endCol - s.startCol) + 1
  return `${rowCount} 行 x ${colCount} 列（共 ${rowCount * colCount} 个单元格）`
})

const isSubmitDisabled = computed(() => {
  if (fillMode.value === 'same') {
    return !fillValue.value
  }
  if (fillMode.value === 'custom') {
    return !customPattern.value
  }
  return false
})

watch(
  () => props.modelValue,
  (value) => {
    visible.value = value
    if (value) {
      fillValue.value = ''
      fillMode.value = 'same'
      seqStart.value = 1
      seqStep.value = 1
      customPattern.value = ''
    }
  }
)

watch(visible, (value) => {
  emit('update:modelValue', value)
})

function handleFill() {
  const s = props.selection
  const minRow = Math.min(s.startRow, s.endRow)
  const maxRow = Math.max(s.startRow, s.endRow)
  const minCol = Math.min(s.startCol, s.endCol)
  const maxCol = Math.max(s.startCol, s.endCol)
  const values: any[][] = []

  if (fillMode.value === 'same') {
    for (let row = minRow; row <= maxRow; row += 1) {
      for (let col = minCol; col <= maxCol; col += 1) {
        values.push([row, col, fillValue.value])
      }
    }
  } else if (fillMode.value === 'sequence') {
    let current = seqStart.value
    for (let row = minRow; row <= maxRow; row += 1) {
      for (let col = minCol; col <= maxCol; col += 1) {
        values.push([row, col, String(current)])
        current += seqStep.value
      }
    }
  } else {
    let index = 0
    for (let row = minRow; row <= maxRow; row += 1) {
      for (let col = minCol; col <= maxCol; col += 1) {
        values.push([
          row,
          col,
          customPattern.value
            .replace('{row}', String(row + 1))
            .replace('{col}', String(col + 1))
            .replace('{index}', String(index)),
        ])
        index += 1
      }
    }
  }

  emit('confirm', values)
  visible.value = false
}
</script>

<style scoped>
.fill-dialog-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.selection-info {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 14px;
  background: #ecf5ff;
  border-radius: 6px;
  color: #409eff;
  font-size: 13px;
}

.seq-config {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #606266;
}

.pattern-hint {
  margin-top: 4px;
  font-size: 12px;
  color: #909399;
  line-height: 1.4;
}
</style>
