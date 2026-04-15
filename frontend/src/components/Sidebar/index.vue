<template>
  <div class="sidebar-container" :class="{ 'is-collapsed': collapsed }">
    <div class="sidebar-logo">
      <span v-if="!collapsed" class="logo-text">AI 测试</span>
      <el-icon v-else class="logo-icon"><Monitor /></el-icon>
    </div>

    <el-scrollbar class="sidebar-menu-wrapper">
      <el-menu :default-active="activeMenu" :collapse="collapsed" router class="sidebar-el-menu">
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <template #title>仪表盘</template>
        </el-menu-item>

        <el-sub-menu index="/test-manage">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>测试管理</span>
          </template>
          <el-menu-item index="/testcase">
            <el-icon><Tickets /></el-icon>
            <template #title>测试用例集</template>
          </el-menu-item>
          <el-menu-item index="/template">
            <el-icon><SetUp /></el-icon>
            <template #title>模板管理</template>
          </el-menu-item>
          <el-menu-item index="/plan">
            <el-icon><Calendar /></el-icon>
            <template #title>测试计划</template>
          </el-menu-item>
          <el-menu-item index="/report">
            <el-icon><DataAnalysis /></el-icon>
            <template #title>测试报告</template>
          </el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="/ai-tool">
          <template #title>
            <el-icon><MagicStick /></el-icon>
            <span>AI 工具</span>
          </template>
          <el-menu-item index="/ai-tool/upload">
            <el-icon><Upload /></el-icon>
            <template #title>文档上传</template>
          </el-menu-item>
          <el-menu-item index="/ai-tool/knowledge">
            <el-icon><FolderOpened /></el-icon>
            <template #title>知识库</template>
          </el-menu-item>
          <el-menu-item index="/ai-tool/generate">
            <el-icon><Cpu /></el-icon>
            <template #title>AI 生成</template>
          </el-menu-item>
        </el-sub-menu>

        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <template #title>设置</template>
        </el-menu-item>
      </el-menu>
    </el-scrollbar>

    <div class="sidebar-footer" @click="appStore.toggleSidebar()">
      <el-icon class="collapse-icon" :class="{ 'is-reversed': collapsed }"><Fold /></el-icon>
      <span v-if="!collapsed">收起菜单</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import {
  Calendar,
  Cpu,
  DataAnalysis,
  Document,
  Fold,
  FolderOpened,
  MagicStick,
  Monitor,
  Odometer,
  SetUp,
  Setting,
  Tickets,
  Upload,
} from '@element-plus/icons-vue'

const route = useRoute()
const appStore = useAppStore()

const collapsed = computed(() => appStore.sidebarCollapsed)
const activeMenu = computed(() => route.path)
</script>

<style scoped>
.sidebar-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  width: var(--sidebar-width);
  background-color: var(--sidebar-bg);
  transition: width var(--transition-duration);
  overflow: hidden;
  flex-shrink: 0;
}

.sidebar-container.is-collapsed {
  width: var(--sidebar-collapsed-width);
}

.sidebar-logo {
  height: var(--topbar-height);
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  flex-shrink: 0;
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
}

.logo-icon {
  font-size: 24px;
  color: var(--primary-color);
}

.sidebar-menu-wrapper {
  flex: 1;
}

.sidebar-el-menu {
  border-right: none !important;
  background-color: transparent !important;
}

.sidebar-footer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px 12px;
  color: #fff;
  cursor: pointer;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.collapse-icon {
  transition: transform 0.2s ease;
}

.collapse-icon.is-reversed {
  transform: rotate(180deg);
}
</style>
