import { defineStore } from 'pinia'
import { ref } from 'vue'
import { aiApi, type KnowledgeDoc } from '@/api/ai'
import { ElMessage } from 'element-plus'
import { getHttpErrorMessage } from '@/utils/error-handler'

export interface GenerationResult {
  success: boolean
  test_cases?: Record<string, any>[]
  count?: number
  content?: string
  type?: string
  model_used?: string
  error?: string
  raw_response?: string
  fallback_reason?: string
}

export interface GenerationHistory {
  id: string
  type: 'test-cases' | 'test-plan' | 'document' | 'chat'
  documentIds: string[]
  templateId?: number
  result: GenerationResult
  createdAt: Date
}

export const useAiStore = defineStore('ai', () => {
  const knowledgeDocs = ref<KnowledgeDoc[]>([])
  const generating = ref(false)
  const generationResult = ref<GenerationResult | null>(null)
  const generationHistory = ref<GenerationHistory[]>([])
  const uploadProgress = ref(0)
  const uploading = ref(false)

  async function fetchKnowledgeBase() {
    try {
      const res: any = await aiApi.getKnowledgeBase()
      knowledgeDocs.value = res.files || []
    } catch (error) {
      console.error('获取知识库失败:', error)
    }
  }

  async function uploadDocument(file: File) {
    uploading.value = true
    uploadProgress.value = 0

    try {
      const res: any = await aiApi.uploadDocument(file)

      if (res.file_id) {
        knowledgeDocs.value.push({
          file_id: res.file_id,
          filename: res.filename,
          type: res.status,
          chunks_count: res.chunks_count,
        })
        ElMessage.success(`"${res.filename}" 上传成功，共生成 ${res.chunks_count} 个片段`)
        return res
      }
    } catch (error: any) {
      ElMessage.error(error?.message || '上传失败')
      throw error
    } finally {
      uploading.value = false
      uploadProgress.value = 0
    }
  }

  async function deleteDocument(fileId: string) {
    try {
      await aiApi.deleteFromKB(fileId)
      knowledgeDocs.value = knowledgeDocs.value.filter((doc) => doc.file_id !== fileId)
      ElMessage.success('文档已删除')
    } catch (error: any) {
      ElMessage.error(error?.message || '删除失败')
      throw error
    }
  }

  async function clearKnowledgeBase() {
    try {
      await aiApi.clearKnowledgeBase()
      knowledgeDocs.value = []
      ElMessage.success('知识库已清空')
    } catch (error: any) {
      ElMessage.error(error?.message || '清空知识库失败')
      throw error
    }
  }

  async function generateTestCases(params: {
    document_ids: string[]
    template_id: number
    custom_prompt?: string
    count?: number
    llm_config?: Record<string, any>
  }) {
    generating.value = true
    generationResult.value = null

    try {
      const res: any = await aiApi.generateTestCases(params)
      generationResult.value = res as GenerationResult

      generationHistory.value.unshift({
        id: `gen_${Date.now()}`,
        type: 'test-cases',
        documentIds: params.document_ids,
        templateId: params.template_id,
        result: res,
        createdAt: new Date(),
      })

      return res
    } catch (error: any) {
      const message = getHttpErrorMessage(error)
      generationResult.value = {
        success: false,
        type: 'test-cases',
        error: message,
      }
      ElMessage.error(message || '生成失败')
      throw error
    } finally {
      generating.value = false
    }
  }

  async function generateTestPlan(params: {
    document_ids: string[]
    custom_prompt?: string
    llm_config?: Record<string, any>
  }) {
    generating.value = true
    generationResult.value = null

    try {
      const res: any = await aiApi.generateTestPlan(params)
      generationResult.value = res as GenerationResult

      generationHistory.value.unshift({
        id: `plan_${Date.now()}`,
        type: 'test-plan',
        documentIds: params.document_ids,
        result: res,
        createdAt: new Date(),
      })

      return res
    } catch (error: any) {
      const message = getHttpErrorMessage(error)
      generationResult.value = {
        success: false,
        type: 'test-plan',
        error: message,
      }
      ElMessage.error(message || '生成失败')
      throw error
    } finally {
      generating.value = false
    }
  }

  async function chat(message: string, documentIds?: string[]) {
    generating.value = true
    try {
      const res: any = await aiApi.chat({ message, document_ids: documentIds })
      return res
    } finally {
      generating.value = false
    }
  }

  function clearResult() {
    generationResult.value = null
  }

  async function generateDocument(params: {
    document_ids: string[]
    template_name: string
    template_outline: string[]
    custom_prompt?: string
    llm_config?: Record<string, any>
  }) {
    generating.value = true
    generationResult.value = null

    try {
      const res: any = await aiApi.generateDocument(params)
      generationResult.value = res as GenerationResult

      generationHistory.value.unshift({
        id: `doc_${Date.now()}`,
        type: 'document',
        documentIds: params.document_ids,
        result: res,
        createdAt: new Date(),
      })

      return res
    } catch (error: any) {
      const message = getHttpErrorMessage(error)
      generationResult.value = {
        success: false,
        type: 'document',
        error: message,
      }
      ElMessage.error(message || '生成失败')
      throw error
    } finally {
      generating.value = false
    }
  }

  return {
    knowledgeDocs,
    generating,
    generationResult,
    generationHistory,
    uploadProgress,
    uploading,
    fetchKnowledgeBase,
    uploadDocument,
    deleteDocument,
    clearKnowledgeBase,
    generateTestCases,
    generateTestPlan,
    generateDocument,
    chat,
    clearResult,
  }
})
