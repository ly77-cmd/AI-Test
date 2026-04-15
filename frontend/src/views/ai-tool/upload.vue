<template>
  <div class="page-container">
    <section class="page-header">
      <h1>文档上传</h1>
      <p>将需求、设计或参考资料上传到知识库中。</p>
    </section>

    <el-card shadow="never">
      <el-upload
        ref="uploadRef"
        drag
        :auto-upload="false"
        :file-list="fileList"
        :limit="10"
        accept=".pdf,.doc,.docx,.xls,.xlsx,.txt,.md"
        :before-upload="beforeUpload"
        :on-change="handleFileChange"
      >
        <el-icon :size="40"><UploadFilled /></el-icon>
        <div class="upload-copy">
          <p>将文件拖到此处，或点击选择文件。</p>
          <p class="muted">支持 PDF、Word、Excel、TXT、Markdown，单个文件不超过 50MB。</p>
        </div>
      </el-upload>

      <div class="actions" v-if="selectedFiles.length">
        <el-button type="primary" :loading="aiStore.uploading" @click="handleUploadAll">
          上传 {{ selectedFiles.length }} 个文件
        </el-button>
        <el-button @click="clearFiles">清空</el-button>
      </div>
    </el-card>

    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>知识库文件</span>
          <div class="header-actions">
            <el-button text @click="refreshDocs">刷新</el-button>
            <el-popconfirm
              title="确定清空整个知识库吗？这会删除所有已上传文档。"
              @confirm="handleClearKnowledgeBase"
            >
              <template #reference>
                <el-button text type="danger" :disabled="!knowledgeDocs.length">清空知识库</el-button>
              </template>
            </el-popconfirm>
          </div>
        </div>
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
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage, type UploadFile } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { useAiStore } from '@/stores/ai'

const aiStore = useAiStore()
const uploadRef = ref()
const fileList = ref<UploadFile[]>([])
const loading = ref(false)

const knowledgeDocs = computed(() => aiStore.knowledgeDocs)
const selectedFiles = computed(() => fileList.value.filter((file) => file.raw))

function beforeUpload(file: UploadFile) {
  const allowed = /\.(pdf|doc|docx|xls|xlsx|txt|md)$/i.test(file.name)
  if (!allowed) {
    ElMessage.error(`不支持的文件类型：${file.name}`)
    return false
  }

  const isUnderLimit = (file.size || 0) / 1024 / 1024 < 50
  if (!isUnderLimit) {
    ElMessage.error('单个文件大小不能超过 50MB')
    return false
  }

  return true
}

function handleFileChange(uploadFile: UploadFile) {
  if (!uploadFile.raw) return
  const exists = fileList.value.some((item) => item.uid === uploadFile.uid)
  if (!exists) {
    fileList.value.push(uploadFile)
  }
}

async function handleUploadAll() {
  for (const file of selectedFiles.value) {
    if (file.raw) {
      await aiStore.uploadDocument(file.raw)
    }
  }
  clearFiles()
  await refreshDocs()
}

function clearFiles() {
  fileList.value = []
  uploadRef.value?.clearFiles?.()
}

async function handleDelete(fileId: string) {
  await aiStore.deleteDocument(fileId)
}

async function handleClearKnowledgeBase() {
  await aiStore.clearKnowledgeBase()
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

.upload-copy {
  text-align: center;
}

.muted {
  color: var(--el-text-color-secondary);
}

.actions {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
