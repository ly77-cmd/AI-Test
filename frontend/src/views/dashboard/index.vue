<template>
  <div class="dashboard-page">
    <section class="page-header">
      <h1>仪表盘</h1>
      <p>查看测试用例、测试计划、最近变更和 AI 活动总览。</p>
    </section>

    <el-row :gutter="16" class="stats-grid">
      <el-col :xs="24" :sm="12" :lg="6">
        <el-card shadow="hover" @click="router.push('/testcase')">
          <div class="stat-card">
            <span class="stat-label">测试用例集</span>
            <strong class="stat-value">{{ dashboardStore.stats.total_test_cases }}</strong>
            <span class="stat-note">本周新增：{{ dashboardStore.stats.new_this_week }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <el-card shadow="hover" @click="router.push('/plan')">
          <div class="stat-card">
            <span class="stat-label">测试计划</span>
            <strong class="stat-value">{{ dashboardStore.stats.total_plans }}</strong>
            <span class="stat-note">
              进行中：{{ dashboardStore.stats.active_plans }} | 已完成：{{ dashboardStore.stats.completed_plans }}
            </span>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <span class="stat-label">通过率</span>
            <strong class="stat-value">{{ dashboardStore.stats.pass_rate }}%</strong>
            <el-progress :percentage="dashboardStore.stats.pass_rate" :show-text="false" />
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <span class="stat-label">缺陷数</span>
            <strong class="stat-value">{{ dashboardStore.stats.defect_count }}</strong>
            <span class="stat-note">失败用例：{{ dashboardStore.stats.failed_count }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :xs="24" :lg="12">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>周趋势</span>
              <el-button text @click="dashboardStore.fetchDashboardData()">刷新</el-button>
            </div>
          </template>
          <div v-if="dashboardStore.weeklyTrend.length" class="trend-list">
            <div v-for="item in dashboardStore.weeklyTrend" :key="`${item.day}-${item.weekday}`" class="trend-item">
              <span>{{ item.weekday }} {{ item.day }}</span>
              <strong>{{ item.count }}</strong>
            </div>
          </div>
          <el-empty v-else description="暂无趋势数据" />
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card shadow="never">
          <template #header>
            <span>最近活动</span>
          </template>
          <el-timeline v-if="dashboardStore.recentActivities.length">
            <el-timeline-item
              v-for="activity in dashboardStore.recentActivities"
              :key="activity.id"
              :timestamp="formatRelativeTime(activity.timestamp)"
            >
              {{ activity.description }}
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="暂无最近活动" />
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never" class="recent-card">
      <template #header>
        <div class="card-header">
          <span>最近更新的用例</span>
          <el-button text @click="router.push('/testcase')">打开列表</el-button>
        </div>
      </template>
      <el-table :data="dashboardStore.recentCases" v-loading="dashboardStore.loading" stripe>
        <el-table-column prop="name" label="名称" min-width="220" />
        <el-table-column prop="priority" label="优先级" width="120">
          <template #default="{ row }">
            <el-tag :type="priorityTagType(row.priority)" effect="plain">{{ priorityLabel(row.priority) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="140">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" effect="plain">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.updated_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useDashboardStore } from '@/stores/dashboard'

const router = useRouter()
const dashboardStore = useDashboardStore()

function formatTime(value: string) {
  if (!value) return '-'
  return new Date(value).toLocaleString()
}

function formatRelativeTime(value: string) {
  if (!value) return ''
  const diffMs = Date.now() - new Date(value).getTime()
  const diffMinutes = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMinutes < 1) return '刚刚'
  if (diffMinutes < 60) return `${diffMinutes} 分钟前`
  if (diffHours < 24) return `${diffHours} 小时前`
  if (diffDays < 7) return `${diffDays} 天前`
  return formatTime(value)
}

function statusTagType(status: string): '' | 'success' | 'warning' | 'info' | 'danger' {
  const mapping: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    active: 'success',
    draft: 'info',
    deprecated: 'warning',
    archived: 'danger',
  }
  return mapping[status] || 'info'
}

function statusLabel(status: string) {
  const mapping: Record<string, string> = {
    active: '有效',
    draft: '草稿',
    deprecated: '已废弃',
    archived: '已归档',
  }
  return mapping[status] || status
}

function priorityTagType(priority: string): '' | 'success' | 'warning' | 'info' | 'danger' {
  const mapping: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    P0: 'danger',
    P1: 'warning',
    P2: 'info',
    P3: 'success',
  }
  return mapping[priority] || 'info'
}

function priorityLabel(priority: string) {
  const mapping: Record<string, string> = {
    P0: 'P0 / 阻断',
    P1: 'P1 / 高',
    P2: 'P2 / 中',
    P3: 'P3 / 低',
  }
  return mapping[priority] || priority
}

onMounted(() => {
  dashboardStore.fetchDashboardData()
})
</script>

<style scoped>
.dashboard-page {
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

.stats-grid {
  margin: 0;
}

.stat-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stat-label {
  color: var(--el-text-color-secondary);
}

.stat-value {
  font-size: 28px;
}

.stat-note {
  color: var(--el-text-color-secondary);
  font-size: 13px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.trend-list {
  display: grid;
  gap: 12px;
}

.trend-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  border-radius: 8px;
  background: var(--el-fill-color-light);
}

.recent-card {
  margin-bottom: 16px;
}

:deep(.el-timeline) {
  padding-left: 8px;
}
</style>
