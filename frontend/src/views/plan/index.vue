<template>
  <div class="page-container">
    <section class="page-header">
      <h1>测试计划</h1>
      <p>创建测试计划并分配测试用例集，跟踪执行进度。</p>
    </section>

    <el-card shadow="never">
      <div class="toolbar">
        <el-select
          v-model="filterStatus"
          clearable
          placeholder="按状态筛选"
          style="width: 220px"
          @change="fetchPlans"
        >
          <el-option label="草稿" value="draft" />
          <el-option label="进行中" value="in_progress" />
          <el-option label="已完成" value="completed" />
          <el-option label="已取消" value="cancelled" />
        </el-select>
        <el-button type="primary" @click="openCreateDialog">新建计划</el-button>
      </div>
    </el-card>

    <el-card shadow="never">
      <el-table :data="plans" v-loading="loading" stripe>
        <el-table-column prop="name" label="名称" min-width="220" />
        <el-table-column prop="description" label="描述" min-width="220" />
        <el-table-column prop="status" label="状态" width="130">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" effect="plain">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="计划周期" width="220">
          <template #default="{ row }">
            {{ row.start_date || '-' }} 至 {{ row.end_date || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEditDialog(row)">编辑</el-button>
            <el-button link @click="viewProgress(row.id)">进度</el-button>
            <el-popconfirm title="确定删除这个计划吗？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button link type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <span>共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="sizes, prev, pager, next"
          @current-change="fetchPlans"
          @size-change="fetchPlans"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEditing ? '编辑计划' : '创建计划'" width="720px">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" maxlength="300" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="状态">
              <el-select v-model="form.status" style="width: 100%">
                <el-option label="草稿" value="draft" />
                <el-option label="进行中" value="in_progress" />
                <el-option label="已完成" value="completed" />
                <el-option label="已取消" value="cancelled" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="开始日期">
              <el-date-picker v-model="form.start_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="结束日期">
              <el-date-picker v-model="form.end_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="计划范围">
          <el-input v-model="form.plan_info.scope" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="目标">
          <el-input v-model="form.plan_info.objectives" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="策略">
          <el-input v-model="form.plan_info.strategy" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="关联测试用例集">
          <el-select v-model="selectedCaseIds" multiple filterable clearable style="width: 100%">
            <el-option
              v-for="item in testcaseSetOptions"
              :key="item.id"
              :label="`${item.name}（${item.row_count} 行）`"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="progressVisible" title="计划进度" width="520px">
      <el-descriptions v-if="progressData" :column="2" border>
        <el-descriptions-item label="计划">{{ progressData.plan_name }}</el-descriptions-item>
        <el-descriptions-item label="用例集数">{{ progressData.total_sets }}</el-descriptions-item>
        <el-descriptions-item label="用例数">{{ progressData.total_cases }}</el-descriptions-item>
        <el-descriptions-item label="已执行">{{ progressData.executed_cases }}</el-descriptions-item>
        <el-descriptions-item label="通过">{{ progressData.passed_cases }}</el-descriptions-item>
        <el-descriptions-item label="失败">{{ progressData.failed_cases }}</el-descriptions-item>
        <el-descriptions-item label="阻塞">{{ progressData.blocked_cases }}</el-descriptions-item>
        <el-descriptions-item label="未执行">{{ progressData.not_run_cases }}</el-descriptions-item>
        <el-descriptions-item label="执行率">
          <el-progress :percentage="progressData.execution_rate" />
        </el-descriptions-item>
        <el-descriptions-item label="通过率">
          <el-progress :percentage="progressData.pass_rate" color="#67c23a" />
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { planApi, type PlanCreate, type PlanItem, type PlanProgress } from '@/api/plan'
import { testcaseApi } from '@/api/testcase'

const plans = ref<PlanItem[]>([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const filterStatus = ref('')
const dialogVisible = ref(false)
const progressVisible = ref(false)
const isEditing = ref(false)
const editingId = ref<number | null>(null)
const submitting = ref(false)
const formRef = ref<FormInstance>()
const selectedCaseIds = ref<number[]>([])
const testcaseSetOptions = ref<any[]>([])
const progressData = ref<PlanProgress | null>(null)

const form = reactive({
  name: '',
  description: '',
  status: 'draft',
  start_date: '',
  end_date: '',
  plan_info: {
    scope: '',
    objectives: '',
    strategy: '',
  },
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入计划名称', trigger: 'blur' }],
}

function formatTime(value: string) {
  return value ? new Date(value).toLocaleString() : '-'
}

function statusType(status: string): '' | 'success' | 'warning' | 'danger' | 'info' {
  const mapping: Record<string, '' | 'success' | 'warning' | 'danger' | 'info'> = {
    draft: 'info',
    in_progress: 'warning',
    completed: 'success',
    cancelled: 'danger',
  }
  return mapping[status] || 'info'
}

function resetForm() {
  form.name = ''
  form.description = ''
  form.status = 'draft'
  form.start_date = ''
  form.end_date = ''
  form.plan_info = { scope: '', objectives: '', strategy: '' }
  selectedCaseIds.value = []
  editingId.value = null
  isEditing.value = false
}

async function loadTestcaseSets() {
  const response = await testcaseApi.listSets({ page: 1, pageSize: 200 })
  testcaseSetOptions.value = response.items
}

async function fetchPlans() {
  loading.value = true
  try {
    const response = await planApi.list({
      page: page.value,
      pageSize: pageSize.value,
      status: filterStatus.value || undefined,
    })
    plans.value = response.items
    total.value = response.total
    page.value = response.page
    pageSize.value = response.pageSize
  } finally {
    loading.value = false
  }
}

async function openCreateDialog() {
  resetForm()
  await loadTestcaseSets()
  dialogVisible.value = true
}

async function openEditDialog(plan: PlanItem) {
  resetForm()
  await loadTestcaseSets()

  isEditing.value = true
  editingId.value = plan.id
  form.name = plan.name
  form.description = plan.description || ''
  form.status = plan.status
  form.start_date = plan.start_date || ''
  form.end_date = plan.end_date || ''
  form.plan_info = {
    scope: plan.plan_info?.scope || '',
    objectives: plan.plan_info?.objectives || '',
    strategy: plan.plan_info?.strategy || '',
  }

  try {
    const cases = await planApi.getCases(plan.id)
    selectedCaseIds.value = cases.map((item: any) => item.id)
  } catch {
    selectedCaseIds.value = []
  }

  dialogVisible.value = true
}

async function handleSubmit() {
  await formRef.value?.validate()
  submitting.value = true
  try {
    const payload: PlanCreate = {
      name: form.name,
      description: form.description,
      status: form.status,
      start_date: form.start_date || undefined,
      end_date: form.end_date || undefined,
      plan_info: { ...form.plan_info },
    }

    let savedPlan: PlanItem
    if (isEditing.value && editingId.value) {
      savedPlan = await planApi.update(editingId.value, payload)
    } else {
      savedPlan = await planApi.create(payload)
    }

    await planApi.setCases(savedPlan.id, selectedCaseIds.value)
    ElMessage.success('测试计划已保存')
    dialogVisible.value = false
    await fetchPlans()
  } finally {
    submitting.value = false
  }
}

async function viewProgress(planId: number) {
  progressData.value = await planApi.getProgress(planId)
  progressVisible.value = true
}

async function handleDelete(planId: number) {
  await planApi.delete(planId)
  ElMessage.success('测试计划已删除')
  await fetchPlans()
}

onMounted(() => {
  fetchPlans()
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
  gap: 12px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16px;
}
</style>
