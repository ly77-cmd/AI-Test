<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑模板' : '新建模板'"
    width="920px"
    :close-on-click-modal="false"
    destroy-on-close
    @closed="handleClosed"
  >
    <div class="designer-body">
      <div class="form-section">
        <el-form ref="formRef" :model="formData" :rules="formRules" label-width="80px" label-position="top">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="模板名称" prop="name">
                <el-input v-model="formData.name" placeholder="请输入模板名称（1-100字符）" maxlength="100" show-word-limit />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="描述" prop="description">
                <el-input v-model="formData.description" type="textarea" :rows="2" placeholder="请输入模板描述（可选）" maxlength="500" show-word-limit />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>

        <div class="section-header">
          <span class="section-title">列定义</span>
          <el-button type="primary" size="small" @click="addColumn">
            <el-icon><Plus /></el-icon> 添加列
          </el-button>
        </div>

        <div v-if="columns.length === 0" class="empty-columns">
          <el-empty description="暂无列定义，请点击上方按钮添加列" :image-size="60" />
        </div>

        <el-table v-else :data="columns" border stripe class="column-table" row-key="id" max-height="300">
          <el-table-column label="#" width="50" align="center">
            <template #default="{ $index }">{{ $index + 1 }}</template>
          </el-table-column>
          <el-table-column label="列名" min-width="140">
            <template #default="{ row }">
              <el-input v-model="row.name" placeholder="请输入列名" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="字段类型" width="130">
            <template #default="{ row }">
              <el-select v-model="row.field_type" size="small" style="width: 100%">
                <el-option v-for="opt in fieldTypes" :key="opt.value" :label="opt.label" :value="opt.value" />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column label="必填" width="70" align="center">
            <template #default="{ row }">
              <el-switch v-model="row.required" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="宽度" width="90">
            <template #default="{ row }">
              <el-input-number v-model="row.width" :min="50" :max="600" :step="10" size="small" controls-position="right" style="width: 100%" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="160" align="center">
            <template #default="{ $index, row }">
              <el-button-group size="small">
                <el-button :disabled="$index === 0" @click="moveUp($index)" title="上移">
                  <el-icon><Top /></el-icon>
                </el-button>
                <el-button :disabled="$index === columns.length - 1" @click="moveDown($index)" title="下移">
                  <el-icon><Bottom /></el-icon>
                </el-button>
                <el-button type="primary" @click="editColumnDetail(row)" title="详细配置">
                  <el-icon><Edit /></el-icon>
                </el-button>
                <el-button type="danger" @click="removeColumn($index)" title="删除">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </el-button-group>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="preview-section">
        <div class="section-header">
          <span class="section-title">实时预览</span>
        </div>
        <div class="preview-table-wrapper">
          <table class="preview-table">
            <thead>
              <tr>
                <th v-for="col in columns" :key="col.id" :style="{ minWidth: col.width + 'px' }">
                  {{ col.name || '(未命名)' }}
                  <el-tag v-if="col.required" size="small" type="danger" effect="plain" style="margin-left: 4px;">必填</el-tag>
                </th>
                <th style="width: 40px; text-align: center;">
                  <el-button link type="primary" size="small" title="添加列" @click="addColumn">
                    <el-icon><Plus /></el-icon>
                  </el-button>
                </th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td v-for="col in columns" :key="'preview-' + col.id" class="preview-cell">
                  <component :is="getPreviewComponent(col.field_type)" :placeholder="col.placeholder || `请输入${col.name}`" :disabled="true" size="small" style="width: 100%">
                    <template v-if="col.field_type === 'select' && col.options?.length">
                      <option value="" disabled>{{ col.placeholder || '请选择' }}</option>
                      <option v-for="(opt, oi) in col.options" :key="oi" :value="opt">{{ opt }}</option>
                    </template>
                  </component>
                </td>
                <td></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :loading="saving" @click="handleSave">保存模板</el-button>
    </template>

    <el-dialog v-model="detailDialogVisible" title="列详细配置" width="560px" append-to-body destroy-on-close>
      <el-form v-if="editingColumn" :model="editingColumn" label-position="top" label-width="100px">
        <el-form-item label="列名">
          <el-input v-model="editingColumn.name" placeholder="请输入列名" />
        </el-form-item>
        <el-form-item label="字段类型">
          <el-select v-model="editingColumn.field_type" style="width: 100%">
            <el-option v-for="opt in fieldTypes" :key="opt.value" :label="opt.label" :value="opt.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="占位符文本">
          <el-input v-model="editingColumn.placeholder" placeholder="输入框的占位提示文字" />
        </el-form-item>
        <el-form-item label="默认值">
          <el-input v-if="!['select', 'date', 'number'].includes(editingColumn.field_type)" v-model="editingColumn.default_value" placeholder="默认值" />
          <el-input-number v-else-if="editingColumn.field_type === 'number'" v-model="editingColumn.default_value" style="width: 100%" placeholder="默认值" />
          <el-date-picker v-else-if="editingColumn.field_type === 'date'" v-model="editingColumn.default_value" type="date" placeholder="选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
          <el-select v-else v-model="editingColumn.default_value" style="width: 100%" placeholder="选择默认值">
            <el-option v-for="(opt, i) in editingColumn.options || []" :key="i" :label="opt" :value="opt" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="editingColumn.field_type === 'select'" label="下拉选项">
          <div class="options-editor">
            <div v-for="(_opt, idx) in editingColumn.options || []" :key="idx" class="option-item">
              <el-input v-model="(editingColumn.options || [])[idx]" size="small" placeholder="选项名称" />
              <el-button type="danger" size="small" plain @click="removeOption(idx)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button size="small" dashed @click="addOption">
              <el-icon><Plus /></el-icon> 添加选项
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="验证规则">
          <el-input v-model="validationRuleText" placeholder='例如: {"max_length": 50}' />
        </el-form-item>
        <el-form-item label="宽度 (px)">
          <el-input-number v-model="editingColumn.width" :min="50" :max="600" :step="10" style="width: 100%" />
        </el-form-item>
        <el-form-item label="必填">
          <el-switch v-model="editingColumn.required" active-text="是" inactive-text="否" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="detailDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveColumnDetail">确定</el-button>
      </template>
    </el-dialog>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import { Plus, Top, Bottom, Edit, Delete } from '@element-plus/icons-vue'
import type { ColumnDef, TemplateDetail, TemplateCreate, FieldType } from '@/types/template'
import { createDefaultColumn, FIELD_TYPE_OPTIONS } from '@/types/template'
import { useTemplateStore } from '@/stores/template'

const props = defineProps<{
  modelValue: boolean
  template?: TemplateDetail | null
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', val: boolean): void
  (e: 'saved'): void
}>()

const store = useTemplateStore()
const formRef = ref<FormInstance>()
const saving = ref(false)
const detailDialogVisible = ref(false)
const editingColumn = ref<ColumnDef | null>(null)
const editingColumnIndex = ref(-1)

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val),
})

const isEdit = computed(() => !!props.template)

const fieldTypes = FIELD_TYPE_OPTIONS

const formData = reactive({
  name: '',
  description: '',
})

const columns = ref<ColumnDef[]>([])

const validationRuleText = computed({
  get() {
    if (!editingColumn.value?.validation_rules) return ''
    return JSON.stringify(editingColumn.value.validation_rules)
  },
  set(val: string) {
    if (editingColumn.value) {
      try {
        editingColumn.value.validation_rules = JSON.parse(val)
      } catch {
        editingColumn.value.validation_rules = {}
      }
    }
  },
})

const formRules: FormRules = {
  name: [
    { required: true, message: '请输入模板名称', trigger: 'blur' },
    { min: 1, max: 100, message: '名称长度在1-100个字符之间', trigger: 'blur' },
  ],
}

watch(() => props.modelValue, (val) => {
  if (val) {
    if (props.template) {
      formData.name = props.template.name
      formData.description = props.template.description
      columns.value = JSON.parse(JSON.stringify(props.template.columns_def))
    } else {
      formData.name = ''
      formData.description = ''
      columns.value = []
    }
  }
})

function addColumn() {
  const newCol = createDefaultColumn(columns.value.length)
  columns.value.push(newCol)
}

function removeColumn(index: number) {
  columns.value.splice(index, 1)
  updateOrder()
}

function moveUp(index: number) {
  if (index <= 0) return
  const temp = columns.value[index]
  columns.value[index] = columns.value[index - 1]
  columns.value[index - 1] = temp
  updateOrder()
}

function moveDown(index: number) {
  if (index >= columns.value.length - 1) return
  const temp = columns.value[index]
  columns.value[index] = columns.value[index + 1]
  columns.value[index + 1] = temp
  updateOrder()
}

function updateOrder() {
  columns.value.forEach((col, idx) => {
    col.order = idx
  })
}

function editColumnDetail(col: ColumnDef) {
  editingColumnIndex.value = columns.value.findIndex(c => c.id === col.id)
  editingColumn.value = JSON.parse(JSON.stringify(col))
  detailDialogVisible.value = true
}

function saveColumnDetail() {
  if (editingColumn.value && editingColumnIndex.value >= 0) {
    columns.value[editingColumnIndex.value] = JSON.parse(JSON.stringify(editingColumn.value))
  }
  detailDialogVisible.value = false
  ElMessage.success('配置已保存')
}

function addOption() {
  if (!editingColumn.value) return
  if (!editingColumn.value.options) {
    editingColumn.value.options = []
  }
  editingColumn.value.options.push('')
}

function removeOption(index: number) {
  if (editingColumn.value?.options) {
    editingColumn.value.options.splice(index, 1)
  }
}

function getPreviewComponent(fieldType: FieldType): string {
  switch (fieldType) {
    case 'textarea':
      return 'textarea'
    case 'select':
      return 'select'
    case 'date':
      return 'input'
    case 'number':
      return 'input'
    case 'rich_text':
      return 'textarea'
    default:
      return 'input'
  }
}

async function handleSave() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  if (columns.value.length === 0) {
    ElMessage.warning('至少需要添加一列')
    return
  }

  const emptyName = columns.value.find(c => !c.name.trim())
  if (emptyName) {
    ElMessage.warning('所有列名不能为空')
    return
  }

  const duplicateNames = columns.value.map(c => c.name.trim()).filter((name, idx, arr) => arr.indexOf(name) !== idx)
  if (duplicateNames.length > 0) {
    ElMessage.warning(`存在重复的列名: ${[...new Set(duplicateNames)].join(', ')}`)
    return
  }

  saving.value = true
  try {
    const data: TemplateCreate | any = {
      name: formData.name,
      description: formData.description,
      columns_def: columns.value,
    }

    if (isEdit.value && props.template) {
      await store.updateTemplate(props.template.id, data)
      ElMessage.success('模板更新成功')
    } else {
      await store.createTemplate(data)
      ElMessage.success('模板创建成功')
    }

    visible.value = false
    emit('saved')
  } catch (err: any) {
    console.error(err)
  } finally {
    saving.value = false
  }
}

function handleClosed() {
  columns.value = []
  formData.name = ''
  formData.description = ''
}
</script>

<style scoped>
.designer-body {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-height: calc(85vh - 120px);
  overflow-y: auto;
  padding-right: 8px;
}

.form-section {
  flex-shrink: 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #e4e7ed;
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.empty-columns {
  padding: 20px 0;
  text-align: center;
}

.column-table {
  width: 100%;
}

.column-table :deep(.el-table__header th) {
  background-color: #f5f7fa;
  font-weight: 600;
  color: #606266;
}

.preview-section {
  flex-shrink: 0;
  background-color: #fafbfc;
  border-radius: 8px;
  padding: 16px;
  border: 1px solid #ebeef5;
}

.preview-table-wrapper {
  overflow-x: auto;
}

.preview-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.preview-table th {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 10px 12px;
  text-align: left;
  font-weight: 600;
  font-size: 12px;
  white-space: nowrap;
  position: sticky;
  top: 0;
  z-index: 1;
}

.preview-table td {
  padding: 10px 8px;
  border: 1px solid #ebeef5;
  background: white;
  vertical-align: middle;
}

.preview-cell {
  min-width: 80px;
}

.preview-cell :deep(.el-input),
.preview-cell :deep(.el-textarea),
.preview-cell :deep(.el-select),
.preview-cell :deep(.el-input-number) {
  width: 100%;
}

.options-editor {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.option-item {
  display: flex;
  gap: 8px;
  align-items: center;
}
</style>
