let BASE_URL = '/api/v1'
// #ifdef MP-WEIXIN
BASE_URL = 'http://127.0.0.1:8000/api/v1'
// #endif
// BASE_URL = 'http://192.168.0.106:8000/api/v1'

export const getHostUrl = () => {
    // #ifdef MP-WEIXIN
    return 'http://127.0.0.1:8000'
    // #endif
    return '' // For H5, relative path works fine with proxy
}

export function formatImageUrl(url: string | null | undefined): string {
    if (!url) return '/static/placeholder.png'
    if (url.startsWith('http://') || url.startsWith('https://') || url.startsWith('data:')) {
        return url
    }
    const host = getHostUrl()
    return url.startsWith('/') ? `${host}${url}` : `${host}/${url}`
}
interface RequestOptions {
    url: string
    method?: string
    data?: any
    header?: Record<string, string>
    showError?: boolean
    skipToken?: boolean
    _retryCount?: number
}
export function getToken(): string {
    return uni.getStorageSync('token') || ''
}
export function setToken(token: string) {
    uni.setStorageSync('token', token)
}
export function clearToken() {
    uni.removeStorageSync('token')
}
export function request<T = any>(options: RequestOptions): Promise<T> {
    const { url, method = 'GET', data, header = {}, showError = true, skipToken = false } = options
    const token = getToken()
    if (token && !skipToken) {
        header['Authorization'] = `Bearer ${token}`
    }
    return new Promise((resolve, reject) => {
        uni.request({
            url: `${BASE_URL}${url}`,
            method: method as any,
            data,
            header: {
                'Content-Type': 'application/json',
                ...header,
            },
            success: (res: any) => {
                if (res.statusCode === 401) {
                    clearToken()
                    uni.showToast({ title: '登录已过期，请重新登录', icon: 'none' })
                    setTimeout(() => {
                        uni.navigateTo({ url: '/pages/login/login' })
                    }, 1500)
                    reject(new Error('Unauthorized'))
                    return
                }
                const currentRetry = options._retryCount || 0
                const maxRetries = 2

                if (res.statusCode >= 500 && currentRetry < maxRetries) {
                    setTimeout(() => {
                        resolve(request({ ...options, _retryCount: currentRetry + 1 }))
                    }, 1000 * (currentRetry + 1))
                    return
                }

                if (res.statusCode >= 400) {
                    let msg = res.data?.detail || '请求失败'
                    if (Array.isArray(msg)) {
                        msg = msg.map((m: any) => m.msg || JSON.stringify(m)).join('; ')
                    }
                    if (typeof msg !== 'string') {
                        msg = JSON.stringify(msg)
                    }
                    if (showError) {
                        uni.showToast({ title: msg, icon: 'none' })
                    }
                    reject(new Error(msg))
                    return
                }
                resolve(res.data as T)
            },
            fail: (err: any) => {
                const currentRetry = options._retryCount || 0
                const maxRetries = 2
                if (currentRetry < maxRetries) {
                    setTimeout(() => {
                        resolve(request({ ...options, _retryCount: currentRetry + 1 }))
                    }, 1000 * (currentRetry + 1))
                    return
                }
                if (showError) {
                    uni.showToast({ title: '网络异常，请稍后重试', icon: 'none' })
                }
                reject(err)
            },
        })
    })
}
