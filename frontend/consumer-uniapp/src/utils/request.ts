/**
 * HTTP 请求封装
 * - 统一处理 Token / 错误提示
 * - 自动过滤 undefined/null 查询参数
 * - 兼容后端返回：{ ok: true, data } / { code, message, data } / 直接数组
 */

const DEFAULT_API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

export function getApiBaseUrl(): string {
    const override = uni.getStorageSync('api_base_url');
    return typeof override === 'string' && override.trim() ? override.trim() : DEFAULT_API_BASE_URL;
}

let isRedirectingToLogin = false;
function redirectToLoginOnce() {
    if (isRedirectingToLogin) return;
    isRedirectingToLogin = true;
    uni.navigateTo({
        url: '/pages/auth/login',
        complete: () => {
            setTimeout(() => {
                isRedirectingToLogin = false;
            }, 800);
        },
    });
}

interface RequestOptions {
    url: string;
    method?: 'GET' | 'POST' | 'PUT' | 'DELETE';
    data?: any;
    header?: any;
    needAuth?: boolean;
}

interface ApiResponse<T = any> {
    code: number;
    message: string;
    data: T;
}

function extractErrorMessage(payload: any, status: number): string {
    if (payload) {
        if (typeof payload === 'string') return payload;
        if (typeof payload === 'object') {
            if (typeof payload.detail === 'string' && payload.detail.trim()) return payload.detail.trim();
            if (typeof payload.message === 'string' && payload.message.trim()) return payload.message.trim();
            // FastAPI validation errors: { detail: [ { msg } ... ] }
            if (Array.isArray(payload.detail)) {
                const msgs = payload.detail
                    .map((d: any) => (d && typeof d.msg === 'string' ? d.msg : ''))
                    .filter(Boolean);
                if (msgs.length) return msgs.join('；');
            }
        }
    }
    if (status === 409) return '数据冲突，请检查是否已注册';
    if (status === 404) return '接口不存在';
    return `请求失败（${status}）`;
}

export function request<T = any>(options: RequestOptions): Promise<T> {
    const { url, method = 'GET', data, header = {}, needAuth = false } = options;

    if (needAuth) {
        const token = uni.getStorageSync('token');
        if (!token) {
            uni.showToast({ title: '请先登录', icon: 'none' });
            redirectToLoginOnce();
            return Promise.reject(new Error('未登录'));
        }
        header['Authorization'] = `Bearer ${token}`;
    }

    return new Promise((resolve, reject) => {
        uni.request({
            url: `${getApiBaseUrl()}${url}`,
            method,
            data,
            header: {
                'Content-Type': 'application/json',
                ...header,
            },
            success: (res: any) => {
                const status = res.statusCode;
                const payload: any = res.data;

                if (status >= 200 && status < 300) {
                    if (payload && typeof payload === 'object' && 'ok' in payload && 'data' in payload) {
                        resolve(payload.data as T);
                        return;
                    }

                    if (payload && typeof payload === 'object' && ('code' in payload || 'message' in payload)) {
                        const response = payload as ApiResponse<T>;
                        if (response.code === 0 || response.code === 200) {
                            resolve(response.data);
                        } else {
                            uni.showToast({ title: response.message || '请求失败', icon: 'none' });
                            reject(new Error(response.message || '请求失败'));
                        }
                        return;
                    }

                    resolve(payload as T);
                    return;
                }

                if (status === 401) {
                    if (needAuth) {
                        uni.showToast({ title: '登录已过期，请重新登录', icon: 'none' });
                        uni.removeStorageSync('token');
                        uni.removeStorageSync('userInfo');
                        redirectToLoginOnce();
                        reject(new Error('未授权'));
                        return;
                    }
                    const message = extractErrorMessage(payload, status);
                    uni.showToast({ title: message, icon: 'none' });
                    reject(new Error(message));
                    return;
                }

                const message = extractErrorMessage(payload, status);
                uni.showToast({ title: message, icon: 'none' });
                reject(new Error(message));
            },
            fail: (err) => {
                console.error('Request failed:', err);
                uni.showToast({ title: '网络请求失败', icon: 'none' });
                reject(err);
            },
        });
    });
}

export function get<T = any>(url: string, params?: any, needAuth = false): Promise<T> {
    const queryEntries = params
        ? Object.entries(params).filter(([, value]) => value !== undefined && value !== null && value !== '')
        : [];

    const queryString = queryEntries.length
        ? '?' + queryEntries.map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`).join('&')
        : '';

    return request<T>({ url: url + queryString, method: 'GET', needAuth });
}

export function post<T = any>(url: string, data?: any, needAuth = false): Promise<T> {
    return request<T>({ url, method: 'POST', data, needAuth });
}

export function put<T = any>(url: string, data?: any, needAuth = false): Promise<T> {
    return request<T>({ url, method: 'PUT', data, needAuth });
}

export function del<T = any>(url: string, needAuth = false): Promise<T> {
    return request<T>({ url, method: 'DELETE', needAuth });
}
