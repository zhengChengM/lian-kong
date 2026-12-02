<template>
  <div class="empty">
    <div class="empty__icon">
      <AppIcon :name="icon" :size="26" />
    </div>
    <h4>{{ title }}</h4>
    <p>{{ desc }}</p>
    <div v-if="$slots.default" class="empty__actions">
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
import AppIcon from './AppIcon.vue'

withDefaults(defineProps<{ icon?: string; title: string; desc?: string }>(), {
  icon: 'search',
  desc: '',
})
</script>

<style scoped>
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 52px 24px;
  text-align: center;
}

.empty__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 54px;
  height: 54px;
  margin-bottom: 14px;
  border-radius: 16px;
  background: var(--surface-3);
  color: var(--ink-3);
}

.empty h4 {
  font-size: 15px;
  font-weight: 600;
  color: var(--ink);
}

.empty p {
  max-width: 420px;
  margin-top: 6px;
  color: var(--ink-3);
  font-size: 13px;
}

.empty__actions {
  display: flex;
  gap: 10px;
  margin-top: 18px;
}
</style>
