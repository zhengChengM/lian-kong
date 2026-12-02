<template>
  <view class="empty">
    <view class="empty__icon">
      <app-icon :name="icon" :size="64" color="#b3bac4" />
    </view>
    <text class="empty__title">{{ title }}</text>
    <text v-if="desc" class="empty__desc">{{ desc }}</text>
    <view v-if="actionText" class="empty__btn btn btn--ghost btn--sm" @tap="emit('action')">
      {{ actionText }}
    </view>
  </view>
</template>

<script setup lang="ts">
import AppIcon from '@/components/app-icon.vue'
import type { IconName } from '@/utils/icons'

withDefaults(defineProps<{ title: string; desc?: string; actionText?: string; icon?: IconName }>(), {
  desc: '',
  actionText: '',
  icon: 'package',
})

const emit = defineEmits<{ (event: 'action'): void }>()
</script>

<style scoped>
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 96rpx 40rpx 80rpx;
}
.empty__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 128rpx;
  height: 128rpx;
  border-radius: 50%;
  background: var(--surface-2);
  margin-bottom: 24rpx;
}
.empty__title {
  font-size: 29rpx;
  font-weight: 600;
  color: var(--ink);
}
.empty__desc {
  margin-top: 8rpx;
  font-size: 24rpx;
  line-height: 1.6;
  text-align: center;
  color: var(--ink-3);
}
.empty__btn {
  margin-top: 32rpx;
  padding: 0 40rpx;
}
</style>
