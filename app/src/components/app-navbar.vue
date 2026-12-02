<template>
  <view class="navbar">
    <view class="navbar__status" :style="{ height: statusBarHeight + 'px' }" />
    <view class="navbar__bar">
      <view class="navbar__side">
        <view v-if="showBack" class="navbar__btn press" @tap="handleBack">
          <app-icon name="arrow-left" :size="38" />
        </view>
        <slot name="left" />
      </view>
      <text class="navbar__title">{{ title }}</text>
      <view class="navbar__side navbar__side--right">
        <slot name="right" />
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import AppIcon from '@/components/app-icon.vue'
import { useNavSize } from '@/composables/useNavSize'

withDefaults(defineProps<{ title?: string; showBack?: boolean }>(), {
  title: '',
  showBack: true,
})

const { statusBarHeight } = useNavSize()

function handleBack() {
  const pages = getCurrentPages()
  if (pages.length > 1) {
    uni.navigateBack()
  } else {
    uni.reLaunch({ url: '/pages/index/index' })
  }
}
</script>

<style scoped>
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 99;
  background: rgba(242, 243, 245, 0.86);
  backdrop-filter: saturate(180%) blur(20rpx);
  -webkit-backdrop-filter: saturate(180%) blur(20rpx);
  border-bottom: 1rpx solid rgba(16, 20, 24, 0.04);
}
.navbar__bar {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 44px;
  padding: 0 20rpx;
}
.navbar__side {
  display: flex;
  align-items: center;
  min-width: 64rpx;
}
.navbar__side--right {
  justify-content: flex-end;
}
.navbar__btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
}
.navbar__title {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  max-width: 400rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-size: 31rpx;
  font-weight: 600;
  letter-spacing: 0.5rpx;
  color: var(--ink);
}

@media (prefers-color-scheme: dark) {
  .navbar {
    background: rgba(13, 16, 20, 0.86);
    border-bottom-color: rgba(255, 255, 255, 0.06);
  }
}
</style>
