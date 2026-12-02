<template>
  <div class="stepper">
    <div
      v-for="(stage, index) in STAGES"
      :key="stage.key"
      class="stepper__item"
      :class="{ 'is-done': !!nodeOf(stage.key), 'is-current': index === activeIndex }"
    >
      <div class="stepper__track">
        <div class="stepper__dot">
          <AppIcon :name="stage.icon" :size="18" />
        </div>
        <div v-if="index < STAGES.length - 1" class="stepper__line" />
      </div>
      <div class="stepper__text">
        <span class="stepper__name">{{ stage.name }}</span>
        <span class="stepper__meta">
          {{ nodeOf(stage.key) ? nodeOf(stage.key)?.time.slice(5) : '待上链' }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from './AppIcon.vue'
import { STAGES } from '@/constants/stages'
import type { StageKey, TraceNode } from '@/types'

const props = defineProps<{ nodes: TraceNode[] }>()

const activeIndex = computed(() => Math.max(props.nodes.length - 1, 0))

function nodeOf(key: StageKey) {
  return props.nodes.find((item) => item.stage === key)
}
</script>

<style scoped>
.stepper {
  display: flex;
  width: 100%;
}

.stepper__item {
  flex: 1;
  min-width: 0;
  padding-right: 10px;
}

.stepper__item:last-child {
  padding-right: 0;
}

.stepper__track {
  display: flex;
  align-items: center;
}

.stepper__dot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  flex-shrink: 0;
  border: 1px solid var(--line);
  border-radius: 50%;
  background: var(--surface-3);
  color: var(--ink-3);
  transition: all 0.2s ease;
}

.stepper__item.is-done .stepper__dot {
  border-color: transparent;
  background: var(--brand-soft);
  color: var(--brand);
}

.stepper__item.is-current .stepper__dot {
  background: var(--brand);
  color: #ffffff;
  box-shadow: 0 0 0 5px var(--brand-soft);
}

.stepper__line {
  flex: 1;
  height: 2px;
  margin-left: 8px;
  background: var(--line);
  border-radius: 2px;
}

.stepper__item.is-done .stepper__line {
  background: linear-gradient(90deg, var(--brand), var(--brand-soft));
}

.stepper__text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin-top: 10px;
  padding-right: 8px;
}

.stepper__name {
  overflow: hidden;
  color: var(--ink-2);
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.stepper__item.is-current .stepper__name {
  color: var(--brand);
  font-weight: 600;
}

.stepper__meta {
  overflow: hidden;
  color: var(--ink-3);
  font-size: 11px;
  white-space: nowrap;
  text-overflow: ellipsis;
}

@media (max-width: 880px) {
  .stepper__meta {
    display: none;
  }
}
</style>
