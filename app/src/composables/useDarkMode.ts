import { ref } from 'vue'

const isDark = ref(false)
let inited = false

function init() {
  if (inited) return
  inited = true

  // #ifdef H5
  if (typeof window !== 'undefined' && window.matchMedia) {
    const query = window.matchMedia('(prefers-color-scheme: dark)')
    isDark.value = query.matches
    const handler = (event: MediaQueryListEvent) => {
      isDark.value = event.matches
    }
    query.addEventListener ? query.addEventListener('change', handler) : query.addListener(handler)
  }
  // #endif

  // #ifndef H5
  const info = uni.getSystemInfoSync()
  isDark.value = info.theme === 'dark'
  uni.onThemeChange?.((res) => {
    isDark.value = res.theme === 'dark'
  })
  // #endif
}

/** 深浅色模式（模块级单例，避免重复监听） */
export function useDarkMode() {
  init()
  return isDark
}
