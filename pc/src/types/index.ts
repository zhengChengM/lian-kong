/** 全链路六个环节 */
export type StageKey = 'origin' | 'supply' | 'manufacture' | 'distribution' | 'retail' | 'user'

export type IconName =
  | 'dashboard'
  | 'search'
  | 'box'
  | 'qrcode'
  | 'building'
  | 'file'
  | 'chart'
  | 'settings'
  | 'bell'
  | 'sun'
  | 'moon'
  | 'chevron-down'
  | 'chevron-right'
  | 'copy'
  | 'check'
  | 'shield'
  | 'link'
  | 'alert'
  | 'clock'
  | 'pin'
  | 'phone'
  | 'users'
  | 'scan'
  | 'close'
  | 'plus'
  | 'filter'
  | 'more'
  | 'arrow-up-right'
  | 'refresh'
  | 'download'
  | 'leaf'
  | 'truck'
  | 'factory'
  | 'warehouse'
  | 'store'
  | 'user'
  | 'share'
  | 'help'
  | 'history'
  | 'database'
  | 'activity'
  | 'lock'
  | 'external'
  | 'calendar'
  | 'arrow-right'
  | 'trending'
  | 'check-circle'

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

export interface QueryRecord {
  code: string
  name: string
  time: string
}

/* ============================ 管理端扩展模型 ============================ */

export type BatchStatus = 'active' | 'done' | 'risk' | 'pending'

export interface Batch {
  id: string
  batchNo: string
  productName: string
  productCode: string
  brand: string
  category: string
  specification: string
  thumb: string
  productionDate: string
  expiryDate: string
  quantity: number
  unit: string
  /** 已完成环节数量 0-6 */
  progress: number
  currentNode: StageKey
  status: BatchStatus
  updatedAt: string
}

export type CodeStatus = 'idle' | 'active' | 'scanned' | 'risk'

export interface CodeItem {
  code: string
  productName: string
  productCode: string
  batchNo: string
  status: CodeStatus
  scans: number
  firstScanAt: string
  createdAt: string
}

export interface Entity {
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
  productCount: number
  joinedAt: string
}

export interface CertItem extends TraceCert {
  entity: string
  productName: string
  stage: StageKey
}

export interface AlertItem {
  id: string
  title: string
  desc: string
  level: 'high' | 'medium' | 'low'
  time: string
  handled: boolean
}

export interface ActivityItem {
  id: string
  productName: string
  batchNo: string
  stage: StageKey
  title: string
  org: string
  time: string
  txHash: string
}

export interface AnomalyItem {
  id: string
  code: string
  productName: string
  region: string
  scans: number
  type: string
  level: 'high' | 'medium' | 'low'
  time: string
  handled: boolean
}

export interface CategoryShare {
  label: string
  value: number
  color: string
}

export interface RegionStat {
  region: string
  value: number
  ratio: number
}
