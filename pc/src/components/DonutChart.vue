<template>
  <div class="donut" :style="{ width: `${size}px`, height: `${size}px` }">
    <svg :width="size" :height="size" class="donut__svg">
      <circle
        :cx="size / 2"
        :cy="size / 2"
        :r="radius"
        fill="none"
        stroke="var(--surface-3)"
        :stroke-width="thickness"
      />
      <circle
        v-for="segment in segments"
        :key="segment.label"
        :cx="size / 2"
        :cy="size / 2"
        :r="radius"
        fill="none"
        :stroke="segment.color"
        :stroke-width="thickness"
        :stroke-dasharray="segment.dash"
        :stroke-dashoffset="segment.offset"
        :transform="`rotate(-90 ${size / 2} ${size / 2})`"
        stroke-linecap="butt"
      >
        <title>{{ segment.label }} {{ segment.percent }}%</title>
      </circle>
    </svg>
    <div class="donut__center">
      <strong>{{ displayTotal }}</strong>
      <span>{{ label }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface DonutSegment {
  label: string
  value: number
  color: string
}

const props = withDefaults(
  defineProps<{
    segments: DonutSegment[]
    size?: number
    thickness?: number
    label?: string
    displayTotal?: string
  }>(),
  { size: 168, thickness: 16, label: '总计', displayTotal: '' }
)

const radius = computed(() => (props.size - props.thickness) / 2)
const circumference = computed(() => 2 * Math.PI * radius.value)
const total = computed(() => props.segments.reduce((sum, item) => sum + item.value, 0))

const segments = computed(() => {
  let cursor = 0
  const denom = total.value || 1
  return props.segments.map((item) => {
    const ratio = item.value / denom
    const length = ratio * circumference.value
    const segment = {
      ...item,
      percent: (ratio * 100).toFixed(1),
      dash: `${Math.max(length - 1.5, 0)} ${circumference.value}`,
      offset: -cursor,
    }
    cursor += length
    return segment
  })
})
</script>

<style scoped>
.donut {
  position: relative;
  flex-shrink: 0;
}

.donut__svg {
  display: block;
}

.donut__center {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  pointer-events: none;
}

.donut__center strong {
  color: var(--ink);
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.2px;
}

.donut__center span {
  color: var(--ink-3);
  font-size: 11px;
}
</style>
