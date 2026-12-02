<template>
  <view class="timeline">
    <view v-for="(node, index) in nodes" :key="node.id" class="tl-item">
      <view class="tl-rail">
        <view class="tl-dot" :class="{ 'is-current': index === nodes.length - 1 }">
          <view class="tl-dot__core" />
        </view>
        <view v-if="index !== nodes.length - 1" class="tl-line" />
      </view>

      <view class="tl-card press" @tap="emit('select', node)">
        <view class="tl-head">
          <view class="tag tag--brand">{{ stageName(node.stage) }}</view>
          <text class="tl-time mono">{{ node.time }}</text>
        </view>
        <text class="tl-title">{{ node.title }}</text>
        <view class="tl-org">
          <app-icon name="location" :size="24" color="#9099a6" />
          <text class="tl-org__text ellipsis">{{ node.org }}</text>
        </view>
        <text class="tl-desc">{{ node.description }}</text>

        <view class="tl-metrics">
          <view v-for="metric in node.metrics.slice(0, 3)" :key="metric.label" class="tl-metric">
            <text class="tl-metric__label">{{ metric.label }}</text>
            <text class="tl-metric__value" :class="{ 'is-brand': metric.tone === 'brand' }">
              {{ metric.value }}<text class="tl-metric__unit">{{ metric.unit || '' }}</text>
            </text>
          </view>
        </view>

        <view class="tl-foot">
          <image v-if="node.images && node.images.length" class="tl-thumb" :src="node.images[0]" mode="aspectFill" />
          <view class="tl-more">
            <text>查看环节详情</text>
            <app-icon name="chevron-right" :size="22" color="#9099a6" />
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import AppIcon from '@/components/app-icon.vue'
import { STAGE_MAP } from '@/constants/stages'
import type { StageKey, TraceNode } from '@/types/trace'

defineProps<{ nodes: TraceNode[] }>()
const emit = defineEmits<{ (event: 'select', node: TraceNode): void }>()

function stageName(key: StageKey) {
  return STAGE_MAP[key]?.name ?? ''
}
</script>

<style scoped>
.timeline {
  padding: 0 32rpx;
}
.tl-item {
  display: flex;
  gap: 20rpx;
}
.tl-rail {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 28rpx;
  padding-top: 34rpx;
}
.tl-dot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 22rpx;
  height: 22rpx;
  border-radius: 50%;
  background: var(--surface);
  border: 2rpx solid var(--brand);
  box-sizing: border-box;
}
.tl-dot__core {
  width: 8rpx;
  height: 8rpx;
  border-radius: 50%;
  background: var(--brand);
}
.tl-dot.is-current {
  box-shadow: 0 0 0 6rpx var(--brand-soft);
}
.tl-line {
  flex: 1;
  width: 2rpx;
  margin: 10rpx 0;
  background: linear-gradient(to bottom, var(--brand), var(--line-2));
  opacity: 0.35;
}
.tl-card {
  flex: 1;
  min-width: 0;
  margin-bottom: 24rpx;
  padding: 26rpx 26rpx 22rpx;
  background: var(--surface);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow);
}
.tl-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12rpx;
}
.tl-time {
  font-size: 22rpx;
  color: var(--ink-3);
}
.tl-title {
  display: block;
  font-size: 31rpx;
  font-weight: 600;
  color: var(--ink);
  letter-spacing: 0.4rpx;
}
.tl-org {
  display: flex;
  align-items: center;
  gap: 6rpx;
  margin-top: 8rpx;
}
.tl-org__text {
  font-size: 23rpx;
  color: var(--ink-3);
}
.tl-desc {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-top: 10rpx;
  font-size: 25rpx;
  line-height: 1.6;
  color: var(--ink-2);
}
.tl-metrics {
  display: flex;
  margin-top: 18rpx;
  padding: 16rpx 0 2rpx;
  border-top: 1rpx solid var(--line);
}
.tl-metric {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}
.tl-metric__label {
  font-size: 21rpx;
  color: var(--ink-3);
}
.tl-metric__value {
  font-size: 27rpx;
  font-weight: 600;
  color: var(--ink);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.tl-metric__value.is-brand {
  color: var(--brand);
}
.tl-metric__unit {
  font-size: 20rpx;
  font-weight: 400;
  margin-left: 2rpx;
  color: var(--ink-3);
}
.tl-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 18rpx;
}
.tl-thumb {
  width: 132rpx;
  height: 84rpx;
  border-radius: 12rpx;
  background: var(--surface-3);
}
.tl-more {
  display: flex;
  align-items: center;
  gap: 2rpx;
  margin-left: auto;
  font-size: 24rpx;
  color: var(--ink-3);
}
</style>
