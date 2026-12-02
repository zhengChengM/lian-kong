<template>
  <div
    ref="wrap"
    class="line-chart"
    :style="{ height: `${height}px` }"
    @mousemove="onMove"
    @mouseleave="hover = -1"
  >
    <svg v-if="width > 0" :width="width" :height="height" class="line-chart__svg">
      <defs>
        <linearGradient :id="gradientId" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" :stop-color="color" stop-opacity="0.22" />
          <stop offset="100%" :stop-color="color" stop-opacity="0" />
        </linearGradient>
      </defs>

      <g class="line-chart__grid">
        <template v-for="tick in yTicks" :key="tick.value">
          <line
            :x1="pad.left"
            :x2="width - pad.right"
            :y1="tick.y"
            :y2="tick.y"
            stroke="var(--line)"
            stroke-dasharray="3 4"
          />
          <text :x="6" :y="tick.y + 4" fill="var(--ink-3)" font-size="10">
            {{ formatCompact(tick.value) }}
          </text>
        </template>
      </g>

      <path :d="areaPath" :fill="`url(#${gradientId})`" />
      <path
        :d="linePath"
        fill="none"
        :stroke="color"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
      />

      <g v-if="hover >= 0 && hoverPoint">
        <line
          :x1="hoverPoint[0]"
          :x2="hoverPoint[0]"
          :y1="pad.top"
          :y2="height - pad.bottom"
          stroke="var(--line-2)"
          stroke-dasharray="3 3"
        />
        <circle :cx="hoverPoint[0]" :cy="hoverPoint[1]" r="4.5" :fill="color" stroke="var(--surface)" stroke-width="2" />
      </g>

      <g v-for="item in xLabels" :key="item.index">
        <text
          :x="item.x"
          :y="height - 7"
          fill="var(--ink-3)"
          font-size="10"
          :text-anchor="item.anchor"
        >
          {{ item.label }}
        </text>
      </g>
    </svg>

    <div v-if="hover >= 0 && hoverPoint" class="line-chart__tip" :style="tipStyle">
      <strong>{{ formatFull(data[hover]) }}{{ suffix }}</strong>
      <span>{{ labels[hover] }}</span>
    </div>

    <div v-if="width === 0" class="line-chart__loading" />
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { thousands } from '@/utils/format'

const props = withDefaults(
  defineProps<{
    data: number[]
    labels: string[]
    height?: number
    color?: string
    suffix?: string
  }>(),
  { height: 240, color: 'var(--brand)', suffix: '' }
)

const pad = { top: 16, right: 14, bottom: 26, left: 44 }
const wrap = ref<HTMLElement | null>(null)
const width = ref(0)
const hover = ref(-1)
let observer: ResizeObserver | null = null

const gradientId = `lc-grad-${Math.random().toString(36).slice(2, 9)}`

const innerWidth = computed(() => Math.max(width.value - pad.left - pad.right, 10))
const innerHeight = computed(() => Math.max(props.height - pad.top - pad.bottom, 10))

const maxValue = computed(() => {
  const max = Math.max(...props.data, 1)
  return max * 1.12
})

const points = computed<[number, number][]>(() => {
  const count = props.data.length
  if (!count) return []
  return props.data.map((value, index) => {
    const x =
      count === 1
        ? pad.left + innerWidth.value / 2
        : pad.left + (index / (count - 1)) * innerWidth.value
    const y = pad.top + innerHeight.value - (value / maxValue.value) * innerHeight.value
    return [x, y]
  })
})

const linePath = computed(() => buildSmoothPath(points.value))
const areaPath = computed(() => {
  if (!points.value.length) return ''
  const baseline = pad.top + innerHeight.value
  const last = points.value[points.value.length - 1]
  const first = points.value[0]
  return `${linePath.value} L${last[0].toFixed(1)} ${baseline} L${first[0].toFixed(1)} ${baseline} Z`
})

const yTicks = computed(() =>
  [0, 0.25, 0.5, 0.75, 1].map((ratio) => ({
    value: maxValue.value * ratio,
    y: pad.top + innerHeight.value * (1 - ratio),
  }))
)

const xLabels = computed(() => {
  const count = props.labels.length
  if (!count) return []
  const step = Math.ceil(count / 7)
  return props.labels
    .map((label, index) => ({ label, index }))
    .filter(({ index }) => index === 0 || index === count - 1 || index % step === 0)
    .filter(({ index }) => count - 1 - index > step / 2 || index === count - 1)
    .map(({ label, index }) => {
      const x = points.value[index]?.[0] ?? 0
      const anchor = index === 0 ? 'start' : index === count - 1 ? 'end' : 'middle'
      return { label, index, x, anchor }
    })
})

const hoverPoint = computed(() => (hover.value >= 0 ? points.value[hover.value] : null))

const tipStyle = computed(() => {
  const point = hoverPoint.value
  if (!point) return {}
  const left = Math.min(Math.max(point[0], 60), Math.max(width.value - 60, 60))
  return {
    left: `${left}px`,
    top: `${Math.max(point[1] - 12, 8)}px`,
  }
})

function buildSmoothPath(pts: [number, number][]) {
  if (!pts.length) return ''
  if (pts.length < 3) {
    return pts.map(([x, y], index) => `${index === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ')
  }
  let path = `M${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`
  for (let index = 0; index < pts.length - 1; index += 1) {
    const p0 = pts[index - 1] ?? pts[index]
    const p1 = pts[index]
    const p2 = pts[index + 1]
    const p3 = pts[index + 2] ?? p2
    const cp1x = p1[0] + (p2[0] - p0[0]) / 6
    const cp1y = p1[1] + (p2[1] - p0[1]) / 6
    const cp2x = p2[0] - (p3[0] - p1[0]) / 6
    const cp2y = p2[1] - (p3[1] - p1[1]) / 6
    path += ` C${cp1x.toFixed(1)} ${cp1y.toFixed(1)}, ${cp2x.toFixed(1)} ${cp2y.toFixed(1)}, ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`
  }
  return path
}

function formatCompact(value: number) {
  if (value >= 10000) return `${(value / 10000).toFixed(1)}万`
  if (value >= 1000) return `${(value / 1000).toFixed(1)}k`
  return String(Math.round(value))
}

function formatFull(value: number) {
  return thousands(Math.round(value))
}

function onMove(event: MouseEvent) {
  if (!wrap.value || !points.value.length) return
  const rect = wrap.value.getBoundingClientRect()
  const x = event.clientX - rect.left
  const ratio = (x - pad.left) / innerWidth.value
  hover.value = Math.max(0, Math.min(props.data.length - 1, Math.round(ratio * (props.data.length - 1))))
}

onMounted(() => {
  if (!wrap.value) return
  const measure = () => {
    width.value = wrap.value?.clientWidth ?? 0
  }
  measure()
  observer = new ResizeObserver(measure)
  observer.observe(wrap.value)
})

watch(
  () => props.data,
  () => {
    hover.value = -1
  }
)

onBeforeUnmount(() => {
  observer?.disconnect()
})
</script>

<style scoped>
.line-chart {
  position: relative;
  width: 100%;
}

.line-chart__svg {
  display: block;
  overflow: visible;
}

.line-chart__grid text {
  font-family: inherit;
}

.line-chart__tip {
  position: absolute;
  z-index: 5;
  display: flex;
  flex-direction: column;
  gap: 1px;
  min-width: 76px;
  padding: 7px 10px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface);
  box-shadow: var(--shadow);
  transform: translate(-50%, -100%);
  pointer-events: none;
  white-space: nowrap;
}

.line-chart__tip strong {
  color: var(--ink);
  font-size: 13px;
  font-weight: 650;
  font-variant-numeric: tabular-nums;
}

.line-chart__tip span {
  color: var(--ink-3);
  font-size: 11px;
}

.line-chart__loading {
  height: 100%;
  border-radius: var(--radius);
  background: linear-gradient(90deg, var(--surface-2), var(--surface-3), var(--surface-2));
  background-size: 200% 100%;
  animation: chart-shimmer 1.4s infinite linear;
}

@keyframes chart-shimmer {
  0% {
    background-position: 100% 0;
  }
  100% {
    background-position: -100% 0;
  }
}
</style>
