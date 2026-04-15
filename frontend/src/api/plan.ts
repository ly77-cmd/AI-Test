import service from './index'

export interface PlanItem {
  id: number
  name: string
  description?: string
  status: 'draft' | 'in_progress' | 'completed' | 'cancelled'
  testcase_ids: number[]
  start_date?: string
  end_date?: string
  plan_info: Record<string, any>
  creator_id: number
  created_at: string
  updated_at: string
}

export interface PlanCreate {
  name: string
  description?: string
  status?: string
  testcase_ids?: number[]
  start_date?: string
  end_date?: string
  plan_info?: Record<string, any>
}

export interface PlanProgress {
  plan_id: number
  plan_name: string
  total_sets: number
  total_cases: number
  executed_cases: number
  passed_cases: number
  failed_cases: number
  blocked_cases: number
  not_run_cases: number
  execution_rate: number
  pass_rate: number
}

function normalizePaginated<T>(response: any) {
  return {
    items: response.items || [],
    total: response.total || 0,
    page: response.page || 1,
    pageSize: response.page_size ?? response.pageSize ?? 20,
    totalPages: response.total_pages ?? response.totalPages ?? 0,
  } as {
    items: T[]
    total: number
    page: number
    pageSize: number
    totalPages: number
  }
}

export const planApi = {
  async list(params?: { page?: number; pageSize?: number; status?: string }) {
    const response: any = await service.get('/v1/plans', {
      params: {
        page: params?.page,
        page_size: params?.pageSize,
        status: params?.status,
      },
    })
    return normalizePaginated<PlanItem>(response)
  },

  detail(id: number) {
    return service.get<any, PlanItem>(`/v1/plans/${id}`)
  },

  create(data: PlanCreate) {
    return service.post<any, PlanItem>('/v1/plans', data)
  },

  update(id: number, data: Partial<PlanCreate>) {
    return service.put<any, PlanItem>(`/v1/plans/${id}`, data)
  },

  delete(id: number) {
    return service.delete(`/v1/plans/${id}`)
  },

  setCases(planId: number, testcaseSetIds: number[]) {
    return service.put<any, PlanItem>(`/v1/plans/${planId}/cases`, {
      testcase_set_ids: testcaseSetIds,
    })
  },

  getCases(planId: number) {
    return service.get<any, any[]>(`/v1/plans/${planId}/cases`)
  },

  getProgress(planId: number) {
    return service.get<any, PlanProgress>(`/v1/plans/${planId}/progress`)
  },
}
