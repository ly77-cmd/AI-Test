<template>
  <div class="skeleton-loader" :class="{ 'dark': isDark }">
    <div v-if="type === 'card'" class="skeleton-card">
      <el-skeleton :rows="3" animated />
    </div>
    <div v-else-if="type === 'table'" class="skeleton-table">
      <el-skeleton :rows="8" animated :th-width="120" />
    </div>
    <div v-else-if="type === 'dashboard'" class="skeleton-dashboard">
      <div class="sk-cards">
        <el-skeleton v-for="i in 4" :key="i" :rows="4" animated />
      </div>
      <el-skeleton :rows="6" animated style="margin-top: 20px" />
    </div>
    <div v-else class="skeleton-article">
      <el-skeleton :rows="10" animated />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

defineProps<{
  type?: 'card' | 'table' | 'dashboard' | 'article'
}>()

const isDark = ref(false)

const observer = new MutationObserver(() => {
  isDark.value = document.documentElement.classList.contains('dark')
})

onMounted(() => {
  isDark.value = document.documentElement.classList.contains('dark')
  observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] })
})

onUnmounted(() => {
  observer.disconnect()
})
</script>

<style scoped>
.skeleton-loader {
  padding: 16px;
}

.sk-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

@media (max-width: 992px) {
  .sk-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .sk-cards {
    grid-template-columns: 1fr;
  }
}
</style>
