import service from './index'

export interface KnowledgeDoc {
  file_id: string
  filename: string
  type: string
  chunks_count: number
}

export interface GenerateTestCasesParams {
  document_ids: string[]
  template_id: number
  custom_prompt?: string
  count?: number
  llm_config?: Record<string, any>
}

export interface GenerateTestPlanParams {
  document_ids: string[]
  custom_prompt?: string
  llm_config?: Record<string, any>
}

export interface GenerateDocumentParams {
  document_ids: string[]
  template_name: string
  template_outline: string[]
  custom_prompt?: string
  llm_config?: Record<string, any>
}

export interface ChatParams {
  message: string
  document_ids?: string[]
}

export interface ProviderCatalogItem {
  provider: string
  label: string
  description: string
  default_model: string
  default_base_url: string
  configured: boolean
  api_key_configured: boolean
  current_model: string
  current_base_url: string
}

export interface ProviderCatalogResponse {
  default_provider: string
  providers: ProviderCatalogItem[]
}

export interface ResolveProviderResponse {
  provider: string
  name: string
  model: string
  base_url: string
  configured: boolean
  api_key_configured: boolean
  label: string
  display_label: string
  provider_label: string
  description: string
  notes: string
  is_default: boolean
}

export interface TestProviderResponse {
  success: boolean
  message: string
  model_used: string
  response_preview: string
  elapsed_ms: number
}

export const aiApi = {
  uploadDocument(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    return service.post('/v1/ai/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  getKnowledgeBase() {
    return service.get<{ files: KnowledgeDoc[]; total: number }>('/v1/ai/knowledge-base')
  },

  deleteFromKB(fileId: string) {
    return service.delete(`/v1/ai/knowledge-base/${fileId}`)
  },

  clearKnowledgeBase() {
    return service.delete('/v1/ai/knowledge-base')
  },

  searchKnowledgeBase(query: string, topK = 5) {
    return service.post('/v1/ai/knowledge-base/search', null, {
      params: { query, top_k: topK },
    })
  },

  generateTestCases(data: GenerateTestCasesParams) {
    return service.post('/v1/ai/generate/test-cases', data)
  },

  generateTestPlan(data: GenerateTestPlanParams) {
    return service.post('/v1/ai/generate/test-plan', data)
  },

  generateDocument(data: GenerateDocumentParams) {
    return service.post('/v1/ai/generate/document', data)
  },

  getProviders() {
    return service.get<ProviderCatalogResponse>('/v1/ai/providers')
  },

  resolveProvider(llm_config?: Record<string, any>) {
    return service.post<ResolveProviderResponse>('/v1/ai/providers/resolve', { llm_config })
  },

  testProvider(llm_config?: Record<string, any>) {
    return service.post<TestProviderResponse>('/v1/ai/providers/test', { llm_config })
  },

  chat(data: ChatParams) {
    return service.post('/v1/ai/chat', data)
  },
}
