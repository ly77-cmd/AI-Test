import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  getDashboardStats,
  getWeeklyTrend,
  getRecentCases,
  getActivities,
  type DashboardStats,
  type WeeklyTrendItem,
  type RecentCaseItem,
  type ActivityItem,
} from '@/api/dashboard'

export const useDashboardStore = defineStore('dashboard', () => {
  const loading = ref(false)
  const stats = ref<DashboardStats>({
    total_test_cases: 0,
    total_plans: 0,
    active_plans: 0,
    completed_plans: 0,
    paused_plans: 0,
    pass_rate: 0,
    passed_count: 0,
    failed_count: 0,
    defect_count: 0,
    new_this_week: 0,
  })
  const weeklyTrend = ref<WeeklyTrendItem[]>([])
  const recentCases = ref<RecentCaseItem[]>([])
  const recentActivities = ref<ActivityItem[]>([])

  async function fetchDashboardData() {
    loading.value = true
    try {
      const [statsRes, trendRes, casesRes, activitiesRes] = await Promise.allSettled([
        getDashboardStats(),
        getWeeklyTrend(),
        getRecentCases(),
        getActivities(),
      ])
      if (statsRes.status === 'fulfilled') stats.value = statsRes.value
      if (trendRes.status === 'fulfilled') weeklyTrend.value = trendRes.value.trend
      if (casesRes.status === 'fulfilled') recentCases.value = casesRes.value.items
      if (activitiesRes.status === 'fulfilled') recentActivities.value = activitiesRes.value.items
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    stats,
    weeklyTrend,
    recentCases,
    recentActivities,
    fetchDashboardData,
  }
})
