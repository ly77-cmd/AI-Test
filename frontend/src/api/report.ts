import service from './index'

export interface ReportData {
  plan_name: string
  plan_id: number
  status: string
  generated_at: string
  summary: {
    total_test_sets: number
    total_test_cases: number
    execution_rate: number
    pass_rate: number
    defect_count: number
  }
  details: Array<{
    set_index: number
    set_name: string
    template_id: number
    row_count: number
    version: number
  }>
  charts_data: {
    status_distribution: Array<{ name: string; value: number }>
    daily_trend: Array<{ date: string; executed: number; passed: number; failed: number }>
    module_coverage: Array<{ module: string; total: number; executed: number; passed: number }>
  }
}

export const reportApi = {
  generate(planId: number) {
    return service.get<any, ReportData>(`/v1/reports/generate/${planId}`)
  },
}
