import { PLATFORM_STATS, SAMPLE_CODES, TRACE_PRODUCTS } from '@/mock/trace-data'
import type { TraceProduct } from '@/types/trace'
import { request, USE_MOCK } from './request'

const MOCK_DELAY = 360

function delay<T>(data: T, ms = MOCK_DELAY): Promise<T> {
  return new Promise((resolve) => setTimeout(() => resolve(data), ms))
}

/** 根据溯源码查询全链路信息 */
export async function fetchTraceByCode(code: string): Promise<TraceProduct> {
  const keyword = code.trim().toUpperCase()
  if (!keyword) throw new Error('请输入溯源码')

  if (USE_MOCK) {
    const hit = TRACE_PRODUCTS.find((item) => item.traceCode.toUpperCase() === keyword)
    if (!hit) throw new Error('TRACE_NOT_FOUND')
    return delay(hit)
  }

  return request<TraceProduct>({
    url: `/trace/${encodeURIComponent(keyword)}`,
    method: 'GET',
  })
}

/** 首页示例商品（也用于扫码页兜底展示） */
export async function fetchSampleProducts(): Promise<TraceProduct[]> {
  if (USE_MOCK) return delay(TRACE_PRODUCTS, 120)
  return request<TraceProduct[]>({ url: '/trace/samples', method: 'GET' })
}

export async function fetchSampleCodes() {
  if (USE_MOCK) return delay(SAMPLE_CODES, 120)
  return request<typeof SAMPLE_CODES>({ url: '/trace/sample-codes', method: 'GET' })
}

export async function fetchPlatformStats() {
  if (USE_MOCK) return delay(PLATFORM_STATS, 120)
  return request<typeof PLATFORM_STATS>({ url: '/stats/overview', method: 'GET' })
}
