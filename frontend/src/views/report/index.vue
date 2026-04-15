<template>
  <div class="page-container">
    <section class="page-header">
      <h1>测试报告</h1>
      <p>为测试计划生成汇总报告，并支持导出结果。</p>
    </section>

    <el-card shadow="never">
      <div class="toolbar">
        <el-select
          v-model="selectedPlanId"
          filterable
          clearable
          placeholder="请选择测试计划"
          style="width: 320px"
        >
          <el-option v-for="plan in planList" :key="plan.id" :label="plan.name" :value="plan.id" />
        </el-select>
        <el-button type="primary" :loading="generating" :disabled="!selectedPlanId" @click="handleGenerate">
          生成报告
        </el-button>
        <el-button v-if="reportData" @click="showExportDialog = true">导出</el-button>
      </div>
    </el-card>

    <el-empty v-if="!reportData && !generating" description="生成报告后可查看详细信息。" />

    <el-card v-else-if="reportData" shadow="never">
      <template #header>
        <div class="card-header">
          <span>{{ reportData.plan_name }}</span>
          <el-tag effect="plain">{{ reportData.status }}</el-tag>
        </div>
      </template>

      <el-descriptions :column="3" border>
        <el-descriptions-item label="计划 ID">{{ reportData.plan_id }}</el-descriptions-item>
        <el-descriptions-item label="生成时间">{{ formatTime(reportData.generated_at) }}</el-descriptions-item>
        <el-descriptions-item label="缺陷数">{{ reportData.summary.defect_count }}</el-descriptions-item>
        <el-descriptions-item label="用例集数量">{{ reportData.summary.total_test_sets }}</el-descriptions-item>
        <el-descriptions-item label="用例数量">{{ reportData.summary.total_test_cases }}</el-descriptions-item>
        <el-descriptions-item label="执行率">
          <el-progress :percentage="reportData.summary.execution_rate" />
        </el-descriptions-item>
        <el-descriptions-item label="通过率">
          <el-progress :percentage="reportData.summary.pass_rate" color="#67c23a" />
        </el-descriptions-item>
      </el-descriptions>

      <el-divider />

      <el-table :data="reportData.details" stripe>
        <el-table-column prop="set_index" label="#" width="60" />
        <el-table-column prop="set_name" label="用例集名称" min-width="220" />
        <el-table-column prop="template_id" label="模板 ID" width="120" />
        <el-table-column prop="row_count" label="行数" width="100" />
        <el-table-column prop="version" label="版本" width="100" />
      </el-table>
    </el-card>

    <ExportDialog
      v-model:visible="showExportDialog"
      :data="exportRows"
      :columns="exportColumns"
      :default-title="`报告-${reportData?.plan_name || '导出'}`"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import ExportDialog from '@/components/ExportDialog.vue'
import { planApi, type PlanItem } from '@/api/plan'
import { reportApi, type ReportData } from '@/api/report'

const selectedPlanId = ref<number | null>(null)
const generating = ref(false)
const reportData = ref<ReportData | null>(null)
const planList = ref<PlanItem[]>([])
const showExportDialog = ref(false)

const exportColumns = computed(() => [
  { name: '指标', field: 'metric', width: 180 },
  { name: '值', field: 'value', width: 180 },
])

const exportRows = computed(() => {
  if (!reportData.value) return []
  const summary = reportData.value.summary
  return [
    { metric: '测试计划', value: reportData.value.plan_name },
    { metric: '生成时间', value: reportData.value.generated_at },
    { metric: '用例集数量', value: summary.total_test_sets },
    { metric: '用例数量', value: summary.total_test_cases },
    { metric: '执行率', value: summary.execution_rate },
    { metric: '通过率', value: summary.pass_rate },
    { metric: '缺陷数', value: summary.defect_count },
  ]
})

function formatTime(value: string) {
  return value ? new Date(value).toLocaleString() : '-'
}

async function loadPlans() {
  const response = await planApi.list({ page: 1, pageSize: 100 })
  planList.value = response.items
}

async function handleGenerate() {
  if (!selectedPlanId.value) return
  generating.value = true
  try {
    reportData.value = await reportApi.generate(selectedPlanId.value)
    ElMessage.success('报告生成成功')
  } finally {
    generating.value = false
  }
}

onMounted(() => {
  loadPlans()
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

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
