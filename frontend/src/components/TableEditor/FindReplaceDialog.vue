<template>
  <el-dialog
    v-model="visible"
    title="查找与替换"
    width="480px"
    :close-on-click-modal="false"
    append-to-body
    destroy-on-close
  >
    <div class="find-replace-body">
      <div class="form-row">
        <label class="form-label">查找内容</label>
        <el-input
          v-model="findText"
          placeholder="请输入要查找的文本"
          clearable
          @keyup.enter="handleFindNext"
        />
      </div>

      <div class="form-row">
        <label class="form-label">替换为</label>
        <el-input
          v-model="replaceText"
          placeholder="请输入替换后的文本"
          clearable
        />
      </div>

      <div class="options-row">
        <el-checkbox v-model="options.caseSensitive">区分大小写</el-checkbox>
        <el-checkbox v-model="options.wholeWord">整词匹配</el-checkbox>
        <el-checkbox v-model="options.useRegex">使用正则</el-checkbox>
      </div>

      <div class="action-buttons">
        <el-button type="primary" :disabled="!findText" @click="handleFindNext">
          查找下一个
        </el-button>
        <el-button :disabled="!findText || !replaceText" @click="handleReplaceOne">
          替换
        </el-button>
        <el-button type="warning" :disabled="!findText || !replaceText" @click="handleReplaceAll">
          全部替换
        </el-button>
      </div>

      <div class="status-bar">
        <span v-if="matchCount >= 0" class="match-info">
          <el-icon v-if="matchCount > 0" color="#67c23a"><SuccessFilled /></el-icon>
          <el-icon v-else-if="findText" color="#f56c6c"><WarningFilled /></el-icon>
          {{ matchText }}
        </span>
        <span v-if="replacedCount > 0" class="replace-info">
          已替换 <strong>{{ replacedCount }}</strong> 个单元格
        </span>
      </div>
    </div>

    <template #footer>
      <el-button @click="visible = false">关闭</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { SuccessFilled, WarningFilled } from '@element-plus/icons-vue'

const props = defineProps<{
  modelValue: boolean
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', val: boolean): void
  (e: 'find-next', text: string, opts: any): void
  (e: 'replace-one', find: string, replace: string, opts: any): void
  (e: 'replace-all', find: string, replace: string, opts: any): void
}>()

const visible = ref(false)
const findText = ref('')
const replaceText = ref('')
const matchCount = ref(-1)
const replacedCount = ref(0)

const options = reactive({
  caseSensitive: false,
  wholeWord: false,
  useRegex: false,
})

const matchText = computed(() => {
  if (!findText.value || matchCount.value < 0) {
    return ''
  }

  return matchCount.value > 0
    ? `找到 ${matchCount.value} 个匹配项`
    : '未找到匹配项'
})

watch(
  () => props.modelValue,
  (value) => {
    visible.value = value
    if (value) {
      findText.value = ''
      replaceText.value = ''
      matchCount.value = -1
      replacedCount.value = 0
    }
  }
)

watch(visible, (value) => {
  emit('update:modelValue', value)
})

function handleFindNext() {
  if (!findText.value) {
    return
  }
  emit('find-next', findText.value, { ...options })
}

function handleReplaceOne() {
  if (!findText.value || !replaceText.value) {
    return
  }
  emit('replace-one', findText.value, replaceText.value, { ...options })
}

function handleReplaceAll() {
  if (!findText.value || !replaceText.value) {
    return
  }
  emit('replace-all', findText.value, replaceText.value, { ...options })
}

function setMatchCount(count: number) {
  matchCount.value = count
}

function setReplacedCount(count: number) {
  replacedCount.value = count
}

defineExpose({
  setMatchCount,
  setReplacedCount,
})
</script>

<style scoped>
.find-replace-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.form-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 13px;
  font-weight: 500;
  color: #606266;
}

.options-row {
  display: flex;
  gap: 20px;
  padding: 8px 4px;
  background: #f5f7fa;
  border-radius: 6px;
}

.action-buttons {
  display: flex;
  gap: 10px;
  justify-content: flex-start;
}

.status-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 6px;
  font-size: 13px;
  color: #606266;
}

.match-info {
  display: flex;
  align-items: center;
  gap: 4px;
}

.replace-info {
  color: #409eff;
}

.replace-info strong {
  color: #409eff;
  font-weight: 600;
}
</style>
