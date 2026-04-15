<template>
  <div class="page-container">
    <section class="page-header">
      <h1>知识库</h1>
      <p>搜索并管理供 AI 功能使用的已索引文档片段。</p>
    </section>

    <el-card shadow="never">
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索知识库内容"
          clearable
          @keyup.enter="handleSearch"
        />
        <el-button type="primary" :loading="searching" @click="handleSearch">搜索</el-button>
        <el-button @click="refreshDocs">刷新</el-button>
        <el-button :disabled="!searchResults.length" @click="clearSearchResults">清空结果</el-button>
        <el-popconfirm
          title="确定清空整个知识库吗？这会删除所有已上传文档。"
          @confirm="handleClearKnowledgeBase"
        >
          <template #reference>
            <el-button type="danger" plain :disabled="!knowledgeDocs.length">清空知识库</el-button>
          </template>
        </el-popconfirm>
      </div>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <span>已索引文件</span>
      </template>
      <el-table :data="knowledgeDocs" v-loading="loading" stripe>
        <el-table-column prop="filename" label="文件名" min-width="260" />
        <el-table-column prop="type" label="类型" width="120" />
        <el-table-column prop="chunks_count" label="分片数" width="100" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-popconfirm title="确认从知识库中删除这个文件吗？" @confirm="handleDelete(row.file_id)">
              <template #reference>
                <el-button link type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card v-if="searchResults.length" shadow="never">
      <template #header>
        <span>搜索结果</span>
      </template>
      <div class="results">
        <article v-for="(item, index) in searchResults" :key="index" class="result-item">
          <div class="result-meta">
            <el-tag size="small">{{ item.metadata?.source || '未知来源' }}</el-tag>
            <span>匹配度：{{ Math.round((item.score || 0) * 100) }}%</span>
          </div>
          <p>{{ item.content }}</p>
        </article>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { aiApi } from '@/api/ai'
import { useAiStore } from '@/stores/ai'

const aiStore = useAiStore()
const loading = ref(false)
const searching = ref(false)
const searchQuery = ref('')
const searchResults = ref<any[]>([])

const knowledgeDocs = computed(() => aiStore.knowledgeDocs)

async function handleSearch() {
  if (!searchQuery.value.trim()) {
    ElMessage.warning('请先输入搜索关键词')
    return
  }

  searching.value = true
  try {
    const response: any = await aiApi.searchKnowledgeBase(searchQuery.value.trim(), 10)
    searchResults.value = response.results || []
  } finally {
    searching.value = false
  }
}

async function handleDelete(fileId: string) {
  await aiStore.deleteDocument(fileId)
}

function clearSearchResults() {
  searchResults.value = []
  searchQuery.value = ''
}

async function handleClearKnowledgeBase() {
  await aiStore.clearKnowledgeBase()
  clearSearchResults()
}

async function refreshDocs() {
  loading.value = true
  try {
    await aiStore.fetchKnowledgeBase()
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  refreshDocs()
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

.search-bar {
  display: flex;
  gap: 12px;
}

.results {
  display: grid;
  gap: 12px;
}

.result-item {
  padding: 12px;
  border-radius: 8px;
  background: var(--el-fill-color-light);
}

.result-item p {
  margin: 8px 0 0;
}

.result-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
</style>
