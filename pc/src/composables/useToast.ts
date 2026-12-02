import { reactive } from 'vue'

type ToastType = 'success' | 'info' | 'error'

export interface ToastItem {
  id: number
  message: string
  type: ToastType
}

const toasts = reactive<ToastItem[]>([])
let seed = 0

function dismiss(id: number) {
  const index = toasts.findIndex((item) => item.id === id)
  if (index > -1) toasts.splice(index, 1)
}

function push(message: string, type: ToastType = 'success') {
  const id = ++seed
  toasts.push({ id, message, type })
  window.setTimeout(() => dismiss(id), 2400)
}

export function useToast() {
  return { toasts, push, dismiss }
}
