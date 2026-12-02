<template>
  <view class="page page--tabbar">
    <app-navbar title="帮助与关于" :show-back="false" />
    <view :style="{ height: navTotalHeight + 'px' }" />

    <view class="wrap">
      <view class="intro">
        <view class="intro__glow" />
        <text class="intro__eyebrow">WHAT IS FULL-CHAIN TRACE</text>
        <text class="intro__title">什么是全链路溯源？</text>
        <text class="intro__desc">
          从原材料产地、供应渠道、生产厂家、销售渠道、零售店，直到商品到达你的手中，每个环节都由参与方录入并上链存证，形成一条不可篡改的完整记录。
        </text>
        <view class="intro__stages">
          <view v-for="(stage, index) in STAGES" :key="stage.key" class="intro__stage">
            <view class="intro__stage-dot">
              <app-icon :name="stage.icon" :size="24" color="#8fd8c3" />
            </view>
            <text class="intro__stage-name">{{ stage.short }}</text>
            <view v-if="index !== STAGES.length - 1" class="intro__stage-line" />
          </view>
        </view>
      </view>

      <view class="block-title">常见问题</view>
      <view class="faq card">
        <view
          v-for="(item, index) in FAQS"
          :key="item.q"
          class="faq__item"
          :class="{ 'is-last': index === FAQS.length - 1 }"
        >
          <view class="faq__q press" @tap="toggle(index)">
            <text class="faq__q-text">{{ item.q }}</text>
            <app-icon
              name="chevron-right"
              :size="22"
              color="#9099a6"
              :class="['faq__arrow', { 'is-open': expanded === index }]"
            />
          </view>
          <view v-if="expanded === index" class="faq__a">
            <text>{{ item.a }}</text>
          </view>
        </view>
      </view>

      <view class="block-title">扫码方式</view>
      <view class="card scan-help">
        <view v-for="(step, index) in SCAN_STEPS" :key="step.title" class="scan-help__step">
          <text class="scan-help__num">{{ index + 1 }}</text>
          <view class="grow">
            <text class="scan-help__title">{{ step.title }}</text>
            <text class="scan-help__desc">{{ step.desc }}</text>
          </view>
        </view>
      </view>

      <view class="block-title">关于平台</view>
      <view class="card about">
        <view class="about__row">
          <text class="about__k">平台名称</text>
          <text class="about__v">链控 · 产品全链路溯源</text>
        </view>
        <view class="about__row">
          <text class="about__k">当前版本</text>
          <text class="about__v mono">v0.1.0（移动端）</text>
        </view>
        <view class="about__row">
          <text class="about__k">客服热线</text>
          <text class="about__v about__v--link" @tap="call">400-800-1288</text>
        </view>
        <view class="about__row">
          <text class="about__k">服务时间</text>
          <text class="about__v">每日 09:00 - 21:00</text>
        </view>
        <view class="about__row">
          <text class="about__k">数据说明</text>
          <text class="about__v">由生产企业、物流与零售终端共同上链</text>
        </view>
      </view>

      <view class="foot-note">
        当前为演示版本，页面内商品与主体信息均为示例数据，仅用于展示全链路溯源能力，不构成任何实际商品信息。
      </view>
    </view>

    <app-tabbar active="help" />
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import AppNavbar from '@/components/app-navbar.vue'
import AppTabbar from '@/components/app-tabbar.vue'
import AppIcon from '@/components/app-icon.vue'
import { STAGES } from '@/constants/stages'
import { useNavSize } from '@/composables/useNavSize'

const { navTotalHeight } = useNavSize()
const expanded = ref(0)

const FAQS = [
  {
    q: '溯源码在哪里可以找到？',
    a: '溯源码印在商品包装的二维码旁，通常为 16 位字符（如 LK2026CN05001234）。也可以直接使用微信或支付宝「扫一扫」包装上的二维码进入溯源页。',
  },
  {
    q: '为什么查询次数会累加？',
    a: '每次扫码或输入溯源码查询都会记入该码的查询次数。首次查询时间与查询次数可用于辅助判断是否存在异常扫码风险，若查询次数明显异常建议联系客服核实。',
  },
  {
    q: '溯源数据会被篡改吗？',
    a: '关键环节数据在录入后会生成哈希并写入区块链，任何后续修改都会导致哈希不一致。页面中的“区块链存证”区域展示了存证网络、交易哈希与上链时间。',
  },
  {
    q: '检测报告和资质是否真实有效？',
    a: '凭证由第三方检测机构或监管部门签发，平台展示签发机构、证书编号与有效期。你可以通过签发机构官方渠道，使用证书编号进行二次核验。',
  },
  {
    q: '发现信息与实物不符怎么办？',
    a: '请保留商品实物、包装与购买凭证，通过溯源详情页底部的“发现问题？反馈”入口或客服热线 400-800-1288 联系平台，我们会联动生产企业核查。',
  },
]

const SCAN_STEPS = [
  { title: '打开微信或支付宝', desc: '使用右上角「+」中的扫一扫，或首页搜索“扫一扫”' },
  { title: '对准包装二维码', desc: '保持 10–20cm 距离，识别后自动跳转到本溯源页' },
  { title: '查看全链路信息', desc: '无需安装 App，可直接查看产地、生产、流通与零售全链路' },
]

function toggle(index: number) {
  expanded.value = expanded.value === index ? -1 : index
}

function call() {
  uni.makePhoneCall({
    phoneNumber: '4008001288',
    fail: () => uni.showToast({ title: '当前设备不支持拨号', icon: 'none' }),
  })
}
</script>

<style scoped>
.intro {
  position: relative;
  overflow: hidden;
  padding: 36rpx 30rpx 30rpx;
  border-radius: 32rpx;
  background: linear-gradient(155deg, #1a2129 0%, #10151a 65%);
  box-shadow: 0 18rpx 40rpx rgba(16, 20, 24, 0.2);
}
.intro__glow {
  position: absolute;
  top: -140rpx;
  right: -100rpx;
  width: 360rpx;
  height: 360rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(23, 161, 132, 0.4) 0%, rgba(23, 161, 132, 0) 68%);
}
.intro__eyebrow {
  position: relative;
  display: block;
  font-size: 18rpx;
  letter-spacing: 3rpx;
  color: rgba(255, 255, 255, 0.38);
}
.intro__title {
  position: relative;
  display: block;
  margin-top: 8rpx;
  font-size: 40rpx;
  font-weight: 700;
  color: #ffffff;
}
.intro__desc {
  position: relative;
  display: block;
  margin-top: 14rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: rgba(255, 255, 255, 0.56);
}
.intro__stages {
  position: relative;
  display: flex;
  margin-top: 28rpx;
}
.intro__stage {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  position: relative;
}
.intro__stage-dot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 52rpx;
  height: 52rpx;
  border-radius: 50%;
  background: rgba(143, 216, 195, 0.12);
  border: 1rpx solid rgba(143, 216, 195, 0.24);
}
.intro__stage-name {
  font-size: 19rpx;
  color: rgba(255, 255, 255, 0.52);
}
.intro__stage-line {
  position: absolute;
  top: 26rpx;
  left: 66%;
  width: 68%;
  height: 1rpx;
  background: rgba(143, 216, 195, 0.2);
}

.block-title {
  margin: 36rpx 6rpx 16rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: var(--ink);
}

.faq {
  padding: 0 26rpx;
}
.faq__item {
  border-bottom: 1rpx solid var(--line);
}
.faq__item.is-last {
  border-bottom: none;
}
.faq__q {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 26rpx 0;
}
.faq__q-text {
  flex: 1;
  font-size: 26rpx;
  font-weight: 500;
  color: var(--ink);
}
.faq__arrow {
  transition: transform 0.2s ease;
}
.faq__arrow.is-open {
  transform: rotate(90deg);
}
.faq__a {
  padding: 0 0 26rpx;
  font-size: 24rpx;
  line-height: 1.75;
  color: var(--ink-2);
}

.scan-help {
  padding: 8rpx 26rpx;
}
.scan-help__step {
  display: flex;
  gap: 16rpx;
  padding: 22rpx 0;
  border-bottom: 1rpx solid var(--line);
}
.scan-help__step:last-child {
  border-bottom: none;
}
.scan-help__num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40rpx;
  height: 40rpx;
  border-radius: 50%;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 20rpx;
  font-weight: 700;
}
.scan-help__title {
  display: block;
  font-size: 26rpx;
  font-weight: 500;
  color: var(--ink);
}
.scan-help__desc {
  display: block;
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1.6;
  color: var(--ink-3);
}

.about {
  padding: 8rpx 26rpx;
}
.about__row {
  display: flex;
  justify-content: space-between;
  gap: 24rpx;
  padding: 20rpx 0;
  border-bottom: 1rpx solid var(--line);
}
.about__row:last-child {
  border-bottom: none;
}
.about__k {
  flex-shrink: 0;
  font-size: 23rpx;
  color: var(--ink-3);
}
.about__v {
  flex: 1;
  text-align: right;
  font-size: 23rpx;
  color: var(--ink);
}
.about__v--link {
  color: var(--brand);
}

.foot-note {
  padding: 36rpx 10rpx 20rpx;
  font-size: 20rpx;
  line-height: 1.7;
  color: var(--ink-3);
  opacity: 0.85;
}
</style>
