<template>
  <el-result
    :icon="icon"
    :title="title"
    :sub-title="subTitle"
  >
    <template #extra>
      <el-button type="primary" @click="$emit('action')">{{ actionText }}</el-button>
    </template>
  </el-result>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  icon?: 'Info' | 'Warning' | 'Success'
  title: string
  subTitle?: string
  actionText?: string
}>(), {
  icon: 'Info',
  actionText: '立即创建'
})
defineEmits<{ (e: 'action'): void }>()
</script>
