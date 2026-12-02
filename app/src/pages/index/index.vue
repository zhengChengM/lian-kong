<template>
  <view class="page page--tabbar">
    <app-navbar :show-back="false" title="">
      <template #left>
        <view class="brand">
          <view class="brand__mark">链</view>
          <view class="brand__text">
            <text class="brand__name">链控</text>
            <text class="brand__sub">全链路溯源</text>
          </view>
        </view>
      </template>
      <template #right>
        <view class="nav-icon press" @tap="goHelp">
          <app-icon name="help" :size="38" />
        </view>
      </template>
    </app-navbar>

    <view :style="{ height: navTotalHeight + 'px' }" />

    <view class="wrap">
      <view class="hero">
        <view class="hero__glow" />
        <text class="hero__eyebrow">CHAIN TRACEABILITY</text>
        <text class="hero__title">每一件商品</text>
        <text class="hero__title">都有迹可循</text>
        <text class="hero__desc">从原料产地到你的手中，六大环节全流程上链存证</text>

        <view class="query">
          <view class="query__field">
            <app-icon name="search" :size="30" color="#98a2b0" />
            <input
              v-model="code"
              class="query__input"
              type="text"
              confirm-type="search"
              placeholder="输入 16 位溯源码"
              placeholder-style="color: rgba(255,255,255,0.38)"
              @confirm="doQuery"
            />
            <view v-if="code" class="query__clear" @tap="code = ''">
              <app-icon name="close" :size="20" color="#98a2b0" />
            </view>
          </view>
          <view class="query__btn press" @tap="doQuery">查询</view>
        </view>

        <view class="scan" @tap="showScanTip">
          <app-icon name="scan" :size="26" color="#8fd8c3" />
          <text class="scan__text">微信 / 支付宝「扫一扫」包装二维码，直达溯源页</text>
        </view>
      </view>
    </view>

    <view class="wrap">
      <view class="stats card">
        <view v-for="(item, index) in stats" :key="item.label" class="stats__item">
          <view class="stats__value">
            {{ item.value }}<text class="stats__unit">{{ item.unit }}</text>
          </view>
          <text class="stats__label">{{ item.label }}</text>
          <view v-if="index !== stats.length - 1" class="stats__line" />
        </view>
      </view>
    </view>

    <view v-if="recent.length" class="section">
      <view class="section-head">
        <text class="section-title">最近查询</text>
        <text class="section-extra" @tap="goRecords">全部记录</text>
      </view>
      <view class="wrap">
        <view class="recent card">
          <view
            v-for="(item, index) in recent"
            :key="item.code"
            class="recent__item press"
            :class="{ 'is-last': index === recent.length - 1 }"
            @tap="openByCode(item.code)"
          >
            <image class="recent__thumb" :src="item.thumb" mode="aspectFill" />
            <view class="grow">
              <text class="recent__name ellipsis">{{ item.name }}</text>
              <text class="recent__meta mono">{{ item.code }}</text>
            </view>
            <app-icon name="chevron-right" :size="24" color="#b3bac4" />
          </view>
        </view>
      </view>
    </view>

    <view class="section">
      <view class="section-head">
        <text class="section-title">可溯源商品</text>
        <text class="section-extra">示例数据</text>
      </view>
      <view class="wrap">
        <view
          v-for="item in products"
          :key="item.traceCode"
          class="product press"
          @tap="openByCode(item.traceCode)"
        >
          <image class="product__thumb" :src="item.thumb" mode="aspectFill" />
          <view class="product__body">
            <view class="product__top">
              <text class="product__brand">{{ item.brand }}</text>
              <text class="tag tag--brand">{{ item.category }}</text>
            </view>
            <text class="product__name ellipsis">{{ item.name }}</text>
            <text class="product__meta ellipsis">{{ item.spec }} · {{ item.origin }}</text>
            <view class="product__foot">
              <text class="product__code mono">{{ item.traceCode }}</text>
              <text class="product__more">查看链路</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <view class="section">
      <view class="section-head">
        <text class="section-title">怎么用</text>
      </view>
      <view class="wrap">
        <view class="steps card">
          <view v-for="(step, index) in STEPS" :key="step.title" class="step">
            <view class="step__num">{{ index + 1 }}</view>
            <view class="grow">
              <text class="step__title">{{ step.title }}</text>
              <text class="step__desc">{{ step.desc }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <view class="footer">
      <text class="footer__main">链控 · 产品全链路可信溯源</text>
      <text class="footer__sub">数据由生产、物流与零售终端共同上链</text>
    </view>

    <app-tabbar active="home" />
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import AppNavbar from '@/components/app-navbar.vue'
import AppTabbar from '@/components/app-tabbar.vue'
import AppIcon from '@/components/app-icon.vue'
import { fetchPlatformStats, fetchSampleProducts } from '@/api/trace'
import { PLATFORM_STATS } from '@/mock/trace-data'
import { useTraceStore } from '@/stores/trace'
import { useNavSize } from '@/composables/useNavSize'
import type { TraceProduct } from '@/types/trace'

const { navTotalHeight } = useNavSize()
const traceStore = useTraceStore()

const code = ref('')
const products = ref<TraceProduct[]>([])
const stats = ref(PLATFORM_STATS)

const recent = computed(() => traceStore.recentRecords)

const STEPS = [
  { title: '扫码或输入溯源码', desc: '包装二维码扫码直达，也可手动输入 16 位溯源码' },
  { title: '核验真伪', desc: '比对链上存证与查询次数，识别异常扫码风险' },
  { title: '查看全链路', desc: '产地、供应、生产、经销、零售到手的完整记录' },
  { title: '查看凭证', desc: '检测报告、生产许可与资质证明逐项可查' },
]

onLoad((query) => {
  traceStore.load()
  const scanned = readScannedCode(query)
  if (scanned) {
    // 扫码落地：带 code 参数进入时直接打开溯源详情
    setTimeout(() => {
      uni.navigateTo({ url: `/pages/trace/detail?code=${encodeURIComponent(scanned)}` })
    }, 80)
  }
})

/** 兼容两种扫码落地链接：#/pages/index/index?code=xxx 与 /?code=xxx */
function readScannedCode(query?: Record<string, string | undefined>): string {
  const fromRoute = query?.code || query?.traceCode
  if (fromRoute) return fromRoute
  // #ifdef H5
  if (typeof window !== 'undefined') {
    const params = new URLSearchParams(window.location.search)
    return params.get('code') || params.get('traceCode') || ''
  }
  // #endif
  return ''
}

onShow(() => {
  traceStore.load()
})

fetchSampleProducts().then((list) => {
  products.value = list
})
fetchPlatformStats().then((list) => {
  stats.value = list
})

function doQuery() {
  const value = code.value.trim()
  if (!value) {
    uni.showToast({ title: '请输入溯源码', icon: 'none' })
    return
  }
  if (value.length < 6) {
    uni.showToast({ title: '请输入完整溯源码', icon: 'none' })
    return
  }
  openByCode(value)
}

function openByCode(value: string) {
  uni.navigateTo({ url: `/pages/trace/detail?code=${encodeURIComponent(value)}` })
}

function goRecords() {
  uni.reLaunch({ url: '/pages/records/index' })
}

function goHelp() {
  uni.reLaunch({ url: '/pages/help/index' })
}

function showScanTip() {
  uni.showModal({
    title: '使用微信 / 支付宝扫码',
    content:
      '打开微信或支付宝，使用「扫一扫」对准商品包装上的溯源二维码，即可直接进入本页查看全链路信息。',
    showCancel: false,
    confirmText: '我知道了',
  })
}
</script>

<style scoped>
.brand {
  display: flex;
  align-items: center;
  gap: 14rpx;
}
.brand__mark {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 56rpx;
  height: 56rpx;
  border-radius: 16rpx;
  background: var(--brand);
  color: #ffffff;
  font-size: 28rpx;
  font-weight: 700;
}
.brand__text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}
.brand__name {
  font-size: 27rpx;
  font-weight: 700;
  letter-spacing: 1rpx;
  color: var(--ink);
}
.brand__sub {
  font-size: 18rpx;
  letter-spacing: 2rpx;
  color: var(--ink-3);
}
.nav-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
}

/* ---------- Hero ---------- */
.hero {
  position: relative;
  overflow: hidden;
  margin-top: 12rpx;
  padding: 44rpx 34rpx 34rpx;
  border-radius: 36rpx;
  background: linear-gradient(155deg, #1a2129 0%, #10151a 62%);
  box-shadow: 0 20rpx 46rpx rgba(16, 20, 24, 0.22);
}
.hero__glow {
  position: absolute;
  top: -160rpx;
  right: -120rpx;
  width: 420rpx;
  height: 420rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(23, 161, 132, 0.42) 0%, rgba(23, 161, 132, 0) 68%);
  pointer-events: none;
}
.hero__eyebrow {
  position: relative;
  display: block;
  font-size: 19rpx;
  letter-spacing: 4rpx;
  color: rgba(255, 255, 255, 0.4);
}
.hero__title {
  position: relative;
  display: block;
  margin-top: 6rpx;
  font-size: 56rpx;
  font-weight: 700;
  line-height: 1.24;
  letter-spacing: 2rpx;
  color: #ffffff;
}
.hero__desc {
  position: relative;
  display: block;
  margin-top: 18rpx;
  font-size: 24rpx;
  line-height: 1.6;
  color: rgba(255, 255, 255, 0.56);
}
.query {
  position: relative;
  display: flex;
  gap: 12rpx;
  margin-top: 32rpx;
}
.query__field {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12rpx;
  height: 88rpx;
  padding: 0 22rpx;
  border-radius: 18rpx;
  background: rgba(255, 255, 255, 0.08);
  border: 1rpx solid rgba(255, 255, 255, 0.13);
}
.query__input {
  flex: 1;
  height: 88rpx;
  font-size: 27rpx;
  color: #ffffff;
}
.query__clear {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34rpx;
  height: 34rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.14);
}
.query__btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 142rpx;
  height: 88rpx;
  border-radius: 18rpx;
  background: #17a184;
  color: #ffffff;
  font-size: 28rpx;
  font-weight: 600;
  letter-spacing: 2rpx;
}
.scan {
  position: relative;
  display: flex;
  align-items: center;
  gap: 8rpx;
  margin-top: 22rpx;
}
.scan__text {
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.46);
}

/* ---------- 平台数据 ---------- */
.stats {
  display: flex;
  margin-top: 24rpx;
  padding: 28rpx 8rpx;
}
.stats__item {
  position: relative;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
}
.stats__value {
  font-size: 36rpx;
  font-weight: 700;
  letter-spacing: 0.5rpx;
  color: var(--ink);
}
.stats__unit {
  margin-left: 4rpx;
  font-size: 20rpx;
  font-weight: 400;
  color: var(--ink-3);
}
.stats__label {
  font-size: 21rpx;
  color: var(--ink-3);
}
.stats__line {
  position: absolute;
  right: 0;
  top: 10rpx;
  bottom: 10rpx;
  width: 1rpx;
  background: var(--line);
}

/* ---------- 最近查询 ---------- */
.recent {
  padding: 4rpx 26rpx;
}
.recent__item {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 24rpx 0;
  border-bottom: 1rpx solid var(--line);
}
.recent__item.is-last {
  border-bottom: none;
}
.recent__thumb {
  width: 84rpx;
  height: 84rpx;
  border-radius: 14rpx;
  background: var(--surface-3);
}
.recent__name {
  display: block;
  font-size: 27rpx;
  font-weight: 500;
  color: var(--ink);
}
.recent__meta {
  font-size: 21rpx;
  color: var(--ink-3);
}

/* ---------- 商品卡片 ---------- */
.product {
  display: flex;
  gap: 22rpx;
  padding: 22rpx;
  margin-bottom: 20rpx;
  background: var(--surface);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow);
}
.product__thumb {
  width: 176rpx;
  height: 176rpx;
  border-radius: 20rpx;
  background: var(--surface-3);
}
.product__body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  padding: 4rpx 0;
}
.product__top {
  display: flex;
  align-items: center;
  gap: 10rpx;
}
.product__brand {
  font-size: 21rpx;
  letter-spacing: 1rpx;
  color: var(--ink-3);
}
.product__name {
  margin-top: 8rpx;
  font-size: 30rpx;
  font-weight: 600;
  color: var(--ink);
}
.product__meta {
  margin-top: 6rpx;
  font-size: 22rpx;
  color: var(--ink-3);
}
.product__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: auto;
  padding-top: 14rpx;
}
.product__code {
  font-size: 20rpx;
  color: var(--ink-3);
}
.product__more {
  font-size: 23rpx;
  font-weight: 500;
  color: var(--brand);
}

/* ---------- 使用步骤 ---------- */
.steps {
  padding: 6rpx 26rpx;
}
.step {
  display: flex;
  gap: 20rpx;
  padding: 24rpx 0;
  border-bottom: 1rpx solid var(--line);
}
.step:last-child {
  border-bottom: none;
}
.step__num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 22rpx;
  font-weight: 700;
}
.step__title {
  display: block;
  font-size: 27rpx;
  font-weight: 500;
  color: var(--ink);
}
.step__desc {
  display: block;
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1.6;
  color: var(--ink-3);
}

.footer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
  padding: 56rpx 0 24rpx;
}
.footer__main {
  font-size: 23rpx;
  letter-spacing: 1rpx;
  color: var(--ink-3);
}
.footer__sub {
  font-size: 20rpx;
  color: var(--ink-3);
  opacity: 0.7;
}
</style>
