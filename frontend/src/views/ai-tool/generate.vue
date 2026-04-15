<template>
  <div class="generate-page">
    <section class="hero-panel">
      <div class="hero-copy">
        <p class="hero-eyebrow">AI 生成工作台</p>
        <h1>面向测试工程师的用例与文档工作台</h1>
        <p class="hero-description">
          先选参考资料，再选任务和模板，最后补充你的要求。生成结果会直接进入可继续编辑的工作区，适合写测试计划、测试报告、验收文档和测试用例草稿。
        </p>
      </div>

      <div class="hero-side">
        <div class="hero-metric">
          <span>当前模型</span>
          <strong>{{ currentModel?.name || '未选择' }}</strong>
          <small>{{ currentModel?.provider || '请先配置模型' }}</small>
        </div>
        <div class="hero-metric">
          <span>已选资料</span>
          <strong>{{ selectedDocIds.length }}</strong>
          <small>从知识库中选择参考文档</small>
        </div>
        <div class="hero-metric">
          <span>文档模板</span>
          <strong>{{ settingsStore.allDocumentTemplates.length }}</strong>
          <small>支持内置参考模板和自定义模板</small>
        </div>
      </div>
    </section>

    <el-alert
      v-if="currentModel && !settingsStore.isModelConfigured(currentModel)"
      type="warning"
      show-icon
      :closable="false"
      title="当前模型还没有填写 API Key"
      description="你仍然可以先体验生成流程；如果要正式接入团队模型，请先到系统设置里补充 Base URL 和 API Key。"
    />

    <el-alert
      v-if="settingsStore.builtinModelsError"
      type="warning"
      show-icon
      :closable="false"
      :title="settingsStore.builtinModelsError"
      description="工作台会继续使用本地已保存的模型配置；如果需要刷新后端目录，请前往系统设置。"
    />

    <el-row :gutter="18" class="workspace-grid">
      <el-col :xs="24" :xl="16">
        <el-card shadow="never" class="workspace-card">
          <template #header>
            <div class="card-header">
              <div>
                <strong>生成配置</strong>
                <p>按照步骤完成设置，生成结果会直接出现在下方工作区。</p>
              </div>
              <el-button plain @click="goToSettings">配置模型与模板</el-button>
            </div>
          </template>

          <div class="step-section">
            <div class="section-heading">
              <span class="section-step">步骤 1</span>
              <div>
                <strong>选择任务类型</strong>
                <p>不同任务会带出不同模板和结果形态。</p>
              </div>
            </div>

            <el-radio-group v-model="generateType" class="type-selector">
              <el-radio-button label="testcases">测试用例</el-radio-button>
              <el-radio-button label="plan">测试计划</el-radio-button>
              <el-radio-button label="document">测试文档</el-radio-button>
            </el-radio-group>
          </div>

          <div class="step-section">
            <div class="section-heading">
              <span class="section-step">步骤 2</span>
              <div>
                <strong>选择模型</strong>
                <p>优先使用已配置密钥的模型。默认模型会自动带出，你也可以临时切换。</p>
              </div>
            </div>

            <el-form label-position="top">
              <el-form-item label="使用模型">
                <el-select
                  v-model="selectedModelId"
                  :loading="settingsStore.loadingBuiltinModels"
                  style="width: 100%"
                >
                  <el-option
                    v-for="model in settingsStore.allModels"
                    :key="model.id"
                    :label="`${model.name} (${model.provider})`"
                    :value="model.id"
                  />
                </el-select>
              </el-form-item>
            </el-form>

            <div v-if="currentModel" class="inline-summary">
              <div>
                <strong>{{ currentModel.name }}</strong>
                <p>{{ currentModel.notes }}</p>
              </div>
              <div class="tag-list">
                <el-tag
                  v-for="item in currentModel.capabilities"
                  :key="`${currentModel.id}-${item}`"
                  size="small"
                  effect="plain"
                >
                  {{ item }}
                </el-tag>
              </div>
            </div>
          </div>

          <div class="step-section">
            <div class="section-heading">
              <span class="section-step">步骤 3</span>
              <div>
                <strong>选择参考资料</strong>
                <p>从知识库选择一个或多个文档，生成结果会优先参考这些资料。</p>
              </div>
            </div>

            <el-form label-position="top">
              <el-form-item label="参考文档">
                <el-select
                  v-model="selectedDocIds"
                  multiple
                  filterable
                  clearable
                  placeholder="请选择一个或多个已索引文档"
                  style="width: 100%"
                >
                  <el-option
                    v-for="doc in knowledgeDocs"
                    :key="doc.file_id"
                    :label="`${doc.filename}（${doc.chunks_count} 个片段）`"
                    :value="doc.file_id"
                  />
                </el-select>
              </el-form-item>
            </el-form>

            <div v-if="selectedDocs.length" class="selection-list">
              <span
                v-for="doc in selectedDocs"
                :key="doc.file_id"
                class="selection-chip"
              >
                {{ doc.filename }}
              </span>
            </div>
          </div>

          <div class="step-section">
            <div class="section-heading">
              <span class="section-step">步骤 4</span>
              <div>
                <strong>选择模板与生成要求</strong>
                <p>模板决定章节结构，补充说明决定输出重点和口吻。</p>
              </div>
            </div>

            <el-form label-position="top">
              <el-form-item v-if="generateType === 'testcases'" label="用例模板">
                <el-select
                  v-model="selectedTemplateId"
                  filterable
                  clearable
                  placeholder="请选择测试用例模板"
                  style="width: 100%"
                >
                  <el-option
                    v-for="template in templates"
                    :key="template.id"
                    :label="template.name"
                    :value="template.id"
                  />
                </el-select>
              </el-form-item>

              <el-form-item v-if="generateType === 'testcases'" label="生成数量">
                <el-slider v-model="generateCount" :min="1" :max="30" :step="1" show-input />
              </el-form-item>

              <el-form-item v-if="generateType === 'document'" label="文档模板">
                <el-select v-model="selectedDocumentTemplateId" style="width: 100%">
                  <el-option
                    v-for="template in settingsStore.allDocumentTemplates"
                    :key="template.id"
                    :label="`${template.name} (${template.category})`"
                    :value="template.id"
                  />
                </el-select>
              </el-form-item>

              <el-form-item label="补充说明">
                <el-input
                  v-model="customPrompt"
                  type="textarea"
                  :rows="6"
                  placeholder="补充业务背景、关键风险、覆盖重点、输出格式、受众对象或语言风格要求"
                />
              </el-form-item>
            </el-form>

            <div class="prompt-preset-row">
              <span class="subtle-label">常用提示</span>
              <div class="tag-list">
                <el-tag
                  v-for="preset in activePromptPresets"
                  :key="preset"
                  class="clickable-tag"
                  effect="plain"
                  @click="appendPrompt(preset)"
                >
                  {{ preset }}
                </el-tag>
              </div>
            </div>

            <div class="actions">
              <el-button type="primary" :loading="aiStore.generating" :disabled="!canGenerate" @click="handleGenerate">
                开始生成
              </el-button>
              <el-button @click="resetInputs">重置输入</el-button>
              <el-button @click="clearWorkspace">清空结果</el-button>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :xl="8">
        <div class="sidebar-stack">
          <el-card shadow="never" class="sidebar-card">
            <template #header>
              <div class="card-header">
                <strong>当前任务摘要</strong>
              </div>
            </template>

            <div class="summary-block">
              <span class="subtle-label">任务类型</span>
              <strong>{{ currentTaskLabel }}</strong>
              <p>{{ currentTaskDescription }}</p>
            </div>

            <div class="summary-block">
              <span class="subtle-label">输入检查</span>
              <ul class="check-list">
                <li :class="{ ready: !!selectedDocIds.length }">已选择参考文档</li>
                <li :class="{ ready: generateType !== 'testcases' || !!selectedTemplateId }">已选择用例模板</li>
                <li :class="{ ready: generateType !== 'document' || !!selectedDocumentTemplateId }">已选择文档模板</li>
                <li :class="{ ready: !!selectedModelId }">已选择模型</li>
              </ul>
            </div>
          </el-card>

          <el-card shadow="never" class="sidebar-card" v-if="currentTemplateCard">
            <template #header>
              <div class="card-header">
                <strong>模板参考</strong>
              </div>
            </template>

            <div class="summary-block">
              <strong>{{ currentTemplateCard.name }}</strong>
              <p>{{ currentTemplateCard.description }}</p>
              <div class="tag-list">
                <el-tag
                  v-for="section in currentTemplateCard.outline"
                  :key="`${currentTemplateCard.id}-${section}`"
                  size="small"
                  effect="plain"
                >
                  {{ section }}
                </el-tag>
              </div>
              <p class="template-hint">建议：{{ currentTemplateCard.promptHint }}</p>
            </div>
          </el-card>

          <el-card shadow="never" class="sidebar-card">
            <template #header>
              <div class="card-header">
                <strong>模型与写作建议</strong>
              </div>
            </template>

            <div class="summary-block">
              <span class="subtle-label">当前模型</span>
              <strong>{{ currentModelLabel }}</strong>
              <p>{{ currentModel?.setupHint || '建议先在系统设置里完成模型接入。' }}</p>
            </div>

            <div class="summary-block">
              <span class="subtle-label">推荐写法</span>
              <ul class="tips-list">
                <li>先说明业务目标、测试范围和版本背景。</li>
                <li>明确高风险链路、边界场景和验收标准。</li>
                <li>如果是交付文档，补充受众对象和输出风格。</li>
              </ul>
            </div>
          </el-card>
        </div>
      </el-col>
    </el-row>

    <el-card shadow="never" class="result-card">
      <template #header>
        <div class="card-header">
          <div>
            <strong>生成结果工作区</strong>
            <p>这里支持继续编辑、复制和重置草稿，方便直接拿去整理交付文档。</p>
          </div>
          <div class="result-actions">
            <el-tag v-if="generationResult?.model_used" effect="plain" type="success">
              {{ generationResult.model_used }}
            </el-tag>
            <el-tag v-if="generationResult?.fallback_reason" effect="plain" type="warning">
              已降级处理
            </el-tag>
            <el-button v-if="showTextResult" plain @click="restoreDraft">恢复生成稿</el-button>
            <el-button v-if="showTextResult" plain @click="copyDraft">复制文稿</el-button>
          </div>
        </div>
      </template>

      <el-empty v-if="!generationResult" description="暂无生成结果" />

      <template v-else-if="generationResult.success && generateType === 'testcases'">
        <el-table :data="generationResult.test_cases || []" stripe max-height="560">
          <el-table-column
            v-for="column in resultColumns"
            :key="column"
            :prop="column"
            :label="column"
            min-width="180"
            show-overflow-tooltip
          />
        </el-table>
      </template>

      <template v-else-if="generationResult.success">
        <el-alert
          v-if="generationResult.fallback_reason"
          type="warning"
          :closable="false"
          :title="generationResult.fallback_reason"
          class="result-alert"
        />
        <el-input
          v-model="editableContent"
          type="textarea"
          :rows="24"
          resize="vertical"
          class="result-editor"
          placeholder="生成结果会显示在这里，你可以继续手动润色。"
        />
      </template>

      <el-alert
        v-else
        type="error"
        :closable="false"
        :title="generationResult.error || '生成失败'"
        class="result-alert"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { aiApi } from '@/api/ai'
import { templateApi } from '@/api/template'
import { useAiStore } from '@/stores/ai'
import { useWorkspaceSettingsStore } from '@/stores/workspaceSettings'

type GenerateType = 'testcases' | 'plan' | 'document'

const promptPresetsByType: Record<GenerateType, string[]> = {
  testcases: [
    '请补充高风险边界场景、异常流和数据校验点。',
    '请按资深测试工程师的写法输出，保证能直接进入用例评审。',
    '请突出前置条件、步骤和可验证的预期结果。',
  ],
  plan: [
    '请补充测试范围、资源安排、排期和准入准出标准。',
    '请把高风险模块、依赖项和交付物写清楚。',
    '请输出适合评审会直接讨论的测试计划结构。',
  ],
  document: [
    '请按正式交付文档风格输出，语言简洁、结构规范。',
    '请补充风险说明、关键结论和可执行建议。',
    '请结合测试工程师视角，突出验证依据和验收标准。',
  ],
}

const router = useRouter()
const aiStore = useAiStore()
const settingsStore = useWorkspaceSettingsStore()

const knowledgeDocs = ref<any[]>([])
const templates = ref<any[]>([])
const selectedDocIds = ref<string[]>([])
const generateType = ref<GenerateType>('testcases')
const selectedTemplateId = ref<number | null>(null)
const selectedModelId = ref(settingsStore.defaultModelId)
const selectedDocumentTemplateId = ref(settingsStore.defaultDocumentTemplateId)
const generateCount = ref(8)
const customPrompt = ref('')
const editableContent = ref('')

const generationResult = computed(() => aiStore.generationResult)
const selectedDocs = computed(() =>
  knowledgeDocs.value.filter((doc) => selectedDocIds.value.includes(doc.file_id)),
)
const currentModel = computed(
  () => settingsStore.getModelById(selectedModelId.value) || settingsStore.defaultModel,
)
const currentDocumentTemplate = computed(() =>
  settingsStore.getDocumentTemplateById(selectedDocumentTemplateId.value),
)
const selectedCaseTemplate = computed(() =>
  templates.value.find((item) => item.id === selectedTemplateId.value),
)
const currentTemplateCard = computed(() => {
  if (generateType.value === 'document') {
    return currentDocumentTemplate.value
  }
  if (generateType.value === 'testcases' && selectedCaseTemplate.value) {
    return {
      id: `case-template-${selectedCaseTemplate.value.id}`,
      name: selectedCaseTemplate.value.name,
      description: selectedCaseTemplate.value.description || '用于约束测试用例字段结构。',
      outline: ['字段结构', '步骤与预期', '执行说明'],
      promptHint: '建议结合业务链路、边界条件和验收标准补充要求。',
    }
  }
  return null
})
const currentModelLabel = computed(() =>
  currentModel.value ? `${currentModel.value.name} (${currentModel.value.provider})` : '未选择',
)
const currentTaskLabel = computed(() => {
  if (generateType.value === 'testcases') return '测试用例生成'
  if (generateType.value === 'plan') return '测试计划生成'
  return '测试文档生成'
})
const currentTaskDescription = computed(() => {
  if (generateType.value === 'testcases') {
    return '适合先批量生成结构化用例草稿，再进入表格编辑器继续精修。'
  }
  if (generateType.value === 'plan') {
    return '适合先快速起草测试计划，再补充范围、排期、资源和风险细节。'
  }
  return '适合生成测试报告、测试总结、UAT 验收方案等交付文档。'
})
const activePromptPresets = computed(() => promptPresetsByType[generateType.value])
const resultColumns = computed(() => {
  const firstRow = generationResult.value?.test_cases?.[0]
  return firstRow ? Object.keys(firstRow) : []
})
const canGenerate = computed(() => {
  if (!selectedDocIds.value.length) return false
  if (generateType.value === 'testcases') return !!selectedTemplateId.value
  if (generateType.value === 'document') return !!selectedDocumentTemplateId.value
  return true
})
const showTextResult = computed(
  () => !!generationResult.value?.success && generateType.value !== 'testcases',
)

watch(
  () => generationResult.value?.content,
  (value) => {
    editableContent.value = value || ''
  },
  { immediate: true },
)

watch(
  () => settingsStore.defaultModelId,
  (value) => {
    if (!selectedModelId.value || !settingsStore.getModelById(selectedModelId.value)) {
      selectedModelId.value = value
    }
  },
)

watch(
  () => settingsStore.defaultDocumentTemplateId,
  (value) => {
    if (!selectedDocumentTemplateId.value) {
      selectedDocumentTemplateId.value = value
    }
  },
)

watch(generateType, (value) => {
  if (value === 'document' && !selectedDocumentTemplateId.value) {
    selectedDocumentTemplateId.value = settingsStore.defaultDocumentTemplateId
  }
})

async function loadOptions() {
  const [, docsResponse, templateResponse] = await Promise.all([
    settingsStore.loadBuiltinModels(),
    aiApi.getKnowledgeBase(),
    templateApi.list({ page: 1, pageSize: 100 }),
  ])
  knowledgeDocs.value = (docsResponse as any).files || []
  templates.value = (templateResponse as any).items || []
  if (!selectedModelId.value || !settingsStore.getModelById(selectedModelId.value)) {
    selectedModelId.value = settingsStore.defaultModelId
  }
}

function appendPrompt(text: string) {
  customPrompt.value = customPrompt.value ? `${customPrompt.value.trim()}\n${text}` : text
}

function resetInputs() {
  selectedDocIds.value = []
  selectedTemplateId.value = null
  selectedDocumentTemplateId.value = settingsStore.defaultDocumentTemplateId
  selectedModelId.value = settingsStore.defaultModelId
  generateCount.value = 8
  customPrompt.value = ''
}

function clearWorkspace() {
  editableContent.value = ''
  aiStore.clearResult()
}

function restoreDraft() {
  editableContent.value = generationResult.value?.content || ''
}

async function copyDraft() {
  if (!editableContent.value.trim()) {
    ElMessage.warning('当前没有可复制的文稿内容')
    return
  }
  await navigator.clipboard.writeText(editableContent.value)
  ElMessage.success('文稿已复制到剪贴板')
}

function goToSettings() {
  router.push('/settings')
}

async function handleGenerate() {
  if (!canGenerate.value) return

  const llmConfig = settingsStore.toApiModelConfig(selectedModelId.value)

  if (generateType.value === 'testcases') {
    await aiStore.generateTestCases({
      document_ids: selectedDocIds.value,
      template_id: selectedTemplateId.value!,
      custom_prompt: customPrompt.value || undefined,
      count: generateCount.value,
      llm_config: llmConfig,
    })
    return
  }

  if (generateType.value === 'plan') {
    await aiStore.generateTestPlan({
      document_ids: selectedDocIds.value,
      custom_prompt: customPrompt.value || undefined,
      llm_config: llmConfig,
    })
    return
  }

  if (!currentDocumentTemplate.value) return

  await aiStore.generateDocument({
    document_ids: selectedDocIds.value,
    template_name: currentDocumentTemplate.value.name,
    template_outline: currentDocumentTemplate.value.outline,
    custom_prompt: customPrompt.value || undefined,
    llm_config: llmConfig,
  })
}

onMounted(() => {
  loadOptions()
})
</script>

<style scoped>
.generate-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.hero-panel {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(320px, 1fr);
  gap: 18px;
  padding: 24px;
  border-radius: 26px;
  background:
    radial-gradient(circle at top left, rgba(16, 185, 129, 0.14), transparent 28%),
    radial-gradient(circle at top right, rgba(59, 130, 246, 0.16), transparent 26%),
    linear-gradient(135deg, #fffcf4 0%, #f4fbff 46%, #f7fbf8 100%);
  border: 1px solid rgba(148, 163, 184, 0.2);
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.06);
}

.hero-eyebrow {
  margin: 0 0 8px;
  font-size: 13px;
  font-weight: 700;
  color: #0f766e;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.hero-copy h1 {
  margin: 0;
  font-size: 32px;
  line-height: 1.2;
  color: #0f172a;
}

.hero-description {
  margin: 14px 0 0;
  max-width: 760px;
  line-height: 1.8;
  color: #475569;
}

.hero-side {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.hero-metric,
.workspace-card,
.sidebar-card,
.result-card {
  border-radius: 22px;
}

.hero-metric {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 16px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(148, 163, 184, 0.18);
}

.hero-metric span,
.subtle-label,
.card-header p,
.section-heading p,
.inline-summary p,
.summary-block p,
.template-hint,
.tips-list,
.check-list {
  color: #64748b;
}

.hero-metric strong {
  color: #0f172a;
  font-size: 22px;
}

.workspace-grid {
  margin: 0;
}

.card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.card-header p {
  margin: 6px 0 0;
  line-height: 1.7;
}

.workspace-card,
.sidebar-card,
.result-card {
  border: 1px solid rgba(148, 163, 184, 0.16);
}

.step-section + .step-section {
  margin-top: 18px;
  padding-top: 18px;
  border-top: 1px dashed rgba(148, 163, 184, 0.26);
}

.section-heading {
  display: grid;
  grid-template-columns: 72px minmax(0, 1fr);
  gap: 14px;
  align-items: flex-start;
  margin-bottom: 14px;
}

.section-step {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 36px;
  border-radius: 999px;
  background: linear-gradient(135deg, #bbf7d0 0%, #bfdbfe 100%);
  font-size: 13px;
  font-weight: 700;
  color: #0f172a;
}

.section-heading strong,
.inline-summary strong,
.summary-block strong {
  color: #0f172a;
}

.section-heading p,
.inline-summary p,
.summary-block p,
.template-hint {
  margin: 6px 0 0;
  line-height: 1.7;
}

.type-selector {
  display: flex;
  flex-wrap: wrap;
}

.inline-summary,
.selection-list,
.tag-list,
.prompt-preset-row,
.actions,
.result-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.inline-summary,
.summary-block {
  flex-direction: column;
}

.inline-summary {
  padding: 14px;
  border-radius: 18px;
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
  border: 1px solid rgba(148, 163, 184, 0.16);
}

.selection-chip {
  display: inline-flex;
  align-items: center;
  padding: 6px 10px;
  border-radius: 999px;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 13px;
}

.clickable-tag {
  cursor: pointer;
}

.sidebar-stack {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

.summary-block + .summary-block {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px dashed rgba(148, 163, 184, 0.26);
}

.check-list,
.tips-list {
  margin: 8px 0 0;
  padding-left: 18px;
  line-height: 1.8;
}

.check-list li.ready {
  color: #15803d;
}

.result-editor :deep(textarea) {
  font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
  line-height: 1.8;
}

.result-alert {
  margin-bottom: 14px;
}

@media (max-width: 1200px) {
  .hero-panel {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .hero-panel {
    padding: 18px;
  }

  .hero-copy h1 {
    font-size: 26px;
  }

  .section-heading,
  .card-header {
    grid-template-columns: 1fr;
    flex-direction: column;
  }
}
</style>
