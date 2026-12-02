<template>
  <view class="page">
    <app-navbar title="环节详情" />
    <view :style="{ height: navTotalHeight + 'px' }" />

    <empty-state
      v-if="!node"
      icon="alert"
      title="未找到该环节记录"
      desc="请返回溯源详情页重新进入，或核对链接是否完整"
      action-text="返回首页"
      @action="goHome"
    />

    <block v-else>
      <view class="wrap">
        <view class="head">
          <view class="head__stage">
            <app-icon :name="stage?.icon || 'package'" :size="26" color="#0f6b57" />
            <text>{{ stage?.name }}</text>
          </view>
          <text class="head__title">{{ node.title }}</text>
          <view class="head__time">
            <app-icon name="clock" :size="24" color="#9099a6" />
            <text class="mono">{{ node.time }}</text>
          </view>
        </view>

        <view class="card org">
          <text class="org__name">{{ node.org }}</text>
          <view class="org__line">
            <app-icon name="location" :size="24" color="#9099a6" />
            <text class="org__text">{{ node.address }}</text>
          </view>
          <view v-if="node.operator" class="org__line">
            <app-icon name="user" :size="24" color="#9099a6" />
            <text class="org__text">作业人 · {{ node.operator }}</text>
          </view>
          <view v-if="node.batchNo" class="org__line">
            <app-icon name="package" :size="24" color="#9099a6" />
            <text class="org__text">批次号 · {{ node.batchNo }}</text>
          </view>
        </view>

        <view class="block-title">作业记录</view>
        <view class="card desc">
          <text class="desc__text">{{ node.description }}</text>
        </view>

        <view class="block-title">关键数据</view>
        <view class="card metrics">
          <view v-for="metric in node.metrics" :key="metric.label" class="metric">
            <text class="metric__label">{{ metric.label }}</text>
            <text class="metric__value" :class="{ 'is-brand': metric.tone === 'brand' }">
              {{ metric.value }}<text class="metric__unit">{{ metric.unit || '' }}</text>
            </text>
          </view>
        </view>

        <block v-if="node.images && node.images.length">
          <view class="block-title">现场影像</view>
          <view class="gallery">
            <image
              v-for="(picture, index) in node.images"
              :key="index"
              class="gallery__img"
              :src="picture"
              mode="aspectFill"
              @tap="preview(picture)"
            />
          </view>
        </block>

        <block v-if="relatedCerts.length">
          <view class="block-title">关联凭证</view>
          <view
            v-for="cert in relatedCerts"
            :key="cert.id"
            class="card cert press"
            @tap="openCert(cert.id)"
          >
            <view class="cert__icon">
              <app-icon name="document" :size="34" color="#0f6b57" />
            </view>
            <view class="grow">
              <text class="cert__name ellipsis">{{ cert.name }}</text>
              <text class="cert__no mono">{{ cert.no }}</text>
            </view>
            <app-icon name="chevron-right" :size="24" color="#b3bac4" />
          </view>
        </block>

        <view class="bottom-space" />
      </view>

      <view class="pager">
        <view class="pager__btn press" :class="{ 'is-disabled': !prevNode }" @tap="goNode(prevNode)">
          <app-icon name="arrow-left" :size="24" color="#5b6472" />
          <text>上一环节</text>
        </view>
        <view class="pager__btn pager__btn--next press" :class="{ 'is-disabled': !nextNode }" @tap="goNode(nextNode)">
          <text>下一环节</text>
          <app-icon name="chevron-right" :size="24" color="#5b6472" />
        </view>
      </view>
    </block>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import AppNavbar from '@/components/app-navbar.vue'
import AppIcon from '@/components/app-icon.vue'
import EmptyState from '@/components/empty-state.vue'
import { fetchTraceByCode } from '@/api/trace'
import { STAGE_MAP } from '@/constants/stages'
import { useNavSize } from '@/composables/useNavSize'
import type { TraceCert, TraceNode, TraceProduct } from '@/types/trace'

const { navTotalHeight } = useNavSize()

const product = ref<TraceProduct | null>(null)
const nodeId = ref('')
const code = ref('')

const node = computed<TraceNode | null>(
  () => product.value?.nodes.find((item) => item.id === nodeId.value) ?? null
)
const stage = computed(() => (node.value ? STAGE_MAP[node.value.stage] : null))
const nodeIndex = computed(() =>
  product.value && node.value ? product.value.nodes.findIndex((item) => item.id === node.value?.id) : -1
)
const prevNode = computed(() =>
  product.value && nodeIndex.value > 0 ? product.value.nodes[nodeIndex.value - 1] : null
)
const nextNode = computed(() => {
  if (!product.value) return null
  const next = product.value.nodes[nodeIndex.value + 1]
  return next || null
})
const relatedCerts = computed<TraceCert[]>(() => {
  if (!product.value || !node.value?.certIds) return []
  return product.value.certs.filter((cert) => node.value?.certIds?.includes(cert.id))
})

onLoad(async (query) => {
  code.value = (query?.code || '') as string
  nodeId.value = (query?.nodeId || '') as string
  if (!code.value) return
  try {
    product.value = await fetchTraceByCode(code.value)
  } catch {
    product.value = null
  }
})

function goNode(target: TraceNode | null) {
  if (!target) return
  uni.redirectTo({
    url: `/pages/trace/node?code=${encodeURIComponent(code.value)}&nodeId=${target.id}`,
  })
}

function openCert(certId: string) {
  uni.navigateTo({
    url: `/pages/trace/cert?code=${encodeURIComponent(code.value)}&certId=${certId}`,
  })
}

function preview(url: string) {
  const urls = node.value?.images ?? [url]
  uni.previewImage({ current: url, urls })
}

function goHome() {
  uni.reLaunch({ url: '/pages/index/index' })
}
</script>

<style scoped>
.head {
  padding: 20rpx 6rpx 26rpx;
}
.head__stage {
  display: inline-flex;
  align-items: center;
  gap: 6rpx;
  padding: 6rpx 16rpx;
  border-radius: 10rpx;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 21rpx;
}
.head__title {
  display: block;
  margin-top: 16rpx;
  font-size: 44rpx;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: 1rpx;
  color: var(--ink);
}
.head__time {
  display: flex;
  align-items: center;
  gap: 6rpx;
  margin-top: 10rpx;
  font-size: 23rpx;
  color: var(--ink-3);
}

.org {
  padding: 26rpx;
}
.org__name {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: var(--ink);
}
.org__line {
  display: flex;
  align-items: flex-start;
  gap: 8rpx;
  margin-top: 12rpx;
}
.org__text {
  flex: 1;
  font-size: 23rpx;
  line-height: 1.55;
  color: var(--ink-2);
}

.block-title {
  margin: 34rpx 6rpx 16rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: var(--ink);
}

.desc {
  padding: 26rpx;
}
.desc__text {
  font-size: 26rpx;
  line-height: 1.75;
  color: var(--ink-2);
}

.metrics {
  display: flex;
  flex-wrap: wrap;
  padding: 10rpx 26rpx;
}
.metric {
  width: 50%;
  padding: 18rpx 0;
  box-sizing: border-box;
}
.metric__label {
  display: block;
  font-size: 21rpx;
  color: var(--ink-3);
}
.metric__value {
  display: block;
  margin-top: 4rpx;
  font-size: 32rpx;
  font-weight: 600;
  color: var(--ink);
}
.metric__value.is-brand {
  color: var(--brand);
}
.metric__unit {
  margin-left: 2rpx;
  font-size: 20rpx;
  font-weight: 400;
  color: var(--ink-3);
}

.gallery {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}
.gallery__img {
  width: 100%;
  height: 380rpx;
  border-radius: var(--radius-lg);
  background: var(--surface-3);
}

.cert {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx;
  margin-bottom: 18rpx;
}
.cert__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 76rpx;
  height: 76rpx;
  border-radius: 18rpx;
  background: var(--brand-soft);
}
.cert__name {
  display: block;
  font-size: 27rpx;
  font-weight: 500;
  color: var(--ink);
}
.cert__no {
  display: block;
  margin-top: 2rpx;
  font-size: 21rpx;
  color: var(--ink-3);
}

.bottom-space {
  height: 190rpx;
}

.pager {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 30;
  display: flex;
  gap: 16rpx;
  padding: 18rpx 32rpx;
  padding-bottom: calc(18rpx + constant(safe-area-inset-bottom));
  padding-bottom: calc(18rpx + env(safe-area-inset-bottom));
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(20rpx);
  border-top: 1rpx solid rgba(16, 20, 24, 0.06);
}
.pager__btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
  height: 84rpx;
  border-radius: 18rpx;
  background: var(--surface-2);
  border: 1rpx solid var(--line);
  font-size: 26rpx;
  color: var(--ink);
}
.pager__btn--next {
  background: var(--brand);
  border-color: var(--brand);
  color: #ffffff;
}
.pager__btn.is-disabled {
  opacity: 0.35;
}

@media (prefers-color-scheme: dark) {
  .pager {
    background: rgba(22, 26, 32, 0.94);
    border-top-color: rgba(255, 255, 255, 0.07);
  }
}
</style>
