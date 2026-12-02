<template>
  <div class="page">
    <PageHeader title="扫码分析" desc="洞察消费者扫码行为、区域分布与异常风险，辅助渠道决策">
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
        <button class="btn btn--ghost" type="button" @click="exportReport">
          <AppIcon name="download" :size="15" />
          导出报表
        </button>
      </template>
    </PageHeader>

    <section class="kpis">
      <StatCard
        v-for="item in KPIS"
        :key="item.label"
        :label="item.label"
        :value="item.value"
        :unit="item.unit"
        :delta="item.delta"
        :hint="item.hint"
        :icon="item.icon"
        :spark="item.spark"
        :tone="item.tone === 'danger' ? 'danger' : 'default'"
      />
    </section>

    <section class="grid grid--2-1">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>扫码趋势</h3>
            <p>{{ range === '7d' ? '近 7 天' : '近 30 天' }}消费者扫码量 · 单位：次</p>
          </div>
          <div class="chart-total">
            <span>区间累计</span>
            <strong>{{ thousands(scanTotal) }}</strong>
          </div>
        </div>
        <LineChart :data="scanTrend.data" :labels="scanTrend.labels" :height="250" />
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>扫码渠道</h3>
            <p>消费者进入溯源页的方式</p>
          </div>
          <span class="tag tag--line">全渠道</span>
        </div>
        <div class="channel">
          <DonutChart
            :segments="SCAN_CHANNELS"
            :display-total="`${channels[0]?.percent ?? '62'}%`"
            label="微信扫一扫"
            :size="156"
            :thickness="15"
          />
          <ul class="legend">
            <li v-for="item in SCAN_CHANNELS" :key="item.label">
              <span class="legend__dot" :style="{ background: item.color }" />
              <span class="legend__label">{{ item.label }}</span>
              <strong>{{ item.value }}%</strong>
            </li>
          </ul>
        </div>
      </article>
    </section>

    <section class="grid grid--2">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>区域扫码分布</h3>
            <p>近 30 天扫码量省份排行</p>
          </div>
          <span class="tag tag--line">Top 8</span>
        </div>
        <ul class="region-list">
          <li v-for="(item, index) in REGION_STATS" :key="item.region">
            <span class="region-list__rank">{{ index + 1 }}</span>
            <span class="region-list__name">{{ item.region }}</span>
            <div class="progress region-list__bar">
              <div class="progress__bar" :style="{ width: `${item.ratio}%` }" />
            </div>
            <strong class="region-list__value">{{ thousands(item.value) }}</strong>
          </li>
        </ul>
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>扫码时段分布</h3>
            <p>近 30 天每小时扫码量（0 – 23 时）</p>
          </div>
          <span class="tag tag--brand">高峰 09:00</span>
        </div>
        <div class="hourly">
          <div v-for="(value, index) in HOURLY_SCANS" :key="index" class="hourly__item">
            <div class="hourly__bar-wrap">
              <div
                class="hourly__bar"
                :class="{ 'is-peak': value === maxHourly }"
                :style="{ height: `${Math.max((value / maxHourly) * 100, 3)}%` }"
                :title="`${index}:00 · ${thousands(value)} 次`"
              />
            </div>
            <span v-if="index % 3 === 0" class="hourly__label">{{ index }}</span>
          </div>
        </div>
        <div class="hourly__foot">
          <span>0 时</span>
          <span>扫码高峰集中在 08:00 – 11:00 与 18:00 – 20:00</span>
          <span>23 时</span>
        </div>
      </article>
    </section>

    <section class="card panel">
      <div class="panel__head">
        <div>
          <h3>异常扫码明细</h3>
          <p>系统自动识别异地高频、未激活查询等风险行为</p>
        </div>
        <div class="row gap-8">
          <div class="segmented">
            <button
              v-for="item in ANOMALY_FILTERS"
              :key="item.key"
              type="button"
              :class="{ 'is-active': anomalyFilter === item.key }"
              @click="anomalyFilter = item.key"
            >
              {{ item.label }}
            </button>
          </div>
          <button class="btn btn--sm" type="button" :disabled="!pendingCount" @click="handleAll">
            全部处理
          </button>
        </div>
      </div>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>溯源码</th>
              <th>商品</th>
              <th>扫码区域</th>
              <th class="num">扫码次数</th>
              <th>异常类型</th>
              <th>风险等级</th>
              <th>发生时间</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in filteredAnomalies" :key="item.id">
              <td class="mono cell-strong">{{ groupCode(item.code) }}</td>
              <td class="cell-sub ellipsis product-cell">{{ item.productName }}</td>
              <td class="cell-sub">{{ item.region }}</td>
              <td class="num cell-strong">{{ item.scans }}</td>
              <td>
                <span class="tag tag--line">{{ item.type }}</span>
              </td>
              <td>
                <StatusTag :text="levelText(item.level)" :tone="levelTone(item.level)" dot />
              </td>
              <td class="cell-sub">{{ item.time }}</td>
              <td>
                <StatusTag :text="item.handled ? '已处理' : '待处理'" :tone="item.handled ? 'neutral' : 'danger'" />
              </td>
              <td>
                <button v-if="!item.handled" class="text-link" type="button" @click="handleOne(item.id)">
                  标记处理
                </button>
                <span v-else class="cell-sub">—</span>
              </td>
            </tr>
            <tr v-if="!filteredAnomalies.length">
              <td colspan="9">
                <div class="empty-hint">当前筛选下没有异常记录</div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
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
import { ANOMALIES, HOURLY_SCANS, REGION_STATS, SCAN_CHANNELS, SCAN_TREND_30D } from '@/mock/data'
import { useToast } from '@/composables/useToast'
import { downloadCsv, groupCode, thousands } from '@/utils/format'
import type { AnomalyItem } from '@/types'

const { push } = useToast()

const RANGES = [
  { key: '7d', label: '近 7 天' },
  { key: '30d', label: '近 30 天' },
] as const

const ANOMALY_FILTERS = [
  { key: 'all', label: '全部' },
  { key: 'pending', label: '待处理' },
  { key: 'handled', label: '已处理' },
] as const

const KPIS: Array<{
  label: string
  value: string
  unit: string
  delta: string
  hint: string
  icon: string
  spark?: number[]
  tone?: 'danger'
}> = [
  {
    label: '今日扫码',
    value: '18,432',
    unit: '次',
    delta: '+8.4%',
    hint: '较昨日',
    icon: 'scan',
    spark: [12, 14, 13, 16, 15, 18, 17],
  },
  {
    label: '扫码转化率',
    value: '68.2',
    unit: '%',
    delta: '+2.1pt',
    hint: '查看完整链路占比',
    icon: 'trending',
    spark: [10, 11, 10, 12, 12, 13, 14],
  },
  {
    label: '异常扫码',
    value: '42',
    unit: '条',
    delta: '-12.5%',
    hint: '较上周下降',
    icon: 'alert',
  },
  {
    label: '覆盖地区',
    value: '31',
    unit: '省',
    delta: '+2',
    hint: '本月新增地区',
    icon: 'pin',
    spark: [8, 9, 9, 10, 10, 11, 11],
  },
]

const range = ref<'7d' | '30d'>('30d')
const anomalyFilter = ref<'all' | 'pending' | 'handled'>('all')
const anomalies = ref<AnomalyItem[]>(ANOMALIES.map((item) => ({ ...item })))

const scanTrend = computed(() =>
  range.value === '7d'
    ? {
        labels: SCAN_TREND_30D.labels.slice(-7),
        data: SCAN_TREND_30D.data.slice(-7),
      }
    : SCAN_TREND_30D
)

const scanTotal = computed(() => scanTrend.value.data.reduce((sum, value) => sum + value, 0))

const channels = computed(() => {
  const total = SCAN_CHANNELS.reduce((sum, item) => sum + item.value, 0)
  return SCAN_CHANNELS.map((item) => ({ ...item, percent: ((item.value / total) * 100).toFixed(0) }))
})

const maxHourly = computed(() => Math.max(...HOURLY_SCANS))

const filteredAnomalies = computed(() => {
  if (anomalyFilter.value === 'pending') return anomalies.value.filter((item) => !item.handled)
  if (anomalyFilter.value === 'handled') return anomalies.value.filter((item) => item.handled)
  return anomalies.value
})

const pendingCount = computed(() => anomalies.value.filter((item) => !item.handled).length)

function levelText(level: AnomalyItem['level']) {
  return level === 'high' ? '高风险' : level === 'medium' ? '中风险' : '低风险'
}

function levelTone(level: AnomalyItem['level']) {
  if (level === 'high') return 'danger' as const
  if (level === 'medium') return 'warn' as const
  return 'neutral' as const
}

function handleOne(id: string) {
  const target = anomalies.value.find((item) => item.id === id)
  if (target) target.handled = true
  push('异常记录已标记处理，处理结果已写入日志')
}

function handleAll() {
  anomalies.value = anomalies.value.map((item) => ({ ...item, handled: true }))
  push('全部异常记录已处理')
}

function exportReport() {
  downloadCsv(
    '链控-扫码分析报表.csv',
    ['溯源码', '商品', '扫码区域', '扫码次数', '异常类型', '风险等级', '发生时间', '状态'],
    anomalies.value.map((item) => [
      item.code,
      item.productName,
      item.region,
      item.scans,
      item.type,
      levelText(item.level),
      item.time,
      item.handled ? '已处理' : '待处理',
    ])
  )
  push('扫码分析报表已导出')
}
</script>

<style scoped>
.kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.chart-total {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.chart-total span {
  color: var(--ink-3);
  font-size: 11px;
}

.chart-total strong {
  color: var(--ink);
  font-size: 18px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.channel {
  display: flex;
  align-items: center;
  gap: 18px;
}

.legend {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 9px;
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
  color: var(--ink-2);
}

.legend strong {
  color: var(--ink);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}

.region-list {
  display: flex;
  flex-direction: column;
  gap: 11px;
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

.region-list__name {
  width: 52px;
  flex-shrink: 0;
  color: var(--ink-2);
  font-size: 12px;
}

.region-list__bar {
  flex: 1;
}

.region-list__value {
  width: 56px;
  flex-shrink: 0;
  color: var(--ink);
  font-size: 11.5px;
  font-weight: 600;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.hourly {
  display: flex;
  align-items: flex-end;
  gap: 4px;
  height: 136px;
  padding-top: 6px;
}

.hourly__item {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  height: 100%;
  min-width: 0;
}

.hourly__bar-wrap {
  display: flex;
  align-items: flex-end;
  justify-content: center;
  width: 100%;
  flex: 1;
}

.hourly__bar {
  width: 66%;
  min-width: 3px;
  border-radius: 3px 3px 0 0;
  background: var(--brand-soft);
  border-top: 2px solid var(--brand-2);
  transition: height 0.3s ease, background 0.15s ease;
}

.hourly__bar:hover {
  background: var(--brand-soft);
  filter: brightness(0.96);
}

.hourly__bar.is-peak {
  background: var(--brand);
  border-top-color: var(--brand);
}

.hourly__label {
  margin-top: 4px;
  color: var(--ink-3);
  font-size: 9px;
  white-space: nowrap;
}

.hourly__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 8px;
  padding-top: 10px;
  border-top: 1px solid var(--line);
  color: var(--ink-3);
  font-size: 10.5px;
}

.hourly__foot span:nth-child(2) {
  color: var(--ink-3);
}

.product-cell {
  max-width: 210px;
}

@media (max-width: 1280px) {
  .kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 1080px) {
  .channel {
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

  .hourly {
    gap: 2px;
  }

  .hourly__label {
    transform: scale(0.85);
  }
}
</style>
