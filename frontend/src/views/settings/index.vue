<template>
  <div class="settings-page">
    <section class="hero-panel">
      <div class="hero-copy">
        <p class="hero-eyebrow">系统设置</p>
        <h1>把模型接入、文档模板和团队习惯一次配好</h1>
        <p class="hero-description">
          现在可以直接配置内置模型，也可以新增团队自定义模型。测试计划、测试报告、UAT 验收方案等高标准模板也集中放在这里统一维护。
        </p>
      </div>

      <div class="hero-stats">
        <article class="stat-card">
          <span>已接入模型</span>
          <strong>{{ settingsStore.configuredModelCount }}</strong>
          <small>已填写密钥的模型数量</small>
        </article>
        <article class="stat-card">
          <span>默认模型</span>
          <strong>{{ settingsStore.defaultModel.name }}</strong>
          <small>{{ settingsStore.defaultModel.provider }} / {{ settingsStore.defaultModel.model }}</small>
        </article>
        <article class="stat-card">
          <span>文档模板库</span>
          <strong>{{ settingsStore.allDocumentTemplates.length }}</strong>
          <small>含内置参考模板与自定义模板</small>
        </article>
      </div>
    </section>

    <el-alert
      v-if="settingsStore.builtinModelsError"
      type="warning"
      show-icon
      :closable="false"
      :title="settingsStore.builtinModelsError"
      description="当前页面会优先展示本地已保存的模型配置。你也可以点击“刷新目录”重新向后端获取 provider 列表。"
    />

    <el-tabs v-model="activeTab" class="settings-tabs">
      <el-tab-pane label="模型配置" name="models">
        <div class="overview-grid">
          <el-card shadow="never" class="feature-card">
            <template #header>
              <div class="card-header">
                <span>快速接入引导</span>
                <el-tag type="success" effect="plain">3 步完成</el-tag>
              </div>
            </template>

            <div class="guide-list">
              <div class="guide-item">
                <span class="guide-step">01</span>
                <div>
                  <strong>选择一个内置模型或新增自定义模型</strong>
                  <p>内置模型已经给你准备好常见厂商和模型名，不需要从零配置。</p>
                </div>
              </div>
              <div class="guide-item">
                <span class="guide-step">02</span>
                <div>
                  <strong>填写 Base URL 和 API Key</strong>
                  <p>如果你使用的是团队网关、代理服务或 OpenAI 兼容接口，也可以直接填自定义地址。</p>
                </div>
              </div>
              <div class="guide-item">
                <span class="guide-step">03</span>
                <div>
                  <strong>设为默认模型</strong>
                  <p>AI 生成工作台会优先使用默认模型，这样测试工程师打开就能直接开始工作。</p>
                </div>
              </div>
            </div>
          </el-card>

          <el-card shadow="never" class="feature-card">
            <template #header>
              <div class="card-header">
                <span>当前默认模型</span>
                <el-button type="primary" plain @click="openModelDialog(settingsStore.defaultModel)">
                  配置当前默认模型
                </el-button>
              </div>
            </template>

            <div class="default-summary">
              <div class="summary-main">
                <div>
                  <strong>{{ settingsStore.defaultModel.name }}</strong>
                  <p>{{ settingsStore.defaultModel.provider }} / {{ settingsStore.defaultModel.model }}</p>
                </div>
                <el-tag :type="settingsStore.isModelConfigured(settingsStore.defaultModel) ? 'success' : 'warning'">
                  {{ settingsStore.isModelConfigured(settingsStore.defaultModel) ? '已配置' : '待补充密钥' }}
                </el-tag>
              </div>

              <p>{{ settingsStore.defaultModel.notes }}</p>

              <div class="tag-list">
                <el-tag
                  v-for="item in settingsStore.defaultModel.recommendedFor"
                  :key="`${settingsStore.defaultModel.id}-${item}`"
                  effect="plain"
                >
                  {{ item }}
                </el-tag>
              </div>

              <div class="summary-meta">
                <span>Base URL：{{ formatBaseUrl(settingsStore.defaultModel.baseUrl) }}</span>
                <span>API Key：{{ formatApiKey(settingsStore.defaultModel) }}</span>
              </div>
            </div>
          </el-card>
        </div>

        <el-card shadow="never" class="catalog-card">
          <template #header>
            <div class="card-header">
              <div>
                <strong>模型目录</strong>
                <p class="header-subtitle">内置模型目录直接来自后端 provider 适配层，自定义模型适合团队私有网关和特殊场景。</p>
              </div>
              <div class="header-actions">
                <el-button plain :loading="settingsStore.loadingBuiltinModels" @click="refreshProviderCatalog">
                  刷新目录
                </el-button>
                <el-button type="primary" @click="openModelDialog()">新增自定义模型</el-button>
              </div>
            </div>
          </template>

          <section class="catalog-section">
            <div class="section-title">
              <strong>内置模型</strong>
              <span>这里展示的是后端统一维护的 provider 目录，前后端共享同一套模型来源。</span>
            </div>

            <div v-if="builtinModels.length" class="card-grid">
              <article v-for="model in builtinModels" :key="model.id" class="config-card">
                <div class="config-top">
                  <div>
                    <strong>{{ model.name }}</strong>
                    <p>{{ model.provider }} / {{ model.model }}</p>
                  </div>
                  <div class="status-stack">
                    <el-tag effect="plain" type="success">内置推荐</el-tag>
                    <el-tag
                      :type="settingsStore.isModelConfigured(model) ? 'success' : 'warning'"
                      effect="plain"
                    >
                      {{ settingsStore.isModelConfigured(model) ? '已配置' : '待配置' }}
                    </el-tag>
                  </div>
                </div>

                <p class="config-desc">{{ model.notes }}</p>
                <p class="config-hint">{{ model.setupHint }}</p>

                <div class="tag-list">
                  <el-tag
                    v-for="capability in model.capabilities"
                    :key="`${model.id}-${capability}`"
                    size="small"
                    effect="plain"
                  >
                    {{ capability }}
                  </el-tag>
                </div>

                <div class="summary-meta compact">
                  <span>Base URL：{{ formatBaseUrl(model.baseUrl) }}</span>
                  <span>API Key：{{ formatApiKey(model) }}</span>
                </div>

                <div class="config-actions">
                  <el-button
                    :type="settingsStore.defaultModelId === model.id ? 'success' : 'primary'"
                    plain
                    @click="settingsStore.setDefaultModel(model.id)"
                  >
                    {{ settingsStore.defaultModelId === model.id ? '当前默认' : '设为默认' }}
                  </el-button>
                  <el-button @click="openModelDialog(model)">
                    {{ settingsStore.isModelConfigured(model) ? '更新配置' : '配置接入' }}
                  </el-button>
                  <el-button v-if="hasBuiltinOverride(model.id)" plain @click="handleResetBuiltinModel(model.id)">
                    恢复预设
                  </el-button>
                </div>
              </article>
            </div>

            <el-empty
              v-else-if="!settingsStore.loadingBuiltinModels"
              description="后端暂未返回可用的内置模型目录。"
            />
          </section>

          <section class="catalog-section">
            <div class="section-title">
              <strong>自定义模型</strong>
              <span>适合 OpenAI 兼容网关、私有化部署模型或团队统一代理服务。</span>
            </div>

            <div v-if="customModels.length" class="card-grid">
              <article v-for="model in customModels" :key="model.id" class="config-card">
                <div class="config-top">
                  <div>
                    <strong>{{ model.name }}</strong>
                    <p>{{ model.provider }} / {{ model.model }}</p>
                  </div>
                  <div class="status-stack">
                    <el-tag effect="plain" type="info">自定义</el-tag>
                    <el-tag
                      :type="settingsStore.isModelConfigured(model) ? 'success' : 'warning'"
                      effect="plain"
                    >
                      {{ settingsStore.isModelConfigured(model) ? '已配置' : '待补充密钥' }}
                    </el-tag>
                  </div>
                </div>

                <p class="config-desc">{{ model.notes || '建议记录模型适用场景、速率限制和团队说明。' }}</p>

                <div v-if="model.recommendedFor.length" class="tag-list">
                  <el-tag
                    v-for="item in model.recommendedFor"
                    :key="`${model.id}-${item}`"
                    size="small"
                    effect="plain"
                  >
                    {{ item }}
                  </el-tag>
                </div>

                <div class="summary-meta compact">
                  <span>Base URL：{{ formatBaseUrl(model.baseUrl) }}</span>
                  <span>API Key：{{ formatApiKey(model) }}</span>
                </div>

                <div class="config-actions">
                  <el-button
                    :type="settingsStore.defaultModelId === model.id ? 'success' : 'primary'"
                    plain
                    @click="settingsStore.setDefaultModel(model.id)"
                  >
                    {{ settingsStore.defaultModelId === model.id ? '当前默认' : '设为默认' }}
                  </el-button>
                  <el-button @click="openModelDialog(model)">编辑</el-button>
                  <el-popconfirm title="确定删除这个自定义模型吗？" @confirm="settingsStore.removeCustomModel(model.id)">
                    <template #reference>
                      <el-button type="danger" plain>删除</el-button>
                    </template>
                  </el-popconfirm>
                </div>
              </article>
            </div>

            <el-empty
              v-else
              description="还没有自定义模型。你可以接入团队专用网关、私有部署模型或其他 OpenAI 兼容接口。"
            />
          </section>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="文档模板" name="documents">
        <div class="overview-grid">
          <el-card shadow="never" class="feature-card">
            <template #header>
              <div class="card-header">
                <span>默认文档模板</span>
                <el-select
                  v-model="settingsStore.defaultDocumentTemplateId"
                  style="width: 260px"
                  @change="settingsStore.setDefaultDocumentTemplate"
                >
                  <el-option
                    v-for="template in settingsStore.allDocumentTemplates"
                    :key="template.id"
                    :label="`${template.name} (${template.category})`"
                    :value="template.id"
                  />
                </el-select>
              </div>
            </template>

            <div class="default-summary">
              <div class="summary-main">
                <div>
                  <strong>{{ settingsStore.defaultDocumentTemplate.name }}</strong>
                  <p>{{ settingsStore.defaultDocumentTemplate.category }}</p>
                </div>
                <el-tag type="success" effect="plain">默认模板</el-tag>
              </div>

              <p>{{ settingsStore.defaultDocumentTemplate.description }}</p>

              <div class="tag-list">
                <el-tag
                  v-for="item in settingsStore.defaultDocumentTemplate.outline"
                  :key="`${settingsStore.defaultDocumentTemplate.id}-${item}`"
                  effect="plain"
                >
                  {{ item }}
                </el-tag>
              </div>

              <p class="config-hint">建议：{{ settingsStore.defaultDocumentTemplate.promptHint }}</p>
            </div>
          </el-card>

          <el-card shadow="never" class="feature-card">
            <template #header>
              <div class="card-header">
                <span>模板使用建议</span>
                <el-button type="primary" plain @click="openDocumentDialog()">新增自定义模板</el-button>
              </div>
            </template>

            <div class="guide-list">
              <div class="guide-item">
                <span class="guide-step">A</span>
                <div>
                  <strong>先用内置高标准模板起草</strong>
                  <p>内置模板适合快速产出规范结构，避免从空白文档开始。</p>
                </div>
              </div>
              <div class="guide-item">
                <span class="guide-step">B</span>
                <div>
                  <strong>把团队要求沉淀为自定义模板</strong>
                  <p>每个章节单独一行，测试工程师就能稳定复用同一套交付标准。</p>
                </div>
              </div>
              <div class="guide-item">
                <span class="guide-step">C</span>
                <div>
                  <strong>把最常用模板设为默认</strong>
                  <p>AI 生成工作台会自动带出默认模板，减少重复选择。</p>
                </div>
              </div>
            </div>
          </el-card>
        </div>

        <el-card shadow="never" class="catalog-card">
          <template #header>
            <div class="card-header">
              <div>
                <strong>文档模板中心</strong>
                <p class="header-subtitle">这里集中维护参考模板、自定义模板和适用建议，方便测试工程师稳定产出交付文档。</p>
              </div>
              <el-button type="primary" @click="openDocumentDialog()">新增自定义模板</el-button>
            </div>
          </template>

          <div class="card-grid">
            <article v-for="template in settingsStore.allDocumentTemplates" :key="template.id" class="config-card">
              <div class="config-top">
                <div>
                  <strong>{{ template.name }}</strong>
                  <p>{{ template.category }}</p>
                </div>
                <div class="status-stack">
                  <el-tag :type="template.builtin ? 'success' : 'info'" effect="plain">
                    {{ template.builtin ? '参考模板' : '自定义模板' }}
                  </el-tag>
                  <el-tag
                    v-if="settingsStore.defaultDocumentTemplateId === template.id"
                    type="success"
                    effect="plain"
                  >
                    当前默认
                  </el-tag>
                </div>
              </div>

              <p class="config-desc">{{ template.description }}</p>

              <div class="tag-list">
                <el-tag
                  v-for="section in template.outline"
                  :key="`${template.id}-${section}`"
                  size="small"
                  effect="plain"
                >
                  {{ section }}
                </el-tag>
              </div>

              <p class="config-hint">建议：{{ template.promptHint }}</p>

              <div class="config-actions">
                <el-button
                  :type="settingsStore.defaultDocumentTemplateId === template.id ? 'success' : 'primary'"
                  plain
                  @click="settingsStore.setDefaultDocumentTemplate(template.id)"
                >
                  {{ settingsStore.defaultDocumentTemplateId === template.id ? '当前默认' : '设为默认' }}
                </el-button>
                <el-button v-if="!template.builtin" @click="openDocumentDialog(template)">编辑</el-button>
                <el-popconfirm
                  v-if="!template.builtin"
                  title="确定删除这个自定义文档模板吗？"
                  @confirm="settingsStore.removeCustomDocumentTemplate(template.id)"
                >
                  <template #reference>
                    <el-button type="danger" plain>删除</el-button>
                  </template>
                </el-popconfirm>
              </div>
            </article>
          </div>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="modelDialogVisible" :title="modelDialogTitle" width="680px">
      <el-form ref="modelFormRef" :model="modelForm" :rules="modelRules" label-position="top">
        <div class="preset-panel">
          <span class="preset-label">常用接入预设</span>
          <div class="preset-list">
            <button
              v-for="preset in providerPresets"
              :key="preset.label"
              class="preset-pill"
              type="button"
              @click="applyProviderPreset(preset)"
            >
              {{ preset.label }}
            </button>
          </div>
          <p class="preset-hint">{{ providerHint }}</p>
        </div>

        <el-row :gutter="12">
          <el-col :xs="24" :md="12">
            <el-form-item label="显示名称" prop="name">
              <el-input v-model="modelForm.name" placeholder="例如：团队统一网关 / 测试文档专用模型" />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :md="12">
            <el-form-item label="提供商标识" prop="provider">
              <el-input v-model="modelForm.provider" placeholder="例如：dashscope、deepseek、openai-compatible" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="12">
          <el-col :xs="24" :md="12">
            <el-form-item label="模型名称" prop="model">
              <el-input v-model="modelForm.model" placeholder="例如：qwen-max、deepseek-chat、gpt-4.1-mini" />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :md="12">
            <el-form-item label="Base URL">
              <el-input v-model="modelForm.baseUrl" placeholder="例如：https://api.example.com/v1" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="API Key">
          <el-input
            v-model="modelForm.apiKey"
            type="password"
            show-password
            placeholder="填写模型访问密钥，留空则仍显示为未配置"
          />
        </el-form-item>

        <el-form-item label="适用场景">
          <el-input
            v-model="modelForm.recommendedForText"
            placeholder="用顿号、逗号或换行分隔，例如：测试计划、测试报告、复杂分析"
          />
        </el-form-item>

        <el-form-item label="能力标签">
          <el-input
            v-model="modelForm.capabilitiesText"
            placeholder="例如：长文档、推理、中文表达、批量生成"
          />
        </el-form-item>

        <el-form-item label="接入提示">
          <el-input
            v-model="modelForm.setupHint"
            type="textarea"
            :rows="2"
            placeholder="给团队成员看的配置说明，例如密钥来源、网关要求或适用建议"
          />
        </el-form-item>

        <el-form-item label="备注">
          <el-input
            v-model="modelForm.notes"
            type="textarea"
            :rows="3"
            placeholder="记录模型特点、限制、费用说明或建议用途"
          />
        </el-form-item>

        <el-alert
          v-if="testConnectionState"
          :type="testConnectionState.type"
          :closable="false"
          :title="testConnectionState.title"
          :description="testConnectionState.description"
          class="test-connection-alert"
        />
      </el-form>

      <template #footer>
        <el-button @click="modelDialogVisible = false">取消</el-button>
        <el-button :loading="testingConnection" @click="handleTestConnection">测试连接</el-button>
        <el-button type="primary" @click="handleSaveModel">保存配置</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="documentDialogVisible" :title="documentDialogTitle" width="680px">
      <el-form ref="documentFormRef" :model="documentForm" :rules="documentRules" label-position="top">
        <el-row :gutter="12">
          <el-col :xs="24" :md="12">
            <el-form-item label="模板名称" prop="name">
              <el-input v-model="documentForm.name" placeholder="例如：上线验收报告" />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :md="12">
            <el-form-item label="模板分类" prop="category">
              <el-input v-model="documentForm.category" placeholder="例如：结果文档 / 规划文档 / 执行文档" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="模板描述" prop="description">
          <el-input
            v-model="documentForm.description"
            type="textarea"
            :rows="2"
            placeholder="说明这个模板适合什么阶段、要解决什么问题"
          />
        </el-form-item>

        <el-form-item label="章节大纲" prop="outlineText">
          <el-input
            v-model="documentForm.outlineText"
            type="textarea"
            :rows="6"
            placeholder="每行一个章节，例如：&#10;文档目的&#10;测试范围&#10;风险与建议"
          />
        </el-form-item>

        <el-form-item label="使用建议">
          <el-input
            v-model="documentForm.promptHint"
            type="textarea"
            :rows="3"
            placeholder="告诉测试工程师这个模板适合什么时候用、需要补充什么信息"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="documentDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveDocumentTemplate">保存模板</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { aiApi, type TestProviderResponse } from '@/api/ai'
import {
  useWorkspaceSettingsStore,
  type DocumentTemplateItem,
  type ModelConfigItem,
} from '@/stores/workspaceSettings'
import { getHttpErrorMessage } from '@/utils/error-handler'

type ModelDialogMode = 'builtin' | 'custom'

const settingsStore = useWorkspaceSettingsStore()

const activeTab = ref('models')
const modelDialogVisible = ref(false)
const documentDialogVisible = ref(false)
const editingModelId = ref('')
const editingModelMode = ref<ModelDialogMode>('custom')
const editingDocumentId = ref('')
const modelFormRef = ref<FormInstance>()
const documentFormRef = ref<FormInstance>()
const testingConnection = ref(false)
const testConnectionState = ref<{
  type: 'success' | 'error' | 'warning'
  title: string
  description: string
} | null>(null)

const modelForm = reactive({
  name: '',
  provider: '',
  model: '',
  baseUrl: '',
  apiKey: '',
  notes: '',
  setupHint: '',
  recommendedForText: '',
  capabilitiesText: '',
})

const documentForm = reactive({
  name: '',
  category: '',
  description: '',
  outlineText: '',
  promptHint: '',
})

const modelRules: FormRules = {
  name: [{ required: true, message: '请输入模型显示名称', trigger: 'blur' }],
  provider: [{ required: true, message: '请输入提供商标识', trigger: 'blur' }],
  model: [{ required: true, message: '请输入模型名称', trigger: 'blur' }],
}

const documentRules: FormRules = {
  name: [{ required: true, message: '请输入模板名称', trigger: 'blur' }],
  category: [{ required: true, message: '请输入模板分类', trigger: 'blur' }],
  description: [{ required: true, message: '请输入模板描述', trigger: 'blur' }],
  outlineText: [{ required: true, message: '请至少填写一个章节', trigger: 'blur' }],
}

const builtinModels = computed(() => settingsStore.builtinModels)
const customModels = computed(() => settingsStore.allModels.filter((item) => !item.builtin))
const providerPresets = computed(() =>
  settingsStore.providerCatalog.map((item) => ({
    label: item.label,
    provider: item.provider,
    baseUrl: item.current_base_url || item.default_base_url,
    model: item.current_model || item.default_model,
    description: item.description,
  })),
)

const modelDialogTitle = computed(() => {
  if (editingModelMode.value === 'builtin') {
    return '配置内置模型'
  }
  return editingModelId.value ? '编辑自定义模型' : '新增自定义模型'
})

const documentDialogTitle = computed(() =>
  editingDocumentId.value ? '编辑自定义文档模板' : '新增自定义文档模板',
)

const providerHint = computed(() => {
  const matchedPreset = providerPresets.value.find((item) => item.provider === modelForm.provider)
  if (matchedPreset) {
    return matchedPreset.description
  }
  return '可直接使用后端返回的 provider 目录，也可以按团队网关要求补充自定义配置。'
})

function splitTagText(value: string) {
  return value
    .split(/[\n,，、]+/)
    .map((item) => item.trim())
    .filter(Boolean)
}

function formatBaseUrl(value: string) {
  return value?.trim() || '未填写'
}

function formatApiKey(model: ModelConfigItem) {
  const text = model.apiKey?.trim()
  if (!text) {
    return model.serverConfigured ? '由后端环境提供' : '未填写'
  }
  if (text.length <= 8) {
    return `${text.slice(0, 2)}***${text.slice(-1)}`
  }
  return `${text.slice(0, 4)}********${text.slice(-4)}`
}

function hasBuiltinOverride(id: string) {
  return Boolean(settingsStore.builtinModelOverrides[id])
}

function resetModelForm() {
  editingModelId.value = ''
  editingModelMode.value = 'custom'
  modelForm.name = ''
  modelForm.provider = ''
  modelForm.model = ''
  modelForm.baseUrl = ''
  modelForm.apiKey = ''
  modelForm.notes = ''
  modelForm.setupHint = ''
  modelForm.recommendedForText = ''
  modelForm.capabilitiesText = ''
  testConnectionState.value = null
}

function resetDocumentForm() {
  editingDocumentId.value = ''
  documentForm.name = ''
  documentForm.category = ''
  documentForm.description = ''
  documentForm.outlineText = ''
  documentForm.promptHint = ''
}

function applyProviderPreset(preset: (typeof providerPresets.value)[number]) {
  modelForm.provider = preset.provider
  modelForm.baseUrl = preset.baseUrl
  if (!modelForm.model.trim() || modelForm.model === 'gpt-4.1-mini') {
    modelForm.model = preset.model
  }
}

async function refreshProviderCatalog() {
  await settingsStore.loadBuiltinModels(true)
}

async function buildResolvedModelPayload() {
  await modelFormRef.value?.validate()

  const payload = {
    name: modelForm.name.trim(),
    provider: modelForm.provider.trim(),
    model: modelForm.model.trim(),
    baseUrl: modelForm.baseUrl.trim(),
    apiKey: modelForm.apiKey.trim(),
    notes: modelForm.notes.trim(),
    setupHint: modelForm.setupHint.trim(),
    recommendedFor: splitTagText(modelForm.recommendedForText),
    capabilities: splitTagText(modelForm.capabilitiesText),
  }

  const resolved = await settingsStore.resolveModelConfig(payload)
  if (resolved) {
    payload.provider = resolved.provider || payload.provider
    payload.model = resolved.model || payload.model
    payload.baseUrl = resolved.base_url || payload.baseUrl
    if (!payload.name) {
      payload.name = resolved.provider_label || payload.provider
    }
    if (!payload.notes) {
      payload.notes = resolved.description || payload.notes
    }
  }

  return payload
}

function openModelDialog(model?: ModelConfigItem) {
  resetModelForm()

  if (model) {
    editingModelId.value = model.id
    editingModelMode.value = model.builtin ? 'builtin' : 'custom'
    modelForm.name = model.name
    modelForm.provider = model.provider
    modelForm.model = model.model
    modelForm.baseUrl = model.baseUrl
    modelForm.apiKey = model.apiKey
    modelForm.notes = model.notes
    modelForm.setupHint = model.setupHint
    modelForm.recommendedForText = model.recommendedFor.join('、')
    modelForm.capabilitiesText = model.capabilities.join('、')
  }

  modelDialogVisible.value = true
}

function openDocumentDialog(template?: DocumentTemplateItem) {
  resetDocumentForm()

  if (template) {
    editingDocumentId.value = template.id
    documentForm.name = template.name
    documentForm.category = template.category
    documentForm.description = template.description
    documentForm.outlineText = template.outline.join('\n')
    documentForm.promptHint = template.promptHint
  }

  documentDialogVisible.value = true
}

function handleResetBuiltinModel(id: string) {
  settingsStore.resetBuiltinModel(id)
  ElMessage.success('已恢复为内置预设')
}

async function handleSaveModel() {
  const payload = await buildResolvedModelPayload()

  if (editingModelMode.value === 'builtin' && editingModelId.value) {
    settingsStore.updateBuiltinModel(editingModelId.value, payload)
    ElMessage.success('内置模型配置已更新')
  } else if (editingModelId.value) {
    settingsStore.updateCustomModel(editingModelId.value, payload)
    ElMessage.success('自定义模型已更新')
  } else {
    settingsStore.addCustomModel(payload)
    ElMessage.success('自定义模型已添加')
  }

  modelDialogVisible.value = false
}

async function handleTestConnection() {
  testingConnection.value = true
  testConnectionState.value = null

  try {
    const payload = await buildResolvedModelPayload()
    const response = (await aiApi.testProvider({
      name: payload.name,
      provider: payload.provider,
      model: payload.model,
      base_url: payload.baseUrl,
      api_key: payload.apiKey,
      notes: payload.notes,
    })) as unknown as TestProviderResponse

    testConnectionState.value = {
      type: 'success',
      title: response.message,
      description: `模型：${response.model_used}；耗时：${response.elapsed_ms} ms；返回：${response.response_preview}`,
    }
    ElMessage.success(response.message)
  } catch (error) {
    const message = getHttpErrorMessage(error)
    testConnectionState.value = {
      type: 'error',
      title: '连接测试失败',
      description: message,
    }
    ElMessage.error(message)
  } finally {
    testingConnection.value = false
  }
}

async function handleSaveDocumentTemplate() {
  await documentFormRef.value?.validate()

  const payload = {
    name: documentForm.name.trim(),
    category: documentForm.category.trim(),
    description: documentForm.description.trim(),
    outline: documentForm.outlineText
      .split('\n')
      .map((item) => item.trim())
      .filter(Boolean),
    promptHint: documentForm.promptHint.trim(),
  }

  if (editingDocumentId.value) {
    settingsStore.updateCustomDocumentTemplate(editingDocumentId.value, payload)
    ElMessage.success('文档模板已更新')
  } else {
    settingsStore.addCustomDocumentTemplate(payload)
    ElMessage.success('自定义文档模板已添加')
  }

  documentDialogVisible.value = false
}

onMounted(() => {
  settingsStore.loadBuiltinModels()
})
</script>

<style scoped>
.settings-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.hero-panel {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(320px, 1fr);
  gap: 18px;
  padding: 24px;
  border-radius: 24px;
  background:
    radial-gradient(circle at top left, rgba(57, 181, 74, 0.16), transparent 32%),
    radial-gradient(circle at top right, rgba(64, 158, 255, 0.18), transparent 28%),
    linear-gradient(135deg, #fffdf7 0%, #f4f8ff 48%, #f8fbf8 100%);
  border: 1px solid rgba(148, 163, 184, 0.22);
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.06);
}

.hero-eyebrow {
  margin: 0 0 8px;
  font-size: 13px;
  font-weight: 700;
  color: #15803d;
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
  font-size: 15px;
  color: #475569;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.stat-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-height: 132px;
  padding: 16px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid rgba(148, 163, 184, 0.2);
}

.stat-card span,
.header-subtitle,
.config-desc,
.config-hint,
.summary-meta,
.default-summary p,
.guide-item p {
  color: #64748b;
}

.stat-card strong {
  font-size: 24px;
  line-height: 1.2;
  color: #0f172a;
}

.settings-tabs {
  width: 100%;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 16px;
}

.feature-card,
.catalog-card {
  border-radius: 22px;
  border: 1px solid rgba(148, 163, 184, 0.16);
}

.card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.header-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.guide-list,
.default-summary,
.tag-list,
.config-actions,
.status-stack {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.guide-list,
.default-summary {
  flex-direction: column;
}

.guide-item {
  display: grid;
  grid-template-columns: 46px minmax(0, 1fr);
  gap: 12px;
  align-items: flex-start;
  padding: 14px;
  border-radius: 16px;
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
  border: 1px solid rgba(148, 163, 184, 0.14);
}

.guide-step {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  height: 46px;
  border-radius: 14px;
  background: linear-gradient(135deg, #d9f99d 0%, #bfdbfe 100%);
  font-weight: 700;
  color: #1e293b;
}

.guide-item strong,
.summary-main strong,
.config-top strong {
  color: #0f172a;
}

.guide-item p,
.summary-main p,
.config-top p,
.config-desc,
.config-hint,
.header-subtitle {
  margin: 6px 0 0;
  line-height: 1.7;
}

.summary-main,
.config-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.summary-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 13px;
}

.summary-meta.compact {
  padding-top: 4px;
  border-top: 1px dashed rgba(148, 163, 184, 0.28);
}

.catalog-section + .catalog-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px dashed rgba(148, 163, 184, 0.28);
}

.section-title {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 14px;
}

.section-title span {
  color: #64748b;
  font-size: 14px;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 14px;
}

.config-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 280px;
  padding: 18px;
  border-radius: 20px;
  background:
    radial-gradient(circle at top right, rgba(59, 130, 246, 0.08), transparent 28%),
    linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
  border: 1px solid rgba(148, 163, 184, 0.16);
}

.status-stack {
  justify-content: flex-end;
}

.preset-panel {
  margin-bottom: 16px;
  padding: 14px;
  border-radius: 16px;
  background: #f8fafc;
  border: 1px solid rgba(148, 163, 184, 0.14);
}

.preset-label {
  display: block;
  margin-bottom: 10px;
  font-size: 13px;
  font-weight: 600;
  color: #334155;
}

.preset-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.preset-pill {
  padding: 8px 12px;
  border: 1px solid rgba(148, 163, 184, 0.26);
  border-radius: 999px;
  background: white;
  color: #0f172a;
  cursor: pointer;
  transition: all 0.2s ease;
}

.preset-pill:hover {
  border-color: #60a5fa;
  color: #2563eb;
}

.preset-hint {
  margin: 10px 0 0;
  line-height: 1.7;
  color: #64748b;
}

.test-connection-alert {
  margin-top: 8px;
}

@media (max-width: 1200px) {
  .hero-panel,
  .overview-grid {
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

  .hero-stats,
  .card-grid {
    grid-template-columns: 1fr;
  }

  .card-header,
  .summary-main,
  .config-top {
    flex-direction: column;
  }
}
</style>
