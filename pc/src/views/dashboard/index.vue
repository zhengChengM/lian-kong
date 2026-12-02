<template>
  <div class="page">
    <PageHeader title="数据看板" desc="平台全链路溯源运行概览 · 数据每 5 分钟自动同步">
      <template #actions>
        <div class="segmented">
          <button
            v-for="item in RANGES"
            :key="item.key"
            type="button"
            :class="{ 'is-active': range === item.key }"
            @click="range = item.key"
          >
            {{ item.label }}
          </button>
        </div>
        <button class="btn btn--ghost" type="button" @click="refresh">
          <AppIcon name="refresh" :size="15" />
          刷新
        </button>
      </template>
    </PageHeader>

    <section class="kpis">
      <StatCard
        v-for="(item, index) in PLATFORM_STATS"
        :key="item.label"
        :label="item.label"
        :value="item.value"
        :unit="item.unit"
        :delta="item.delta"
        :hint="item.hint"
        :icon="KPI_ICONS[index]"
        :tone="item.tone === 'danger' ? 'danger' : 'default'"
        :spark="KPI_SPARKS[index]"
      />
    </section>

    <section class="grid grid--2-1">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>溯源查询趋势</h3>
            <p>{{ trendHint }} · 单位：次</p>
          </div>
          <div class="trend-total">
            <span>区间累计</span>
            <strong>{{ trendTotal }}</strong>
            <span class="tag tag--brand">
              <AppIcon name="trending" :size="11" />
              环比 +12.8%
            </span>
          </div>
        </div>
        <LineChart :data="trend.data" :labels="trend.labels" :height="248" />
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>环节存证分布</h3>
            <p>六个环节的链上节点占比</p>
          </div>
          <span class="tag tag--line">全量上链</span>
        </div>

        <div class="donut-block">
          <DonutChart :segments="stageSegments" :display-total="stageTotalText" label="存证节点" />
          <ul class="legend">
            <li v-for="item in STAGE_SHARE" :key="item.label">
              <span class="legend__dot" :style="{ background: item.color }" />
              <span class="legend__label">{{ item.label }}</span>
              <strong class="legend__value">{{ thousands(item.value) }}</strong>
              <span class="legend__percent">{{ ((item.value / stageTotal) * 100).toFixed(1) }}%</span>
            </li>
          </ul>
        </div>
      </article>
    </section>

    <section class="grid grid--2-1">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>最新链路动态</h3>
            <p>生产、物流与零售终端实时上链记录</p>
          </div>
          <RouterLink to="/batches" class="panel__link">
            全部批次
            <AppIcon name="chevron-right" :size="12" />
          </RouterLink>
        </div>

        <div class="table-wrap">
          <table class="table">
            <thead>
              <tr>
                <th>环节</th>
                <th>商品 / 机构</th>
                <th>批次号</th>
                <th>上链时间</th>
                <th>存证状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in activities" :key="item.id">
                <td>
                  <StatusTag :text="STAGE_MAP[item.stage].short" tone="brand" />
                </td>
                <td>
                  <div class="cell-strong ellipsis">{{ item.productName }}</div>
                  <div class="cell-sub ellipsis">{{ item.org }}</div>
                </td>
                <td class="mono cell-sub">{{ item.batchNo }}</td>
                <td class="cell-sub">{{ item.time }}</td>
                <td>
                  <span class="chain-ok">
                    <span class="dot" />
                    已上链
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>风险预警</h3>
            <p>近 24 小时异常扫码与合规提醒</p>
          </div>
          <StatusTag :text="`${pendingAlerts} 条待处理`" :tone="pendingAlerts ? 'danger' : 'brand'" />
        </div>

        <ul class="alerts">
          <li v-for="item in alerts" :key="item.id" class="alert" :class="{ 'is-handled': item.handled }">
            <span class="alert__icon" :class="`is-${item.level}`">
              <AppIcon name="alert" :size="15" />
            </span>
            <div class="alert__body">
              <div class="alert__top">
                <strong>{{ item.title }}</strong>
                <button v-if="!item.handled" class="text-link" type="button" @click="handleAlert(item.id)">
                  处理
                </button>
                <span v-else class="tag">已处理</span>
              </div>
              <p>{{ item.desc }}</p>
              <span class="alert__time">{{ item.time }}</span>
            </div>
          </li>
        </ul>

        <div class="pending">
          <div v-for="task in PENDING_TASKS" :key="task.label" class="pending__item">
            <strong>{{ task.value }}<small>{{ task.unit }}</small></strong>
            <span>{{ task.label }}</span>
            <em>{{ task.trend }}</em>
          </div>
        </div>
      </article>
    </section>

    <section class="grid grid--3">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>品类结构</h3>
            <p>已接入商品品类占比</p>
          </div>
        </div>
        <ul class="bar-list">
          <li v-for="item in CATEGORY_SHARE" :key="item.label">
            <div class="bar-list__head">
              <span class="bar-list__label">
                <span class="legend__dot" :style="{ background: item.color }" />
                {{ item.label }}
              </span>
              <strong>{{ item.value }}%</strong>
            </div>
            <div class="progress">
              <div class="progress__bar" :style="{ width: `${item.value * 2.4}%`, background: item.color }" />
            </div>
          </li>
        </ul>
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>区域扫码 Top 5</h3>
            <p>近 30 天消费者扫码地分布</p>
          </div>
          <RouterLink to="/analytics" class="panel__link">
            详情
            <AppIcon name="chevron-right" :size="12" />
          </RouterLink>
        </div>
        <ul class="region-list">
          <li v-for="(item, index) in REGION_STATS.slice(0, 5)" :key="item.region">
            <span class="region-list__rank">{{ index + 1 }}</span>
            <div class="region-list__body">
              <div class="region-list__head">
                <span>{{ item.region }}</span>
                <strong>{{ thousands(item.value) }}</strong>
              </div>
              <div class="progress">
                <div class="progress__bar" :style="{ width: `${item.ratio}%` }" />
              </div>
            </div>
          </li>
        </ul>
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>存证网络</h3>
            <p>长安链 · 产品溯源存证网络</p>
          </div>
          <span class="tag tag--brand">
            <span class="dot" />
            运行正常
          </span>
        </div>
        <ul class="network-list">
          <li v-for="item in NETWORK" :key="item.label">
            <span>{{ item.label }}</span>
            <strong :class="{ mono: item.mono }">{{ item.value }}</strong>
          </li>
        </ul>
        <div class="network-foot">
          <AppIcon name="shield" :size="14" />
          数据已通过国密算法签名，支持全链路核验
        </div>
      </article>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import StatCard from '@/components/StatCard.vue'
import StatusTag from '@/components/StatusTag.vue'
import LineChart from '@/components/LineChart.vue'
import DonutChart from '@/components/DonutChart.vue'
import AppIcon from '@/components/AppIcon.vue'
import { useToast } from '@/composables/useToast'
import {
  ACTIVITIES,
  ALERTS,
  CATEGORY_SHARE,
  KPI_SPARKS,
  PENDING_TASKS,
  PLATFORM_STATS,
  QUERY_TREND_30D,
  REGION_STATS,
  STAGE_SHARE,
} from '@/mock/data'
import { STAGE_MAP } from '@/constants/stages'
import { thousands } from '@/utils/format'

const { push } = useToast()

const RANGES = [
  { key: '7d', label: '近 7 天' },
  { key: '30d', label: '近 30 天' },
] as const

const KPI_ICONS = ['users', 'scan', 'link', 'alert']
const NETWORK = [
  { label: '存证网络', value: '长安链 · 溯源存证', mono: false },
  { label: '共识节点', value: '12 / 12 在线', mono: false },
  { label: '区块高度', value: '29,118,640', mono: true },
  { label: '今日存证', value: '18,420 笔', mono: true },
  { label: '平均确认', value: '1.8 s', mono: true },
]

const range = ref<'7d' | '30d'>('7d')

const trend = computed(() => {
  if (range.value === '7d') {
    return {
      labels: QUERY_TREND_30D.labels.slice(-7),
      data: QUERY_TREND_30D.data.slice(-7),
    }
  }
  return QUERY_TREND_30D
})

const trendHint = computed(() => (range.value === '7d' ? '近 7 天查询量' : '近 30 天查询量'))
const trendTotal = computed(() => thousands(trend.value.data.reduce((sum, value) => sum + value, 0)))

const stageTotal = computed(() => STAGE_SHARE.reduce((sum, item) => sum + item.value, 0))
const stageTotalText = computed(() => `${(stageTotal.value / 10000).toFixed(1)} 万`)
const stageSegments = computed(() =>
  STAGE_SHARE.map((item) => ({ label: item.label, value: item.value, color: item.color }))
)

const activities = computed(() => ACTIVITIES.slice(0, 6))
const alerts = ref(ALERTS.map((item) => ({ ...item })))
const pendingAlerts = computed(() => alerts.value.filter((item) => !item.handled).length)

function handleAlert(id: string) {
  const target = alerts.value.find((item) => item.id === id)
  if (target) target.handled = true
  push('已标记为已处理，处理记录已写入操作日志')
}

function refresh() {
  push('看板数据已刷新')
}
</script>

<style scoped>
.kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.trend-total {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.trend-total > span:first-child {
  color: var(--ink-3);
  font-size: 11px;
}

.trend-total strong {
  color: var(--ink);
  font-size: 18px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.donut-block {
  display: flex;
  align-items: center;
  gap: 20px;
}

.legend {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.legend li {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
}

.legend__dot {
  width: 8px;
  height: 8px;
  flex-shrink: 0;
  border-radius: 3px;
}

.legend__label {
  flex: 1;
  overflow: hidden;
  color: var(--ink-2);
  white-space: nowrap;
  text-overflow: ellipsis;
}

.legend__value {
  color: var(--ink);
  font-size: 12px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.legend__percent {
  width: 44px;
  color: var(--ink-3);
  font-size: 11px;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.chain-ok {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--brand);
  font-size: 12px;
}

.alerts {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.alert {
  display: flex;
  gap: 10px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--line);
}

.alert:last-of-type {
  border-bottom: none;
  padding-bottom: 0;
}

.alert.is-handled {
  opacity: 0.55;
}

.alert__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  flex-shrink: 0;
  border-radius: 9px;
  background: var(--warn-soft);
  color: var(--warn);
}

.alert__icon.is-high {
  background: var(--danger-soft);
  color: var(--danger);
}

.alert__icon.is-low {
  background: var(--surface-3);
  color: var(--ink-3);
}

.alert__body {
  flex: 1;
  min-width: 0;
}

.alert__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.alert__top strong {
  color: var(--ink);
  font-size: 12.5px;
  font-weight: 600;
}

.alert__body p {
  display: -webkit-box;
  overflow: hidden;
  margin-top: 3px;
  color: var(--ink-3);
  font-size: 11.5px;
  line-height: 1.55;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.alert__time {
  display: block;
  margin-top: 3px;
  color: var(--ink-3);
  font-size: 10.5px;
  opacity: 0.8;
}

.pending {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.pending__item {
  display: flex;
  flex-direction: column;
  gap: 1px;
  padding: 8px 10px;
  border-radius: 9px;
  background: var(--surface-2);
}

.pending__item strong {
  color: var(--ink);
  font-size: 16px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.pending__item strong small {
  margin-left: 2px;
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 400;
}

.pending__item span {
  color: var(--ink-2);
  font-size: 11px;
}

.pending__item em {
  color: var(--ink-3);
  font-size: 10px;
  font-style: normal;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.bar-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.bar-list__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 6px;
  font-size: 12px;
}

.bar-list__label {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--ink-2);
}

.bar-list__head strong {
  color: var(--ink);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}

.region-list {
  display: flex;
  flex-direction: column;
  gap: 13px;
}

.region-list li {
  display: flex;
  align-items: center;
  gap: 10px;
}

.region-list__rank {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  flex-shrink: 0;
  border-radius: 6px;
  background: var(--surface-3);
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 600;
}

.region-list li:nth-child(-n + 3) .region-list__rank {
  background: var(--brand-soft);
  color: var(--brand);
}

.region-list__body {
  flex: 1;
  min-width: 0;
}

.region-list__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 5px;
  font-size: 12px;
}

.region-list__head span {
  color: var(--ink-2);
}

.region-list__head strong {
  color: var(--ink);
  font-size: 11.5px;
  font-variant-numeric: tabular-nums;
}

.network-list {
  display: flex;
  flex-direction: column;
}

.network-list li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px dashed var(--line);
  font-size: 12px;
}

.network-list li:last-child {
  border-bottom: none;
}

.network-list span {
  color: var(--ink-3);
}

.network-list strong {
  color: var(--ink-2);
  font-size: 12px;
  font-weight: 500;
  text-align: right;
}

.network-foot {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 12px;
  padding: 9px 10px;
  border-radius: 8px;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 11px;
}

@media (max-width: 1280px) {
  .kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 1080px) {
  .donut-block {
    flex-direction: column;
    align-items: flex-start;
  }

  .legend {
    width: 100%;
  }
}

@media (max-width: 720px) {
  .kpis {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
