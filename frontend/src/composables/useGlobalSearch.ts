import { computed, ref } from 'vue'
import { useMagicKeys, whenever } from '@vueuse/core'
import router from '@/router'

interface SearchResult {
  title: string
  path: string
  icon?: string
  description?: string
}

const searchableRoutes: SearchResult[] = [
  { title: '仪表盘', path: '/dashboard', icon: 'Odometer', description: '查看概览和最近动态' },
  { title: '测试用例集', path: '/testcase', icon: 'Document', description: '管理生成的测试用例集' },
  { title: '模板管理', path: '/template', icon: 'SetUp', description: '管理可复用的表格模板' },
  { title: '测试计划', path: '/plan', icon: 'Calendar', description: '规划执行任务并分配用例集' },
  { title: '测试报告', path: '/report', icon: 'DataAnalysis', description: '生成并导出测试计划报告' },
  { title: '文档上传', path: '/ai-tool/upload', icon: 'Upload', description: '上传文件到知识库' },
  { title: '知识库', path: '/ai-tool/knowledge', icon: 'FolderOpened', description: '搜索已索引的文档片段' },
  { title: 'AI 生成', path: '/ai-tool/generate', icon: 'MagicStick', description: '生成测试用例草稿或测试计划' },
  { title: '设置', path: '/settings', icon: 'Setting', description: '应用偏好设置' },
]

interface ShortcutAction {
  key: string
  action: (e?: KeyboardEvent) => void
  label: string
}

const defaultShortcuts: ShortcutAction[] = [
  { key: 'ctrl+k', action: () => {}, label: '打开全局搜索' },
  { key: 'ctrl+n', action: () => router.push('/testcase'), label: '打开测试用例集' },
  { key: 'ctrl+s', action: (event) => event?.preventDefault(), label: '保存当前修改' },
]

let saveCallback: (() => void) | null = null

export function useGlobalSearch() {
  const visible = ref(false)
  const keyword = ref('')
  const results = ref<SearchResult[]>([])
  const loading = ref(false)

  const keys = useMagicKeys()
  const ctrlK = computed(() => keys['ctrl+k'] || keys['meta+k'])
  const ctrlN = computed(() => keys['ctrl+n'] || keys['meta+n'])
  const ctrlS = computed(() => keys['ctrl+s'] || keys['meta+s'])

  function openGlobalSearch() {
    visible.value = true
    keyword.value = ''
    results.value = []
  }

  whenever(ctrlK, openGlobalSearch)
  whenever(ctrlN, () => {
    if (!visible.value) {
      router.push('/testcase')
    }
  })
  whenever(ctrlS, () => {
    saveCallback?.()
  })

  function search() {
    const value = keyword.value.trim().toLowerCase()
    if (!value) {
      results.value = []
      return
    }

    loading.value = true
    setTimeout(() => {
      results.value = searchableRoutes.filter((item) => {
        return item.title.toLowerCase().includes(value) || item.description?.toLowerCase().includes(value)
      })
      loading.value = false
    }, 120)
  }

  function handleSelect(result: SearchResult) {
    visible.value = false
    keyword.value = ''
    results.value = []
    router.push(result.path)
  }

  function handleClose() {
    visible.value = false
    keyword.value = ''
    results.value = []
  }

  function onSave(callback: () => void) {
    saveCallback = callback
  }

  function getShortcuts(): ShortcutAction[] {
    return defaultShortcuts.map((shortcut) => ({
      ...shortcut,
      action: shortcut.key === 'ctrl+k' ? openGlobalSearch : shortcut.action,
    }))
  }

  return {
    visible,
    keyword,
    results,
    loading,
    search,
    handleSelect,
    handleClose,
    onSave,
    getShortcuts,
  }
}
