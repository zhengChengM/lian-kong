import type { StageMeta } from '@/types'

/** 全链路环节定义：顺序即链路顺序 */
export const STAGES: StageMeta[] = [
  { key: 'origin', name: '原材料产地', short: '产地', icon: 'leaf', desc: '种植 / 养殖与采收' },
  { key: 'supply', name: '供应渠道', short: '供应', icon: 'truck', desc: '收购、初加工与集运' },
  { key: 'manufacture', name: '生产厂家', short: '生产', icon: 'factory', desc: '加工制造与出厂检验' },
  { key: 'distribution', name: '销售渠道', short: '经销', icon: 'warehouse', desc: '仓储与区域分销' },
  { key: 'retail', name: '零售店', short: '零售', icon: 'store', desc: '门店上架与销售' },
  { key: 'user', name: '用户手中', short: '到手', icon: 'user', desc: '签收与溯源查询' },
]

export const STAGE_MAP = STAGES.reduce((acc, item) => {
  acc[item.key] = item
  return acc
}, {} as Record<string, StageMeta>)

export const CERT_STATUS_TEXT = {
  valid: '有效',
  expiring: '即将到期',
  expired: '已过期',
} as const

export const BATCH_STATUS_TEXT = {
  active: '流通中',
  done: '已完成',
  risk: '异常',
  pending: '待启动',
} as const

export const CODE_STATUS_TEXT = {
  idle: '未激活',
  active: '已激活',
  scanned: '已扫码',
  risk: '风险码',
} as const
