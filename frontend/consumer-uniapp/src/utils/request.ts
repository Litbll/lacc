/**
 * HTTP 请求封装
 * 统一处理请求/响应拦截、Token 管理、错误提示
 */

const BASE_URL = 'http://localhost:8080/api/v1';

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

/**
 * 统一请求方法
 */
export function request<T = any>(options: RequestOptions): Promise<T> {
    const { url, method = 'GET', data, header = {}, needAuth = false } = options;

    // 添加 Token
    if (needAuth) {
        const token = uni.getStorageSync('token');
        if (!token) {
            uni.showToast({ title: '请先登录', icon: 'none' });
            uni.navigateTo({ url: '/pages/auth/login' });
            return Promise.reject(new Error('未登录'));
        }
        header['Authorization'] = `Bearer ${token}`;
    }

    return new Promise((resolve, reject) => {
        uni.request({
            url: `${BASE_URL}${url}`,
            method,
            data,
            header: {
                'Content-Type': 'application/json',
                ...header
            },
            success: (res: any) => {
                const response = res.data as ApiResponse<T>;

                // 根据后端返回格式调整
                if (res.statusCode === 200) {
                    // 如果后端直接返回数据数组/对象
                    if (Array.isArray(res.data) || typeof res.data === 'object') {
                        resolve(res.data as T);
                    } else if (response.code === 0 || response.code === 200) {
                        resolve(response.data);
                    } else {
                        uni.showToast({ title: response.message || '请求失败', icon: 'none' });
                        reject(new Error(response.message));
                    }
                } else if (res.statusCode === 401) {
                    uni.showToast({ title: '登录已过期', icon: 'none' });
                    uni.removeStorageSync('token');
                    uni.removeStorageSync('userInfo');
                    uni.navigateTo({ url: '/pages/auth/login' });
                    reject(new Error('未授权'));
                } else {
                    uni.showToast({ title: `请求失败: ${res.statusCode}`, icon: 'none' });
                    reject(new Error(`HTTP ${res.statusCode}`));
                }
            },
            fail: (err) => {
                console.error('Request failed:', err);
                uni.showToast({ title: '网络请求失败', icon: 'none' });
                reject(err);
            }
        });
    });
}

/**
 * GET 请求
 */
export function get<T = any>(url: string, params?: any, needAuth = false): Promise<T> {
    const queryString = params ? '?' + Object.keys(params).map(k => `${k}=${params[k]}`).join('&') : '';
    return request<T>({ url: url + queryString, method: 'GET', needAuth });
}

/**
 * POST 请求
 */
export function post<T = any>(url: string, data?: any, needAuth = false): Promise<T> {
    return request<T>({ url, method: 'POST', data, needAuth });
}

/**
 * PUT 请求
 */
export function put<T = any>(url: string, data?: any, needAuth = false): Promise<T> {
    return request<T>({ url, method: 'PUT', data, needAuth });
}

/**
 * DELETE 请求
 */
export function del<T = any>(url: string, needAuth = false): Promise<T> {
    return request<T>({ url, method: 'DELETE', needAuth });
}
