<template>
  <view class="page page--tabbar">
    <app-navbar title="溯源记录" :show-back="false">
      <template #right>
        <text v-if="records.length" class="nav-text press" @tap="clearAll">清空</text>
      </template>
    </app-navbar>
    <view :style="{ height: navTotalHeight + 'px' }" />

    <view class="wrap">
      <view v-if="records.length" class="summary">
        <view class="summary__main">
          <text class="summary__num">{{ records.length }}</text>
          <text class="summary__label">条查询记录</text>
        </view>
        <text class="summary__hint">仅保存在本机，不会上传</text>
      </view>

      <empty-state
        v-if="!records.length"
        icon="record"
        title="暂无溯源记录"
        desc="查询过的商品会保存在这里，方便随时回看全链路信息"
        action-text="去查询商品"
        @action="goHome"
      />

      <view v-else class="list">
        <view
          v-for="item in records"
          :key="item.code"
          class="card record press"
          @tap="open(item.code)"
        >
          <image class="record__thumb" :src="item.thumb" mode="aspectFill" />
          <view class="grow">
            <text class="record__name ellipsis">{{ item.name }}</text>
            <text class="record__brand ellipsis">{{ item.brand }} · {{ item.origin }}</text>
            <view class="record__foot">
              <text class="record__code mono">{{ item.code }}</text>
              <text class="record__time">{{ relativeTime(item.queriedAt) }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <app-tabbar active="records" />
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AppNavbar from '@/components/app-navbar.vue'
import AppTabbar from '@/components/app-tabbar.vue'
import EmptyState from '@/components/empty-state.vue'
import { useTraceStore } from '@/stores/trace'
import { useNavSize } from '@/composables/useNavSize'
import { relativeTime } from '@/utils/format'

const { navTotalHeight } = useNavSize()
const traceStore = useTraceStore()

const records = computed(() => traceStore.records)

onShow(() => {
  traceStore.load()
})

function open(code: string) {
  uni.navigateTo({ url: `/pages/trace/detail?code=${encodeURIComponent(code)}` })
}

function clearAll() {
  uni.showModal({
    title: '清空溯源记录',
    content: '清空后本机将不再保留查询历史，是否继续？',
    confirmText: '清空',
    confirmColor: '#c2483d',
    success: (res) => {
      if (res.confirm) {
        traceStore.clearRecords()
        uni.showToast({ title: '已清空', icon: 'none' })
      }
    },
  })
}

function goHome() {
  uni.reLaunch({ url: '/pages/index/index' })
}
</script>

<style scoped>
.nav-text {
  font-size: 26rpx;
  color: var(--ink-2);
  padding: 10rpx;
}

.summary {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding: 24rpx 6rpx 26rpx;
}
.summary__main {
  display: flex;
  align-items: baseline;
  gap: 8rpx;
}
.summary__num {
  font-size: 56rpx;
  font-weight: 700;
  line-height: 1;
  letter-spacing: 1rpx;
  color: var(--ink);
}
.summary__label {
  font-size: 23rpx;
  color: var(--ink-3);
}
.summary__hint {
  font-size: 21rpx;
  color: var(--ink-3);
  opacity: 0.8;
}

.list {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}
.record {
  display: flex;
  gap: 20rpx;
  padding: 22rpx;
}
.record__thumb {
  width: 132rpx;
  height: 132rpx;
  border-radius: 18rpx;
  background: var(--surface-3);
}
.record__name {
  display: block;
  font-size: 28rpx;
  font-weight: 600;
  color: var(--ink);
}
.record__brand {
  display: block;
  margin-top: 4rpx;
  font-size: 21rpx;
  color: var(--ink-3);
}
.record__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  margin-top: 16rpx;
}
.record__code {
  font-size: 20rpx;
  color: var(--ink-3);
}
.record__time {
  font-size: 20rpx;
  color: var(--ink-3);
}
</style>
