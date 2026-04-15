import { defineStore } from 'pinia'
import { ref } from 'vue'
import { testcaseApi, type TestCaseSetDetail, type TestCaseSetListItem } from '@/api/testcase'

export interface TestcaseFilters {
  template_id: number | null
  keyword: string
}

export const useTestcaseStore = defineStore('testcase', () => {
  const testcaseSets = ref<TestCaseSetListItem[]>([])
  const currentSet = ref<TestCaseSetDetail | null>(null)
  const loading = ref(false)
  const filters = ref<TestcaseFilters>({
    template_id: null,
    keyword: '',
  })
  const pagination = ref({
    page: 1,
    pageSize: 20,
    total: 0,
  })
  const selectedIds = ref<number[]>([])

  async function fetchSets(resetPage = true) {
    loading.value = true
    try {
      if (resetPage) {
        pagination.value.page = 1
      }

      const response = await testcaseApi.listSets({
        page: pagination.value.page,
        pageSize: pagination.value.pageSize,
        template_id: filters.value.template_id ?? undefined,
        keyword: filters.value.keyword || undefined,
      })

      testcaseSets.value = response.items
      pagination.value.total = response.total
      pagination.value.page = response.page
      pagination.value.pageSize = response.pageSize
    } finally {
      loading.value = false
    }
  }

  async function createSet(templateId: number, name?: string) {
    loading.value = true
    try {
      return await testcaseApi.createSet({
        name: name || `测试用例集-${new Date().toISOString().slice(0, 10)}`,
        template_id: templateId,
      })
    } finally {
      loading.value = false
    }
  }

  async function deleteSet(id: number) {
    await testcaseApi.deleteSet(id)
  }

  async function batchDelete(ids: number[]) {
    await testcaseApi.batchDelete(ids)
  }

  async function copySet(id: number) {
    return testcaseApi.copySet(id)
  }

  async function fetchCurrentSet(id: number) {
    loading.value = true
    try {
      currentSet.value = await testcaseApi.getSet(id)
      return currentSet.value
    } finally {
      loading.value = false
    }
  }

  function clearSelection() {
    selectedIds.value = []
  }

  function setSelection(ids: number[]) {
    selectedIds.value = ids
  }

  function resetFilters() {
    filters.value = {
      template_id: null,
      keyword: '',
    }
  }

  return {
    testcaseSets,
    currentSet,
    loading,
    filters,
    pagination,
    selectedIds,
    fetchSets,
    createSet,
    deleteSet,
    batchDelete,
    copySet,
    fetchCurrentSet,
    clearSelection,
    setSelection,
    resetFilters,
  }
})
