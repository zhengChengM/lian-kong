<template>
  <view class="page">
    <app-navbar title="凭证详情" />
    <view :style="{ height: navTotalHeight + 'px' }" />

    <empty-state
      v-if="!cert"
      icon="document"
      title="未找到该凭证"
      desc="凭证可能已被撤销或链接不完整，请返回溯源详情重新查看"
      action-text="返回首页"
      @action="goHome"
    />

    <block v-else>
      <view class="wrap">
        <view class="cert-head">
          <view class="cert-head__icon">
            <app-icon name="document" :size="56" color="#0f6b57" />
          </view>
          <text class="cert-head__name">{{ cert.name }}</text>
          <view class="cert-head__status">
            <text class="tag" :class="statusClass">{{ CERT_STATUS_TEXT[cert.status] }}</text>
            <text class="cert-head__issuer">{{ cert.issuer }}</text>
          </view>
        </view>

        <view class="card detail">
          <view class="detail__row">
            <text class="detail__k">证书编号</text>
            <text class="detail__v mono">{{ cert.no }}</text>
          </view>
          <view class="detail__row">
            <text class="detail__k">签发机构</text>
            <text class="detail__v">{{ cert.issuer }}</text>
          </view>
          <view class="detail__row">
            <text class="detail__k">签发日期</text>
            <text class="detail__v">{{ cert.issuedAt }}</text>
          </view>
          <view class="detail__row">
            <text class="detail__k">有效期至</text>
            <text class="detail__v">{{ cert.expiresAt }}</text>
          </view>
          <view class="detail__row">
            <text class="detail__k">关联批次</text>
            <text class="detail__v mono">{{ product?.batchNo }}</text>
          </view>
        </view>

        <view class="block-title">凭证说明</view>
        <view class="card desc">
          <text>{{ cert.summary }}</text>
        </view>

        <block v-if="cert.image">
          <view class="block-title">凭证影像</view>
          <view class="scan-card">
            <image class="scan-card__img" :src="cert.image" mode="aspectFill" @tap="preview" />
            <text class="scan-card__tip">点击可查看大图 · 影像与链上存证哈希一一对应</text>
          </view>
        </block>

        <view class="block-title">链上存证</view>
        <view class="card block">
          <view class="block__row">
            <text class="block__k">存证网络</text>
            <text class="block__v">{{ product?.block.chain }}</text>
          </view>
          <view class="block__row">
            <text class="block__k">交易哈希</text>
            <text class="block__v mono">{{ product?.block.txHash }}</text>
          </view>
          <view class="block__row">
            <text class="block__k">上链时间</text>
            <text class="block__v">{{ product?.block.time }}</text>
          </view>
        </view>

        <view class="foot-note">
          本凭证信息由签发机构提供并同步至区块链，平台仅做存证展示，不作为任何商业承诺。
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
import { CERT_STATUS_TEXT } from '@/constants/stages'
import { useNavSize } from '@/composables/useNavSize'
import type { TraceCert, TraceProduct } from '@/types/trace'

const { navTotalHeight } = useNavSize()

const product = ref<TraceProduct | null>(null)
const certId = ref('')

const cert = computed<TraceCert | null>(
  () => product.value?.certs.find((item) => item.id === certId.value) ?? null
)
const statusClass = computed(() => {
  if (cert.value?.status === 'valid') return 'tag--brand'
  if (cert.value?.status === 'expiring') return 'tag--gold'
  return 'tag--danger'
})

onLoad(async (query) => {
  certId.value = (query?.certId || '') as string
  const code = (query?.code || '') as string
  if (!code) return
  try {
    product.value = await fetchTraceByCode(code)
  } catch {
    product.value = null
  }
})

function preview() {
  if (cert.value?.image) uni.previewImage({ urls: [cert.value.image] })
}

function goHome() {
  uni.reLaunch({ url: '/pages/index/index' })
}
</script>

<style scoped>
.cert-head {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 36rpx 0 30rpx;
}
.cert-head__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 120rpx;
  height: 120rpx;
  border-radius: 32rpx;
  background: var(--brand-soft);
}
.cert-head__name {
  margin-top: 20rpx;
  font-size: 38rpx;
  font-weight: 700;
  text-align: center;
  color: var(--ink);
}
.cert-head__status {
  display: flex;
  align-items: center;
  gap: 10rpx;
  margin-top: 12rpx;
}
.cert-head__issuer {
  font-size: 22rpx;
  color: var(--ink-3);
}

.detail {
  padding: 8rpx 26rpx;
}
.detail__row {
  display: flex;
  justify-content: space-between;
  gap: 24rpx;
  padding: 20rpx 0;
  border-bottom: 1rpx solid var(--line);
}
.detail__row:last-child {
  border-bottom: none;
}
.detail__k {
  flex-shrink: 0;
  font-size: 23rpx;
  color: var(--ink-3);
}
.detail__v {
  flex: 1;
  text-align: right;
  font-size: 24rpx;
  color: var(--ink);
  word-break: break-all;
}

.block-title {
  margin: 34rpx 6rpx 16rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: var(--ink);
}

.desc {
  padding: 26rpx;
  font-size: 25rpx;
  line-height: 1.75;
  color: var(--ink-2);
}

.scan-card {
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: var(--surface);
  box-shadow: var(--shadow);
}
.scan-card__img {
  width: 100%;
  height: 420rpx;
  background: var(--surface-3);
}
.scan-card__tip {
  display: block;
  padding: 18rpx 22rpx;
  font-size: 21rpx;
  color: var(--ink-3);
}

.block {
  padding: 20rpx 26rpx;
}
.block__row {
  display: flex;
  justify-content: space-between;
  gap: 20rpx;
  padding: 10rpx 0;
}
.block__k {
  flex-shrink: 0;
  font-size: 22rpx;
  color: var(--ink-3);
}
.block__v {
  flex: 1;
  text-align: right;
  font-size: 22rpx;
  color: var(--ink-2);
  word-break: break-all;
}

.foot-note {
  padding: 40rpx 10rpx 30rpx;
  font-size: 20rpx;
  line-height: 1.7;
  color: var(--ink-3);
  opacity: 0.85;
}
</style>
