import { ref } from 'vue'
import { defineStore } from 'pinia'

export type ThemeMode = 'light' | 'dark'

export const useThemeStore = defineStore('theme', () => {
  const mode = ref<ThemeMode>(
    document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light'
  )

  function apply() {
    document.documentElement.setAttribute('data-theme', mode.value)
    localStorage.setItem('lk_admin_theme', mode.value)
  }

  function toggle() {
    mode.value = mode.value === 'dark' ? 'light' : 'dark'
    apply()
  }

  function setMode(next: ThemeMode) {
    mode.value = next
    apply()
  }

  return { mode, toggle, setMode, apply }
})
