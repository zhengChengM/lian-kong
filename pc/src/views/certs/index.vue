<template>
  <div class="page">
    <PageHeader title="凭证管理" desc="集中管理检测报告、生产许可与认证证书，及时跟踪到期风险">
      <template #actions>
        <button class="btn btn--ghost" type="button" @click="exportCerts">
          <AppIcon name="download" :size="15" />
          导出凭证
        </button>
        <button class="btn btn--primary" type="button" @click="openAdd">
          <AppIcon name="plus" :size="15" />
          新增凭证
        </button>
      </template>
    </PageHeader>

    <div v-if="expiringCount" class="notice notice--warn cta">
      <AppIcon name="alert" :size="16" />
      <span>{{ expiringCount }} 张凭证将在 30 天内到期，请及时联系签发机构完成续期。</span>
      <button class="btn btn--sm" type="button" @click="showExpiring">查看即将到期</button>
    </div>

    <section class="mini-kpis">
      <div v-for="item in kpis" :key="item.label" class="card mini-kpi">
        <span class="mini-kpi__label">{{ item.label }}</span>
        <div class="mini-kpi__value" :class="{ 'is-warn': item.tone === 'warn', 'is-danger': item.tone === 'danger' }">
          {{ item.value }}<small>{{ item.unit }}</small>
        </div>
        <span class="mini-kpi__hint">{{ item.hint }}</span>
      </div>
    </section>

    <section class="card panel">
      <div class="filters">
        <div class="field filters__search">
          <AppIcon name="search" :size="15" />
          <input v-model="keyword" placeholder="搜索凭证名称 / 编号 / 主体" />
        </div>
        <select v-model="statusFilter" class="control">
          <option value="">全部状态</option>
          <option v-for="item in STATUS_OPTIONS" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>
        <span class="filters__count">共 {{ filtered.length }} 张凭证</span>
      </div>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>凭证名称</th>
              <th>签发机构</th>
              <th>证书编号</th>
              <th>关联主体</th>
              <th>签发日期</th>
              <th>有效期至</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in paged" :key="item.id">
              <td>
                <div class="cert-cell">
                  <span class="cert-cell__icon">
                    <AppIcon name="file" :size="15" />
                  </span>
                  <div class="cert-cell__body">
                    <div class="cell-strong ellipsis">{{ item.name }}</div>
                    <div class="cell-sub ellipsis">{{ item.productName }}</div>
                  </div>
                </div>
              </td>
              <td class="cell-sub">{{ item.issuer }}</td>
              <td class="mono cell-sub">{{ item.no }}</td>
              <td class="cell-sub entity-cell ellipsis">{{ item.entity }}</td>
              <td class="cell-sub">{{ item.issuedAt }}</td>
              <td class="cell-sub">
                {{ item.expiresAt }}
                <span v-if="item.status === 'expiring'" class="expire-tip">
                  剩 {{ Math.max(daysToExpire(item.expiresAt), 0) }} 天
                </span>
              </td>
              <td>
                <StatusTag :text="CERT_STATUS_TEXT[item.status]" :tone="statusTone(item.status)" dot />
              </td>
              <td>
                <div class="cell-actions">
                  <button class="text-link" type="button" @click="openCert(item)">查看</button>
                  <button class="text-link" type="button" @click="copyText(item.no)">复制编号</button>
                </div>
              </td>
            </tr>
            <tr v-if="!paged.length">
              <td colspan="8">
                <div class="empty-hint">没有符合条件的凭证</div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="totalPages > 1" class="pager">
        <span class="pager__info">第 {{ page }} / {{ totalPages }} 页</span>
        <div class="pager__buttons">
          <button class="btn btn--sm" type="button" :disabled="page === 1" @click="page -= 1">上一页</button>
          <button
            v-for="item in totalPages"
            :key="item"
            class="pager__num"
            :class="{ 'is-active': item === page }"
            type="button"
            @click="page = item"
          >
            {{ item }}
          </button>
          <button class="btn btn--sm" type="button" :disabled="page === totalPages" @click="page += 1">
            下一页
          </button>
        </div>
      </div>
    </section>

    <!-- 凭证详情 -->
    <ModalDialog
      v-model="detailOpen"
      :title="selected?.name || '凭证详情'"
      :subtitle="selected?.issuer"
      width="600px"
    >
      <template v-if="selected">
        <div class="detail-head">
          <StatusTag :text="CERT_STATUS_TEXT[selected.status]" :tone="statusTone(selected.status)" dot />
          <span class="mono">{{ selected.no }}</span>
          <span class="tag tag--line">已上链</span>
        </div>
        <img v-if="selected.image" class="cert-image" :src="selected.image" alt="" />
        <div v-else class="cert-image cert-image--empty">
          <AppIcon name="file" :size="30" />
          暂无凭证扫描件
        </div>
        <p class="cert-summary">{{ selected.summary }}</p>
        <dl class="kv">
          <div>
            <dt>签发机构</dt>
            <dd>{{ selected.issuer }}</dd>
          </div>
          <div>
            <dt>签发日期</dt>
            <dd>{{ selected.issuedAt }}</dd>
          </div>
          <div>
            <dt>有效期至</dt>
            <dd>{{ selected.expiresAt }}</dd>
          </div>
          <div>
            <dt>关联主体</dt>
            <dd>{{ selected.entity }}</dd>
          </div>
          <div>
            <dt>关联商品</dt>
            <dd>{{ selected.productName }}</dd>
          </div>
          <div>
            <dt>链上存证</dt>
            <dd>已存证 · 与签发时间一致</dd>
          </div>
        </dl>
      </template>
      <template #footer>
        <button class="btn" type="button" @click="detailOpen = false">关闭</button>
        <button v-if="selected" class="btn btn--primary" type="button" @click="copyText(selected.no)">
          <AppIcon name="copy" :size="14" />
          复制证书编号
        </button>
      </template>
    </ModalDialog>

    <!-- 新增凭证 -->
    <ModalDialog v-model="addOpen" title="新增凭证" subtitle="录入凭证信息后同步上链存证" width="620px">
      <div class="form-grid">
        <div class="form-row">
          <label class="form-label">凭证名称</label>
          <input v-model="form.name" class="form-input" placeholder="如：出厂检验报告" />
        </div>
        <div class="form-row">
          <label class="form-label">签发机构</label>
          <input v-model="form.issuer" class="form-input" placeholder="如：市食品药品检验所" />
        </div>
        <div class="form-row">
          <label class="form-label">证书编号</label>
          <input v-model="form.no" class="form-input mono" placeholder="如：JY2026-1102-001" />
        </div>
        <div class="form-row">
          <label class="form-label">有效期至</label>
          <input v-model="form.expiresAt" class="form-input" type="date" />
        </div>
        <div class="form-row">
          <label class="form-label">关联主体</label>
          <input v-model="form.entity" class="form-input" placeholder="填写签发或持有主体" />
        </div>
        <div class="form-row">
          <label class="form-label">关联商品</label>
          <select v-model="form.productCode" class="form-select">
            <option v-for="item in TRACE_PRODUCTS" :key="item.traceCode" :value="item.traceCode">
              {{ item.name }}
            </option>
          </select>
        </div>
      </div>
      <div class="form-row">
        <label class="form-label">凭证说明</label>
        <textarea v-model="form.summary" class="form-textarea" rows="3" placeholder="简要说明检验项目、认证范围等" />
      </div>
      <div class="notice">
        <AppIcon name="shield" :size="15" />
        提交后凭证信息将同步至区块链存证，签发机构与编号不可随意修改。
      </div>
      <template #footer>
        <button class="btn" type="button" @click="addOpen = false">取消</button>
        <button class="btn btn--primary" type="button" @click="saveCert">
          <AppIcon name="check" :size="14" />
          保存并上链
        </button>
      </template>
    </ModalDialog>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import StatusTag from '@/components/StatusTag.vue'
import ModalDialog from '@/components/ModalDialog.vue'
import { CERTS, TRACE_PRODUCTS } from '@/mock/data'
import { CERT_STATUS_TEXT } from '@/constants/stages'
import { useToast } from '@/composables/useToast'
import { daysToExpire, downloadCsv, nowText } from '@/utils/format'
import type { CertItem, CertStatus } from '@/types'

const { push } = useToast()

const STATUS_OPTIONS = (Object.keys(CERT_STATUS_TEXT) as CertStatus[]).map((value) => ({
  value,
  label: CERT_STATUS_TEXT[value],
}))

const certs = ref<CertItem[]>(CERTS.map((item) => ({ ...item })))
const keyword = ref('')
const statusFilter = ref<'' | CertStatus>('')
const page = ref(1)
const pageSize = 8

const detailOpen = ref(false)
const addOpen = ref(false)
const selected = ref<CertItem | null>(null)

const form = reactive({
  name: '',
  issuer: '',
  no: '',
  expiresAt: '',
  entity: '',
  productCode: TRACE_PRODUCTS[0].traceCode,
  summary: '',
})

const filtered = computed(() => {
  const key = keyword.value.trim().toLowerCase()
  return certs.value.filter((item) => {
    const matchKey =
      !key ||
      item.name.toLowerCase().includes(key) ||
      item.no.toLowerCase().includes(key) ||
      item.entity.toLowerCase().includes(key)
    const matchStatus = !statusFilter.value || item.status === statusFilter.value
    return matchKey && matchStatus
  })
})

const totalPages = computed(() => Math.max(1, Math.ceil(filtered.value.length / pageSize)))
const paged = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))

const expiringCount = computed(() => certs.value.filter((item) => item.status === 'expiring').length)

const kpis = computed(() => [
  {
    label: '有效凭证',
    value: certs.value.filter((item) => item.status === 'valid').length,
    unit: '张',
    hint: '链上存证校验通过',
    tone: '',
  },
  {
    label: '即将到期',
    value: expiringCount.value,
    unit: '张',
    hint: '30 天内需续期',
    tone: 'warn',
  },
  {
    label: '已过期',
    value: certs.value.filter((item) => item.status === 'expired').length,
    unit: '张',
    hint: '需重新认证',
    tone: 'danger',
  },
  { label: '本月新增', value: 6, unit: '张', hint: '含第三方检测报告', tone: '' },
])

watch([keyword, statusFilter], () => {
  page.value = 1
})

watch(totalPages, (value) => {
  if (page.value > value) page.value = value
})

function statusTone(value: CertStatus) {
  if (value === 'valid') return 'brand' as const
  if (value === 'expiring') return 'warn' as const
  return 'danger' as const
}

function resolveStatus(expiresAt: string): CertStatus {
  const days = daysToExpire(expiresAt)
  if (days < 0) return 'expired'
  if (days <= 30) return 'expiring'
  return 'valid'
}

function openCert(cert: CertItem) {
  selected.value = cert
  detailOpen.value = true
}

function showExpiring() {
  statusFilter.value = 'expiring'
  page.value = 1
}

function openAdd() {
  Object.assign(form, {
    name: '',
    issuer: '',
    no: '',
    expiresAt: '',
    entity: '',
    productCode: TRACE_PRODUCTS[0].traceCode,
    summary: '',
  })
  addOpen.value = true
}

function saveCert() {
  if (!form.name.trim() || !form.issuer.trim() || !form.no.trim() || !form.expiresAt) {
    push('请填写凭证名称、签发机构、编号与有效期', 'error')
    return
  }
  const product = TRACE_PRODUCTS.find((item) => item.traceCode === form.productCode)
  const cert: CertItem = {
    id: `cert-custom-${Date.now()}`,
    name: form.name.trim(),
    issuer: form.issuer.trim(),
    no: form.no.trim(),
    issuedAt: nowText().slice(0, 10),
    expiresAt: form.expiresAt,
    status: resolveStatus(form.expiresAt),
    summary: form.summary.trim() || '凭证信息已由平台运营人员录入，等待签发机构复核。',
    entity: form.entity.trim() || '平台存证主体',
    productName: product?.name ?? '—',
    stage: 'manufacture',
  }
  certs.value = [cert, ...certs.value]
  page.value = 1
  addOpen.value = false
  push('凭证已保存并提交上链')
}

async function copyText(text: string) {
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
  push('证书编号已复制')
}

function exportCerts() {
  downloadCsv(
    '链控-凭证清单.csv',
    ['凭证名称', '签发机构', '证书编号', '关联主体', '关联商品', '签发日期', '有效期至', '状态'],
    filtered.value.map((item) => [
      item.name,
      item.issuer,
      item.no,
      item.entity,
      item.productName,
      item.issuedAt,
      item.expiresAt,
      CERT_STATUS_TEXT[item.status],
    ])
  )
  push('凭证清单已导出')
}
</script>

<style scoped>
.cta {
  align-items: center;
}

.cta span {
  flex: 1;
}

.mini-kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.mini-kpi {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 14px 16px;
}

.mini-kpi__label {
  color: var(--ink-3);
  font-size: 11px;
}

.mini-kpi__value {
  color: var(--ink);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
}

.mini-kpi__value.is-warn {
  color: var(--warn);
}

.mini-kpi__value.is-danger {
  color: var(--danger);
}

.mini-kpi__value small {
  margin-left: 3px;
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 400;
}

.mini-kpi__hint {
  color: var(--ink-3);
  font-size: 10.5px;
}

.filters {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.filters__search {
  width: 280px;
}

.filters__count {
  margin-left: auto;
  color: var(--ink-3);
  font-size: 11.5px;
}

.cert-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 200px;
}

.cert-cell__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  border-radius: 8px;
  background: var(--brand-soft);
  color: var(--brand);
}

.cert-cell__body {
  min-width: 0;
}

.entity-cell {
  max-width: 190px;
}

.expire-tip {
  margin-left: 4px;
  color: var(--warn);
  font-size: 10px;
  white-space: nowrap;
}

.pager {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.pager__info {
  color: var(--ink-3);
  font-size: 11.5px;
}

.pager__buttons {
  display: flex;
  align-items: center;
  gap: 4px;
}

.pager__num {
  width: 30px;
  height: 30px;
  border: 1px solid var(--line-2);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink-2);
  font-size: 12px;
}

.pager__num:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.pager__num.is-active {
  border-color: var(--brand);
  background: var(--brand);
  color: #ffffff;
}

.detail-head {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}

.detail-head .mono {
  color: var(--ink-3);
  font-size: 11px;
}

.cert-image {
  width: 100%;
  max-height: 230px;
  margin-bottom: 14px;
  border-radius: var(--radius);
  object-fit: cover;
  background: var(--surface-3);
}

.cert-image--empty {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 150px;
  color: var(--ink-3);
  font-size: 12px;
  border: 1px dashed var(--line-2);
  background: var(--surface-2);
}

.cert-summary {
  margin-bottom: 14px;
  color: var(--ink-2);
  font-size: 12.5px;
  line-height: 1.7;
}

@media (max-width: 1280px) {
  .mini-kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .mini-kpis {
    grid-template-columns: minmax(0, 1fr);
  }

  .filters__search {
    width: 100%;
  }
}
</style>
