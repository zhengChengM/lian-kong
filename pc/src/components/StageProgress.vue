<template>
  <div class="sp">
    <div class="sp__track">
      <div
        v-for="(stage, index) in STAGES"
        :key="stage.key"
        class="sp__step"
        :class="{ 'is-done': index < progress, 'is-current': index === progress }"
      >
        <span class="sp__dot">
          <AppIcon v-if="index < progress" name="check" :size="8" :stroke-width="3" />
        </span>
        <span v-if="index < STAGES.length - 1" class="sp__line" />
      </div>
    </div>
    <span class="sp__label" :class="{ 'is-done': progress >= STAGES.length }">{{ label }}</span>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from './AppIcon.vue'
import { STAGES } from '@/constants/stages'

const props = defineProps<{ progress: number }>()

const label = computed(() => {
  if (props.progress >= STAGES.length) return '链路完成'
  const stage = STAGES[props.progress]
  return stage ? `${stage.short}环节` : '待启动'
})
</script>

<style scoped>
.sp {
  display: flex;
  align-items: center;
  gap: 9px;
}

.sp__track {
  display: flex;
  align-items: center;
  width: 92px;
  flex-shrink: 0;
}

.sp__step {
  display: flex;
  flex: 1;
  align-items: center;
}

.sp__dot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 10px;
  height: 10px;
  flex-shrink: 0;
  border: 1.5px solid var(--line-2);
  border-radius: 50%;
  background: var(--surface);
  color: #ffffff;
}

.sp__step.is-done .sp__dot {
  border-color: var(--brand);
  background: var(--brand);
}

.sp__step.is-current .sp__dot {
  border-color: var(--brand);
  background: var(--brand-soft);
  box-shadow: 0 0 0 3px var(--brand-soft);
}

.sp__line {
  flex: 1;
  height: 1.5px;
  background: var(--line-2);
}

.sp__step.is-done .sp__line {
  background: var(--brand);
}

.sp__label {
  color: var(--ink-2);
  font-size: 12px;
  white-space: nowrap;
}

.sp__label.is-done {
  color: var(--brand);
}
</style>
