<template>
  <image class="app-icon" :src="src" :style="sizeStyle" mode="aspectFit" />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { iconUri, type IconName } from '@/utils/icons'
import { useDarkMode } from '@/composables/useDarkMode'

const props = withDefaults(
  defineProps<{
    name: IconName
    color?: string
    size?: number
  }>(),
  { color: '', size: 36 }
)

const isDark = useDarkMode()
const src = computed(() => iconUri(props.name, props.color || (isDark.value ? '#e6eaf0' : '#101418')))
const sizeStyle = computed(() => `width:${props.size}rpx;height:${props.size}rpx;`)
</script>

<style scoped>
.app-icon {
  display: block;
  flex-shrink: 0;
}
</style>
