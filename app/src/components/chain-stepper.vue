<template>
  <view class="stepper">
    <view class="stepper__rail">
      <view class="stepper__rail-bg" />
      <view class="stepper__rail-done" :style="{ width: doneWidth }" />
    </view>
    <view class="stepper__list">
      <view v-for="(stage, index) in STAGES" :key="stage.key" class="stepper__item">
        <view class="stepper__dot" :class="{ 'is-done': index <= activeIndex }">
          <app-icon
            :name="stage.icon"
            :color="index <= activeIndex ? dotColor : '#a8b0bc'"
            :size="30"
          />
        </view>
        <text class="stepper__label" :class="{ 'is-done': index <= activeIndex }">
          {{ stage.short }}
        </text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from '@/components/app-icon.vue'
import { STAGES } from '@/constants/stages'
import { useDarkMode } from '@/composables/useDarkMode'

const props = defineProps<{ activeIndex?: number }>()

const isDark = useDarkMode()
const dotColor = computed(() => (isDark.value ? '#0d1014' : '#ffffff'))
const activeIndex = computed(() => props.activeIndex ?? STAGES.length - 1)
const doneWidth = computed(() => {
  const ratio = Math.min(Math.max(activeIndex.value, 0), STAGES.length - 1) / (STAGES.length - 1)
  return `${ratio * 100}%`
})
</script>

<style scoped>
.stepper {
  position: relative;
  padding: 8rpx 0 4rpx;
}
.stepper__rail {
  position: absolute;
  top: 42rpx;
  left: 8.34%;
  right: 8.34%;
  height: 2rpx;
}
.stepper__rail-bg {
  position: absolute;
  inset: 0;
  background: var(--line-2);
  border-radius: 2rpx;
}
.stepper__rail-done {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  background: var(--brand);
  border-radius: 2rpx;
  transition: width 0.4s ease;
}
.stepper__list {
  position: relative;
  display: flex;
}
.stepper__item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10rpx;
}
.stepper__dot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 68rpx;
  height: 68rpx;
  border-radius: 50%;
  background: var(--surface-3);
  border: 2rpx solid transparent;
  box-sizing: border-box;
}
.stepper__dot.is-done {
  background: var(--brand);
  box-shadow: 0 6rpx 16rpx rgba(15, 107, 87, 0.18);
}
.stepper__label {
  font-size: 21rpx;
  color: var(--ink-3);
  letter-spacing: 0.5rpx;
}
.stepper__label.is-done {
  color: var(--ink-2);
  font-weight: 500;
}
</style>
