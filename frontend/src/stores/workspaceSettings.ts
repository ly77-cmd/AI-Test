import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import {
  aiApi,
  type ProviderCatalogItem,
  type ProviderCatalogResponse,
  type ResolveProviderResponse,
} from '@/api/ai'

export interface ModelConfigItem {
  id: string
  name: string
  provider: string
  model: string
  baseUrl: string
  apiKey: string
  notes: string
  setupHint: string
  recommendedFor: string[]
  capabilities: string[]
  builtin?: boolean
  serverConfigured?: boolean
}

export interface DocumentTemplateItem {
  id: string
  name: string
  category: string
  description: string
  outline: string[]
  promptHint: string
  builtin?: boolean
}

interface PersistedWorkspaceSettings {
  builtinModelOverrides?: Record<string, Partial<ModelConfigItem>>
  customModels?: ModelConfigItem[]
  customDocumentTemplates?: DocumentTemplateItem[]
  defaultModelId?: string
  defaultDocumentTemplateId?: string
}

const STORAGE_KEY = 'workspace-settings-v2'
const LEGACY_STORAGE_KEY = 'workspace-settings-v1'

const builtinDocumentTemplates: DocumentTemplateItem[] = [
  {
    id: 'doc-test-plan',
    name: '测试计划',
    category: '规划文档',
    description: '覆盖测试目标、范围、策略、资源、排期与交付物。',
    outline: ['文档目的', '测试范围', '测试策略', '资源与分工', '进度计划', '风险与交付物'],
    promptHint: '适合版本测试、需求迭代测试和项目上线前的整体规划。',
    builtin: true,
  },
  {
    id: 'doc-test-strategy',
    name: '测试策略',
    category: '规划文档',
    description: '突出测试方法、优先级、覆盖原则与质量门禁。',
    outline: ['背景说明', '质量目标', '测试分层策略', '覆盖规则', '准入准出标准', '风险控制'],
    promptHint: '适合平台型产品、多端协同和长期项目的质量策略输出。',
    builtin: true,
  },
  {
    id: 'doc-uat-plan',
    name: 'UAT 验收方案',
    category: '规划文档',
    description: '面向业务验收阶段，明确验收范围、流程和通过标准。',
    outline: ['验收背景', '验收范围', '角色分工', '验收场景', '通过标准', '问题处理机制'],
    promptHint: '适合业务侧参与较深、需要验收签字或发布闸门的项目。',
    builtin: true,
  },
  {
    id: 'doc-test-report',
    name: '测试报告',
    category: '结果文档',
    description: '汇总执行情况、缺陷分布、遗留风险与发布建议。',
    outline: ['执行概况', '覆盖情况', '缺陷统计', '遗留风险', '结论与建议'],
    promptHint: '适合提测结束、回归完成和发布评审场景。',
    builtin: true,
  },
  {
    id: 'doc-regression-report',
    name: '回归测试报告',
    category: '结果文档',
    description: '重点说明回归范围、覆盖链路、验证结果和风险结论。',
    outline: ['回归背景', '回归范围', '执行结果', '关键问题', '风险评估', '上线建议'],
    promptHint: '适合修复验证、补丁发布和热点问题回归。',
    builtin: true,
  },
  {
    id: 'doc-bug-report',
    name: '缺陷报告',
    category: '结果文档',
    description: '规范记录复现步骤、预期结果、实际结果和影响范围。',
    outline: ['问题概述', '环境信息', '复现步骤', '预期结果', '实际结果', '影响范围与建议'],
    promptHint: '适合提交高质量缺陷单和整理问题复盘材料。',
    builtin: true,
  },
  {
    id: 'doc-test-summary',
    name: '测试总结',
    category: '结果文档',
    description: '输出阶段性结论、经验沉淀和后续改进建议。',
    outline: ['项目背景', '测试完成情况', '主要问题', '经验总结', '后续建议'],
    promptHint: '适合版本结束复盘、阶段总结和团队汇报。',
    builtin: true,
  },
  {
    id: 'doc-smoke-checklist',
    name: '冒烟检查清单',
    category: '执行文档',
    description: '列出上线前必须确认的核心链路和关键项。',
    outline: ['检查目标', '核心链路', '关键数据校验', '异常项确认', '发布建议'],
    promptHint: '适合上线前验证、生产巡检和热修复回归。',
    builtin: true,
  },
  {
    id: 'doc-release-acceptance',
    name: '上线验收报告',
    category: '执行文档',
    description: '面向发布节点，沉淀上线验证结果、风险和建议。',
    outline: ['发布概览', '验证范围', '结果结论', '遗留问题', '风险说明', '验收建议'],
    promptHint: '适合上线前最后评审和发布后验收沉淀。',
    builtin: true,
  },
]

const EMPTY_MODEL: ModelConfigItem = {
  id: '',
  name: '未选择模型',
  provider: '',
  model: '',
  baseUrl: '',
  apiKey: '',
  notes: '请先从后端模型目录加载可用 provider，或新增自定义模型。',
  setupHint: '如果模型目录未加载出来，请检查后端服务与登录状态。',
  recommendedFor: [],
  capabilities: [],
  builtin: false,
  serverConfigured: false,
}

const BUILTIN_MODEL_SETUP_HINT =
  '该模型目录已从后端统一同步。你可以直接补充 Base URL、API Key 或团队说明，然后在工作台里复用。'

const LEGACY_DOUBAO_BASE_URL = 'https://ark.cn-beijing.volces.com/api/v3'
const CURRENT_DOUBAO_BASE_URL = 'https://ark.cn-beijing.volces.com/api/coding/v3'
const LEGACY_DOUBAO_MODEL = 'doubao-pro-32k'
const CURRENT_DOUBAO_MODEL = 'doubao-seed-2.0-pro'

const LEGACY_BUILTIN_MODEL_ID_MAP: Record<string, string> = {
  dashscope: 'builtin:dashscope',
  'dashscope-qwen-max': 'builtin:dashscope',
  'dashscope-qwen-plus': 'builtin:dashscope',
  'dashscope-qwen-turbo': 'builtin:dashscope',
  deepseek: 'builtin:deepseek',
  'deepseek-chat': 'builtin:deepseek',
  'deepseek-reasoner': 'builtin:deepseek',
  zhipuai: 'builtin:zhipuai',
  zhipu: 'builtin:zhipuai',
  'zhipu-glm-4': 'builtin:zhipuai',
  moonshot: 'builtin:moonshot',
  kimi: 'builtin:moonshot',
  'moonshot-kimi': 'builtin:moonshot',
  doubao: 'builtin:doubao',
  'doubao-pro': 'builtin:doubao',
  openai: 'builtin:openai',
  'openai-compatible': 'builtin:openai-compatible',
  openai_compatible: 'builtin:openai-compatible',
}

function generateId(prefix: string) {
  return `${prefix}_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`
}

function normalizeText(value: string | undefined) {
  return value?.trim() || ''
}

function normalizeTextArray(values?: string[]) {
  return (values || []).map((item) => item.trim()).filter(Boolean)
}

function normalizeModelPayload(payload: Partial<ModelConfigItem>): Partial<ModelConfigItem> {
  return {
    name: normalizeText(payload.name),
    provider: normalizeText(payload.provider),
    model: normalizeText(payload.model),
    baseUrl: normalizeText(payload.baseUrl),
    apiKey: normalizeText(payload.apiKey),
    notes: normalizeText(payload.notes),
    setupHint: normalizeText(payload.setupHint),
    recommendedFor: normalizeTextArray(payload.recommendedFor),
    capabilities: normalizeTextArray(payload.capabilities),
  }
}

function getBuiltinModelId(provider: string) {
  return `builtin:${normalizeText(provider)}`
}

function normalizeBuiltinModelId(id?: string) {
  if (!id) {
    return ''
  }
  if (id.startsWith('builtin:')) {
    return id
  }
  return LEGACY_BUILTIN_MODEL_ID_MAP[id] || id
}

function normalizeBuiltinOverrideMap(input?: Record<string, Partial<ModelConfigItem>>) {
  const next: Record<string, Partial<ModelConfigItem>> = {}
  Object.entries(input || {}).forEach(([rawId, value]) => {
    const normalizedId = normalizeBuiltinModelId(rawId)
    if (!normalizedId.startsWith('builtin:')) {
      return
    }
    const normalizedValue = normalizeModelPayload(value)
    if (normalizedId === 'builtin:doubao') {
      if (normalizedValue.baseUrl === LEGACY_DOUBAO_BASE_URL) {
        normalizedValue.baseUrl = CURRENT_DOUBAO_BASE_URL
      }
      if (normalizedValue.model === LEGACY_DOUBAO_MODEL) {
        normalizedValue.model = CURRENT_DOUBAO_MODEL
      }
    }
    next[normalizedId] = {
      ...(next[normalizedId] || {}),
      ...normalizedValue,
    }
  })
  return next
}

function buildBuiltinModel(item: ProviderCatalogItem): ModelConfigItem {
  return {
    id: getBuiltinModelId(item.provider),
    name: normalizeText(item.label) || normalizeText(item.provider),
    provider: normalizeText(item.provider),
    model: normalizeText(item.current_model || item.default_model),
    baseUrl: normalizeText(item.current_base_url || item.default_base_url),
    apiKey: '',
    notes: normalizeText(item.description),
    setupHint: BUILTIN_MODEL_SETUP_HINT,
    recommendedFor: [],
    capabilities: [],
    builtin: true,
    serverConfigured: Boolean(item.configured),
  }
}

export const useWorkspaceSettingsStore = defineStore('workspace-settings', () => {
  const providerCatalog = ref<ProviderCatalogItem[]>([])
  const loadingBuiltinModels = ref(false)
  const builtinModelsLoaded = ref(false)
  const builtinModelsError = ref('')
  const builtinModelOverrides = ref<Record<string, Partial<ModelConfigItem>>>({})
  const customModels = ref<ModelConfigItem[]>([])
  const customDocumentTemplates = ref<DocumentTemplateItem[]>([])
  const defaultModelId = ref('')
  const defaultDocumentTemplateId = ref(builtinDocumentTemplates[0].id)
  let builtinModelLoadTask: Promise<void> | null = null

  const builtinModels = computed(() =>
    providerCatalog.value.map((item) => mergeBuiltinModel(buildBuiltinModel(item))),
  )

  const allModels = computed(() => [...builtinModels.value, ...customModels.value])

  function mergeBuiltinModel(item: ModelConfigItem): ModelConfigItem {
    const override = builtinModelOverrides.value[item.id] || {}
    return {
      ...item,
      ...override,
      baseUrl: normalizeText(override.baseUrl ?? item.baseUrl),
      apiKey: normalizeText(override.apiKey ?? item.apiKey),
      notes: normalizeText(override.notes ?? item.notes),
      setupHint: normalizeText(override.setupHint ?? item.setupHint),
      recommendedFor: normalizeTextArray(override.recommendedFor ?? item.recommendedFor),
      capabilities: normalizeTextArray(override.capabilities ?? item.capabilities),
      builtin: true,
      serverConfigured: item.serverConfigured,
    }
  }

  function getModelById(id?: string) {
    return allModels.value.find((item) => item.id === id)
  }

  function getDocumentTemplateById(id?: string) {
    return allDocumentTemplates.value.find((item) => item.id === id)
  }

  function ensureValidDefaultModelId(preferredProvider?: string) {
    const normalizedCurrent = normalizeBuiltinModelId(defaultModelId.value)
    if (normalizedCurrent !== defaultModelId.value) {
      defaultModelId.value = normalizedCurrent
    }
    if (getModelById(defaultModelId.value)) {
      return
    }

    const preferredId = preferredProvider ? getBuiltinModelId(preferredProvider) : ''
    const nextId =
      [preferredId, builtinModels.value[0]?.id, customModels.value[0]?.id].find(
        (candidate) => candidate && getModelById(candidate),
      ) || ''
    defaultModelId.value = nextId
  }

  function getStorageSnapshot(): PersistedWorkspaceSettings {
    return {
      builtinModelOverrides: builtinModelOverrides.value,
      customModels: customModels.value,
      customDocumentTemplates: customDocumentTemplates.value,
      defaultModelId: defaultModelId.value,
      defaultDocumentTemplateId: defaultDocumentTemplateId.value,
    }
  }

  function persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(getStorageSnapshot()))
  }

  function hydrate() {
    const tryParse = (key: string): PersistedWorkspaceSettings | null => {
      try {
        const raw = localStorage.getItem(key)
        return raw ? (JSON.parse(raw) as PersistedWorkspaceSettings) : null
      } catch {
        return null
      }
    }

    const parsed = tryParse(STORAGE_KEY) || tryParse(LEGACY_STORAGE_KEY)

    if (!parsed) {
      defaultModelId.value = ''
      persist()
      return
    }

    builtinModelOverrides.value = normalizeBuiltinOverrideMap(parsed.builtinModelOverrides)
    customModels.value = (parsed.customModels || []).map((item) => ({
      id: item.id || generateId('model'),
      name: normalizeText(item.name),
      provider: normalizeText(item.provider),
      model: normalizeText(item.model),
      baseUrl: normalizeText(item.baseUrl),
      apiKey: normalizeText(item.apiKey),
      notes: normalizeText(item.notes),
      setupHint: normalizeText(item.setupHint),
      recommendedFor: normalizeTextArray(item.recommendedFor),
      capabilities: normalizeTextArray(item.capabilities),
      builtin: false,
    }))
    customDocumentTemplates.value = (parsed.customDocumentTemplates || []).map((item) => ({
      id: item.id || generateId('doc_template'),
      name: normalizeText(item.name),
      category: normalizeText(item.category),
      description: normalizeText(item.description),
      outline: normalizeTextArray(item.outline),
      promptHint: normalizeText(item.promptHint),
      builtin: false,
    }))
    defaultModelId.value = normalizeBuiltinModelId(parsed.defaultModelId) || ''
    defaultDocumentTemplateId.value =
      parsed.defaultDocumentTemplateId || builtinDocumentTemplates[0].id
    ensureValidDefaultModelId()
    persist()
  }

  const allDocumentTemplates = computed(() => [
    ...builtinDocumentTemplates,
    ...customDocumentTemplates.value,
  ])

  const defaultModel = computed(
    () => getModelById(defaultModelId.value) || allModels.value[0] || EMPTY_MODEL,
  )

  const defaultDocumentTemplate = computed(
    () =>
      getDocumentTemplateById(defaultDocumentTemplateId.value) ||
      allDocumentTemplates.value[0] ||
      builtinDocumentTemplates[0],
  )

  const configuredModelCount = computed(
    () => allModels.value.filter((item) => normalizeText(item.apiKey) || item.serverConfigured).length,
  )

  const configuredBuiltinModelCount = computed(
    () =>
      allModels.value.filter(
        (item) => item.builtin && (normalizeText(item.apiKey) || item.serverConfigured),
      ).length,
  )

  function isModelConfigured(target?: string | ModelConfigItem) {
    const model = typeof target === 'string' ? getModelById(target) : target
    return Boolean(model && (normalizeText(model.apiKey) || model.serverConfigured))
  }

  function setDefaultModel(id: string) {
    if (!getModelById(id)) {
      return
    }
    defaultModelId.value = id
    persist()
  }

  function setDefaultDocumentTemplate(id: string) {
    if (!getDocumentTemplateById(id)) {
      return
    }
    defaultDocumentTemplateId.value = id
    persist()
  }

  function updateBuiltinModel(id: string, payload: Partial<ModelConfigItem>) {
    const builtinModel = builtinModels.value.find((item) => item.id === id)
    if (!builtinModel) {
      return
    }
    builtinModelOverrides.value = {
      ...builtinModelOverrides.value,
      [id]: {
        ...builtinModelOverrides.value[id],
        ...normalizeModelPayload(payload),
      },
    }
    persist()
  }

  function resetBuiltinModel(id: string) {
    const next = { ...builtinModelOverrides.value }
    delete next[id]
    builtinModelOverrides.value = next
    persist()
  }

  function addCustomModel(payload: Omit<ModelConfigItem, 'id' | 'builtin'>) {
    customModels.value.unshift({
      id: generateId('model'),
      builtin: false,
      name: normalizeText(payload.name),
      provider: normalizeText(payload.provider),
      model: normalizeText(payload.model),
      baseUrl: normalizeText(payload.baseUrl),
      apiKey: normalizeText(payload.apiKey),
      notes: normalizeText(payload.notes),
      setupHint: normalizeText(payload.setupHint),
      recommendedFor: normalizeTextArray(payload.recommendedFor),
      capabilities: normalizeTextArray(payload.capabilities),
    })
    persist()
  }

  function updateCustomModel(id: string, payload: Omit<ModelConfigItem, 'id' | 'builtin'>) {
    const index = customModels.value.findIndex((item) => item.id === id)
    if (index === -1) {
      return
    }
    customModels.value[index] = {
      id,
      builtin: false,
      name: normalizeText(payload.name),
      provider: normalizeText(payload.provider),
      model: normalizeText(payload.model),
      baseUrl: normalizeText(payload.baseUrl),
      apiKey: normalizeText(payload.apiKey),
      notes: normalizeText(payload.notes),
      setupHint: normalizeText(payload.setupHint),
      recommendedFor: normalizeTextArray(payload.recommendedFor),
      capabilities: normalizeTextArray(payload.capabilities),
    }
    persist()
  }

  function removeCustomModel(id: string) {
    customModels.value = customModels.value.filter((item) => item.id !== id)
    if (defaultModelId.value === id) {
      ensureValidDefaultModelId()
    }
    persist()
  }

  function addCustomDocumentTemplate(payload: Omit<DocumentTemplateItem, 'id' | 'builtin'>) {
    customDocumentTemplates.value.unshift({
      id: generateId('doc_template'),
      builtin: false,
      name: normalizeText(payload.name),
      category: normalizeText(payload.category),
      description: normalizeText(payload.description),
      outline: normalizeTextArray(payload.outline),
      promptHint: normalizeText(payload.promptHint),
    })
    persist()
  }

  function updateCustomDocumentTemplate(
    id: string,
    payload: Omit<DocumentTemplateItem, 'id' | 'builtin'>,
  ) {
    const index = customDocumentTemplates.value.findIndex((item) => item.id === id)
    if (index === -1) {
      return
    }
    customDocumentTemplates.value[index] = {
      id,
      builtin: false,
      name: normalizeText(payload.name),
      category: normalizeText(payload.category),
      description: normalizeText(payload.description),
      outline: normalizeTextArray(payload.outline),
      promptHint: normalizeText(payload.promptHint),
    }
    persist()
  }

  function removeCustomDocumentTemplate(id: string) {
    customDocumentTemplates.value = customDocumentTemplates.value.filter((item) => item.id !== id)
    if (defaultDocumentTemplateId.value === id) {
      defaultDocumentTemplateId.value = builtinDocumentTemplates[0].id
    }
    persist()
  }

  function toApiModelConfig(id?: string) {
    const target = getModelById(id || defaultModelId.value)
    if (!target) {
      return undefined
    }
    return {
      id: target.id,
      name: target.name,
      provider: target.provider,
      model: target.model,
      base_url: target.baseUrl,
      api_key: target.apiKey,
      notes: target.notes,
    }
  }

  async function loadBuiltinModels(force = false) {
    if (builtinModelLoadTask && !force) {
      return builtinModelLoadTask
    }

    builtinModelLoadTask = (async () => {
      loadingBuiltinModels.value = true
      builtinModelsError.value = ''

      try {
        const response = (await aiApi.getProviders()) as unknown as ProviderCatalogResponse
        providerCatalog.value = response.providers || []
        builtinModelsLoaded.value = true
        ensureValidDefaultModelId(response.default_provider)
        persist()
      } catch (error) {
        console.error('加载后端模型目录失败:', error)
        builtinModelsError.value = '后端模型目录加载失败，请检查服务状态后重试。'
        ensureValidDefaultModelId()
      } finally {
        loadingBuiltinModels.value = false
        builtinModelLoadTask = null
      }
    })()

    return builtinModelLoadTask
  }

  async function resolveModelConfig(
    payload: Partial<ModelConfigItem>,
  ): Promise<ResolveProviderResponse | null> {
    try {
      return (await aiApi.resolveProvider({
        name: normalizeText(payload.name),
        provider: normalizeText(payload.provider),
        model: normalizeText(payload.model),
        base_url: normalizeText(payload.baseUrl),
        api_key: normalizeText(payload.apiKey),
        notes: normalizeText(payload.notes),
      })) as unknown as ResolveProviderResponse
    } catch (error) {
      console.error('解析模型配置失败:', error)
      return null
    }
  }

  hydrate()

  return {
    providerCatalog,
    builtinModels,
    builtinDocumentTemplates,
    loadingBuiltinModels,
    builtinModelsLoaded,
    builtinModelsError,
    builtinModelOverrides,
    customModels,
    customDocumentTemplates,
    defaultModelId,
    defaultDocumentTemplateId,
    allModels,
    allDocumentTemplates,
    defaultModel,
    defaultDocumentTemplate,
    configuredModelCount,
    configuredBuiltinModelCount,
    getModelById,
    getDocumentTemplateById,
    isModelConfigured,
    setDefaultModel,
    setDefaultDocumentTemplate,
    updateBuiltinModel,
    resetBuiltinModel,
    addCustomModel,
    updateCustomModel,
    removeCustomModel,
    addCustomDocumentTemplate,
    updateCustomDocumentTemplate,
    removeCustomDocumentTemplate,
    toApiModelConfig,
    loadBuiltinModels,
    resolveModelConfig,
  }
})
