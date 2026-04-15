<template>
  <div class="topbar">
    <div class="topbar-left">
      <el-button text @click="appStore.toggleSidebar()">
        <el-icon><Fold v-if="!appStore.sidebarCollapsed" /><Expand v-else /></el-icon>
      </el-button>
      <el-breadcrumb separator="/">
        <el-breadcrumb-item to="/">首页</el-breadcrumb-item>
        <el-breadcrumb-item v-for="item in breadcrumbs" :key="item.path">
          {{ item.title }}
        </el-breadcrumb-item>
      </el-breadcrumb>
    </div>

    <div class="topbar-right">
      <el-button text @click="globalSearch.visible.value = true">
        <el-icon><Search /></el-icon>
      </el-button>
      <el-button text @click="toggleDark()">
        <el-icon><Sunny v-if="isDark" /><Moon v-else /></el-icon>
      </el-button>
      <el-dropdown trigger="click" @command="handleUserCommand">
        <div class="user-info">
          <el-avatar :size="32">{{ userInitial }}</el-avatar>
          <span>{{ userName }}</span>
          <el-icon><ArrowDown /></el-icon>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="profile">设置</el-dropdown-item>
            <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>

    <el-dialog
      v-model="globalSearch.visible.value"
      title="全局搜索"
      width="560px"
      @close="globalSearch.handleClose"
      append-to-body
    >
      <el-input
        v-model="globalSearch.keyword.value"
        size="large"
        placeholder="搜索页面"
        clearable
        autofocus
        @input="globalSearch.search()"
        @keyup.enter="handleQuickNav"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>

      <div v-if="globalSearch.loading.value" class="search-state">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>搜索中...</span>
      </div>

      <div v-else-if="globalSearch.results.value.length" class="search-results">
        <div
          v-for="result in globalSearch.results.value"
          :key="result.path"
          class="search-result-item"
          @click="globalSearch.handleSelect(result)"
        >
          <div>
            <strong>{{ result.title }}</strong>
            <p>{{ result.description }}</p>
          </div>
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>

      <el-empty v-else description="未找到匹配页面" :image-size="80" />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { useAppStore } from '@/stores/app'
import { useUserStore } from '@/stores/user'
import { useGlobalSearch } from '@/composables/useGlobalSearch'
import { useTheme } from '@/composables/useTheme'
import {
  ArrowDown,
  ArrowRight,
  Expand,
  Fold,
  Loading,
  Moon,
  Search,
  Sunny,
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()
const globalSearch = useGlobalSearch()
const { isDark, toggleDark } = useTheme()

const breadcrumbs = computed(() =>
  route.matched
    .filter((item) => item.meta?.title)
    .map((item) => ({
      title: item.meta.title as string,
      path: item.path,
    })),
)

const userName = computed(() => userStore.userInfo?.fullName || userStore.userInfo?.username || '用户')
const userInitial = computed(() => userName.value.charAt(0).toUpperCase())

function handleQuickNav() {
  const firstResult = globalSearch.results.value[0]
  if (firstResult) {
    globalSearch.handleSelect(firstResult)
  }
}

async function handleUserCommand(command: string) {
  if (command === 'profile') {
    router.push('/settings')
    return
  }

  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定退出当前登录状态吗？', '退出确认', {
        confirmButtonText: '退出登录',
        cancelButtonText: '取消',
        type: 'warning',
      })
      await userStore.logout()
    } catch {
      // ignored
    }
  }
}
</script>

<style scoped>
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: var(--topbar-height);
  padding: 0 20px;
  background: var(--bg-white);
  border-bottom: 1px solid var(--el-border-color-light);
}

.topbar-left,
.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.search-state {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px 0;
}

.search-results {
  display: grid;
  gap: 8px;
  margin-top: 16px;
}

.search-result-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px;
  border-radius: 8px;
  background: var(--el-fill-color-light);
  cursor: pointer;
}

.search-result-item p {
  margin: 4px 0 0;
  color: var(--el-text-color-secondary);
}
</style>
