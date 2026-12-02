/** 自定义导航栏尺寸计算（H5 / App / 小程序通用） */
export function useNavSize() {
  const info = uni.getSystemInfoSync()
  const statusBarHeight = info.statusBarHeight ?? 0
  const navBarHeight = 44
  return {
    statusBarHeight,
    navBarHeight,
    navTotalHeight: statusBarHeight + navBarHeight,
  }
}
