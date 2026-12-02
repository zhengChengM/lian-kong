<template>
  <article class="stat card">
    <div class="stat__top">
      <span class="stat__label">{{ label }}</span>
      <span class="stat__icon" :class="{ 'is-danger': tone === 'danger' }">
        <AppIcon :name="icon" :size="17" />
      </span>
    </div>

    <div class="stat__value">
      {{ value }}<span v-if="unit" class="stat__unit">{{ unit }}</span>
    </div>

    <div class="stat__foot">
      <span class="stat__delta" :class="{ 'is-danger': tone === 'danger' }">{{ delta }}</span>
      <span class="stat__hint">{{ hint }}</span>
    </div>

    <svg v-if="spark && spark.length" class="stat__spark" viewBox="0 0 120 34" preserveAspectRatio="none">
      <path :d="sparkArea" :fill="tone === 'danger' ? 'var(--danger-soft)' : 'var(--brand-soft)'" />
      <path
        :d="sparkLine"
        fill="none"
        :stroke="tone === 'danger' ? 'var(--danger)' : 'var(--brand)'"
        stroke-width="1.6"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
    </svg>
  </article>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from './AppIcon.vue'

const props = withDefaults(
  defineProps<{
    label: string
    value: string
    unit?: string
    delta: string
    hint: string
    icon: string
    tone?: 'default' | 'danger'
    spark?: number[]
  }>(),
  { unit: '', tone: 'default', spark: () => [] }
)

const points = computed(() => {
  const data = props.spark ?? []
  if (data.length < 2) return []
  const max = Math.max(...data)
  const min = Math.min(...data)
  const span = max - min || 1
  return data.map((value, index) => {
    const x = (index / (data.length - 1)) * 118 + 1
    const y = 31 - ((value - min) / span) * 26
    return [x, y] as [number, number]
  })
})

const sparkLine = computed(() =>
  points.value.map(([x, y], index) => `${index === 0 ? 'M' : 'L'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ')
)

const sparkArea = computed(() => {
  if (!points.value.length) return ''
  const first = points.value[0]
  const last = points.value[points.value.length - 1]
  return `${sparkLine.value} L${last[0].toFixed(1)} 33 L${first[0].toFixed(1)} 33 Z`
})
</script>

<style scoped>
.stat {
  position: relative;
  overflow: hidden;
  padding: 16px 18px 15px;
}

.stat__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.stat__label {
  color: var(--ink-3);
  font-size: 12px;
}

.stat__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border-radius: 9px;
  background: var(--brand-soft);
  color: var(--brand);
}

.stat__icon.is-danger {
  background: var(--danger-soft);
  color: var(--danger);
}

.stat__value {
  margin-top: 10px;
  color: var(--ink);
  font-size: 27px;
  font-weight: 700;
  line-height: 1.15;
  letter-spacing: 0.2px;
  font-variant-numeric: tabular-nums;
}

.stat__unit {
  margin-left: 4px;
  color: var(--ink-3);
  font-size: 12px;
  font-weight: 400;
}

.stat__foot {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
  font-size: 12px;
}

.stat__delta {
  color: var(--brand);
  font-weight: 600;
}

.stat__delta.is-danger {
  color: var(--danger);
}

.stat__hint {
  color: var(--ink-3);
}

.stat__spark {
  position: absolute;
  right: 14px;
  bottom: 12px;
  width: 104px;
  height: 30px;
  opacity: 0.9;
  pointer-events: none;
}

@media (max-width: 1280px) {
  .stat__spark {
    display: none;
  }
}
</style>
