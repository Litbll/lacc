let BASE_URL = '/api/v1'
// #ifdef MP-WEIXIN
BASE_URL = 'http://192.168.0.106:8000/api/v1'
// #endif

interface RequestOptions {
    url: string
    method?: string
    data?: any
    header?: Record<string, string>
    showError?: boolean
    skipToken?: boolean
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
                if (res.statusCode >= 400) {
                    let msg = res.data?.detail || '请求失败'
                    // Handle Pydantic array errors
                    if (Array.isArray(msg)) {
                        msg = msg.map((m: any) => m.msg || JSON.stringify(m)).join('; ')
                    }
                    // Ensure msg is a string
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
                if (showError) {
                    uni.showToast({ title: '网络异常，请稍后重试', icon: 'none' })
                }
                reject(err)
            },
        })
    })
}
