<template>
  <div class="page">
    <PageHeader title="溯源码管理" desc="生成、激活与追踪溯源码，监控异常扫码风险">
      <template #actions>
        <button class="btn btn--ghost" type="button" @click="exportCodes">
          <AppIcon name="download" :size="15" />
          导出码表
        </button>
        <button class="btn btn--primary" type="button" @click="openGenerate">
          <AppIcon name="plus" :size="15" />
          生成溯源码
        </button>
      </template>
    </PageHeader>

    <section class="mini-kpis">
      <div v-for="item in kpis" :key="item.label" class="card mini-kpi">
        <div class="mini-kpi__top">
          <span class="mini-kpi__label">{{ item.label }}</span>
          <span class="mini-kpi__icon" :class="{ 'is-danger': item.tone === 'danger' }">
            <AppIcon :name="item.icon" :size="14" />
          </span>
        </div>
        <div class="mini-kpi__value">{{ item.value }}<small>{{ item.unit }}</small></div>
        <span class="mini-kpi__hint" :class="{ 'is-danger': item.tone === 'danger' }">{{ item.hint }}</span>
      </div>
    </section>

    <section class="notice">
      <AppIcon name="shield" :size="15" />
      未激活的溯源码不对外提供查询。完成包装赋码后请及时激活，避免消费者查询失败。
    </section>

    <section class="card panel">
      <div class="filters">
        <div class="field filters__search">
          <AppIcon name="search" :size="15" />
          <input v-model="keyword" placeholder="搜索溯源码 / 批次号" />
        </div>
        <select v-model="productFilter" class="control">
          <option value="">全部商品</option>
          <option v-for="item in TRACE_PRODUCTS" :key="item.traceCode" :value="item.traceCode">
            {{ item.name }}
          </option>
        </select>
        <select v-model="statusFilter" class="control">
          <option value="">全部状态</option>
          <option v-for="item in STATUS_OPTIONS" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>
        <span class="filters__count">共 {{ filtered.length }} 枚</span>
      </div>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>溯源码</th>
              <th>关联商品</th>
              <th>批次号</th>
              <th>状态</th>
              <th class="num">扫码次数</th>
              <th>首次扫码</th>
              <th>生成时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in paged" :key="item.code">
              <td>
                <div class="code-cell mono">{{ groupCode(item.code) }}</div>
                <button class="text-link code-copy" type="button" @click="copyText(item.code)">
                  <AppIcon name="copy" :size="11" />
                  复制
                </button>
              </td>
              <td>
                <div class="cell-strong ellipsis product-cell">{{ item.productName }}</div>
              </td>
              <td class="mono cell-sub">{{ item.batchNo }}</td>
              <td>
                <StatusTag :text="CODE_STATUS_TEXT[item.status]" :tone="statusTone(item.status)" dot />
              </td>
              <td class="num cell-sub">{{ item.scans }}</td>
              <td class="cell-sub">{{ item.firstScanAt || '—' }}</td>
              <td class="cell-sub">{{ item.createdAt }}</td>
              <td>
                <div class="cell-actions">
                  <button
                    v-if="item.status !== 'idle'"
                    class="text-link"
                    type="button"
                    @click="openTrace(item.productCode)"
                  >
                    查看链路
                  </button>
                  <span v-else class="cell-sub">待激活</span>
                </div>
              </td>
            </tr>
            <tr v-if="!paged.length">
              <td colspan="8">
                <div class="empty-hint">没有符合条件的溯源码</div>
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

    <ModalDialog v-model="generateOpen" title="生成溯源码" subtitle="按批次批量生成溯源码，生成后处于未激活状态" width="520px">
      <div class="form-row">
        <label class="form-label">关联商品</label>
        <select v-model="genProductCode" class="form-select">
          <option v-for="item in TRACE_PRODUCTS" :key="item.traceCode" :value="item.traceCode">
            {{ item.name }}（{{ item.batchNo }}）
          </option>
        </select>
      </div>
      <div class="form-grid">
        <div>
          <label class="form-label">生成数量</label>
          <input v-model.number="genCount" class="form-input" type="number" min="1" max="2000" />
        </div>
        <div>
          <label class="form-label">码前缀</label>
          <input class="form-input mono" :value="genPrefix" readonly />
        </div>
      </div>
      <div class="gen-preview">
        <span>码段预览</span>
        <strong class="mono">{{ genPreview }}</strong>
        <em>共 {{ genCount || 0 }} 枚 · 生成后需在包装赋码环节激活</em>
      </div>
      <div class="notice">
        <AppIcon name="alert" :size="15" />
        批量生成会占用码段资源，请确认批次与数量后再执行。
      </div>

      <template #footer>
        <button class="btn" type="button" @click="generateOpen = false">取消</button>
        <button class="btn btn--primary" type="button" @click="confirmGenerate">
          <AppIcon name="qrcode" :size="15" />
          确认生成
        </button>
      </template>
    </ModalDialog>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import PageHeader from '@/components/PageHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import StatusTag from '@/components/StatusTag.vue'
import ModalDialog from '@/components/ModalDialog.vue'
import { INITIAL_CODES, TRACE_PRODUCTS } from '@/mock/data'
import { CODE_STATUS_TEXT } from '@/constants/stages'
import { useToast } from '@/composables/useToast'
import { downloadCsv, groupCode, nowText } from '@/utils/format'
import type { CodeItem, CodeStatus } from '@/types'

const router = useRouter()
const { push } = useToast()

const STATUS_OPTIONS = (Object.keys(CODE_STATUS_TEXT) as CodeStatus[]).map((value) => ({
  value,
  label: CODE_STATUS_TEXT[value],
}))

const codes = ref<CodeItem[]>(INITIAL_CODES.map((item) => ({ ...item })))
const keyword = ref('')
const productFilter = ref('')
const statusFilter = ref<'' | CodeStatus>('')
const page = ref(1)
const pageSize = 10

const generateOpen = ref(false)
const genProductCode = ref(TRACE_PRODUCTS[0].traceCode)
const genCount = ref(100)

const filtered = computed(() => {
  const key = keyword.value.trim().toLowerCase()
  return codes.value.filter((item) => {
    const matchKey =
      !key || item.code.toLowerCase().includes(key) || item.batchNo.toLowerCase().includes(key)
    const matchProduct = !productFilter.value || item.productCode === productFilter.value
    const matchStatus = !statusFilter.value || item.status === statusFilter.value
    return matchKey && matchProduct && matchStatus
  })
})

const totalPages = computed(() => Math.max(1, Math.ceil(filtered.value.length / pageSize)))
const paged = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))

const generatedTotal = computed(() => codes.value.length - INITIAL_CODES.length)

const kpis = computed(() => [
  {
    label: '码总量',
    value: (128640 + generatedTotal.value).toLocaleString('zh-CN'),
    unit: '枚',
    hint: '覆盖 3 大品类',
    icon: 'qrcode',
    tone: '',
  },
  {
    label: '已激活',
    value: '96,420',
    unit: '枚',
    hint: '激活率 75.0%',
    icon: 'check-circle',
    tone: '',
  },
  { label: '已扫码', value: '68,120', unit: '枚', hint: '较昨日 +1,284', icon: 'scan', tone: '' },
  {
    label: '风险码',
    value: '24',
    unit: '枚',
    hint: '2 枚待处理',
    icon: 'alert',
    tone: 'danger',
  },
])

const genProduct = computed(
  () => TRACE_PRODUCTS.find((item) => item.traceCode === genProductCode.value) ?? TRACE_PRODUCTS[0]
)
const genPrefix = computed(() => genProduct.value.traceCode.slice(0, 10))
const genPreview = computed(() => `${genPrefix.value}00XXXX`)

watch([keyword, productFilter, statusFilter], () => {
  page.value = 1
})

watch(totalPages, (value) => {
  if (page.value > value) page.value = value
})

function statusTone(value: CodeStatus) {
  if (value === 'risk') return 'danger' as const
  if (value === 'scanned') return 'brand' as const
  if (value === 'active') return 'info' as const
  return 'neutral' as const
}

function openGenerate() {
  genCount.value = 100
  generateOpen.value = true
}

function confirmGenerate() {
  const count = Math.floor(Number(genCount.value))
  if (!Number.isFinite(count) || count < 1 || count > 2000) {
    push('生成数量需在 1 – 2000 之间', 'error')
    return
  }

  const product = genProduct.value
  const prefix = product.traceCode.slice(0, 10)
  const existingSerials = codes.value
    .filter((item) => item.code.startsWith(prefix))
    .map((item) => Number(item.code.slice(10)))
    .filter((value) => Number.isFinite(value))
  const base = Math.max(Number(product.traceCode.slice(10)), ...existingSerials, 0)
  const createdAt = nowText()

  const created: CodeItem[] = Array.from({ length: count }, (_, index) => ({
    code: `${prefix}${String(base + index + 1).padStart(6, '0')}`,
    productName: product.name,
    productCode: product.traceCode,
    batchNo: product.batchNo,
    status: 'idle',
    scans: 0,
    firstScanAt: '',
    createdAt,
  }))

  codes.value = [...created, ...codes.value]
  page.value = 1
  generateOpen.value = false
  push(`已生成 ${count} 枚溯源码，待赋码激活`)
}

function openTrace(code: string) {
  router.push({ path: '/trace', query: { code } })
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
  push('溯源码已复制')
}

function exportCodes() {
  downloadCsv(
    '链控-溯源码清单.csv',
    ['溯源码', '关联商品', '批次号', '状态', '扫码次数', '首次扫码', '生成时间'],
    filtered.value.map((item) => [
      item.code,
      item.productName,
      item.batchNo,
      CODE_STATUS_TEXT[item.status],
      item.scans,
      item.firstScanAt || '—',
      item.createdAt,
    ])
  )
  push('码表已导出')
}
</script>

<style scoped>
.mini-kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.mini-kpi {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 14px 16px;
}

.mini-kpi__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.mini-kpi__label {
  color: var(--ink-3);
  font-size: 11px;
}

.mini-kpi__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 7px;
  background: var(--brand-soft);
  color: var(--brand);
}

.mini-kpi__icon.is-danger {
  background: var(--danger-soft);
  color: var(--danger);
}

.mini-kpi__value {
  color: var(--ink);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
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

.mini-kpi__hint.is-danger {
  color: var(--danger);
}

.filters {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.filters__search {
  width: 250px;
}

.filters__count {
  margin-left: auto;
  color: var(--ink-3);
  font-size: 11.5px;
}

.code-cell {
  color: var(--ink);
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.5px;
  white-space: nowrap;
}

.code-copy {
  margin-top: 2px;
  font-size: 10.5px;
}

.product-cell {
  max-width: 220px;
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
  flex-wrap: wrap;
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

.gen-preview {
  display: flex;
  flex-direction: column;
  gap: 3px;
  margin: 16px 0;
  padding: 12px 14px;
  border-radius: var(--radius);
  background: var(--surface-2);
  border: 1px dashed var(--line-2);
}

.gen-preview span {
  color: var(--ink-3);
  font-size: 11px;
}

.gen-preview strong {
  color: var(--ink);
  font-size: 16px;
  letter-spacing: 1px;
}

.gen-preview em {
  color: var(--ink-3);
  font-size: 10.5px;
  font-style: normal;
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
