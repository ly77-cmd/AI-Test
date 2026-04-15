<template>
  <div class="testcase-editor-page">
    <div v-if="!currentSet" class="loading-container">
      <el-icon :size="40" class="is-loading"><Loading /></el-icon>
      <p>正在加载测试用例集...</p>
    </div>

    <div v-else class="editor-wrapper">
      <div class="editor-header">
        <div class="header-left">
          <el-button type="info" :icon="ArrowLeft" circle @click="handleBack" />
          <h2>
            <el-icon><Document /></el-icon>
            {{ currentSet.name }}
            <el-tag size="small" type="info" style="margin-left: 8px">v{{ currentSet.version }}</el-tag>
          </h2>
        </div>

        <div class="header-right">
          <el-dropdown @command="handleVersionCommand" trigger="click">
            <el-button>
              <el-icon><Clock /></el-icon>
              版本历史
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="history">查看历史</el-dropdown-item>
                <el-dropdown-item command="snapshot">创建快照</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <el-button type="primary" @click="handleSaveAndClose">
            <el-icon><Check /></el-icon>
            保存并关闭
          </el-button>
        </div>
      </div>

      <div class="editor-main">
        <TableEditor
          ref="editorRef"
          :template-id="currentSet.template_id"
          :set-id="currentSet.id"
          :initial-data="currentSet.data_rows"
          @data-change="handleDataChange"
          @save-complete="handleSaveComplete"
        />
      </div>

      <el-dialog v-model="versionHistoryVisible" title="版本历史" width="700px">
        <el-table :data="versionHistory" stripe>
          <el-table-column prop="version" label="版本" width="90" align="center" />
          <el-table-column prop="comment" label="备注" min-width="200" show-overflow-tooltip />
          <el-table-column prop="created_by" label="创建人" width="120" />
          <el-table-column prop="created_at" label="创建时间" width="180" />
          <el-table-column label="操作" width="140" align="center">
            <template #default="{ row }">
              <el-button link type="primary" size="small" @click="handleRestoreVersion(row.version)">
                恢复
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-dialog>

      <el-dialog v-model="snapshotVisible" title="创建快照" width="500px">
        <el-form label-position="top">
          <el-form-item label="备注">
            <el-input
              v-model="snapshotComment"
              type="textarea"
              :rows="3"
              placeholder="请描述这个版本"
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="snapshotVisible = false">取消</el-button>
          <el-button type="primary" @click="handleCreateSnapshot">创建</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, ArrowLeft, Check, Clock, Document, Loading } from '@element-plus/icons-vue'
import TableEditor from '@/components/TableEditor/index.vue'
import { testcaseApi, type TestCaseSetDetail } from '@/api/testcase'
import { useTestcaseStore } from '@/stores/testcase'

const router = useRouter()
const route = useRoute()
const store = useTestcaseStore()

const editorRef = ref<InstanceType<typeof TableEditor>>()
const currentSet = ref<TestCaseSetDetail | null>(null)
const versionHistoryVisible = ref(false)
const snapshotVisible = ref(false)
const versionHistory = ref<any[]>([])
const snapshotComment = ref('')
const hasUnsavedChanges = ref(false)

const setId = computed(() => {
  const value = route.query.setId
  return value ? Number(value) : null
})

async function loadSet() {
  if (!setId.value) {
    ElMessage.error('缺少测试用例集 ID')
    router.back()
    return
  }

  try {
    currentSet.value = await store.fetchCurrentSet(setId.value)
  } catch {
    ElMessage.error('加载测试用例集失败')
  }
}

async function handleBack() {
  if (hasUnsavedChanges.value) {
    try {
      await ElMessageBox.confirm(
        '当前有未保存的修改，仍要离开此页面吗？',
        '确认离开',
        {
          confirmButtonText: '离开',
          cancelButtonText: '继续编辑',
          type: 'warning',
        }
      )
    } catch {
      return
    }
  }

  router.push({ name: 'TestCase' })
}

async function handleSaveAndClose() {
  try {
    await editorRef.value?.save()
    hasUnsavedChanges.value = false
    ElMessage.success('保存成功')
    router.push({ name: 'TestCase' })
  } catch {
    ElMessage.error('保存失败')
  }
}

function handleDataChange() {
  hasUnsavedChanges.value = true
}

function handleSaveComplete(data: any[][]) {
  if (currentSet.value) {
    currentSet.value.data_rows = data
  }
  hasUnsavedChanges.value = false
}

async function handleVersionCommand(command: string) {
  if (command === 'history') {
    await loadVersionHistory()
    versionHistoryVisible.value = true
    return
  }

  snapshotComment.value = ''
  snapshotVisible.value = true
}

async function loadVersionHistory() {
  try {
    if (!setId.value) {
      versionHistory.value = []
      return
    }
    versionHistory.value = await testcaseApi.getVersionHistory(setId.value)
  } catch {
    versionHistory.value = []
  }
}

async function handleRestoreVersion(version: number) {
  try {
    await ElMessageBox.confirm(
      `确认将用例集恢复到版本 ${version} 吗？未保存的修改将会丢失。`,
      '确认恢复',
      {
        confirmButtonText: '恢复',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )

    if (!setId.value) {
      return
    }

    currentSet.value = await testcaseApi.restoreVersion(setId.value, version)
    hasUnsavedChanges.value = false
    versionHistoryVisible.value = false
    ElMessage.success('版本恢复成功')
  } catch {
    // User cancelled or request failed.
  }
}

async function handleCreateSnapshot() {
  try {
    if (!setId.value) {
      return
    }

    await testcaseApi.createVersion(setId.value, snapshotComment.value || '手动快照')
    snapshotVisible.value = false
    await loadSet()
    await loadVersionHistory()
    ElMessage.success('快照创建成功')
  } catch {
    ElMessage.error('创建快照失败')
  }
}

onMounted(() => {
  loadSet()
})
</script>

<style scoped>
.testcase-editor-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

.loading-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 16px;
  color: #909399;
}

.editor-wrapper {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-left h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.editor-main {
  flex: 1;
  padding: 16px 24px 24px;
  min-height: 0;
}
</style>
