import { defineStore } from 'pinia'
import { ref } from 'vue'
import { templateApi } from '@/api/template'
import type { TemplateItem, TemplateDetail, TemplateCreate, TemplateUpdate } from '@/types/template'

export const useTemplateStore = defineStore('template', () => {
  const templates = ref<TemplateItem[]>([])
  const currentTemplate = ref<TemplateDetail | null>(null)
  const loading = ref(false)
  const pagination = ref({
    page: 1,
    pageSize: 12,
    total: 0,
  })

  async function fetchTemplates(params?: { page?: number; pageSize?: number; keyword?: string }) {
    loading.value = true
    try {
      const res: any = await templateApi.list({
        page: params?.page || pagination.value.page,
        pageSize: params?.pageSize || pagination.value.pageSize,
        keyword: params?.keyword,
      })
      templates.value = res.items
      pagination.value.total = res.total
      pagination.value.page = res.page
      pagination.value.pageSize = res.pageSize
    } finally {
      loading.value = false
    }
  }

  async function fetchTemplateById(id: number) {
    loading.value = true
    try {
      const res: any = await templateApi.detail(id)
      currentTemplate.value = res
      return res
    } finally {
      loading.value = false
    }
  }

  async function createTemplate(data: TemplateCreate) {
    loading.value = true
    try {
      const res: any = await templateApi.create(data)
      return res as TemplateDetail
    } finally {
      loading.value = false
    }
  }

  async function updateTemplate(id: number, data: TemplateUpdate) {
    loading.value = true
    try {
      const res: any = await templateApi.update(id, data)
      return res as TemplateDetail
    } finally {
      loading.value = false
    }
  }

  async function deleteTemplate(id: number) {
    await templateApi.delete(id)
  }

  async function duplicateTemplate(id: number) {
    const res: any = await templateApi.duplicate(id)
    return res as TemplateDetail
  }

  function resetCurrentTemplate() {
    currentTemplate.value = null
  }

  return {
    templates,
    currentTemplate,
    loading,
    pagination,
    fetchTemplates,
    fetchTemplateById,
    createTemplate,
    updateTemplate,
    deleteTemplate,
    duplicateTemplate,
    resetCurrentTemplate,
  }
})
