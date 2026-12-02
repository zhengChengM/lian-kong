/** 时间 / 文案格式化工具 */

/** 2026-04-05 07:30 -> 04-05 07:30 */
export function shortTime(input: string): string {
  if (!input) return ''
  const parts = input.split(' ')
  const date = parts[0]?.split('-') ?? []
  if (date.length < 3) return input
  return `${date[1]}-${date[2]}${parts[1] ? ` ${parts[1]}` : ''}`
}

/** 2026-04-05 07:30 -> 2026.04.05 */
export function dotDate(input: string): string {
  return input ? input.slice(0, 10).replace(/-/g, '.') : ''
}

/** 溯源码四位分组，便于核对 */
export function groupCode(code: string): string {
  return (code.match(/.{1,4}/g) || []).join(' ')
}

export function relativeTime(input: string): string {
  const target = new Date(input.replace(/-/g, '/')).getTime()
  if (Number.isNaN(target)) return input
  const diff = Date.now() - target
  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour
  if (diff < minute) return '刚刚'
  if (diff < hour) return `${Math.floor(diff / minute)} 分钟前`
  if (diff < day) return `${Math.floor(diff / hour)} 小时前`
  if (diff < day * 30) return `${Math.floor(diff / day)} 天前`
  return input.slice(0, 10)
}

/** 千分位 */
export function thousands(value: number): string {
  return value.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

/** 当前时间：YYYY-MM-DD HH:mm */
export function nowText(): string {
  const date = new Date()
  const pad = (value: number) => String(value).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(
    date.getHours()
  )}:${pad(date.getMinutes())}`
}

/** 2026-11-02 -> 11/02 */
export function monthDay(input: string): string {
  if (!input) return ''
  const parts = input.slice(0, 10).split('-')
  return parts.length === 3 ? `${parts[1]}/${parts[2]}` : input
}

/** 计算距离到期天数（相对今天） */
export function daysToExpire(dateText: string): number {
  const target = new Date(`${dateText.slice(0, 10)}T23:59:59`).getTime()
  if (Number.isNaN(target)) return 0
  return Math.ceil((target - Date.now()) / 86400000)
}

/** 导出 CSV（带 BOM，Excel 中文不乱码） */
export function downloadCsv(filename: string, headers: string[], rows: (string | number)[][]) {
  const escape = (cell: string | number) => `"${String(cell).replace(/"/g, '""')}"`
  const content = `\uFEFF${[headers, ...rows].map((row) => row.map(escape).join(',')).join('\r\n')}`
  const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}
