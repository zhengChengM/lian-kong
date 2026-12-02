<template>
  <div class="timeline">
    <article v-for="(node, index) in nodes" :key="node.id" class="tl-item">
      <div class="tl-rail">
        <span class="tl-dot" :class="{ 'is-current': index === nodes.length - 1 }" />
        <span v-if="index < nodes.length - 1" class="tl-line" />
      </div>

      <div
        class="tl-card"
        role="button"
        tabindex="0"
        @click="emit('select', node)"
        @keydown.enter="emit('select', node)"
      >
        <div class="tl-head">
          <StatusTag :text="stageName(node.stage)" tone="brand" />
          <span class="tl-time mono">{{ node.time }}</span>
        </div>

        <h4>{{ node.title }}</h4>

        <div class="tl-org">
          <AppIcon name="pin" :size="13" />
          <span class="ellipsis">{{ node.org }}</span>
        </div>

        <p class="tl-desc">{{ node.description }}</p>

        <div class="tl-metrics">
          <div v-for="metric in node.metrics" :key="metric.label" class="tl-metric">
            <span class="tl-metric__label">{{ metric.label }}</span>
            <span class="tl-metric__value" :class="{ 'is-brand': metric.tone === 'brand' }">
              {{ metric.value }}<i v-if="metric.unit">{{ metric.unit }}</i>
            </span>
          </div>
        </div>

        <div class="tl-foot">
          <img v-if="node.images && node.images.length" class="tl-thumb" :src="node.images[0]" alt="" />
          <span class="tl-more">
            查看环节详情
            <AppIcon name="chevron-right" :size="12" />
          </span>
        </div>
      </div>
    </article>
  </div>
</template>

<script setup lang="ts">
import AppIcon from './AppIcon.vue'
import StatusTag from './StatusTag.vue'
import { STAGE_MAP } from '@/constants/stages'
import type { StageKey, TraceNode } from '@/types'

defineProps<{ nodes: TraceNode[] }>()
const emit = defineEmits<{ (event: 'select', node: TraceNode): void }>()

function stageName(key: StageKey) {
  return STAGE_MAP[key]?.name ?? ''
}
</script>

<style scoped>
.timeline {
  display: flex;
  flex-direction: column;
}

.tl-item {
  display: flex;
  gap: 14px;
}

.tl-rail {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 18px;
  flex-shrink: 0;
  padding-top: 24px;
}

.tl-dot {
  width: 11px;
  height: 11px;
  flex-shrink: 0;
  border: 2px solid var(--brand);
  border-radius: 50%;
  background: var(--surface);
  box-sizing: border-box;
}

.tl-dot.is-current {
  box-shadow: 0 0 0 5px var(--brand-soft);
}

.tl-line {
  flex: 1;
  width: 2px;
  margin: 6px 0;
  background: linear-gradient(to bottom, var(--brand), var(--line-2));
  opacity: 0.4;
}

.tl-card {
  flex: 1;
  min-width: 0;
  margin-bottom: 16px;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  cursor: pointer;
  transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease;
}

.tl-card:hover {
  border-color: color-mix(in srgb, var(--brand) 26%, var(--line));
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}

.tl-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.tl-time {
  color: var(--ink-3);
  font-size: 11px;
}

.tl-card h4 {
  margin-top: 9px;
  color: var(--ink);
  font-size: 15px;
  font-weight: 650;
  letter-spacing: 0.2px;
}

.tl-org {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: 5px;
  color: var(--ink-3);
  font-size: 12px;
}

.tl-desc {
  display: -webkit-box;
  overflow: hidden;
  margin-top: 8px;
  color: var(--ink-2);
  font-size: 12.5px;
  line-height: 1.65;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.tl-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px dashed var(--line);
}

.tl-metric {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.tl-metric__label {
  color: var(--ink-3);
  font-size: 11px;
}

.tl-metric__value {
  overflow: hidden;
  color: var(--ink);
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.tl-metric__value.is-brand {
  color: var(--brand);
}

.tl-metric__value i {
  margin-left: 2px;
  color: var(--ink-3);
  font-size: 10px;
  font-style: normal;
  font-weight: 400;
}

.tl-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 12px;
}

.tl-thumb {
  width: 84px;
  height: 50px;
  border-radius: 7px;
  object-fit: cover;
  background: var(--surface-3);
}

.tl-more {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  margin-left: auto;
  color: var(--ink-3);
  font-size: 12px;
}

.tl-card:hover .tl-more {
  color: var(--brand);
}

@media (max-width: 720px) {
  .tl-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
