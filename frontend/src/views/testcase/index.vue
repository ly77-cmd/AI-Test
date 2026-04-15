<template>
  <div class="page-container">
    <section class="page-header">
      <h1>测试用例集</h1>
      <p>创建、筛选、导出并编辑生成的测试用例集。</p>
    </section>

    <el-card shadow="never">
      <div class="quick-actions">
        <div class="quick-card">
          <strong>快速创建</strong>
          <p>从标准模板创建测试用例集，进入编辑器后继续细化。</p>
          <el-button type="primary" @click="showCreateDialog = true">新建用例集</el-button>
        </div>
        <div class="quick-card">
          <strong>AI 生成草稿</strong>
          <p>先用知识库和模板生成草稿，再回到表格中精修。</p>
          <el-button @click="router.push('/ai-tool/generate')">打开 AI 工作台</el-button>
        </div>
        <div class="quick-card">
          <strong>模板规范</strong>
          <p>统一列结构、字段规则和测试交付标准。</p>
          <el-button @click="router.push('/template')">进入模板中心</el-button>
        </div>
      </div>
    </el-card>

    <el-card shadow="never">
      <div class="toolbar">
        <el-select
          v-model="store.filters.template_id"
          clearable
          filterable
          placeholder="按模板筛选"
          style="width: 240px"
          @change="store.fetchSets()"
        >
          <el-option v-for="template in templateOptions" :key="template.id" :label="template.name" :value="template.id" />
        </el-select>
        <el-input
          v-model="keywordInput"
          clearable
          placeholder="按用例集名称搜索"
          style="width: 260px"
          @input="handleKeywordInput"
        />
        <el-button type="primary" @click="showCreateDialog = true">新建用例集</el-button>
        <el-button :disabled="store.selectedIds.length !== 1" @click="handleSelectedExport('excel')">导出所选</el-button>
      </div>
    </el-card>

    <el-card shadow="never">
      <el-table
        :data="store.testcaseSets"
        v-loading="store.loading"
        stripe
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="48" />
        <el-table-column prop="name" label="名称" min-width="220" />
        <el-table-column prop="template_name" label="模板" min-width="180" />
        <el-table-column prop="row_count" label="行数" width="90" />
        <el-table-column prop="version" label="版本" width="90" />
        <el-table-column prop="updated_at" label="更新时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleEdit(row.id)">编辑</el-button>
            <el-button link @click="handleCopy(row.id)">复制</el-button>
            <el-button link @click="handleExport(row.id, 'excel')">导出</el-button>
            <el-popconfirm title="确定删除这个测试用例集吗？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button link type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <span>共 {{ store.pagination.total }} 条</span>
        <el-pagination
          v-model:current-page="store.pagination.page"
          v-model:page-size="store.pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="store.pagination.total"
          layout="sizes, prev, pager, next"
          @current-change="store.fetchSets(false)"
          @size-change="store.fetchSets(false)"
        />
      </div>
    </el-card>

    <el-dialog v-model="showCreateDialog" title="创建测试用例集" width="420px">
      <el-form ref="createFormRef" :model="createForm" :rules="rules" label-position="top">
        <el-form-item label="名称" prop="name">
          <el-input v-model="createForm.name" maxlength="200" placeholder="例如：登录模块回归测试集" />
        </el-form-item>
        <el-form-item label="模板" prop="template_id">
          <el-select v-model="createForm.template_id" filterable style="width: 100%">
            <el-option v-for="template in templateOptions" :key="template.id" :label="template.name" :value="template.id" />
          </el-select>
        </el-form-item>
        <div v-if="selectedTemplate" class="template-summary">
          <strong>{{ selectedTemplate.name }}</strong>
          <p>{{ selectedTemplate.description || '该模板适合直接用于测试用例编写。' }}</p>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="handleCreateSet">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { templateApi } from '@/api/template'
import { testcaseApi } from '@/api/testcase'
import { useExport } from '@/composables/useExport'
import { useTestcaseStore } from '@/stores/testcase'

const router = useRouter()
const store = useTestcaseStore()
const { downloadBlob } = useExport()

const showCreateDialog = ref(false)
const creating = ref(false)
const keywordInput = ref('')
const templateOptions = ref<any[]>([])
const createFormRef = ref<FormInstance>()
const createForm = reactive({
  name: '',
  template_id: undefined as number | undefined,
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  template_id: [{ required: true, message: '请选择模板', trigger: 'change' }],
}

let debounceTimer: ReturnType<typeof setTimeout> | null = null

const selectedTemplate = computed(() =>
  templateOptions.value.find((template) => template.id === createForm.template_id),
)

function formatTime(value: string) {
  return value ? new Date(value).toLocaleString() : '-'
}

function handleSelectionChange(rows: any[]) {
  store.setSelection(rows.map((row) => row.id))
}

function handleKeywordInput(value: string) {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    store.filters.keyword = value
    store.fetchSets()
  }, 250)
}

async function loadTemplates() {
  const response = await templateApi.list({ page: 1, pageSize: 100 })
  templateOptions.value = response.items
}

async function handleCreateSet() {
  await createFormRef.value?.validate()
  creating.value = true
  try {
    const created = await store.createSet(createForm.template_id!, createForm.name)
    showCreateDialog.value = false
    createForm.name = ''
    createForm.template_id = undefined
    await store.fetchSets()
    router.push({ name: 'TestCaseEditor', query: { setId: created.id } })
  } finally {
    creating.value = false
  }
}

function handleEdit(id: number) {
  router.push({ name: 'TestCaseEditor', query: { setId: id } })
}

async function handleCopy(id: number) {
  await store.copySet(id)
  ElMessage.success('测试用例集已复制')
  await store.fetchSets(false)
}

async function handleDelete(id: number) {
  await store.deleteSet(id)
  ElMessage.success('测试用例集已删除')
  await store.fetchSets(false)
}

async function handleExport(id: number, format: 'excel' | 'csv' | 'word' | 'html') {
  const blob: any = await testcaseApi.exportSets([id], format)
  downloadBlob(blob as Blob, `testcase-set-${id}.${format === 'excel' ? 'xlsx' : format}`)
}

async function handleSelectedExport(format: 'excel' | 'csv' | 'word' | 'html') {
  if (!store.selectedIds.length) return
  await handleExport(store.selectedIds[0], format)
}

onMounted(async () => {
  await Promise.all([store.fetchSets(), loadTemplates()])
})
</script>

<style scoped>
.page-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-header h1 {
  margin: 0 0 4px;
}

.page-header p {
  margin: 0;
  color: var(--el-text-color-secondary);
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.quick-card {
  padding: 16px;
  border-radius: 12px;
  border: 1px solid var(--el-border-color-light);
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
}

.quick-card p,
.template-summary p {
  margin: 8px 0 0;
  line-height: 1.6;
  color: var(--el-text-color-secondary);
}

.template-summary {
  padding: 12px;
  border-radius: 10px;
  background: var(--el-fill-color-light);
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16px;
}
</style>
