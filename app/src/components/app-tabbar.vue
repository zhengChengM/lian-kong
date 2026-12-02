<template>
  <view class="tabbar">
    <view class="tabbar__inner">
      <view
        v-for="item in TABS"
        :key="item.key"
        class="tabbar__item"
        :class="{ 'is-active': item.key === active }"
        @tap="switchTo(item)"
      >
        <app-icon
          :name="item.icon"
          :color="item.key === active ? activeColor : '#98a1ae'"
          :size="40"
        />
        <text class="tabbar__label">{{ item.label }}</text>
      </view>
    </view>
    <view class="tabbar__safe" />
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from '@/components/app-icon.vue'
import { useDarkMode } from '@/composables/useDarkMode'
import type { IconName } from '@/utils/icons'

defineProps<{ active: 'home' | 'records' | 'help' }>()

interface TabItem {
  key: 'home' | 'records' | 'help'
  label: string
  icon: IconName
  url: string
}

const TABS: TabItem[] = [
  { key: 'home', label: '首页', icon: 'home', url: '/pages/index/index' },
  { key: 'records', label: '记录', icon: 'record', url: '/pages/records/index' },
  { key: 'help', label: '帮助', icon: 'help', url: '/pages/help/index' },
]

const isDark = useDarkMode()
const activeColor = computed(() => (isDark.value ? '#2bb998' : '#0f6b57'))

function switchTo(item: TabItem) {
  uni.reLaunch({ url: item.url })
}
</script>

<style scoped>
.tabbar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 90;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: saturate(180%) blur(20rpx);
  -webkit-backdrop-filter: saturate(180%) blur(20rpx);
  border-top: 1rpx solid rgba(16, 20, 24, 0.06);
}
.tabbar__inner {
  display: flex;
  height: 104rpx;
}
.tabbar__item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4rpx;
}
.tabbar__label {
  font-size: 21rpx;
  color: #98a1ae;
  letter-spacing: 1rpx;
}
.tabbar__item.is-active .tabbar__label {
  color: var(--brand);
  font-weight: 600;
}
.tabbar__safe {
  height: constant(safe-area-inset-bottom);
  height: env(safe-area-inset-bottom);
}

@media (prefers-color-scheme: dark) {
  .tabbar {
    background: rgba(22, 26, 32, 0.92);
    border-top-color: rgba(255, 255, 255, 0.07);
  }
}
</style>
