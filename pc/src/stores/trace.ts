import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { QueryRecord, TraceProduct } from '@/types'
import { nowText } from '@/utils/format'

const STORAGE_KEY = 'lk_admin_query_records'
const MAX_RECORDS = 6

function readRecords(): QueryRecord[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? (JSON.parse(raw) as QueryRecord[]) : []
  } catch {
    return []
  }
}

export const useTraceStore = defineStore('trace', () => {
  const records = ref<QueryRecord[]>(readRecords())

  function persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(records.value))
  }

  /** 查询成功后写入最近查询（同一溯源码只保留最新一条） */
  function addQuery(product: TraceProduct) {
    const record: QueryRecord = {
      code: product.traceCode,
      name: product.name,
      time: nowText(),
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

  const recentRecords = computed(() => records.value.slice(0, 4))

  return { records, recentRecords, addQuery, clearRecords }
})
