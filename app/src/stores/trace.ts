import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { TraceProduct, TraceRecord } from '@/types/trace'
import { nowText } from '@/utils/format'

const STORAGE_KEY = 'lk_trace_records'
const MAX_RECORDS = 30

export const useTraceStore = defineStore('trace', () => {
  const records = ref<TraceRecord[]>([])
  const ready = ref(false)

  function load() {
    if (ready.value) return
    try {
      records.value = (uni.getStorageSync(STORAGE_KEY) as TraceRecord[]) || []
    } catch {
      records.value = []
    }
    ready.value = true
  }

  function persist() {
    uni.setStorageSync(STORAGE_KEY, records.value)
  }

  /** 查询成功后写入本地历史（同一溯源码只保留最新一条） */
  function addRecord(product: TraceProduct) {
    load()
    const record: TraceRecord = {
      code: product.traceCode,
      name: product.name,
      brand: product.brand,
      thumb: product.thumb,
      origin: product.origin,
      queriedAt: nowText(),
    }
    records.value = [record, ...records.value.filter((item) => item.code !== product.traceCode)].slice(
      0,
      MAX_RECORDS
    )
    persist()
  }

  function clearRecords() {
    records.value = []
    persist()
  }

  const recentRecords = computed(() => records.value.slice(0, 3))

  return { records, recentRecords, load, addRecord, clearRecords }
})
