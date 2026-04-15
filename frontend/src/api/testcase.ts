import service from './index'

export interface TestCaseSetCreate {
  name: string
  template_id: number
  data_rows?: any[][]
}

export interface TestCaseSetDetail {
  id: number
  name: string
  template_id: number
  data_rows: any[][]
  version: number
  creator_id: number
  created_at: string
  updated_at: string
}

export interface TestCaseSetListItem {
  id: number
  name: string
  template_id: number
  template_name?: string
  row_count: number
  version: number
  creator_name?: string
  created_at: string
  updated_at: string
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

export const testcaseApi = {
  async list(params?: { page?: number; pageSize?: number; priority?: string; status?: string; tag?: string }) {
    const response: any = await service.get('/v1/testcases', {
      params: {
        page: params?.page,
        page_size: params?.pageSize,
        priority: params?.priority,
        status: params?.status,
        tag: params?.tag,
      },
    })
    return normalizePaginated<any>(response)
  },

  detail(id: number) {
    return service.get<any, any>(`/v1/testcases/${id}`)
  },

  create(data: any) {
    return service.post<any, any>('/v1/testcases', data)
  },

  update(id: number, data: any) {
    return service.put<any, any>(`/v1/testcases/${id}`, data)
  },

  delete(id: number) {
    return service.delete(`/v1/testcases/${id}`)
  },

  createSet(data: TestCaseSetCreate) {
    return service.post<any, TestCaseSetDetail>('/v1/testcases/sets', data)
  },

  async listSets(params?: { page?: number; pageSize?: number; template_id?: number; keyword?: string }) {
    const response: any = await service.get('/v1/testcases/sets', {
      params: {
        page: params?.page,
        page_size: params?.pageSize,
        template_id: params?.template_id,
        keyword: params?.keyword,
      },
    })
    return normalizePaginated<TestCaseSetListItem>(response)
  },

  getSet(id: number) {
    return service.get<any, TestCaseSetDetail>(`/v1/testcases/sets/${id}`)
  },

  updateSet(id: number, data: { name?: string }) {
    return service.put<any, TestCaseSetDetail>(`/v1/testcases/sets/${id}`, data)
  },

  saveSetData(id: number, data: { data_rows: any[][]; comment?: string }) {
    return service.put<any, TestCaseSetDetail>(`/v1/testcases/sets/${id}/data`, data)
  },

  deleteSet(id: number) {
    return service.delete(`/v1/testcases/sets/${id}`)
  },

  createVersion(setId: number, comment?: string) {
    return service.post<any, any>(`/v1/testcases/sets/${setId}/version`, null, {
      params: { comment },
    })
  },

  getVersionHistory(setId: number) {
    return service.get<any, any[]>(`/v1/testcases/sets/${setId}/history`)
  },

  restoreVersion(setId: number, version: number) {
    return service.post<any, TestCaseSetDetail>(`/v1/testcases/sets/${setId}/restore`, null, {
      params: { version },
    })
  },

  copySet(id: number) {
    return service.post<any, TestCaseSetDetail>(`/v1/testcases/sets/${id}/copy`)
  },

  batchDelete(ids: number[]) {
    return service.post('/v1/testcases/sets/batch-delete', ids)
  },

  exportSets(ids: number[], format: 'excel' | 'csv' | 'word' | 'html') {
    return service.get(`/v1/testcases/sets/export/${format}`, {
      params: { ids: ids.join(',') },
      responseType: 'blob',
    })
  },
}
