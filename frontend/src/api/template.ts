import service from './index'
import type { TemplateCreate, TemplateDetail, TemplateItem, TemplateUpdate } from '@/types/template'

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

export const templateApi = {
  async list(params?: { page?: number; pageSize?: number; keyword?: string }) {
    const response: any = await service.get('/v1/templates', {
      params: {
        page: params?.page,
        page_size: params?.pageSize,
        keyword: params?.keyword,
      },
    })
    return normalizePaginated<TemplateItem>(response)
  },

  detail(id: number) {
    return service.get<any, TemplateDetail>(`/v1/templates/${id}`)
  },

  create(data: TemplateCreate) {
    return service.post<any, TemplateDetail>('/v1/templates', data)
  },

  update(id: number, data: TemplateUpdate) {
    return service.put<any, TemplateDetail>(`/v1/templates/${id}`, data)
  },

  delete(id: number) {
    return service.delete(`/v1/templates/${id}`)
  },

  duplicate(id: number) {
    return service.post<any, TemplateDetail>(`/v1/templates/${id}/duplicate`)
  },

  builtinList() {
    return service.get<any, TemplateDetail[]>('/v1/templates/builtin')
  },
}
