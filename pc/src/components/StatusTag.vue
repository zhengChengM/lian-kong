<template>
  <span class="tag" :class="`tag--${tone}`">
    <span v-if="dot" class="dot" />
    {{ text }}
  </span>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    text: string
    tone?: 'brand' | 'neutral' | 'warn' | 'danger' | 'info'
    dot?: boolean
  }>(),
  { tone: 'neutral', dot: false }
)
</script>
