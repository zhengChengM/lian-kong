/** 统一请求层：当前阶段使用本地 Mock，接入 api 服务后切换 VITE_USE_MOCK=false 即可 */
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'
export const BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export function request<T>(
  options: UniApp.RequestOptions & { url: string }
): Promise<T> {
  return new Promise((resolve, reject) => {
    uni.request({
      ...options,
      url: `${BASE_URL}${options.url}`,
      success: (res) => {
        const body = res.data as ApiResponse<T>
        if (res.statusCode >= 200 && res.statusCode < 300 && body?.code === 0) {
          resolve(body.data)
        } else {
          reject(new Error(body?.message || '服务异常，请稍后重试'))
        }
      },
      fail: () => reject(new Error('网络异常，请检查网络后重试')),
    })
  })
}
