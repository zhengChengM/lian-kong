import type { IconName } from '@/utils/icons'

/** 全链路六个环节 */
export type StageKey = 'origin' | 'supply' | 'manufacture' | 'distribution' | 'retail' | 'user'

export interface StageMeta {
  key: StageKey
  name: string
  short: string
  icon: IconName
  desc: string
}

export type MetricTone = 'normal' | 'brand' | 'warn'

export interface Metric {
  label: string
  value: string
  unit?: string
  tone?: MetricTone
}

export type NodeStatus = 'done' | 'current' | 'pending'

export interface TraceNode {
  id: string
  stage: StageKey
  title: string
  org: string
  /** 发生时间，格式 YYYY-MM-DD HH:mm */
  time: string
  location: string
  address: string
  operator?: string
  description: string
  metrics: Metric[]
  images?: string[]
  batchNo?: string
  certIds?: string[]
  status?: NodeStatus
}

export type CertStatus = 'valid' | 'expiring' | 'expired'

export interface TraceCert {
  id: string
  name: string
  issuer: string
  no: string
  issuedAt: string
  expiresAt: string
  status: CertStatus
  summary: string
  image?: string
}

export type CompanyRole = '原料主体' | '供应渠道' | '生产厂家' | '销售渠道' | '零售终端'

export interface TraceCompany {
  id: string
  name: string
  role: CompanyRole
  stage: StageKey
  creditCode: string
  address: string
  contact: string
  phone: string
  tags: string[]
  verified: boolean
}

export interface BlockProof {
  chain: string
  txHash: string
  height: string
  time: string
}

export interface TraceStats {
  nodeCount: number
  durationDays: number
  distanceKm: number
  scanCount: number
  firstScanAt: string
  lastScanAt: string
}

export interface TraceProduct {
  traceCode: string
  name: string
  brand: string
  spec: string
  category: string
  thumb: string
  batchNo: string
  productionDate: string
  expiryDate: string
  shelfLife: string
  origin: string
  price: string
  summary: Metric[]
  nodes: TraceNode[]
  certs: TraceCert[]
  companies: TraceCompany[]
  block: BlockProof
  stats: TraceStats
}

export interface TraceRecord {
  code: string
  name: string
  brand: string
  thumb: string
  origin: string
  queriedAt: string
}
