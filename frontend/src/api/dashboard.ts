import request from './index'

export interface DashboardStats {
  total_test_cases: number
  total_plans: number
  active_plans: number
  completed_plans: number
  paused_plans: number
  pass_rate: number
  passed_count: number
  failed_count: number
  defect_count: number
  new_this_week: number
}

export interface WeeklyTrendItem {
  day: string
  weekday: string
  count: number
}

export interface RecentCaseItem {
  id: string
  name: string
  status: string
  priority: string
  updated_at: string
}

export interface ActivityItem {
  id: number
  type: string
  description: string
  target_type: string
  timestamp: string
}

export const getDashboardStats = () =>
  request.get<any, DashboardStats>('/v1/dashboard/stats')

export const getWeeklyTrend = () =>
  request.get<any, { trend: WeeklyTrendItem[] }>('/v1/dashboard/weekly-trend')

export const getRecentCases = (limit = 10) =>
  request.get<any, { items: RecentCaseItem[] }>('/v1/dashboard/recent-cases', {
    params: { limit },
  })

export const getActivities = (limit = 10) =>
  request.get<any, { items: ActivityItem[] }>('/v1/dashboard/activities', {
    params: { limit },
  })
