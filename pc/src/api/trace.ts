import { TRACE_PRODUCTS } from '@/mock/data'
import type { TraceProduct } from '@/types'

const MOCK_DELAY = 280

function delay<T>(data: T, ms = MOCK_DELAY): Promise<T> {
  return new Promise((resolve) => setTimeout(() => resolve(data), ms))
}

/** 根据溯源码查询全链路信息（当前走本地模拟数据，后续可直接替换为真实接口） */
export async function fetchTraceByCode(code: string): Promise<TraceProduct> {
  const keyword = code.trim().toUpperCase()
  if (!keyword) throw new Error('请输入溯源码')
  const hit = TRACE_PRODUCTS.find((item) => item.traceCode.toUpperCase() === keyword)
  if (!hit) throw new Error('TRACE_NOT_FOUND')
  return delay(hit)
}

export async function fetchSampleProducts(): Promise<TraceProduct[]> {
  return delay(TRACE_PRODUCTS, 120)
}
