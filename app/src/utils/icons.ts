export type IconName =
  | 'home'
  | 'record'
  | 'help'
  | 'search'
  | 'scan'
  | 'shield'
  | 'location'
  | 'clock'
  | 'chevron-right'
  | 'arrow-left'
  | 'share'
  | 'leaf'
  | 'truck'
  | 'factory'
  | 'warehouse'
  | 'store'
  | 'user'
  | 'package'
  | 'check'
  | 'alert'
  | 'document'
  | 'copy'
  | 'close'
  | 'phone'
  | 'link'

const PATHS: Record<IconName, string> = {
  home: '<path d="M3.5 10.4 12 3.6l8.5 6.8"/><path d="M5.8 9.2V20.4h12.4V9.2"/>',
  record:
    '<path d="M3.6 12a8.4 8.4 0 1 0 2.5-6"/><path d="M3.2 4.6v4.2h4.2"/><path d="M12 7.6V12l3.1 1.9"/>',
  help: '<circle cx="12" cy="12" r="8.5"/><path d="M9.5 9.4a2.5 2.5 0 1 1 3.4 2.3c-.7.3-1 .9-1 1.7v.3"/><path d="M12 16.7v.2"/>',
  search: '<circle cx="11" cy="11" r="6.4"/><path d="m15.7 15.7 4.3 4.3"/>',
  scan: '<path d="M4 8.4V6a2 2 0 0 1 2-2h2.4"/><path d="M20 8.4V6a2 2 0 0 0-2-2h-2.4"/><path d="M4 15.6V18a2 2 0 0 0 2 2h2.4"/><path d="M20 15.6V18a2 2 0 0 1-2 2h-2.4"/><path d="M3.4 12h17.2"/>',
  shield:
    '<path d="M12 3.2 19 6v6c0 4.2-2.9 7.7-7 9-4.1-1.3-7-4.8-7-9V6Z"/><path d="m8.9 12.1 2.2 2.2 4.1-4.3"/>',
  location:
    '<path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11Z"/><circle cx="12" cy="10" r="2.5"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.2V12l3.2 1.9"/>',
  'chevron-right': '<path d="m9.4 4.8 7.2 7.2-7.2 7.2"/>',
  'arrow-left': '<path d="M15 4.8 7.8 12 15 19.2"/>',
  share:
    '<circle cx="17.6" cy="6" r="2.4"/><circle cx="6.4" cy="12" r="2.4"/><circle cx="17.6" cy="18" r="2.4"/><path d="m8.6 10.9 6.8-3.7"/><path d="m8.6 13.1 6.8 3.7"/>',
  leaf: '<path d="M20.2 3.8C12 3.8 5.8 7.7 5.8 13.7a5.9 5.9 0 0 0 5.9 5.9c6 0 8.5-8 8.5-15.8Z"/><path d="M3.8 20.2c1.9-5 5.9-8.2 10.8-9.1"/>',
  truck:
    '<path d="M2.8 7h10v9.2h-10z"/><path d="M12.8 10.2h3.8l3.4 3.3v2.7h-7.2z"/><circle cx="6.6" cy="18.2" r="1.7"/><circle cx="16.8" cy="18.2" r="1.7"/>',
  factory:
    '<path d="M3.8 20.2V10l4.7 2.9V10l4.7 2.9V7l6.9 3.3v9.9z"/><path d="M3.8 20.2h16.4"/><path d="M7.6 20.2v-2.8h3v2.8"/>',
  warehouse:
    '<path d="M3.4 20.2V9.2L12 5.2l8.6 4v11"/><path d="M7.2 20.2v-6h9.6v6"/><path d="M7.2 16.9h9.6"/>',
  store:
    '<path d="M4.2 9.4h15.6v10.8H4.2z"/><path d="M3.2 9.4 5 4.2h14l1.8 5.2"/><path d="M9.4 20.2v-4.8h5.2v4.8"/>',
  user: '<circle cx="12" cy="8.2" r="3.5"/><path d="M5.2 20c.8-3.5 3.5-5.4 6.8-5.4s6 1.9 6.8 5.4"/>',
  package:
    '<path d="m12 3.2 8 4.4v8.8L12 20.8l-8-4.4V7.6z"/><path d="m4.2 7.7 7.8 4.4 7.8-4.4"/><path d="M12 12.1v8.7"/>',
  check: '<path d="m5 12.6 4.4 4.4L19 7.4"/>',
  alert: '<path d="M12 3.8 3.6 19h16.8z"/><path d="M12 9.4v4.2"/><path d="M12 16.4v.2"/>',
  document:
    '<path d="M6 3.2h7.6L18 7.6v13.2H6z"/><path d="M13.6 3.2v4.4H18"/><path d="M9 12.4h6"/><path d="M9 16.2h6"/>',
  copy: '<rect x="8.8" y="8.8" width="11" height="11" rx="2.2"/><path d="M15.2 5.4A1.6 1.6 0 0 0 13.6 3.8H5.2a1 1 0 0 0-1 1v8.4a1.6 1.6 0 0 0 1.6 1.6"/>',
  close: '<path d="m6 6 12 12"/><path d="M18 6 6 18"/>',
  phone:
    '<path d="M7.2 3.8h3l1.4 3.5-2 1.4a11 11 0 0 0 5.7 5.7l1.4-2 3.5 1.4v3a2 2 0 0 1-2.2 2A16.4 16.4 0 0 1 5.2 6a2 2 0 0 1 2-2.2Z"/>',
  link: '<path d="M10.2 13.8a4 4 0 0 0 5.7 0l2.6-2.6a4 4 0 0 0-5.7-5.7l-1.3 1.3"/><path d="M13.8 10.2a4 4 0 0 0-5.7 0l-2.6 2.6a4 4 0 0 0 5.7 5.7l1.3-1.3"/>',
}

/**
 * 生成 data URI 形式的 SVG 图标（无需字体文件 / 图片资源）
 * 说明：H5、App 端表现最佳；小程序端对 SVG data URI 支持有限，后续可替换为 iconfont。
 */
export function iconUri(name: IconName, color = '#101418', size = 48): string {
  const svg =
    `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 24 24" ` +
    `fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">` +
    `${PATHS[name]}</svg>`
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`
}
