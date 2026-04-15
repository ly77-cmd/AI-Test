<template>
  <div class="page-container">
    <section class="page-header">
      <h1>模板中心</h1>
      <p>提供高标准参考模板，也支持团队按实际流程沉淀自定义模板。</p>
    </section>

    <el-row :gutter="16" class="overview-grid">
      <el-col :xs="24" :md="8">
        <el-card shadow="never" class="overview-card">
          <span class="overview-label">参考模板</span>
          <strong class="overview-value">{{ builtinTemplates.length }}</strong>
          <p>覆盖测试用例、接口验证、缺陷跟踪、回归清单和计划编排。</p>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="8">
        <el-card shadow="never" class="overview-card">
          <span class="overview-label">当前模板总数</span>
          <strong class="overview-value">{{ store.pagination.total }}</strong>
          <p>支持按团队规范持续扩展，自定义列结构和字段约束。</p>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="8">
        <el-card shadow="never" class="overview-card">
          <span class="overview-label">推荐做法</span>
          <strong class="overview-value">先参考，再固化</strong>
          <p>建议先复制参考模板，再按项目特点调整为团队专用版本。</p>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>高标准参考模板</span>
          <el-button @click="loadBuiltinTemplates">刷新参考模板</el-button>
        </div>
      </template>

      <div class="builtin-grid">
        <article v-for="template in builtinTemplates" :key="template.id" class="builtin-card">
          <div class="builtin-top">
            <div>
              <strong>{{ template.name }}</strong>
              <p>{{ template.description }}</p>
            </div>
            <el-tag type="success" effect="plain">内置参考</el-tag>
          </div>
          <div class="column-tags">
            <el-tag
              v-for="column in template.columns_def.slice(0, 6)"
              :key="`${template.id}-${column.id}`"
              size="small"
              effect="plain"
            >
              {{ column.name }}
            </el-tag>
            <el-tag v-if="template.columns_def.length > 6" size="small" effect="plain">
              +{{ template.columns_def.length - 6 }}
            </el-tag>
          </div>
          <div class="builtin-actions">
            <el-button type="primary" plain @click="viewBuiltinDetail(template)">查看详情</el-button>
            <el-button @click="handleDuplicate(template.id)">复制为自定义模板</el-button>
          </div>
        </article>
      </div>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>模板列表</span>
          <div class="toolbar">
            <el-radio-group v-model="filterMode" @change="loadData">
              <el-radio-button label="all">全部</el-radio-button>
              <el-radio-button label="builtin">仅内置</el-radio-button>
              <el-radio-button label="custom">仅自定义</el-radio-button>
            </el-radio-group>
            <el-input
              v-model="searchKeyword"
              clearable
              placeholder="搜索模板名称或描述"
              style="width: 260px"
              @input="handleSearch"
            />
            <el-button type="primary" @click="openCreateDialog">新建自定义模板</el-button>
          </div>
        </div>
      </template>

      <el-table :data="filteredTemplates" v-loading="store.loading" stripe>
        <el-table-column prop="name" label="名称" min-width="220" />
        <el-table-column prop="description" label="描述" min-width="260" />
        <el-table-column prop="column_count" label="列数" width="100" />
        <el-table-column prop="creator_name" label="创建者" width="140" />
        <el-table-column prop="is_builtin" label="类型" width="110">
          <template #default="{ row }">
            <el-tag :type="row.is_builtin ? 'success' : 'info'" effect="plain">
              {{ row.is_builtin ? '内置' : '自定义' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="viewDetail(row.id)">查看</el-button>
            <el-button v-if="!row.is_builtin" link @click="openEditDialog(row.id)">编辑</el-button>
            <el-button link @click="handleDuplicate(row.id)">复制</el-button>
            <el-popconfirm v-if="!row.is_builtin" title="确定删除这个模板吗？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button link type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <span>共 {{ store.pagination.total }} 个模板</span>
        <el-pagination
          v-model:current-page="store.pagination.page"
          v-model:page-size="store.pagination.pageSize"
          :page-sizes="[8, 12, 24]"
          :total="store.pagination.total"
          layout="sizes, prev, pager, next"
          @current-change="loadData"
          @size-change="loadData"
        />
      </div>
    </el-card>

    <TemplateDesigner v-model="designerVisible" :template="editingTemplate" @saved="handleDesignerSaved" />

    <el-dialog v-model="detailVisible" :title="detailTemplate?.name || '模板详情'" width="780px">
      <div v-if="detailTemplate">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="名称">{{ detailTemplate.name }}</el-descriptions-item>
          <el-descriptions-item label="类型">{{ detailTemplate.is_builtin ? '内置参考模板' : '自定义模板' }}</el-descriptions-item>
          <el-descriptions-item label="描述" :span="2">{{ detailTemplate.description || '-' }}</el-descriptions-item>
        </el-descriptions>
        <el-table :data="detailTemplate.columns_def" stripe style="margin-top: 16px">
          <el-table-column prop="name" label="列名" min-width="180" />
          <el-table-column prop="field_type" label="字段类型" width="140" />
          <el-table-column prop="required" label="必填" width="100">
            <template #default="{ row }">
              {{ row.required ? '是' : '否' }}
            </template>
          </el-table-column>
          <el-table-column prop="placeholder" label="占位提示" min-width="220" />
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { templateApi } from '@/api/template'
import { useTemplateStore } from '@/stores/template'
import TemplateDesigner from '@/components/TemplateDesigner.vue'
import type { TemplateDetail } from '@/types/template'

const store = useTemplateStore()
const searchKeyword = ref('')
const designerVisible = ref(false)
const detailVisible = ref(false)
const filterMode = ref<'all' | 'builtin' | 'custom'>('all')
const editingTemplate = ref<TemplateDetail | null>(null)
const detailTemplate = ref<TemplateDetail | null>(null)
const builtinTemplates = ref<TemplateDetail[]>([])

let searchTimer: ReturnType<typeof setTimeout> | null = null

const filteredTemplates = computed(() => {
  if (filterMode.value === 'builtin') {
    return store.templates.filter((item) => item.is_builtin)
  }
  if (filterMode.value === 'custom') {
    return store.templates.filter((item) => !item.is_builtin)
  }
  return store.templates
})

async function loadBuiltinTemplates() {
  builtinTemplates.value = await templateApi.builtinList()
}

async function loadData() {
  await store.fetchTemplates({
    page: store.pagination.page,
    pageSize: store.pagination.pageSize,
    keyword: searchKeyword.value || undefined,
  })
}

function handleSearch() {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    store.pagination.page = 1
    loadData()
  }, 250)
}

function openCreateDialog() {
  editingTemplate.value = null
  designerVisible.value = true
}

async function openEditDialog(id: number) {
  editingTemplate.value = await store.fetchTemplateById(id)
  designerVisible.value = true
}

async function viewDetail(id: number) {
  detailTemplate.value = await store.fetchTemplateById(id)
  detailVisible.value = true
}

function viewBuiltinDetail(template: TemplateDetail) {
  detailTemplate.value = template
  detailVisible.value = true
}

async function handleDuplicate(id: number) {
  await store.duplicateTemplate(id)
  ElMessage.success('模板已复制为自定义模板')
  await Promise.all([loadData(), loadBuiltinTemplates()])
}

async function handleDelete(id: number) {
  await store.deleteTemplate(id)
  ElMessage.success('模板已删除')
  await loadData()
}

async function handleDesignerSaved() {
  ElMessage.success('模板已保存')
  await Promise.all([loadData(), loadBuiltinTemplates()])
}

onMounted(() => {
  Promise.all([loadData(), loadBuiltinTemplates()])
})
</script>

<style scoped>
.page-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-header h1 {
  margin: 0 0 4px;
}

.page-header p {
  margin: 0;
  color: var(--el-text-color-secondary);
}

.overview-grid {
  margin: 0;
}

.overview-card {
  height: 100%;
}

.overview-card p {
  margin: 8px 0 0;
  color: var(--el-text-color-secondary);
  line-height: 1.6;
}

.overview-label {
  color: var(--el-text-color-secondary);
  font-size: 13px;
}

.overview-value {
  display: block;
  margin-top: 10px;
  font-size: 28px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.builtin-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 14px;
}

.builtin-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
  border: 1px solid var(--el-border-color-light);
  border-radius: 12px;
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
}

.builtin-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.builtin-top p {
  margin: 6px 0 0;
  line-height: 1.6;
  color: var(--el-text-color-secondary);
}

.column-tags,
.builtin-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16px;
}

@media (max-width: 768px) {
  .card-header,
  .toolbar,
  .pagination {
    align-items: flex-start;
    flex-direction: column;
  }

  .builtin-grid {
    grid-template-columns: 1fr;
  }
}
</style>
