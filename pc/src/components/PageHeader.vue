<template>
  <header class="page-head">
    <div class="page-head__main">
      <span v-if="eyebrow" class="page-head__eyebrow">{{ eyebrow }}</span>
      <h1>{{ title }}</h1>
      <p v-if="desc">{{ desc }}</p>
    </div>
    <div v-if="$slots.actions" class="page-head__actions">
      <slot name="actions" />
    </div>
  </header>
</template>

<script setup lang="ts">
withDefaults(defineProps<{ title: string; desc?: string; eyebrow?: string }>(), {
  desc: '',
  eyebrow: '',
})
</script>

<style scoped>
.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
}

.page-head__eyebrow {
  display: block;
  margin-bottom: 4px;
  color: var(--brand);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 1.6px;
  text-transform: uppercase;
}

.page-head h1 {
  font-size: 23px;
  font-weight: 700;
  letter-spacing: 0.3px;
  color: var(--ink);
}

.page-head p {
  margin-top: 5px;
  color: var(--ink-3);
  font-size: 13px;
}

.page-head__actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
</style>
