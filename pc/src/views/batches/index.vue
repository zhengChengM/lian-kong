<template>
  <div class="page">
    <PageHeader title="批次管理" desc="管理生产批次与链路进度，追踪每个批次的环节完成情况">
      <template #actions>
        <button class="btn btn--ghost" type="button" @click="refresh">
          <AppIcon name="refresh" :size="15" />
          刷新
        </button>
        <button class="btn btn--primary" type="button" @click="exportBatches">
          <AppIcon name="download" :size="15" />
          导出批次
        </button>
      </template>
    </PageHeader>

    <section class="mini-kpis">
      <div v-for="item in kpis" :key="item.label" class="card mini-kpi">
        <span class="mini-kpi__label">{{ item.label }}</span>
        <div class="mini-kpi__value">
          {{ item.value }}<small>{{ item.unit }}</small>
        </div>
        <span class="mini-kpi__hint" :class="{ 'is-danger': item.tone === 'danger' }">{{ item.hint }}</span>
      </div>
    </section>

    <section class="card panel">
      <div class="filters">
        <div class="field filters__search">
          <AppIcon name="search" :size="15" />
          <input v-model="keyword" placeholder="搜索批次号 / 商品名称" />
        </div>
        <select v-model="category" class="control">
          <option value="">全部品类</option>
          <option v-for="item in categories" :key="item" :value="item">{{ item }}</option>
        </select>
        <select v-model="status" class="control">
          <option value="">全部状态</option>
          <option v-for="item in STATUS_OPTIONS" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>
        <span class="filters__count">共 {{ filtered.length }} 个批次</span>
      </div>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>批次 / 商品</th>
              <th>品类</th>
              <th>生产日期</th>
              <th>有效期至</th>
              <th>当前环节</th>
              <th class="num">批次数量</th>
              <th>状态</th>
              <th>更新时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="batch in paged" :key="batch.id">
              <td>
                <div class="batch-cell">
                  <img :src="batch.thumb" :alt="batch.productName" />
                  <div>
                    <div class="cell-strong mono">{{ batch.batchNo }}</div>
                    <div class="cell-sub ellipsis">{{ batch.productName }}</div>
                  </div>
                </div>
              </td>
              <td>
                <span class="tag tag--line">{{ batch.category }}</span>
              </td>
              <td class="cell-sub">{{ batch.productionDate }}</td>
              <td class="cell-sub">{{ batch.expiryDate }}</td>
              <td>
                <StageProgress :progress="batch.progress" />
              </td>
              <td class="num cell-sub">{{ thousands(batch.quantity) }} {{ batch.unit }}</td>
              <td>
                <StatusTag :text="BATCH_STATUS_TEXT[batch.status]" :tone="statusTone(batch.status)" dot />
              </td>
              <td class="cell-sub">{{ batch.updatedAt }}</td>
              <td>
                <div class="cell-actions">
                  <button class="text-link" type="button" @click="openTrace(batch)">查看链路</button>
                  <button class="text-link" type="button" @click="copyBatch(batch.batchNo)">复制</button>
                </div>
              </td>
            </tr>
            <tr v-if="!paged.length">
              <td colspan="9">
                <div class="empty-hint">没有符合条件的批次，试试调整筛选条件</div>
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
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import PageHeader from '@/components/PageHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import StatusTag from '@/components/StatusTag.vue'
import StageProgress from '@/components/StageProgress.vue'
import { BATCHES } from '@/mock/data'
import { BATCH_STATUS_TEXT } from '@/constants/stages'
import { useToast } from '@/composables/useToast'
import { downloadCsv, thousands } from '@/utils/format'
import type { Batch, BatchStatus } from '@/types'

const router = useRouter()
const { push } = useToast()

const STATUS_OPTIONS = (Object.keys(BATCH_STATUS_TEXT) as BatchStatus[]).map((value) => ({
  value,
  label: BATCH_STATUS_TEXT[value],
}))

const keyword = ref('')
const category = ref('')
const status = ref<'' | BatchStatus>('')
const page = ref(1)
const pageSize = 8

const categories = computed(() => Array.from(new Set(BATCHES.map((item) => item.category))))

const filtered = computed(() => {
  const key = keyword.value.trim().toLowerCase()
  return BATCHES.filter((item) => {
    const matchKey =
      !key ||
      item.batchNo.toLowerCase().includes(key) ||
      item.productName.toLowerCase().includes(key)
    const matchCategory = !category.value || item.category === category.value
    const matchStatus = !status.value || item.status === status.value
    return matchKey && matchCategory && matchStatus
  })
})

const totalPages = computed(() => Math.max(1, Math.ceil(filtered.value.length / pageSize)))
const paged = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))

const kpis = computed(() => [
  { label: '批次总数', value: BATCHES.length, unit: '个', hint: '全部接入批次', tone: '' },
  {
    label: '流通中',
    value: BATCHES.filter((item) => item.status === 'active').length,
    unit: '个',
    hint: '链路正在上链',
    tone: '',
  },
  {
    label: '异常批次',
    value: BATCHES.filter((item) => item.status === 'risk').length,
    unit: '个',
    hint: '需质检复核',
    tone: 'danger',
  },
  {
    label: '链路完成',
    value: BATCHES.filter((item) => item.status === 'done').length,
    unit: '个',
    hint: '六环节全部完成',
    tone: '',
  },
])

watch([keyword, category, status], () => {
  page.value = 1
})

watch(totalPages, (value) => {
  if (page.value > value) page.value = value
})

function statusTone(value: BatchStatus) {
  if (value === 'risk') return 'danger' as const
  if (value === 'active') return 'info' as const
  if (value === 'done') return 'brand' as const
  return 'neutral' as const
}

function openTrace(batch: Batch) {
  router.push({ path: '/trace', query: { code: batch.productCode } })
}

async function copyBatch(batchNo: string) {
  try {
    await navigator.clipboard.writeText(batchNo)
    push('批次号已复制')
  } catch {
    push('复制失败，请手动选择复制', 'error')
  }
}

function exportBatches() {
  downloadCsv(
    '链控-批次清单.csv',
    ['批次号', '商品名称', '品类', '生产日期', '有效期至', '数量', '当前环节', '状态', '更新时间'],
    filtered.value.map((item) => [
      item.batchNo,
      item.productName,
      item.category,
      item.productionDate,
      item.expiryDate,
      `${item.quantity} ${item.unit}`,
      item.currentNode,
      BATCH_STATUS_TEXT[item.status],
      item.updatedAt,
    ])
  )
  push('批次清单已导出')
}

function refresh() {
  push('批次数据已刷新')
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

.mini-kpi__value small {
  margin-left: 3px;
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 400;
}

.mini-kpi__hint {
  color: var(--brand);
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
  width: 260px;
}

.filters__count {
  margin-left: auto;
  color: var(--ink-3);
  font-size: 11.5px;
}

.batch-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 200px;
}

.batch-cell img {
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border-radius: 7px;
  object-fit: cover;
  background: var(--surface-3);
}

.batch-cell > div {
  min-width: 0;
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

  .pager {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
