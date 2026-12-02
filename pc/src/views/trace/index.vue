<template>
  <div class="page">
    <PageHeader title="溯源查询" desc="输入溯源码查看商品从原料产地到用户手中的全链路存证信息">
      <template #actions>
        <button class="btn btn--ghost" type="button" @click="router.push('/codes')">
          <AppIcon name="qrcode" :size="15" />
          溯源码管理
        </button>
        <button class="btn btn--soft" type="button" @click="focusSearch">
          <AppIcon name="scan" :size="15" />
          扫码查询
        </button>
      </template>
    </PageHeader>

    <section class="card search-card">
      <div class="search-card__main">
        <label class="search-label" for="trace-code">溯源码</label>
        <div class="search-row">
          <div class="field search-field" @click="focusSearch">
            <AppIcon name="search" :size="16" />
            <input
              id="trace-code"
              ref="searchInput"
              v-model="code"
              placeholder="请输入 16 位溯源码，如 LK2026CN05001234"
              autocomplete="off"
              spellcheck="false"
              @keyup.enter="runQuery()"
            />
            <button v-if="code" class="icon-btn" type="button" aria-label="清空" @click.stop="clearQuery">
              <AppIcon name="close" :size="14" />
            </button>
          </div>
          <button class="btn btn--primary search-submit" type="button" :disabled="loading" @click="runQuery()">
            <AppIcon v-if="loading" name="refresh" :size="15" class="spin" />
            {{ loading ? '查询中…' : '查询链路' }}
          </button>
        </div>

        <div class="samples">
          <span class="samples__label">示例商品</span>
          <button
            v-for="item in SAMPLE_CODES"
            :key="item.code"
            class="sample-chip"
            type="button"
            @click="quickQuery(item.code)"
          >
            {{ item.name }}
            <em class="mono">{{ item.code }}</em>
          </button>
        </div>
      </div>

      <aside v-if="traceStore.recentRecords.length" class="recent">
        <div class="recent__head">
          <span>最近查询</span>
          <button class="text-link" type="button" @click="clearHistory">清空</button>
        </div>
        <button
          v-for="record in traceStore.recentRecords"
          :key="record.code"
          class="recent__item"
          type="button"
          @click="quickQuery(record.code)"
        >
          <span class="ellipsis">{{ record.name }}</span>
          <em class="mono">{{ record.code }}</em>
        </button>
      </aside>
    </section>

    <section v-if="loading" class="card panel skeleton">
      <div class="skeleton__row">
        <div class="sk sk--thumb" />
        <div class="skeleton__lines">
          <div class="sk" style="width: 32%" />
          <div class="sk" style="width: 58%; height: 22px" />
          <div class="sk" style="width: 44%" />
        </div>
      </div>
      <div class="sk" style="height: 64px; margin-top: 20px" />
      <div class="sk" style="height: 180px; margin-top: 16px" />
    </section>

    <section v-else-if="queried && !product" class="card">
      <EmptyState
        icon="alert"
        title="未查询到该溯源码"
        desc="请核对包装上的溯源码是否输入正确，或直接使用微信 / 支付宝扫码进入溯源页。"
      >
        <button class="btn btn--primary" type="button" @click="code = ''; queried = false">
          重新输入
        </button>
        <button class="btn" type="button" @click="quickQuery(SAMPLE_CODES[0].code)">查看示例链路</button>
      </EmptyState>
    </section>

    <template v-else-if="product">
      <!-- 商品信息 -->
      <section class="card product">
        <img class="product__thumb" :src="product.thumb" :alt="product.name" />
        <div class="product__body">
          <div class="product__eyebrow">
            <span>{{ product.brand }}</span>
            <StatusTag :text="product.category" tone="brand" />
            <StatusTag :text="product.stats.nodeCount + ' 个环节'" tone="neutral" />
          </div>
          <h2>{{ product.name }}</h2>
          <p class="product__meta">
            {{ product.spec }} · 批次 <span class="mono">{{ product.batchNo }}</span>
          </p>
          <div class="code-line">
            <span class="code-line__label">溯源码</span>
            <strong class="mono">{{ groupedCode }}</strong>
            <button class="btn btn--sm" type="button" @click="copyText(product.traceCode, '溯源码已复制')">
              <AppIcon name="copy" :size="13" />
              复制
            </button>
            <button class="btn btn--sm" type="button" @click="copyShareLink">
              <AppIcon name="share" :size="13" />
              分享链接
            </button>
          </div>
        </div>

        <div class="product__verify">
          <span class="verify-pill">
            <AppIcon name="shield" :size="15" />
            正品验证通过
          </span>
          <dl>
            <div>
              <dt>首次查询</dt>
              <dd>{{ product.stats.firstScanAt }}</dd>
            </div>
            <div>
              <dt>累计查询</dt>
              <dd>{{ product.stats.scanCount }} 次</dd>
            </div>
            <div>
              <dt>上链时间</dt>
              <dd>{{ product.block.time }}</dd>
            </div>
          </dl>
          <span class="tag tag--line">
            <span class="dot" />
            已上链存证
          </span>
        </div>
      </section>

      <!-- 关键信息 -->
      <section class="facts">
        <div v-for="fact in facts" :key="fact.label" class="fact card">
          <span class="fact__label">{{ fact.label }}</span>
          <strong class="fact__value">{{ fact.value }}</strong>
        </div>
      </section>

      <!-- 环节导航 -->
      <section class="card panel stepper-card">
        <div class="stepper-head">
          <div>
            <h3>全链路环节</h3>
            <p>历时 {{ product.stats.durationDays }} 天 · 约 {{ thousands(product.stats.distanceKm) }} 公里</p>
          </div>
          <StatusTag text="链路完整" tone="brand" dot />
        </div>
        <ChainStepper :nodes="product.nodes" />
      </section>

      <!-- 分段导航 -->
      <div class="tabs">
        <button
          v-for="tab in TABS"
          :key="tab.key"
          type="button"
          class="tabs__item"
          :class="{ 'is-active': activeTab === tab.key }"
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
          <span v-if="tab.count !== undefined" class="tabs__count">{{ tab.count }}</span>
        </button>
      </div>

      <section class="detail-grid">
        <div class="detail-main">
          <!-- 全链路 -->
          <template v-if="activeTab === 'chain'">
            <TraceTimeline :nodes="product.nodes" @select="openNode" />
          </template>

          <!-- 检测报告 -->
          <div v-else-if="activeTab === 'cert'" class="cert-grid">
            <article
              v-for="cert in product.certs"
              :key="cert.id"
              class="card cert-card"
              role="button"
              tabindex="0"
              @click="openCert(cert)"
              @keydown.enter="openCert(cert)"
            >
              <span class="cert-card__icon">
                <AppIcon name="file" :size="18" />
              </span>
              <div class="cert-card__body">
                <div class="cert-card__top">
                  <h4 class="ellipsis">{{ cert.name }}</h4>
                  <StatusTag :text="CERT_STATUS_TEXT[cert.status]" :tone="certTone(cert.status)" />
                </div>
                <p class="ellipsis">{{ cert.issuer }}</p>
                <em class="mono">{{ cert.no }}</em>
                <span class="cert-card__date">有效期至 {{ cert.expiresAt }}</span>
              </div>
              <AppIcon name="chevron-right" :size="15" class="cert-card__arrow" />
            </article>
            <div class="note">
              凭证由签发机构提供，链上存证时间与签发时间一致，点击可查看凭证详情。
            </div>
          </div>

          <!-- 企业资质 -->
          <div v-else class="company-grid">
            <article v-for="company in product.companies" :key="company.id" class="card company-card">
              <div class="company-card__head">
                <StatusTag :text="company.role" tone="brand" />
                <span v-if="company.verified" class="verified">
                  <AppIcon name="check-circle" :size="13" />
                  工商已核验
                </span>
              </div>
              <h4>{{ company.name }}</h4>
              <dl class="kv">
                <div>
                  <dt>统一社会信用代码</dt>
                  <dd class="mono">{{ company.creditCode }}</dd>
                </div>
                <div>
                  <dt>注册地址</dt>
                  <dd>{{ company.address }}</dd>
                </div>
                <div>
                  <dt>联系方式</dt>
                  <dd>{{ company.contact }} · {{ company.phone }}</dd>
                </div>
              </dl>
              <div class="company-card__tags">
                <span v-for="tag in company.tags" :key="tag" class="tag">{{ tag }}</span>
              </div>
              <div class="company-card__foot">
                <button class="text-link" type="button" @click="copyText(company.phone, '联系电话已复制')">
                  <AppIcon name="copy" :size="12" />
                  复制联系电话
                </button>
              </div>
            </article>
          </div>
        </div>

        <!-- 侧栏 -->
        <aside class="detail-aside">
          <section class="card panel">
            <div class="aside-head">
              <AppIcon name="link" :size="15" />
              <h3>区块链存证</h3>
            </div>
            <dl class="kv kv--tight">
              <div>
                <dt>存证网络</dt>
                <dd>{{ product.block.chain }}</dd>
              </div>
              <div>
                <dt>区块高度</dt>
                <dd class="mono">{{ product.block.height }}</dd>
              </div>
              <div>
                <dt>上链时间</dt>
                <dd>{{ product.block.time }}</dd>
              </div>
            </dl>
            <div class="hash">
              <span>交易哈希</span>
              <code class="mono">{{ product.block.txHash }}</code>
              <button class="text-link" type="button" @click="copyText(product.block.txHash, '交易哈希已复制')">
                <AppIcon name="copy" :size="12" />
                复制
              </button>
            </div>
          </section>

          <section class="card panel">
            <div class="aside-head">
              <AppIcon name="scan" :size="15" />
              <h3>扫码与链路统计</h3>
            </div>
            <div class="mini-stats">
              <div>
                <strong>{{ product.stats.scanCount }}</strong>
                <span>累计扫码</span>
              </div>
              <div>
                <strong>{{ product.stats.nodeCount }}</strong>
                <span>覆盖环节</span>
              </div>
              <div>
                <strong>{{ product.stats.durationDays }}</strong>
                <span>流转天数</span>
              </div>
              <div>
                <strong>{{ thousands(product.stats.distanceKm) }}</strong>
                <span>流转里程</span>
              </div>
            </div>
            <div class="meter">
              <div class="meter__head">
                <span>链路完整度</span>
                <strong>100%</strong>
              </div>
              <div class="progress">
                <div class="progress__bar" style="width: 100%" />
              </div>
            </div>
            <div class="meter">
              <div class="meter__head">
                <span>凭证有效率</span>
                <strong>{{ validCertRate }}%</strong>
              </div>
              <div class="progress">
                <div class="progress__bar" :style="{ width: `${validCertRate}%` }" />
              </div>
            </div>
          </section>

          <section class="card panel">
            <div class="aside-head">
              <AppIcon name="shield" :size="15" />
              <h3>链路健康度</h3>
            </div>
            <ul class="checks">
              <li>
                <AppIcon name="check-circle" :size="14" />
                六个环节全部完成上链
              </li>
              <li>
                <AppIcon name="check-circle" :size="14" />
                {{ product.certs.length }} 份凭证均在有效期内
              </li>
              <li>
                <AppIcon name="check-circle" :size="14" />
                区块链存证校验通过
              </li>
              <li>
                <AppIcon name="check-circle" :size="14" />
                未发现异常扫码风险
              </li>
            </ul>
          </section>
        </aside>
      </section>
    </template>

    <!-- 初始引导 -->
    <section v-else class="card panel intro">
      <div class="panel__head">
        <div>
          <h3>三种查询方式</h3>
          <p>移动端与 PC 端共用同一套链上数据，查询结果实时一致</p>
        </div>
      </div>
      <div class="intro-grid">
        <div v-for="item in INTRO" :key="item.title" class="intro-item">
          <span class="intro-item__icon">
            <AppIcon :name="item.icon" :size="18" />
          </span>
          <div>
            <strong>{{ item.title }}</strong>
            <p>{{ item.desc }}</p>
          </div>
        </div>
      </div>
      <div class="sample-products">
        <button
          v-for="item in TRACE_PRODUCTS"
          :key="item.traceCode"
          class="sample-product"
          type="button"
          @click="quickQuery(item.traceCode)"
        >
          <img :src="item.thumb" :alt="item.name" />
          <span class="sample-product__body">
            <strong>{{ item.name }}</strong>
            <span>{{ item.brand }} · {{ item.category }}</span>
            <em class="mono">{{ item.traceCode }}</em>
          </span>
          <AppIcon name="arrow-up-right" :size="15" />
        </button>
      </div>
    </section>

    <!-- 环节详情 -->
    <ModalDialog
      v-model="nodeModal"
      :title="selectedNode?.title || '环节详情'"
      :subtitle="selectedNode ? `${STAGE_MAP[selectedNode.stage]?.name} · ${selectedNode.time}` : ''"
      width="620px"
    >
      <template v-if="selectedNode">
        <img v-if="selectedNode.images?.length" class="modal-image" :src="selectedNode.images[0]" alt="" />
        <p class="modal-desc">{{ selectedNode.description }}</p>
        <div class="modal-metrics">
          <div v-for="metric in selectedNode.metrics" :key="metric.label">
            <span>{{ metric.label }}</span>
            <strong :class="{ 'is-brand': metric.tone === 'brand' }">
              {{ metric.value }}<i>{{ metric.unit }}</i>
            </strong>
          </div>
        </div>
        <dl class="kv kv--tight modal-kv">
          <div>
            <dt>操作主体</dt>
            <dd>{{ selectedNode.org }}</dd>
          </div>
          <div>
            <dt>操作人</dt>
            <dd>{{ selectedNode.operator || '系统自动记录' }}</dd>
          </div>
          <div>
            <dt>所在地区</dt>
            <dd>{{ selectedNode.location }}</dd>
          </div>
          <div>
            <dt>详细地址</dt>
            <dd>{{ selectedNode.address }}</dd>
          </div>
          <div>
            <dt>关联批次</dt>
            <dd class="mono">{{ selectedNode.batchNo || '—' }}</dd>
          </div>
        </dl>
        <div v-if="selectedNode.certIds?.length" class="modal-certs">
          <span>关联凭证</span>
          <button
            v-for="certId in selectedNode.certIds"
            :key="certId"
            class="tag tag--brand"
            type="button"
            @click="openCertById(certId)"
          >
            <AppIcon name="file" :size="11" />
            {{ certName(certId) }}
          </button>
        </div>
      </template>
    </ModalDialog>

    <!-- 凭证详情 -->
    <ModalDialog
      v-model="certModal"
      :title="selectedCert?.name || '凭证详情'"
      :subtitle="selectedCert?.issuer"
      width="600px"
    >
      <template v-if="selectedCert">
        <div class="cert-detail__head">
          <StatusTag :text="CERT_STATUS_TEXT[selectedCert.status]" :tone="certTone(selectedCert.status)" />
          <span class="mono">{{ selectedCert.no }}</span>
        </div>
        <img v-if="selectedCert.image" class="modal-image" :src="selectedCert.image" alt="" />
        <p class="modal-desc">{{ selectedCert.summary }}</p>
        <dl class="kv kv--tight modal-kv">
          <div>
            <dt>签发机构</dt>
            <dd>{{ selectedCert.issuer }}</dd>
          </div>
          <div>
            <dt>签发日期</dt>
            <dd>{{ selectedCert.issuedAt }}</dd>
          </div>
          <div>
            <dt>有效期至</dt>
            <dd>{{ selectedCert.expiresAt }}</dd>
          </div>
          <div>
            <dt>链上存证</dt>
            <dd>已存证 · 与签发时间一致</dd>
          </div>
        </dl>
      </template>
    </ModalDialog>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import PageHeader from '@/components/PageHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import StatusTag from '@/components/StatusTag.vue'
import EmptyState from '@/components/EmptyState.vue'
import ChainStepper from '@/components/ChainStepper.vue'
import TraceTimeline from '@/components/TraceTimeline.vue'
import ModalDialog from '@/components/ModalDialog.vue'
import { fetchTraceByCode } from '@/api/trace'
import { SAMPLE_CODES, TRACE_PRODUCTS } from '@/mock/data'
import { CERT_STATUS_TEXT, STAGE_MAP } from '@/constants/stages'
import { useTraceStore } from '@/stores/trace'
import { useToast } from '@/composables/useToast'
import { groupCode, thousands } from '@/utils/format'
import type { CertStatus, TraceCert, TraceNode, TraceProduct } from '@/types'

type TabKey = 'chain' | 'cert' | 'company'

const route = useRoute()
const router = useRouter()
const traceStore = useTraceStore()
const { push } = useToast()

const TABS: { key: TabKey; label: string; count?: number }[] = [
  { key: 'chain', label: '全链路' },
  { key: 'cert', label: '检测报告' },
  { key: 'company', label: '企业资质' },
]

const INTRO = [
  { icon: 'search', title: '手动输入', desc: '输入包装上的 16 位溯源码，快速定位商品全链路档案。' },
  { icon: 'scan', title: '扫码查询', desc: '移动端扫码直达，PC 端可直接粘贴扫码结果进行查询。' },
  { icon: 'link', title: '接口对接', desc: '通过开放接口批量核验溯源码，支持 ERP 与门店系统集成。' },
]

const searchInput = ref<HTMLInputElement | null>(null)
const code = ref(typeof route.query.code === 'string' ? route.query.code.toUpperCase() : '')
const product = ref<TraceProduct | null>(null)
const loading = ref(false)
const queried = ref(false)
const activeTab = ref<TabKey>('chain')

const nodeModal = ref(false)
const certModal = ref(false)
const selectedNode = ref<TraceNode | null>(null)
const selectedCert = ref<TraceCert | null>(null)

let requestId = 0

const groupedCode = computed(() => groupCode(product.value?.traceCode ?? ''))
const facts = computed(() => {
  if (!product.value) return []
  return [
    { label: '生产日期', value: product.value.productionDate },
    { label: '保质期至', value: product.value.expiryDate },
    { label: '保质期', value: product.value.shelfLife },
    { label: '原料产地', value: product.value.origin },
  ]
})

const validCertRate = computed(() => {
  const certs = product.value?.certs ?? []
  if (!certs.length) return 100
  const valid = certs.filter((cert) => cert.status === 'valid').length
  return Math.round((valid / certs.length) * 100)
})

onMounted(() => {
  if (code.value) runQuery()
})

watch(
  () => route.query.code,
  (value) => {
    const next = typeof value === 'string' ? value.toUpperCase() : ''
    if (!next || next === product.value?.traceCode || next === code.value) return
    code.value = next
    runQuery(next)
  }
)

async function runQuery(raw?: string) {
  const value = (raw ?? code.value).trim().toUpperCase()
  if (!value) {
    push('请输入溯源码', 'error')
    return
  }
  if (value.length < 6) {
    push('请输入完整的溯源码', 'error')
    return
  }

  code.value = value
  queried.value = true
  loading.value = true
  activeTab.value = 'chain'
  const currentId = ++requestId

  try {
    const detail = await fetchTraceByCode(value)
    if (currentId !== requestId) return
    product.value = detail
    traceStore.addQuery(detail)
    router.replace({ path: '/trace', query: { code: value } })
  } catch {
    if (currentId !== requestId) return
    product.value = null
  } finally {
    if (currentId === requestId) loading.value = false
  }
}

function quickQuery(value: string) {
  code.value = value
  runQuery(value)
}

function clearQuery() {
  requestId += 1
  loading.value = false
  code.value = ''
  product.value = null
  queried.value = false
  activeTab.value = 'chain'
  router.replace({ path: '/trace' })
  nextTick(() => searchInput.value?.focus())
}

function clearHistory() {
  traceStore.clearRecords()
  push('最近查询已清空')
}

function focusSearch() {
  searchInput.value?.focus()
}

function openNode(node: TraceNode) {
  selectedNode.value = node
  nodeModal.value = true
}

function openCert(cert: TraceCert) {
  selectedCert.value = cert
  certModal.value = true
}

function openCertById(certId: string) {
  const cert = product.value?.certs.find((item) => item.id === certId)
  if (!cert) return
  nodeModal.value = false
  openCert(cert)
}

function certName(certId: string) {
  return product.value?.certs.find((item) => item.id === certId)?.name ?? certId
}

function certTone(status: CertStatus) {
  if (status === 'valid') return 'brand' as const
  if (status === 'expiring') return 'warn' as const
  return 'danger' as const
}

async function copyText(text: string, message: string) {
  try {
    await navigator.clipboard.writeText(text)
  } catch {
    const area = document.createElement('textarea')
    area.value = text
    area.style.position = 'fixed'
    area.style.opacity = '0'
    document.body.appendChild(area)
    area.select()
    document.execCommand('copy')
    document.body.removeChild(area)
  }
  push(message)
}

function copyShareLink() {
  if (!product.value) return
  copyText(
    `https://trace.liankong.cn/#/pages/trace/detail?code=${product.value.traceCode}`,
    '溯源链接已复制'
  )
}
</script>

<style scoped>
/* ---------- 查询卡 ---------- */
.search-card {
  display: flex;
  align-items: stretch;
  gap: 24px;
  padding: 18px 20px;
}

.search-card__main {
  flex: 1;
  min-width: 0;
}

.search-label {
  display: block;
  margin-bottom: 7px;
  color: var(--ink-3);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 1.2px;
}

.search-row {
  display: flex;
  gap: 10px;
}

.search-field {
  flex: 1;
  height: 42px;
}

.search-field input {
  font-family: 'SFMono-Regular', ui-monospace, Consolas, monospace;
  font-size: 14px;
  letter-spacing: 0.6px;
}

.search-submit {
  height: 42px;
  padding: 0 22px;
}

.spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.samples {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 12px;
}

.samples__label {
  color: var(--ink-3);
  font-size: 11px;
}

.sample-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 26px;
  padding: 0 9px;
  border: 1px solid var(--line);
  border-radius: 7px;
  background: var(--surface-2);
  color: var(--ink-2);
  font-size: 11.5px;
  transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
}

.sample-chip:hover {
  border-color: var(--brand);
  background: var(--brand-soft);
  color: var(--brand);
}

.sample-chip em {
  color: var(--ink-3);
  font-size: 10.5px;
  font-style: normal;
}

.sample-chip:hover em {
  color: var(--brand);
}

.recent {
  width: 250px;
  flex-shrink: 0;
  padding-left: 22px;
  border-left: 1px solid var(--line);
}

.recent__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
  color: var(--ink-3);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.8px;
}

.recent__item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  width: 100%;
  padding: 5px 0;
  border: 0;
  background: transparent;
  color: var(--ink-2);
  font-size: 11.5px;
  text-align: left;
}

.recent__item:hover {
  color: var(--brand);
}

.recent__item em {
  flex-shrink: 0;
  color: var(--ink-3);
  font-size: 10px;
  font-style: normal;
}

/* ---------- 骨架屏 ---------- */
.skeleton__row {
  display: flex;
  gap: 18px;
}

.skeleton__lines {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-top: 4px;
}

.sk {
  height: 14px;
  border-radius: 6px;
  background: linear-gradient(90deg, var(--surface-2), var(--surface-3), var(--surface-2));
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite linear;
}

.sk--thumb {
  width: 96px;
  height: 96px;
  flex-shrink: 0;
  border-radius: 12px;
}

@keyframes shimmer {
  0% {
    background-position: 100% 0;
  }
  100% {
    background-position: -100% 0;
  }
}

/* ---------- 商品卡 ---------- */
.product {
  display: flex;
  align-items: flex-start;
  gap: 20px;
  padding: 20px;
}

.product__thumb {
  width: 108px;
  height: 108px;
  flex-shrink: 0;
  border-radius: 14px;
  object-fit: cover;
  background: var(--surface-3);
}

.product__body {
  flex: 1;
  min-width: 0;
}

.product__eyebrow {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--ink-3);
  font-size: 12px;
}

.product__body h2 {
  margin-top: 6px;
  color: var(--ink);
  font-size: 21px;
  font-weight: 700;
  letter-spacing: 0.2px;
}

.product__meta {
  margin-top: 5px;
  color: var(--ink-3);
  font-size: 12px;
}

.code-line {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px dashed var(--line);
}

.code-line__label {
  color: var(--ink-3);
  font-size: 11px;
}

.code-line strong {
  color: var(--ink);
  font-size: 14px;
  letter-spacing: 1px;
}

.product__verify {
  width: 230px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 14px;
  border-radius: var(--radius);
  background: linear-gradient(135deg, color-mix(in srgb, var(--brand) 12%, transparent), transparent);
  border: 1px solid color-mix(in srgb, var(--brand) 18%, transparent);
}

.verify-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--brand);
  font-size: 13px;
  font-weight: 650;
}

.product__verify dl {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.product__verify dl div {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: 11px;
}

.product__verify dt {
  color: var(--ink-3);
}

.product__verify dd {
  margin: 0;
  color: var(--ink-2);
  font-variant-numeric: tabular-nums;
}

/* ---------- 关键信息 ---------- */
.facts {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.fact {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 14px 16px;
}

.fact__label {
  color: var(--ink-3);
  font-size: 11px;
}

.fact__value {
  overflow: hidden;
  color: var(--ink);
  font-size: 13.5px;
  font-weight: 600;
  white-space: nowrap;
  text-overflow: ellipsis;
}

/* ---------- 环节导航 ---------- */
.stepper-card {
  padding: 18px 22px 20px;
}

.stepper-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.stepper-head h3 {
  color: var(--ink);
  font-size: 15px;
  font-weight: 650;
}

.stepper-head p {
  margin-top: 3px;
  color: var(--ink-3);
  font-size: 12px;
}

/* ---------- 分段导航 ---------- */
.tabs {
  display: inline-flex;
  align-self: flex-start;
  gap: 2px;
  padding: 3px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface);
}

.tabs__item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 16px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--ink-3);
  font-size: 12.5px;
  font-weight: 500;
  transition: background 0.15s ease, color 0.15s ease;
}

.tabs__item:hover {
  color: var(--ink);
}

.tabs__item.is-active {
  background: var(--brand-soft);
  color: var(--brand);
  font-weight: 600;
}

.tabs__count {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 17px;
  height: 17px;
  padding: 0 4px;
  border-radius: 999px;
  background: var(--surface-3);
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 600;
}

.tabs__item.is-active .tabs__count {
  background: var(--surface);
  color: var(--brand);
}

/* ---------- 详情布局 ---------- */
.detail-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  gap: 20px;
  align-items: start;
}

.detail-main {
  min-width: 0;
}

.detail-aside {
  position: sticky;
  top: calc(var(--topbar-h) + 20px);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.aside-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 14px;
  color: var(--brand);
}

.aside-head h3 {
  color: var(--ink);
  font-size: 14px;
  font-weight: 650;
}

.kv {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.kv > div {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  font-size: 12px;
}

.kv dt {
  flex-shrink: 0;
  color: var(--ink-3);
}

.kv dd {
  margin: 0;
  color: var(--ink-2);
  text-align: right;
  word-break: break-all;
}

.kv--tight {
  gap: 9px;
}

.hash {
  margin-top: 12px;
  padding: 10px;
  border-radius: 8px;
  background: var(--surface-2);
}

.hash > span {
  color: var(--ink-3);
  font-size: 11px;
}

.hash code {
  display: block;
  margin: 4px 0 6px;
  color: var(--ink-2);
  font-size: 10.5px;
  line-height: 1.5;
  word-break: break-all;
}

.mini-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.mini-stats > div {
  display: flex;
  flex-direction: column;
  gap: 1px;
  padding: 9px 10px;
  border-radius: 8px;
  background: var(--surface-2);
}

.mini-stats strong {
  color: var(--ink);
  font-size: 16px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.mini-stats span {
  color: var(--ink-3);
  font-size: 10.5px;
}

.meter {
  margin-top: 14px;
}

.meter__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
  color: var(--ink-3);
  font-size: 11px;
}

.meter__head strong {
  color: var(--ink-2);
  font-weight: 600;
}

.checks {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.checks li {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--ink-2);
  font-size: 12px;
}

.checks .app-icon {
  color: var(--brand);
}

/* ---------- 凭证卡 ---------- */
.cert-grid {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.cert-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  cursor: pointer;
  transition: border-color 0.15s ease, transform 0.15s ease, box-shadow 0.15s ease;
}

.cert-card:hover {
  border-color: color-mix(in srgb, var(--brand) 26%, var(--line));
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}

.cert-card__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  flex-shrink: 0;
  border-radius: 11px;
  background: var(--brand-soft);
  color: var(--brand);
}

.cert-card__body {
  flex: 1;
  min-width: 0;
}

.cert-card__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.cert-card__top h4 {
  color: var(--ink);
  font-size: 13.5px;
  font-weight: 600;
}

.cert-card__body p {
  margin-top: 2px;
  color: var(--ink-3);
  font-size: 11.5px;
}

.cert-card__body em {
  display: inline-block;
  margin-top: 3px;
  color: var(--ink-3);
  font-size: 10.5px;
  font-style: normal;
}

.cert-card__date {
  display: block;
  margin-top: 2px;
  color: var(--ink-3);
  font-size: 10.5px;
}

.cert-card__arrow {
  flex-shrink: 0;
  color: var(--ink-3);
}

.note {
  padding: 4px 2px;
  color: var(--ink-3);
  font-size: 11px;
  line-height: 1.6;
}

/* ---------- 企业卡 ---------- */
.company-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.company-card {
  padding: 18px;
}

.company-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 9px;
}

.verified {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--brand);
  font-size: 10.5px;
}

.company-card h4 {
  color: var(--ink);
  font-size: 14px;
  font-weight: 650;
  line-height: 1.4;
}

.company-card .kv {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed var(--line);
}

.company-card .kv dt {
  width: 100px;
}

.company-card__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 12px;
}

.company-card__foot {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px solid var(--line);
}

/* ---------- 初始引导 ---------- */
.intro-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.intro-item {
  display: flex;
  gap: 11px;
  padding: 14px;
  border-radius: var(--radius);
  background: var(--surface-2);
}

.intro-item__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 10px;
  background: var(--brand-soft);
  color: var(--brand);
}

.intro-item strong {
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
}

.intro-item p {
  margin-top: 3px;
  color: var(--ink-3);
  font-size: 11.5px;
  line-height: 1.6;
}

.sample-products {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 18px;
}

.sample-product {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  text-align: left;
  transition: border-color 0.15s ease, transform 0.15s ease, box-shadow 0.15s ease;
}

.sample-product:hover {
  border-color: color-mix(in srgb, var(--brand) 26%, var(--line));
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}

.sample-product img {
  width: 54px;
  height: 54px;
  flex-shrink: 0;
  border-radius: 9px;
  object-fit: cover;
  background: var(--surface-3);
}

.sample-product__body {
  display: flex;
  flex-direction: column;
  gap: 1px;
  flex: 1;
  min-width: 0;
}

.sample-product__body strong {
  overflow: hidden;
  color: var(--ink);
  font-size: 12.5px;
  font-weight: 600;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.sample-product__body span {
  color: var(--ink-3);
  font-size: 10.5px;
}

.sample-product__body em {
  overflow: hidden;
  color: var(--ink-3);
  font-size: 10px;
  font-style: normal;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.sample-product > .app-icon {
  flex-shrink: 0;
  color: var(--ink-3);
}

/* ---------- 弹窗内容 ---------- */
.modal-image {
  width: 100%;
  max-height: 220px;
  margin-bottom: 14px;
  border-radius: var(--radius);
  object-fit: cover;
  background: var(--surface-3);
}

.modal-desc {
  color: var(--ink-2);
  font-size: 12.5px;
  line-height: 1.7;
}

.modal-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin-top: 14px;
}

.modal-metrics > div {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px;
  border-radius: 8px;
  background: var(--surface-2);
}

.modal-metrics span {
  color: var(--ink-3);
  font-size: 10.5px;
}

.modal-metrics strong {
  color: var(--ink);
  font-size: 13.5px;
  font-weight: 650;
}

.modal-metrics strong.is-brand {
  color: var(--brand);
}

.modal-metrics i {
  margin-left: 2px;
  color: var(--ink-3);
  font-size: 10px;
  font-style: normal;
  font-weight: 400;
}

.modal-kv {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.modal-certs {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 14px;
}

.modal-certs > span {
  color: var(--ink-3);
  font-size: 11px;
}

.cert-detail__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 14px;
}

.cert-detail__head .mono {
  color: var(--ink-3);
  font-size: 11px;
}

/* ---------- 响应式 ---------- */
@media (max-width: 1180px) {
  .recent {
    display: none;
  }

  .search-card {
    padding: 16px;
  }
}

@media (max-width: 1080px) {
  .detail-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .detail-aside {
    position: static;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .product {
    flex-wrap: wrap;
  }

  .product__verify {
    width: 100%;
  }

  .facts {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .company-grid,
  .intro-grid,
  .sample-products {
    grid-template-columns: minmax(0, 1fr);
  }

  .detail-aside {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 720px) {
  .search-row {
    flex-direction: column;
  }

  .search-submit {
    width: 100%;
  }

  .modal-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
