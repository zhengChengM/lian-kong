<template>
  <view class="page">
    <app-navbar title="溯源详情">
      <template #right>
        <view class="nav-icon press" @tap="share">
          <app-icon name="share" :size="36" />
        </view>
      </template>
    </app-navbar>
    <view :style="{ height: navTotalHeight + 'px' }" />

    <!-- 加载态 -->
    <view v-if="loading" class="wrap skeleton">
      <view class="card sk-card">
        <view class="sk sk-thumb" />
        <view class="grow">
          <view class="sk sk-line" style="width: 40%" />
          <view class="sk sk-line" style="width: 80%; height: 32rpx" />
          <view class="sk sk-line" style="width: 60%" />
        </view>
      </view>
      <view class="card sk-card" style="height: 180rpx" />
      <view class="card sk-card" style="height: 300rpx" />
    </view>

    <!-- 查询失败 -->
    <view v-else-if="!product">
      <empty-state
        icon="alert"
        title="未查询到该溯源码"
        desc="请核对包装上的溯源码是否输入正确，或直接使用微信 / 支付宝扫码进入"
        action-text="返回首页"
        @action="goHome"
      />
      <view class="wrap">
        <view class="suggest card">
          <text class="suggest__title">试试示例溯源码</text>
          <view
            v-for="item in SAMPLE_CODES"
            :key="item.code"
            class="suggest__item press"
            @tap="reopen(item.code)"
          >
            <text class="suggest__name">{{ item.name }}</text>
            <text class="suggest__code mono">{{ item.code }}</text>
          </view>
        </view>
      </view>
    </view>

    <block v-else>
      <view class="wrap">
        <!-- 商品信息 -->
        <view class="card p-card">
          <view class="p-head">
            <image class="p-thumb" :src="product.thumb" mode="aspectFill" />
            <view class="grow">
              <view class="p-brand">
                <text>{{ product.brand }}</text>
                <text class="tag tag--brand">{{ product.category }}</text>
              </view>
              <text class="p-name">{{ product.name }}</text>
              <text class="p-spec">{{ product.spec }} · 批次 {{ product.batchNo }}</text>
            </view>
          </view>

          <view class="p-code">
            <view class="grow">
              <text class="p-code__label">溯源码</text>
              <text class="p-code__value mono">{{ groupedCode }}</text>
            </view>
            <view class="p-code__copy press" @tap="copyCode">
              <app-icon name="copy" :size="24" color="#5b6472" />
              <text>复制</text>
            </view>
          </view>
        </view>

        <!-- 验真横幅 -->
        <view class="verify">
          <view class="verify__icon">
            <app-icon name="shield" :size="50" color="#17a184" />
          </view>
          <view class="grow">
            <view class="verify__title">正品验证通过</view>
            <view class="verify__desc">
              首次查询 {{ product.stats.firstScanAt }} · 累计 {{ product.stats.scanCount }} 次查询
            </view>
          </view>
          <text class="verify__seal">已上链</text>
        </view>

        <!-- 关键信息 -->
        <view class="card info">
          <view class="info__row">
            <view class="info__item">
              <text class="info__label">生产日期</text>
              <text class="info__value">{{ product.productionDate }}</text>
            </view>
            <view class="info__item">
              <text class="info__label">保质期至</text>
              <text class="info__value">{{ product.expiryDate }}</text>
            </view>
          </view>
          <view class="info__row">
            <view class="info__item">
              <text class="info__label">原料产地</text>
              <text class="info__value">{{ product.origin }}</text>
            </view>
            <view class="info__item">
              <text class="info__label">保质期</text>
              <text class="info__value">{{ product.shelfLife }}</text>
            </view>
          </view>
        </view>

        <!-- 链路概览 -->
        <view class="overview">
          <view class="grow">
            <text class="overview__title">全链路概览</text>
            <text class="overview__desc">
              {{ product.stats.nodeCount }} 个环节 · 历时 {{ product.stats.durationDays }} 天 · 约
              {{ thousands(product.stats.distanceKm) }} 公里
            </text>
          </view>
          <view class="overview__badge">
            <app-icon name="check" :size="24" color="#0f6b57" />
            <text>链路完整</text>
          </view>
        </view>
      </view>

      <!-- 分段导航 -->
      <view class="tabs" :style="{ top: navTotalHeight + 'px' }">
        <view
          v-for="tab in TABS"
          :key="tab.key"
          class="tabs__item"
          :class="{ 'is-active': activeTab === tab.key }"
          @tap="activeTab = tab.key"
        >
          {{ tab.label }}
        </view>
      </view>

      <!-- 全链路 -->
      <view v-if="activeTab === 'chain'" class="tab-body">
        <view class="wrap">
          <view class="card stepper-card">
            <chain-stepper :active-index="product.nodes.length - 1" />
          </view>
        </view>

        <view class="chain-head">
          <text class="chain-head__title">全链路时间轴</text>
          <text class="chain-head__hint">共 {{ product.nodes.length }} 个节点</text>
        </view>

        <chain-timeline :nodes="product.nodes" @select="openNode" />

        <view class="wrap">
          <view class="card block">
            <view class="block__head">
              <app-icon name="link" :size="28" color="#0f6b57" />
              <text>区块链存证</text>
            </view>
            <view class="block__row">
              <text class="block__k">存证网络</text>
              <text class="block__v">{{ product.block.chain }}</text>
            </view>
            <view class="block__row">
              <text class="block__k">交易哈希</text>
              <text class="block__v mono">{{ shortHash }}</text>
            </view>
            <view class="block__row">
              <text class="block__k">区块高度</text>
              <text class="block__v mono">{{ product.block.height }}</text>
            </view>
            <view class="block__row">
              <text class="block__k">上链时间</text>
              <text class="block__v">{{ product.block.time }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 检测报告 -->
      <view v-else-if="activeTab === 'cert'" class="tab-body">
        <view class="wrap">
          <view
            v-for="cert in product.certs"
            :key="cert.id"
            class="card cert press"
            @tap="openCert(cert.id)"
          >
            <view class="cert__icon">
              <app-icon name="document" :size="38" color="#0f6b57" />
            </view>
            <view class="grow">
              <view class="cert__top">
                <text class="cert__name ellipsis">{{ cert.name }}</text>
                <text class="tag" :class="certTagClass(cert.status)">
                  {{ CERT_STATUS_TEXT[cert.status] }}
                </text>
              </view>
              <text class="cert__issuer ellipsis">{{ cert.issuer }}</text>
              <text class="cert__no mono">{{ cert.no }}</text>
            </view>
            <app-icon name="chevron-right" :size="24" color="#b3bac4" />
          </view>
          <view class="hint">凭证由签发机构提供，链上存证时间与签发时间一致，可点击查看详情。</view>
        </view>
      </view>

      <!-- 企业资质 -->
      <view v-else class="tab-body">
        <view class="wrap">
          <view v-for="company in product.companies" :key="company.id" class="card company">
            <view class="company__top">
              <text class="company__role">{{ company.role }}</text>
              <text class="company__name">{{ company.name }}</text>
            </view>
            <view class="company__line">
              <text class="company__k">统一社会信用代码</text>
              <text class="company__v mono">{{ company.creditCode }}</text>
            </view>
            <view class="company__line">
              <text class="company__k">注册地址</text>
              <text class="company__v">{{ company.address }}</text>
            </view>
            <view class="company__tags">
              <text v-for="tag in company.tags" :key="tag" class="tag">{{ tag }}</text>
              <text class="tag tag--brand">工商已核验</text>
            </view>
            <view class="company__foot">
              <text class="company__contact">联系人 {{ company.contact }}</text>
              <view class="company__call press" @tap="call(company.phone)">
                <app-icon name="phone" :size="22" color="#0f6b57" />
                <text>联系企业</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <view class="bottom-space" />
    </block>

    <!-- 底部操作栏 -->
    <view v-if="product && !loading" class="actions">
      <view class="actions__item press" @tap="share">
        <app-icon name="share" :size="34" />
        <text>分享</text>
      </view>
      <view class="actions__main btn btn--primary press" @tap="feedback">发现问题？反馈</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import AppNavbar from '@/components/app-navbar.vue'
import AppIcon from '@/components/app-icon.vue'
import ChainStepper from '@/components/chain-stepper.vue'
import ChainTimeline from '@/components/chain-timeline.vue'
import EmptyState from '@/components/empty-state.vue'
import { fetchTraceByCode } from '@/api/trace'
import { SAMPLE_CODES } from '@/mock/trace-data'
import { CERT_STATUS_TEXT } from '@/constants/stages'
import { useTraceStore } from '@/stores/trace'
import { useNavSize } from '@/composables/useNavSize'
import { groupCode, thousands } from '@/utils/format'
import type { CertStatus, TraceNode, TraceProduct } from '@/types/trace'

type TabKey = 'chain' | 'cert' | 'company'

const TABS: { key: TabKey; label: string }[] = [
  { key: 'chain', label: '全链路' },
  { key: 'cert', label: '检测报告' },
  { key: 'company', label: '企业资质' },
]

const { navTotalHeight } = useNavSize()
const traceStore = useTraceStore()

const product = ref<TraceProduct | null>(null)
const loading = ref(true)
const activeTab = ref<TabKey>('chain')
const currentCode = ref('')

const groupedCode = computed(() => groupCode(product.value?.traceCode ?? ''))
const shortHash = computed(() => {
  const hash = product.value?.block.txHash ?? ''
  return hash.length > 22 ? `${hash.slice(0, 10)}...${hash.slice(-10)}` : hash
})

onLoad((query) => {
  currentCode.value = (query?.code || query?.traceCode || '') as string
  loadTrace(currentCode.value)
})

async function loadTrace(code: string) {
  if (!code) {
    loading.value = false
    product.value = null
    return
  }
  loading.value = true
  try {
    const detail = await fetchTraceByCode(code)
    product.value = detail
    traceStore.addRecord(detail)
  } catch {
    product.value = null
  } finally {
    loading.value = false
  }
}

function reopen(code: string) {
  currentCode.value = code
  activeTab.value = 'chain'
  loadTrace(code)
}

function goHome() {
  uni.reLaunch({ url: '/pages/index/index' })
}

function openNode(node: TraceNode) {
  uni.navigateTo({
    url: `/pages/trace/node?code=${encodeURIComponent(currentCode.value)}&nodeId=${node.id}`,
  })
}

function openCert(certId: string) {
  uni.navigateTo({
    url: `/pages/trace/cert?code=${encodeURIComponent(currentCode.value)}&certId=${certId}`,
  })
}

function certTagClass(status: CertStatus) {
  if (status === 'valid') return 'tag--brand'
  if (status === 'expiring') return 'tag--gold'
  return 'tag--danger'
}

function copyCode() {
  const code = product.value?.traceCode
  if (!code) return
  uni.setClipboardData({
    data: code,
    success: () => uni.showToast({ title: '溯源码已复制', icon: 'none' }),
  })
}

function share() {
  const code = currentCode.value
  const link = `https://trace.liankong.cn/#/pages/trace/detail?code=${code}`
  uni.setClipboardData({
    data: link,
    success: () => uni.showToast({ title: '溯源链接已复制', icon: 'none' }),
  })
}

function call(phone: string) {
  uni.makePhoneCall({
    phoneNumber: phone,
    fail: () => uni.showToast({ title: '当前设备不支持拨号', icon: 'none' }),
  })
}

function feedback() {
  uni.showModal({
    title: '问题反馈',
    content: '如发现溯源信息与实物不符，请联系平台客服核实处理。客服热线 400-800-1288。',
    confirmText: '拨打电话',
    cancelText: '取消',
    success: (res) => {
      if (res.confirm) call('4008001288')
    },
  })
}
</script>

<style scoped>
.nav-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
}

/* 骨架屏 */
.skeleton {
  padding-top: 20rpx;
}
.sk-card {
  display: flex;
  gap: 22rpx;
  padding: 26rpx;
  margin-bottom: 22rpx;
}
.sk {
  background: linear-gradient(90deg, var(--surface-2), var(--surface-3), var(--surface-2));
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite linear;
  border-radius: 10rpx;
}
.sk-thumb {
  width: 150rpx;
  height: 150rpx;
  border-radius: 18rpx;
}
.sk-line {
  height: 24rpx;
  margin-bottom: 16rpx;
}
@keyframes shimmer {
  0% {
    background-position: 100% 0;
  }
  100% {
    background-position: -100% 0;
  }
}

/* 商品卡 */
.p-card {
  margin-top: 20rpx;
  padding: 26rpx;
}
.p-head {
  display: flex;
  gap: 22rpx;
}
.p-thumb {
  width: 168rpx;
  height: 168rpx;
  border-radius: 20rpx;
  background: var(--surface-3);
}
.p-brand {
  display: flex;
  align-items: center;
  gap: 10rpx;
  font-size: 21rpx;
  letter-spacing: 1rpx;
  color: var(--ink-3);
}
.p-name {
  display: block;
  margin-top: 8rpx;
  font-size: 34rpx;
  font-weight: 600;
  line-height: 1.35;
  color: var(--ink);
}
.p-spec {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  color: var(--ink-3);
}
.p-code {
  display: flex;
  align-items: center;
  margin-top: 24rpx;
  padding-top: 22rpx;
  border-top: 1rpx dashed var(--line-2);
}
.p-code__label {
  display: block;
  font-size: 21rpx;
  color: var(--ink-3);
}
.p-code__value {
  display: block;
  margin-top: 4rpx;
  font-size: 28rpx;
  font-weight: 600;
  letter-spacing: 1rpx;
  color: var(--ink);
}
.p-code__copy {
  display: flex;
  align-items: center;
  gap: 6rpx;
  height: 56rpx;
  padding: 0 20rpx;
  border-radius: 28rpx;
  background: var(--surface-2);
  font-size: 22rpx;
  color: var(--ink-2);
}

/* 验真横幅 */
.verify {
  display: flex;
  align-items: center;
  gap: 18rpx;
  margin-top: 22rpx;
  padding: 24rpx 26rpx;
  border-radius: var(--radius-lg);
  background: linear-gradient(120deg, rgba(23, 161, 132, 0.13), rgba(23, 161, 132, 0.04));
  border: 1rpx solid rgba(23, 161, 132, 0.18);
}
.verify__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  background: var(--surface);
}
.verify__title {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--brand);
}
.verify__desc {
  margin-top: 4rpx;
  font-size: 21rpx;
  color: var(--ink-3);
}
.verify__seal {
  flex-shrink: 0;
  padding: 4rpx 14rpx;
  border-radius: 8rpx;
  font-size: 20rpx;
  color: var(--brand);
  background: var(--surface);
  border: 1rpx solid rgba(23, 161, 132, 0.24);
}

/* 关键信息 */
.info {
  margin-top: 22rpx;
  padding: 6rpx 26rpx;
}
.info__row {
  display: flex;
  padding: 20rpx 0;
  border-bottom: 1rpx solid var(--line);
}
.info__row:last-child {
  border-bottom: none;
}
.info__item {
  flex: 1;
  min-width: 0;
}
.info__label {
  display: block;
  font-size: 21rpx;
  color: var(--ink-3);
}
.info__value {
  display: block;
  margin-top: 4rpx;
  font-size: 25rpx;
  font-weight: 500;
  color: var(--ink);
}

/* 概览 */
.overview {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-top: 26rpx;
  padding: 0 6rpx;
}
.overview__title {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: var(--ink);
}
.overview__desc {
  display: block;
  margin-top: 4rpx;
  font-size: 22rpx;
  color: var(--ink-3);
}
.overview__badge {
  display: flex;
  align-items: center;
  gap: 4rpx;
  padding: 8rpx 16rpx;
  border-radius: 10rpx;
  background: var(--brand-soft);
  font-size: 21rpx;
  color: var(--brand);
}

/* 分段导航 */
.tabs {
  position: sticky;
  z-index: 20;
  display: flex;
  gap: 8rpx;
  margin: 26rpx 32rpx 20rpx;
  padding: 8rpx;
  border-radius: 18rpx;
  background: var(--surface-3);
  backdrop-filter: blur(16rpx);
}
.tabs__item {
  flex: 1;
  height: 64rpx;
  line-height: 64rpx;
  text-align: center;
  border-radius: 14rpx;
  font-size: 25rpx;
  color: var(--ink-2);
  transition: background 0.2s ease, color 0.2s ease;
}
.tabs__item.is-active {
  background: var(--surface);
  color: var(--ink);
  font-weight: 600;
  box-shadow: 0 4rpx 12rpx rgba(16, 20, 24, 0.06);
}

.stepper-card {
  padding: 28rpx 16rpx 22rpx;
}

.chain-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding: 34rpx 32rpx 20rpx;
}
.chain-head__title {
  font-size: 30rpx;
  font-weight: 600;
  color: var(--ink);
}
.chain-head__hint {
  font-size: 22rpx;
  color: var(--ink-3);
}

/* 存证卡 */
.block {
  margin-top: 10rpx;
  padding: 26rpx;
}
.block__head {
  display: flex;
  align-items: center;
  gap: 8rpx;
  margin-bottom: 14rpx;
  font-size: 27rpx;
  font-weight: 600;
  color: var(--ink);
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
  font-size: 22rpx;
  text-align: right;
  color: var(--ink-2);
  word-break: break-all;
}

/* 凭证 */
.cert {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 26rpx;
  margin-bottom: 20rpx;
}
.cert__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 84rpx;
  height: 84rpx;
  border-radius: 20rpx;
  background: var(--brand-soft);
}
.cert__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14rpx;
}
.cert__name {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--ink);
}
.cert__issuer {
  display: block;
  margin-top: 4rpx;
  font-size: 22rpx;
  color: var(--ink-2);
}
.cert__no {
  display: block;
  margin-top: 2rpx;
  font-size: 21rpx;
  color: var(--ink-3);
}
.hint {
  padding: 8rpx 8rpx 0;
  font-size: 21rpx;
  line-height: 1.6;
  color: var(--ink-3);
}

/* 企业 */
.company {
  padding: 26rpx;
  margin-bottom: 20rpx;
}
.company__top {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.company__role {
  flex-shrink: 0;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 20rpx;
}
.company__name {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--ink);
}
.company__line {
  display: flex;
  gap: 16rpx;
  margin-top: 12rpx;
}
.company__k {
  flex-shrink: 0;
  width: 190rpx;
  font-size: 22rpx;
  color: var(--ink-3);
}
.company__v {
  flex: 1;
  font-size: 22rpx;
  color: var(--ink-2);
}
.company__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
  margin-top: 16rpx;
}
.company__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 20rpx;
  padding-top: 18rpx;
  border-top: 1rpx solid var(--line);
}
.company__contact {
  font-size: 22rpx;
  color: var(--ink-3);
}
.company__call {
  display: flex;
  align-items: center;
  gap: 6rpx;
  font-size: 22rpx;
  font-weight: 500;
  color: var(--brand);
}

/* 失败建议 */
.suggest {
  padding: 26rpx;
}
.suggest__title {
  display: block;
  font-size: 24rpx;
  color: var(--ink-3);
  margin-bottom: 8rpx;
}
.suggest__item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  padding: 20rpx 0;
  border-bottom: 1rpx solid var(--line);
}
.suggest__item:last-child {
  border-bottom: none;
}
.suggest__name {
  font-size: 25rpx;
  color: var(--ink);
}
.suggest__code {
  font-size: 21rpx;
  color: var(--ink-3);
}

/* 底部操作 */
.bottom-space {
  height: 200rpx;
}
.actions {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 30;
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 18rpx 32rpx;
  padding-bottom: calc(18rpx + constant(safe-area-inset-bottom));
  padding-bottom: calc(18rpx + env(safe-area-inset-bottom));
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(20rpx);
  border-top: 1rpx solid rgba(16, 20, 24, 0.06);
}
.actions__item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2rpx;
  width: 108rpx;
  font-size: 20rpx;
  color: var(--ink-2);
}
.actions__main {
  flex: 1;
  height: 84rpx;
  font-size: 28rpx;
}

@media (prefers-color-scheme: dark) {
  .actions {
    background: rgba(22, 26, 32, 0.94);
    border-top-color: rgba(255, 255, 255, 0.07);
  }
  .verify {
    background: linear-gradient(120deg, rgba(43, 185, 152, 0.16), rgba(43, 185, 152, 0.05));
    border-color: rgba(43, 185, 152, 0.22);
  }
}
</style>
